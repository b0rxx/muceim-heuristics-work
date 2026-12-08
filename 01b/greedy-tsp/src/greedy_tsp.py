"""Nearest-Neighbor greedy solvers for the symmetric TSP (SRP & Solver protocol)."""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from shared.algorithms.tsp.models import TSPInstance, TSPSolution
from shared.core.results import SolveResult


def build_nearest_neighbor_tour(instance: TSPInstance, start_city: int = 0) -> TSPSolution:
    """Construct a deterministic nearest-neighbor tour starting from start_city."""
    n = instance.dimension
    if not (0 <= start_city < n):
        raise ValueError(f"start_city must be in [0, {n - 1}], got {start_city}")

    dm = instance.dist_matrix
    unvisited = set(range(n))
    unvisited.remove(start_city)
    tour = [start_city]
    current = start_city

    while unvisited:
        next_city = min(unvisited, key=lambda city: (float(dm[current, city]), city))
        tour.append(next_city)
        unvisited.remove(next_city)
        current = next_city

    return TSPSolution.from_tour(instance, tour)


@dataclass(frozen=True)
class NearestNeighborSolver:
    """Deterministic single-start Nearest Neighbor heuristic."""

    start_city: int = 0

    @property
    def name(self) -> str:
        return f"Greedy-NN(start={self.start_city})"

    def solve(
        self,
        instance: TSPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSPSolution]:
        del rng
        t0 = time.perf_counter()
        sol = build_nearest_neighbor_tour(instance, start_city=self.start_city)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        instance.validate_tour(sol.tour)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=sol,
            objective=sol.cost,
            elapsed_ms=elapsed_ms,
        )


@dataclass(frozen=True)
class MultiStartNearestNeighborSolver:
    """Exhaustive multi-start Nearest Neighbor trying every city as origin."""

    @property
    def name(self) -> str:
        return "Greedy-NN-AllStarts"

    def solve(
        self,
        instance: TSPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSPSolution]:
        del rng
        t0 = time.perf_counter()
        best_sol: TSPSolution | None = None
        best_start = 0

        for start in range(instance.dimension):
            cand = build_nearest_neighbor_tour(instance, start_city=start)
            if best_sol is None or cand.cost < best_sol.cost:
                best_sol = cand
                best_start = start

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        assert best_sol is not None
        instance.validate_tour(best_sol.tour)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=best_sol,
            objective=best_sol.cost,
            elapsed_ms=elapsed_ms,
            metadata={"best_start_city": best_start},
        )
