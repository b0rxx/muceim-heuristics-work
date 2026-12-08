"""Iterated Local Search (ILS) solver for the symmetric TSP (OCP & DIP)."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.tsp.local_search import DoubleBridgePerturbation, StochasticTwoOptSearch
from shared.algorithms.tsp.models import TSPInstance, TSPSolution
from shared.core.interfaces import LocalSearchOperator, PerturbationOperator
from shared.core.results import SolveResult


@dataclass(frozen=True)
class ILSTSPSolver:
    """Iterated Local Search with injectable local search and perturbation strategies."""

    iterations: int = 300
    local_search: LocalSearchOperator[TSPInstance, TSPSolution] = field(
        default_factory=lambda: StochasticTwoOptSearch(max_no_improv=50)
    )
    perturbation: PerturbationOperator[TSPInstance, TSPSolution] = field(
        default_factory=DoubleBridgePerturbation
    )
    sa_acceptance_temp: float = 0.0

    @property
    def name(self) -> str:
        acc = f", SA(T0={self.sa_acceptance_temp:.1f})" if self.sa_acceptance_temp > 0 else ""
        return f"ILS({self.local_search.name}, {self.perturbation.name}{acc})"

    def _accept(
        self,
        cand_cost: float,
        curr_cost: float,
        iteration: int,
        rng: np.random.Generator,
    ) -> bool:
        if cand_cost <= curr_cost:
            return True
        if self.sa_acceptance_temp <= 0.0:
            return False
        progress = iteration / max(self.iterations, 1)
        temp = self.sa_acceptance_temp * max(1.0 - progress, 1e-4)
        prob = math.exp(-(cand_cost - curr_cost) / temp)
        return float(rng.random()) < prob

    def solve(
        self,
        instance: TSPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()

        perm = list(range(instance.dimension))
        generator.shuffle(perm)
        current = self.local_search.improve(
            instance, TSPSolution.from_tour(instance, perm), rng=generator
        )
        best = current
        history: list[tuple[int, float]] = [(0, best.cost)]

        for it in range(1, self.iterations + 1):
            perturbed = self.perturbation.perturb(instance, current, generator)
            candidate = self.local_search.improve(instance, perturbed, rng=generator)
            if self._accept(candidate.cost, current.cost, it, generator):
                current = candidate
            if candidate.cost < best.cost:
                best = candidate
                history.append((it, best.cost))

        if history[-1][0] != self.iterations:
            history.append((self.iterations, best.cost))

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        instance.validate_tour(best.tour)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=best,
            objective=best.cost,
            elapsed_ms=elapsed_ms,
            history=tuple(history),
        )
