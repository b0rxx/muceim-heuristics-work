"""Optional Activity 7 extension: Biased-Randomized Greedy for the 0-1 Knapsack Problem.

Reuses the shared ``KnapsackInstance`` / ``KnapsackSolution`` models, exact DP solver
(``shared.algorithms.knapsack``), and ``BiasedSampler`` strategies (``shared.core.randomization``).
"""

from __future__ import annotations

import time

import numpy as np

from shared.algorithms.knapsack.exact import DynamicProgrammingSolver
from shared.algorithms.knapsack.models import KnapsackInstance, KnapsackItem, KnapsackSolution
from shared.core.interfaces import BiasedSampler
from shared.core.results import SolveResult


def solve_knapsack_exact_dp(instance: KnapsackInstance) -> int:
    """Compute exact 0-1 Knapsack optimum via the shared Pareto DP solver."""
    return int(round(DynamicProgrammingSolver().solve(instance).objective))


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

        capacity = float(int(round(float(np.sum(weights)) * cap_frac)))
        items = tuple(KnapsackItem(value=float(values[i]), weight=float(weights[i])) for i in range(n))
        raw = KnapsackInstance(name=name, capacity=capacity, items=items)
        opt = float(solve_knapsack_exact_dp(raw))
        instances.append(KnapsackInstance(name=name, capacity=capacity, items=items, optimum=opt))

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
        instance: KnapsackInstance,
        sorted_items: list[tuple[int, KnapsackItem]],
        rng: np.random.Generator,
    ) -> KnapsackSolution:
        remaining_cap = instance.capacity
        candidates = list(sorted_items)
        bits = np.zeros(instance.n_items, dtype=int)

        while candidates:
            feasible = [pair for pair in candidates if pair[1].weight <= remaining_cap + 1e-9]
            if not feasible:
                break
            idx = self._sampler.sample_index(len(feasible), rng)
            item_idx, pick = feasible[idx]
            bits[item_idx] = 1
            remaining_cap -= pick.weight
            candidates.remove((item_idx, pick))

        return KnapsackSolution.from_selection(instance, bits)

    def solve(
        self,
        instance: KnapsackInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[KnapsackSolution]:
        rng = rng if rng is not None else np.random.default_rng()
        t0 = time.perf_counter()

        sorted_items = sorted(
            enumerate(instance.items),
            key=lambda pair: (pair[1].value / pair[1].weight if pair[1].weight > 0 else float("inf"), pair[1].value),
            reverse=True,
        )
        best_sol: KnapsackSolution | None = None
        history: list[tuple[int, float]] = []

        for it in range(1, self._iterations + 1):
            sol = self._construct_once(instance, sorted_items, rng)
            if best_sol is None or sol.value > best_sol.value:
                best_sol = sol
            history.append((it, float(best_sol.value)))

        assert best_sol is not None
        best_sol.validate(instance)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=best_sol,
            objective=float(best_sol.value),
            elapsed_ms=elapsed_ms,
            history=tuple(history),
            metadata={"iterations": self._iterations},
        )
