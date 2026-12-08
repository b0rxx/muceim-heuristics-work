"""Modular CVRP local search operators (intra-route 2-opt + inter-route relocate/swap)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from shared.algorithms.vrp.models import CVRPInstance, CVRPSolution, Route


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
            prev_n = 0 if i == 0 else seq[i - 1]
            for j in range(i + 1, k):
                next_n = 0 if j == k - 1 else seq[j + 1]
                if dm[prev_n, seq[j]] + dm[seq[i], next_n] < dm[prev_n, seq[i]] + dm[seq[j], next_n] - 1e-9:
                    seq[i : j + 1] = reversed(seq[i : j + 1])
                    improved = True
                    break
            if improved:
                break
    return Route.from_customers(instance, seq)


def inter_route_relocate(instance: CVRPInstance, routes: list[Route]) -> tuple[list[Route], bool]:
    """Try moving a single customer to the best feasible position in another route."""
    for a_idx, ra in enumerate(routes):
        for pos_a, cust in enumerate(ra.customers):
            c_demand = float(instance.demands[cust])
            rem_a = list(ra.customers)
            rem_a.pop(pos_a)
            cost_a_new = instance.route_cost(rem_a)
            delta_a = cost_a_new - ra.cost

            best_gain = -1e-6
            best_target: tuple[int, int] | None = None
            for b_idx, rb in enumerate(routes):
                if a_idx == b_idx or rb.demand + c_demand > instance.capacity + 1e-9:
                    continue
                seq_b = rb.customers
                dm = instance.dist_matrix
                for pos_b in range(len(seq_b) + 1):
                    prev_b = 0 if pos_b == 0 else seq_b[pos_b - 1]
                    next_b = 0 if pos_b == len(seq_b) else seq_b[pos_b]
                    delta_b = float(dm[prev_b, cust] + dm[cust, next_b] - dm[prev_b, next_b])
                    if delta_a + delta_b < best_gain:
                        best_gain = delta_a + delta_b
                        best_target = (b_idx, pos_b)

            if best_target is not None:
                b_idx, pos_b = best_target
                new_b = list(routes[b_idx].customers)
                new_b.insert(pos_b, cust)
                updated = list(routes)
                updated[b_idx] = intra_route_two_opt(instance, tuple(new_b))
                if rem_a:
                    updated[a_idx] = intra_route_two_opt(instance, tuple(rem_a))
                else:
                    updated.pop(a_idx)
                return updated, True
    return routes, False


def inter_route_swap(instance: CVRPInstance, routes: list[Route]) -> tuple[list[Route], bool]:
    """Try swapping one customer between two distinct routes while respecting capacity."""
    dm = instance.dist_matrix
    for a_idx in range(len(routes)):
        ra = routes[a_idx]
        for b_idx in range(a_idx + 1, len(routes)):
            rb = routes[b_idx]
            for pos_a, ca in enumerate(ra.customers):
                da = float(instance.demands[ca])
                prev_a = 0 if pos_a == 0 else ra.customers[pos_a - 1]
                next_a = 0 if pos_a == len(ra.customers) - 1 else ra.customers[pos_a + 1]
                for pos_b, cb in enumerate(rb.customers):
                    db = float(instance.demands[cb])
                    if ra.demand - da + db > instance.capacity + 1e-9:
                        continue
                    if rb.demand - db + da > instance.capacity + 1e-9:
                        continue
                    prev_b = 0 if pos_b == 0 else rb.customers[pos_b - 1]
                    next_b = 0 if pos_b == len(rb.customers) - 1 else rb.customers[pos_b + 1]
                    old_c = float(dm[prev_a, ca] + dm[ca, next_a] + dm[prev_b, cb] + dm[cb, next_b])
                    new_c = float(dm[prev_a, cb] + dm[cb, next_a] + dm[prev_b, ca] + dm[ca, next_b])
                    if new_c < old_c - 1e-6:
                        new_a = list(ra.customers)
                        new_b = list(rb.customers)
                        new_a[pos_a], new_b[pos_b] = cb, ca
                        updated = list(routes)
                        updated[a_idx] = intra_route_two_opt(instance, tuple(new_a))
                        updated[b_idx] = intra_route_two_opt(instance, tuple(new_b))
                        return updated, True
    return routes, False


@dataclass(frozen=True)
class CVRPLocalSearch:
    """Composite VND local search: Intra-2opt -> Relocate -> Swap."""

    @property
    def name(self) -> str:
        return "VND(2opt+relocate+swap)"

    def improve(
        self,
        instance: CVRPInstance,
        solution: CVRPSolution,
        rng: np.random.Generator | None = None,
    ) -> CVRPSolution:
        del rng
        routes = [intra_route_two_opt(instance, r.customers) for r in solution.routes]
        improved = True
        while improved:
            improved = False
            routes, moved = inter_route_relocate(instance, routes)
            if moved:
                improved = True
                continue
            routes, swapped = inter_route_swap(instance, routes)
            if swapped:
                improved = True
        return CVRPSolution(routes=tuple(routes))
