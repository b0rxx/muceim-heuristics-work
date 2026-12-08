"""SR-GCWS-CS style Biased-Randomized CWS with Route Cache & 2-opt (Juan et al. 2010/2011)."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.vrp.models import CVRPInstance, CVRPSolution, Route
from shared.algorithms.vrp.savings import ClarkeWrightSolver, build_savings_list
from shared.core.interfaces import BiasedSampler
from shared.core.randomization import GeometricSampler
from shared.core.results import SolveResult


def improve_route_two_opt(instance: CVRPInstance, customers: tuple[int, ...]) -> Route:
    """Apply fast intra-route 2-opt local search (open path from depot 0 to depot 0)."""
    seq = list(customers)
    k = len(seq)
    if k < 3:
        return Route.from_customers(instance, seq)

    dm = instance.dist_matrix
    improved = True
    while improved:
        improved = False
        for i in range(k - 1):
            prev_node = 0 if i == 0 else seq[i - 1]
            for j in range(i + 1, k):
                next_node = 0 if j == k - 1 else seq[j + 1]
                old_len = float(dm[prev_node, seq[i]] + dm[seq[j], next_node])
                new_len = float(dm[prev_node, seq[j]] + dm[seq[i], next_node])
                if new_len < old_len - 1e-9:
                    seq[i : j + 1] = reversed(seq[i : j + 1])
                    improved = True
                    break
            if improved:
                break
    return Route.from_customers(instance, seq)


@dataclass
class RouteCache:
    """Hash-table cache remembering the best known ordering for each customer subset."""

    _best_by_set: dict[frozenset[int], Route] = field(default_factory=dict)
    hits: int = 0
    updates: int = 0

    def lookup_or_refine(self, instance: CVRPInstance, route: Route) -> Route:
        key = frozenset(route.customers)
        cached = self._best_by_set.get(key)
        if cached is not None:
            self.hits += 1
            if route.cost < cached.cost - 1e-9:
                refined = improve_route_two_opt(instance, route.customers)
                if refined.cost < cached.cost - 1e-9:
                    self._best_by_set[key] = refined
                    self.updates += 1
                    return refined
            return cached

        refined = improve_route_two_opt(instance, route.customers)
        self._best_by_set[key] = refined
        self.updates += 1
        return refined


@dataclass(frozen=True)
class CachedBRCWSSolver:
    """Biased-Randomized CWS enhanced with intra-route 2-opt and route memory cache.

    Inspired by Juan et al. (2010, 2011) SR-GCWS-CS (featured in slides 03b / 03c).
    """

    sampler: BiasedSampler = field(default_factory=lambda: GeometricSampler(beta=0.25))
    iterations: int = 500

    @property
    def name(self) -> str:
        return f"SR-GCWS-CS({self.sampler.name}, n={self.iterations})"

    def solve(
        self,
        instance: CVRPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[CVRPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()

        base_savings = build_savings_list(instance)
        constructor = ClarkeWrightSolver(sampler=self.sampler, iterations=1)
        cache = RouteCache()

        best_sol: CVRPSolution | None = None
        best_cost = float("inf")
        history: list[tuple[int, float]] = []

        for it in range(1, self.iterations + 1):
            raw_sol = constructor._construct_once(instance, base_savings, generator)
            refined_routes = tuple(cache.lookup_or_refine(instance, r) for r in raw_sol.routes)
            sol = CVRPSolution(routes=refined_routes)
            if sol.total_cost < best_cost - 1e-9:
                best_cost = sol.total_cost
                best_sol = sol
                history.append((it, best_cost))

        if history and history[-1][0] != self.iterations:
            history.append((self.iterations, best_cost))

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
            metadata={
                "num_routes": best_sol.num_routes,
                "cache_hits": cache.hits,
                "cache_unique_subsets": len(cache._best_by_set),
            },
        )
