"""Optional Activity 7 extension: Biased-Randomized Greedy for the 0-1 Knapsack Problem.

Demonstrates the Open/Closed and Dependency Inversion principles by reusing the exact
same ``BiasedSampler`` abstractions from ``shared.core.randomization`` on a completely
different combinatorial optimization problem (0-1 Knapsack).
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from shared.core.interfaces import BiasedSampler
from shared.core.results import SolveResult


@dataclass(frozen=True, slots=True)
class KnapsackItem:
    """Single item in a 0-1 Knapsack instance."""

    index: int
    value: int
    weight: int

    @property
    def ratio(self) -> float:
        return self.value / self.weight if self.weight > 0 else float("inf")


@dataclass(frozen=True, slots=True)
class KnapsackInstance:
    """Immutable 0-1 Knapsack problem instance."""

    name: str
    capacity: int
    items: tuple[KnapsackItem, ...]
    optimal_value: int | None = None

    @property
    def n_items(self) -> int:
        return len(self.items)


@dataclass(frozen=True, slots=True)
class KnapsackSolution:
    """Feasible selection of items for a 0-1 Knapsack instance."""

    selected_indices: tuple[int, ...]
    total_value: int
    total_weight: int

    def validate(self, instance: KnapsackInstance) -> None:
        if len(set(self.selected_indices)) != len(self.selected_indices):
            raise ValueError("Duplicate item in knapsack solution.")
        by_idx = {item.index: item for item in instance.items}
        weight = sum(by_idx[idx].weight for idx in self.selected_indices)
        value = sum(by_idx[idx].value for idx in self.selected_indices)
        if weight > instance.capacity:
            raise ValueError(f"Knapsack capacity exceeded: {weight} > {instance.capacity}.")
        if weight != self.total_weight or value != self.total_value:
            raise ValueError("Inconsistent total weight/value in knapsack solution.")


def solve_knapsack_exact_dp(instance: KnapsackInstance) -> int:
    """Compute exact 0-1 Knapsack optimum via 1D dynamic programming."""
    dp = np.zeros(instance.capacity + 1, dtype=np.int64)
    for item in instance.items:
        w = item.weight
        if w <= instance.capacity:
            dp[w:] = np.maximum(dp[w:], dp[: instance.capacity + 1 - w] + item.value)
    return int(dp[instance.capacity])


def build_knapsack_benchmark_suite() -> list[KnapsackInstance]:
    """Generate 6 reproducible 0-1 Knapsack benchmarks (Pisinger-style families)."""
    rng = np.random.default_rng(2026)
    instances: list[KnapsackInstance] = []

    specs = [
        ("kp_uncorr_50", 50, "uncorrelated", 0.45),
        ("kp_weak_50", 50, "weak", 0.45),
        ("kp_strong_50", 50, "strong", 0.50),
        ("kp_subset_50", 50, "subset_sum", 0.50),
        ("kp_strong_80", 80, "strong", 0.45),
        ("kp_subset_80", 80, "subset_sum", 0.45),
    ]

    for name, n, kind, cap_frac in specs:
        weights = rng.integers(10, 101, size=n)
        if kind == "uncorrelated":
            values = rng.integers(10, 101, size=n)
        elif kind == "weak":
            noise = rng.integers(-15, 16, size=n)
            values = np.maximum(1, weights + noise)
        elif kind == "strong":
            values = weights + 10
        else:  # subset_sum: value == weight (pure ratio ties / packing hardness)
            values = weights.copy()

        capacity = int(round(float(np.sum(weights)) * cap_frac))
        items = tuple(
            KnapsackItem(index=i, value=int(values[i]), weight=int(weights[i]))
            for i in range(n)
        )
        raw = KnapsackInstance(name=name, capacity=capacity, items=items)
        opt = solve_knapsack_exact_dp(raw)
        instances.append(KnapsackInstance(name=name, capacity=capacity, items=items, optimal_value=opt))

    return instances


class BRAKnapsackSolver:
    """Biased-Randomized ratio-greedy solver for the 0-1 Knapsack Problem.

    Uses ``DeterministicSampler`` (iterations=1) for classical ratio-greedy and
    ``GeometricSampler(beta)`` for multi-start Biased-Randomized construction.
    """

    def __init__(self, sampler: BiasedSampler, iterations: int = 1) -> None:
        if iterations < 1:
            raise ValueError("iterations must be >= 1.")
        self._sampler = sampler
        self._iterations = iterations

    @property
    def name(self) -> str:
        if self._iterations == 1:
            return f"Greedy-KP({self._sampler.name})"
        return f"BRA-KP({self._sampler.name}, n={self._iterations})"

    def _construct_once(
        self,
        sorted_items: list[KnapsackItem],
        capacity: int,
        rng: np.random.Generator,
    ) -> KnapsackSolution:
        remaining_cap = capacity
        candidates = list(sorted_items)
        chosen: list[int] = []
        total_val = 0
        total_w = 0

        while candidates:
            feasible = [it for it in candidates if it.weight <= remaining_cap]
            if not feasible:
                break
            idx = self._sampler.sample_index(len(feasible), rng)
            pick = feasible[idx]
            chosen.append(pick.index)
            total_val += pick.value
            total_w += pick.weight
            remaining_cap -= pick.weight
            candidates.remove(pick)

        return KnapsackSolution(
            selected_indices=tuple(chosen),
            total_value=total_val,
            total_weight=total_w,
        )

    def solve(
        self,
        instance: KnapsackInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[KnapsackSolution]:
        rng = rng if rng is not None else np.random.default_rng()
        t0 = time.perf_counter()

        sorted_items = sorted(instance.items, key=lambda it: (it.ratio, it.value), reverse=True)
        best_sol: KnapsackSolution | None = None
        history: list[tuple[int, float]] = []

        for it in range(1, self._iterations + 1):
            sol = self._construct_once(sorted_items, instance.capacity, rng)
            if best_sol is None or sol.total_value > best_sol.total_value:
                best_sol = sol
            history.append((it, float(best_sol.total_value)))

        assert best_sol is not None
        best_sol.validate(instance)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=best_sol,
            objective=float(best_sol.total_value),
            elapsed_ms=elapsed_ms,
            history=history,
            metadata={"iterations": self._iterations},
        )
