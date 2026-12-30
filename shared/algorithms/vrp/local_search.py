"""Shared CVRP intra-route 2-opt and hash-table RouteCache (Juan et al., 2010, 2011)."""

from __future__ import annotations

from dataclasses import dataclass, field

from shared.algorithms.vrp.models import CVRPInstance, Route


def intra_route_two_opt(instance: CVRPInstance, customers: tuple[int, ...]) -> Route:
    """First-improvement 2-opt inside a single open route (0 -> ... -> 0)."""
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
    """Hash-table cache remembering the best 2-opt ordering for each customer subset."""

    _best_by_set: dict[frozenset[int], Route] = field(default_factory=dict)
    hits: int = 0
    updates: int = 0

    def lookup_or_refine(self, instance: CVRPInstance, route: Route) -> Route:
        key = frozenset(route.customers)
        cached = self._best_by_set.get(key)
        if cached is not None:
            self.hits += 1
            if route.cost < cached.cost - 1e-9:
                refined = intra_route_two_opt(instance, route.customers)
                if refined.cost < cached.cost - 1e-9:
                    self._best_by_set[key] = refined
                    self.updates += 1
                    return refined
            return cached

        refined = intra_route_two_opt(instance, route.customers)
        self._best_by_set[key] = refined
        self.updates += 1
        return refined

    lookup_or_polish = lookup_or_refine
