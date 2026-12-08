"""Hybrid BR-ILS (Biased-Randomized Iterated Local Search) for the CVRP."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np
from src.local_search import CVRPLocalSearch

from shared.algorithms.vrp.models import CVRPInstance, CVRPSolution, Route
from shared.algorithms.vrp.savings import ClarkeWrightSolver, _try_merge_routes, build_savings_list
from shared.core.interfaces import BiasedSampler, LocalSearchOperator
from shared.core.randomization import GeometricSampler
from shared.core.results import SolveResult


@dataclass(frozen=True)
class DestroyRepairBRPerturbation:
    """Destroy a fraction of routes and repair removed customers with BR-CWS."""

    destroy_fraction: float = 0.35
    sampler: BiasedSampler = field(default_factory=lambda: GeometricSampler(beta=0.30))

    @property
    def name(self) -> str:
        return f"BR-DestroyRepair(p={self.destroy_fraction:.2f}, {self.sampler.name})"

    def perturb(
        self,
        instance: CVRPInstance,
        solution: CVRPSolution,
        rng: np.random.Generator,
    ) -> CVRPSolution:
        n_routes = solution.num_routes
        n_remove = max(2, min(n_routes, int(round(n_routes * self.destroy_fraction))))
        remove_indices = set(rng.choice(n_routes, size=n_remove, replace=False).tolist())

        kept_routes = [r for idx, r in enumerate(solution.routes) if idx not in remove_indices]
        removed_customers = [
            c for idx, r in enumerate(solution.routes) if idx in remove_indices for c in r.customers
        ]

        # Rebuild removed customers using biased-randomized parallel savings
        dm = instance.dist_matrix
        sub_routes: dict[int, list[int]] = {c: [c] for c in removed_customers}
        sub_demands: dict[int, float] = {c: float(instance.demands[c]) for c in removed_customers}
        cust_to_route: dict[int, int] = {c: c for c in removed_customers}

        sub_savings: list[tuple[float, int, int]] = []
        for idx_i, i in enumerate(removed_customers):
            for j in removed_customers[idx_i + 1 :]:
                s = float(dm[0, i] + dm[0, j] - dm[i, j])
                if s > 0.0:
                    sub_savings.append((s, i, j))
        sub_savings.sort(key=lambda item: item[0], reverse=True)

        while sub_savings:
            pick = self.sampler.sample_index(len(sub_savings), rng)
            _, i, j = sub_savings.pop(pick)
            _try_merge_routes(sub_routes, sub_demands, cust_to_route, i, j, instance.capacity)

        repaired = [Route.from_customers(instance, seq) for seq in sub_routes.values()]
        return CVRPSolution(routes=tuple(kept_routes + repaired))


@dataclass(frozen=True)
class BRILSCVRPSolver:
    """Biased-Randomized Iterated Local Search (BR-ILS) for CVRP (OCP & DIP)."""

    iterations: int = 80
    beta: float = 0.28
    destroy_fraction: float = 0.40
    initial_temp: float = 15.0
    local_search: LocalSearchOperator[CVRPInstance, CVRPSolution] = field(
        default_factory=CVRPLocalSearch
    )

    @property
    def name(self) -> str:
        return f"BR-ILS(beta={self.beta:.2f}, iters={self.iterations})"

    def solve(
        self,
        instance: CVRPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[CVRPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()

        sampler = GeometricSampler(beta=self.beta)
        perturbation = DestroyRepairBRPerturbation(
            destroy_fraction=self.destroy_fraction, sampler=sampler
        )

        # Warm start: best of 15 fast BR-CWS constructions + local search
        base_savings = build_savings_list(instance)
        init_builder = ClarkeWrightSolver(sampler=sampler, iterations=1)
        init_candidates = [init_builder._construct_once(instance, base_savings, generator) for _ in range(15)]
        current = self.local_search.improve(
            instance, min(init_candidates, key=lambda s: s.total_cost), rng=generator
        )
        best = current
        history: list[tuple[int, float]] = [(0, best.total_cost)]

        for it in range(1, self.iterations + 1):
            perturbed = perturbation.perturb(instance, current, generator)
            candidate = self.local_search.improve(instance, perturbed, rng=generator)

            delta = candidate.total_cost - current.total_cost
            temp = self.initial_temp * max(1.0 - it / max(self.iterations, 1), 1e-4)
            if delta <= 0.0 or float(generator.random()) < math.exp(-delta / temp):
                current = candidate

            if candidate.total_cost < best.total_cost - 1e-9:
                best = candidate
                history.append((it, best.total_cost))

        if history[-1][0] != self.iterations:
            history.append((self.iterations, best.total_cost))

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        best.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=best,
            objective=best.total_cost,
            elapsed_ms=elapsed_ms,
            history=tuple(history),
            metadata={"num_routes": best.num_routes},
        )
