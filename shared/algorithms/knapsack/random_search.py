"""Random search for the 0-1 knapsack with injectable feasibility-repair strategies."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

from shared.algorithms.knapsack.models import KnapsackInstance, KnapsackSolution
from shared.core.results import SolveResult


class RepairStrategy(Protocol):
    """Strategy that turns an arbitrary binary vector into a feasible one."""

    @property
    def name(self) -> str: ...

    def repair(self, instance: KnapsackInstance, bits: np.ndarray, rng: np.random.Generator) -> np.ndarray: ...


def _drop_in_order(instance: KnapsackInstance, bits: np.ndarray, drop_order: np.ndarray) -> np.ndarray:
    """Remove items along drop_order (selected items only) until the weight fits the capacity."""
    excess = float(instance.weights @ bits) - instance.capacity
    if excess <= 0:
        return bits
    removed = np.cumsum(instance.weights[drop_order])
    k = int(np.searchsorted(removed, excess - 1e-12, side="left")) + 1
    repaired = bits.copy()
    repaired[drop_order[:k]] = 0
    return repaired


@dataclass(frozen=True)
class DropRandomRepair:
    """Drop uniformly random selected items until feasible (keeps the search unbiased)."""

    @property
    def name(self) -> str:
        return "drop-random"

    def repair(self, instance: KnapsackInstance, bits: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        return _drop_in_order(instance, bits, rng.permutation(np.flatnonzero(bits)))


@dataclass(frozen=True)
class DropWorstRatioRepair:
    """Drop the selected items with the lowest value/weight ratio first (problem-aware repair)."""

    @property
    def name(self) -> str:
        return "drop-worst-ratio"

    def repair(self, instance: KnapsackInstance, bits: np.ndarray, rng: np.random.Generator) -> np.ndarray:
        selected = np.flatnonzero(bits)
        ratio = instance.values[selected] / np.maximum(instance.weights[selected], 1e-12)
        return _drop_in_order(instance, bits, selected[np.argsort(ratio, kind="stable")])


def history_value_at(history: tuple[tuple[int, float], ...], samples: np.ndarray) -> np.ndarray:
    """Evaluate the best-so-far step function (improvement points) at the given sample counts."""
    xs = np.array([h[0] for h in history])
    ys = np.array([h[1] for h in history])
    idx = np.searchsorted(xs, samples, side="right") - 1
    return np.where(idx >= 0, ys[np.maximum(idx, 0)], 0.0)


@dataclass(frozen=True)
class RandomSearchSolver:
    """Sample uniform random binary vectors, repair infeasible ones, keep the best."""

    n_samples: int = 1000
    repair: RepairStrategy = field(default_factory=DropRandomRepair)

    def __post_init__(self) -> None:
        if self.n_samples <= 0:
            raise ValueError("n_samples must be positive")

    @property
    def name(self) -> str:
        return f"random-search-{self.n_samples}-{self.repair.name}"

    def solve(self, instance: KnapsackInstance, rng: np.random.Generator | None = None) -> SolveResult[KnapsackSolution]:
        rng = rng if rng is not None else np.random.default_rng(0)
        start = time.perf_counter()
        values, weights = instance.values, instance.weights
        samples = rng.integers(0, 2, size=(self.n_samples, instance.n_items))
        best_bits = np.zeros(instance.n_items, dtype=int)
        best_value = 0.0
        history: list[tuple[int, float]] = [(1, 0.0)]
        n_repaired = 0
        for k, bits in enumerate(samples, start=1):
            if weights @ bits > instance.capacity:
                bits = self.repair.repair(instance, bits, rng)
                n_repaired += 1
            value = float(values @ bits)
            if value > best_value:
                best_value, best_bits = value, bits
                history.append((k, best_value))
        solution = KnapsackSolution.from_selection(instance, best_bits)
        solution.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=solution,
            objective=solution.value,
            elapsed_ms=(time.perf_counter() - start) * 1000.0,
            history=tuple(history),
            metadata={"repair": self.repair.name, "n_repaired": n_repaired},
        )
