"""GRASP and BR-GRASP solvers for the symmetric TSP (OCP & DIP via LocalSearchOperator)."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.tsp.local_search import StochasticTwoOptSearch
from shared.algorithms.tsp.models import TSPInstance, TSPSolution
from shared.core.interfaces import BiasedSampler, LocalSearchOperator
from shared.core.randomization import GeometricSampler
from shared.core.results import SolveResult


def build_rcl_tour(
    instance: TSPInstance,
    alpha: float,
    rng: np.random.Generator,
    start_city: int | None = None,
) -> TSPSolution:
    """Construct a greedy randomized TSP tour using a value-based RCL(alpha)."""
    n = instance.dimension
    dm = instance.dist_matrix
    origin = int(rng.integers(0, n)) if start_city is None else start_city
    unvisited = [c for c in range(n) if c != origin]
    tour = [origin]
    current = origin

    while unvisited:
        dists = [float(dm[current, c]) for c in unvisited]
        c_min = min(dists)
        c_max = max(dists)
        threshold = c_min + alpha * (c_max - c_min)
        rcl = [c for c, d in zip(unvisited, dists, strict=True) if d <= threshold + 1e-12]
        chosen = rcl[int(rng.integers(0, len(rcl)))]
        tour.append(chosen)
        unvisited.remove(chosen)
        current = chosen

    return TSPSolution.from_tour(instance, tour)


def build_br_tour(
    instance: TSPInstance,
    sampler: BiasedSampler,
    rng: np.random.Generator,
) -> TSPSolution:
    """Construct a biased-randomized tour for BR-GRASP."""
    n = instance.dimension
    dm = instance.dist_matrix
    origin = int(rng.integers(0, n))
    unvisited = [c for c in range(n) if c != origin]
    tour = [origin]
    current = origin

    while unvisited:
        unvisited.sort(key=lambda c: float(dm[current, c]))
        idx = sampler.sample_index(len(unvisited), rng)
        chosen = unvisited.pop(idx)
        tour.append(chosen)
        current = chosen

    return TSPSolution.from_tour(instance, tour)


@dataclass(frozen=True)
class GRASPTSPSolver:
    """GRASP metaheuristic for the TSP with injectable local search strategy."""

    alpha: float = 0.3
    iterations: int = 100
    local_search: LocalSearchOperator[TSPInstance, TSPSolution] = field(
        default_factory=lambda: StochasticTwoOptSearch(max_no_improv=50)
    )
    br_sampler: BiasedSampler | None = None

    def __post_init__(self) -> None:
        if not (0.0 <= self.alpha <= 1.0):
            raise ValueError(f"alpha must be in [0, 1], got {self.alpha}")

    @property
    def name(self) -> str:
        if self.br_sampler is not None:
            return f"BR-GRASP({self.br_sampler.name}, {self.local_search.name})"
        return f"GRASP(alpha={self.alpha:.2f}, {self.local_search.name})"

    def solve(
        self,
        instance: TSPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()

        best_sol: TSPSolution | None = None
        best_cost = float("inf")
        history: list[tuple[int, float]] = []

        for it in range(1, self.iterations + 1):
            if self.br_sampler is not None:
                cand = build_br_tour(instance, self.br_sampler, generator)
            else:
                cand = build_rcl_tour(instance, self.alpha, generator)

            improved = self.local_search.improve(instance, cand, rng=generator)
            if improved.cost < best_cost:
                best_cost = improved.cost
                best_sol = improved
                history.append((it, best_cost))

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


def make_br_grasp(beta: float = 0.35, iterations: int = 100, local_search: LocalSearchOperator[TSPInstance, TSPSolution] | None = None) -> GRASPTSPSolver:
    """Factory helper for BR-GRASP with geometric biased randomization."""
    ls = local_search if local_search is not None else StochasticTwoOptSearch(max_no_improv=50)
    return GRASPTSPSolver(iterations=iterations, local_search=ls, br_sampler=GeometricSampler(beta=beta))
