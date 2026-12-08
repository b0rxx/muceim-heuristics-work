"""Parallel Clarke & Wright Savings engine with injectable BiasedSampler (OCP/DIP)."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.vrp.models import CVRPInstance, CVRPSolution, Route
from shared.core.interfaces import BiasedSampler
from shared.core.randomization import DeterministicSampler
from shared.core.results import SolveResult


@dataclass(frozen=True)
class SavingsEdge:
    """Directed/undirected merge candidate between customers i and j."""

    i: int
    j: int
    saving: float


def build_savings_list(instance: CVRPInstance) -> list[SavingsEdge]:
    """Compute and sort Clarke & Wright savings s_ij = d(0,i) + d(0,j) - d(i,j) descending."""
    dm = instance.dist_matrix
    n = instance.dimension
    savings: list[SavingsEdge] = []
    for i in range(1, n):
        for j in range(i + 1, n):
            val = float(dm[0, i] + dm[0, j] - dm[i, j])
            if val > 0.0:
                savings.append(SavingsEdge(i=i, j=j, saving=val))
    savings.sort(key=lambda e: e.saving, reverse=True)
    return savings


def _try_merge_routes(
    routes: dict[int, list[int]],
    demands: dict[int, float],
    cust_to_route: dict[int, int],
    i: int,
    j: int,
    capacity: float,
) -> bool:
    """Merge routes containing boundary customers i and j if capacity allows."""
    ri = cust_to_route[i]
    rj = cust_to_route[j]
    if ri == rj:
        return False
    if demands[ri] + demands[rj] > capacity + 1e-9:
        return False

    seq_i = routes[ri]
    seq_j = routes[rj]
    i_is_start, i_is_end = (seq_i[0] == i), (seq_i[-1] == i)
    j_is_start, j_is_end = (seq_j[0] == j), (seq_j[-1] == j)

    if not (i_is_start or i_is_end) or not (j_is_start or j_is_end):
        return False

    # Orient seq_i so i is at its tail, and seq_j so j is at its head
    if not i_is_end:
        seq_i = list(reversed(seq_i))
    if not j_is_start:
        seq_j = list(reversed(seq_j))

    merged = seq_i + seq_j
    routes[ri] = merged
    demands[ri] = demands[ri] + demands[rj]
    del routes[rj]
    del demands[rj]
    for c in merged:
        cust_to_route[c] = ri
    return True


@dataclass(frozen=True)
class ClarkeWrightSolver:
    """Parallel Clarke & Wright Savings solver with pluggable sampling strategy.

    - DeterministicSampler -> Classical CWS (02b)
    - GeometricSampler(beta) -> Biased-Randomized CWS (03a / 03c / 06)
    - UniformSampler -> Unbiased random savings baseline (03a)
    """

    sampler: BiasedSampler = field(default_factory=DeterministicSampler)
    iterations: int = 1

    @property
    def name(self) -> str:
        if self.iterations == 1:
            return f"CWS({self.sampler.name})"
        return f"BR-CWS({self.sampler.name}, n={self.iterations})"

    def _construct_once(
        self,
        instance: CVRPInstance,
        base_savings: list[SavingsEdge],
        rng: np.random.Generator,
    ) -> CVRPSolution:
        n = instance.dimension
        routes: dict[int, list[int]] = {c: [c] for c in range(1, n)}
        demands: dict[int, float] = {c: float(instance.demands[c]) for c in range(1, n)}
        cust_to_route: dict[int, int] = {c: c for c in range(1, n)}

        remaining = list(base_savings)
        while remaining:
            idx = self.sampler.sample_index(len(remaining), rng)
            edge = remaining.pop(idx)
            _try_merge_routes(routes, demands, cust_to_route, edge.i, edge.j, instance.capacity)

        built_routes = tuple(Route.from_customers(instance, seq) for seq in routes.values())
        return CVRPSolution(routes=built_routes)

    def solve(
        self,
        instance: CVRPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[CVRPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()
        base_savings = build_savings_list(instance)

        best_sol: CVRPSolution | None = None
        best_cost = float("inf")
        history: list[tuple[int, float]] = []

        for it in range(1, self.iterations + 1):
            sol = self._construct_once(instance, base_savings, generator)
            cost = sol.total_cost
            if cost < best_cost:
                best_cost = cost
                best_sol = sol
                history.append((it, best_cost))

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        assert best_sol is not None
        best_sol.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=best_sol,
            objective=best_sol.total_cost,
            elapsed_ms=elapsed_ms,
            history=tuple(history),
            metadata={"num_routes": best_sol.num_routes},
        )
