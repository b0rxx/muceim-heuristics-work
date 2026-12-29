"""Exact 0-1 knapsack solver: dynamic programming over the Pareto front of (weight, value) states."""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from shared.algorithms.knapsack.models import KnapsackInstance, KnapsackSolution
from shared.core.results import SolveResult

_WEIGHT_TOL = 1e-9


@dataclass(frozen=True)
class DynamicProgrammingSolver:
    """Optimal solver (Nemhauser-Ullmann DP) that keeps only the non-dominated (weight, value) states.

    Equivalent to the classic O(nC) table for integer weights, but it also handles the real-valued
    coefficients of Pisinger's f5 without scaling them, because states are indexed by their exact
    accumulated weight instead of by an integer capacity level.
    """

    @property
    def name(self) -> str:
        return "dp-exact"

    def solve(self, instance: KnapsackInstance, rng: np.random.Generator | None = None) -> SolveResult[KnapsackSolution]:
        start = time.perf_counter()
        capacity = instance.capacity + _WEIGHT_TOL
        weights, values = np.zeros(1), np.zeros(1)
        stages: list[tuple[np.ndarray, np.ndarray]] = []  # per item: parent state index and 'item taken' flag
        for item in instance.items:
            cand_w = np.concatenate([weights, weights + item.weight])
            cand_v = np.concatenate([values, values + item.value])
            parent = np.concatenate([np.arange(len(weights)), np.arange(len(weights))])
            taken = np.concatenate([np.zeros(len(weights), dtype=bool), np.ones(len(weights), dtype=bool)])
            feasible = cand_w <= capacity
            cand_w, cand_v, parent, taken = cand_w[feasible], cand_v[feasible], parent[feasible], taken[feasible]
            order = np.lexsort((-cand_v, cand_w))  # by weight, ties: higher value first
            cand_w, cand_v, parent, taken = cand_w[order], cand_v[order], parent[order], taken[order]
            best_before = np.concatenate([[-np.inf], np.maximum.accumulate(cand_v)[:-1]])
            keep = cand_v > best_before + 1e-12  # strictly improving value for increasing weight
            weights, values = cand_w[keep], cand_v[keep]
            stages.append((parent[keep], taken[keep]))
        state = int(np.argmax(values))
        bits = np.zeros(instance.n_items, dtype=int)
        for i in range(instance.n_items - 1, -1, -1):
            parent, taken = stages[i]
            bits[i] = int(taken[state])
            state = int(parent[state])
        solution = KnapsackSolution.from_selection(instance, bits)
        solution.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=solution,
            objective=solution.value,
            elapsed_ms=(time.perf_counter() - start) * 1000.0,
            metadata={"final_front_size": len(values)},
        )
