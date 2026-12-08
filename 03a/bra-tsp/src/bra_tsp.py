"""Biased-Randomized Nearest Neighbor TSP solver with pluggable BiasedSampler."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.tsp.models import TSPInstance, TSPSolution
from shared.core.interfaces import BiasedSampler
from shared.core.randomization import GeometricSampler
from shared.core.results import SolveResult


def build_biased_nn_tour(
    instance: TSPInstance,
    sampler: BiasedSampler,
    rng: np.random.Generator,
    start_city: int = 0,
) -> TSPSolution:
    """Construct a TSP tour by biased-randomized selection over sorted nearest neighbors."""
    n = instance.dimension
    dm = instance.dist_matrix
    unvisited = [c for c in range(n) if c != start_city]
    tour = [start_city]
    current = start_city

    while unvisited:
        unvisited.sort(key=lambda city: float(dm[current, city]))
        idx = sampler.sample_index(len(unvisited), rng)
        next_city = unvisited.pop(idx)
        tour.append(next_city)
        current = next_city

    return TSPSolution.from_tour(instance, tour)


@dataclass(frozen=True)
class BiasedRandomizedTSPSolver:
    """Multi-start BRA for the TSP supporting rotating/random start cities."""

    sampler: BiasedSampler = field(default_factory=lambda: GeometricSampler(beta=0.35))
    iterations: int = 1000
    vary_start_city: bool = True

    @property
    def name(self) -> str:
        start_mode = "var-start" if self.vary_start_city else "fixed-start"
        return f"BRA-TSP({self.sampler.name}, {start_mode}, n={self.iterations})"

    def solve(
        self,
        instance: TSPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()
        n = instance.dimension

        best_sol: TSPSolution | None = None
        best_cost = float("inf")
        history: list[tuple[int, float]] = []

        for it in range(1, self.iterations + 1):
            start = (it - 1) % n if self.vary_start_city else 0
            cand = build_biased_nn_tour(instance, self.sampler, generator, start_city=start)
            if cand.cost < best_cost:
                best_cost = cand.cost
                best_sol = cand
                history.append((it, best_cost))

        # Record final point for clean convergence plots
        if history and history[-1][0] != self.iterations:
            history.append((self.iterations, best_cost))

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        assert best_sol is not None
        instance.validate_tour(best_sol.tour)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=best_sol,
            objective=best_sol.cost,
            elapsed_ms=elapsed_ms,
            history=tuple(history),
        )
