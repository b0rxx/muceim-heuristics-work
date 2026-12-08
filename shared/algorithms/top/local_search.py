"""Reusable Local Search operators for the Team Orienteering Problem (TOP).

Used by Activity 11 optional extensions (GRASP-PJS & BR-GRASP-PJS) and Activity 28
optional/extra DEAP TOP solver.
"""

from __future__ import annotations

from shared.algorithms.top.models import TOPInstance, TOPRoute, TOPSolution


def two_opt_top_route(instance: TOPInstance, customers: list[int]) -> list[int]:
    """First-improvement open-path 2-opt preserving fixed start/end depots."""
    n = len(customers)
    if n < 2:
        return list(customers)

    dm = instance.dist_matrix
    s, e = instance.start_depot, instance.end_depot
    seq = list(customers)

    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            a = s if i == 0 else seq[i - 1]
            b = seq[i]
            for j in range(i + 1, n):
                c = seq[j]
                d = e if j == n - 1 else seq[j + 1]
                delta = (dm[a, c] + dm[b, d]) - (dm[a, b] + dm[c, d])
                if delta < -1e-9:
                    seq[i : j + 1] = reversed(seq[i : j + 1])
                    improved = True
                    break
            if improved:
                break
    return seq


class TOPLocalSearch:
    """Composite VND local search for TOP: 2-opt + unvisited insertion + 1-for-1 swap."""

    def improve(self, instance: TOPInstance, solution: TOPSolution) -> TOPSolution:
        dm = instance.dist_matrix
        s, e = instance.start_depot, instance.end_depot
        tmax = instance.tmax

        routes: list[list[int]] = [two_opt_top_route(instance, list(r.customers)) for r in solution.routes]
        while len(routes) < instance.fleet_size:
            routes.append([])

        visited: set[int] = {c for r in routes for c in r}
        reachable = [
            c for c in range(1, e) if dm[s, c] + dm[c, e] <= tmax + 1e-9
        ]

        improved = True
        while improved:
            improved = False

            # 1. Greedy unvisited-node insertion into any feasible route position
            unvisited = [c for c in reachable if c not in visited]
            while unvisited:
                best_move: tuple[float, int, int, int] | None = None  # (score, cust, r_idx, pos)
                for r_idx, seq in enumerate(routes):
                    curr_cost = instance.route_cost(seq)
                    slack = tmax - curr_cost
                    if slack <= 1e-9 and seq:
                        continue
                    for c in unvisited:
                        rew = float(instance.rewards[c])
                        for pos in range(len(seq) + 1):
                            prev_n = s if pos == 0 else seq[pos - 1]
                            next_n = e if pos == len(seq) else seq[pos]
                            if not seq:
                                new_cost = float(dm[s, c] + dm[c, e])
                                delta = new_cost
                            else:
                                delta = float(dm[prev_n, c] + dm[c, next_n] - dm[prev_n, next_n])
                                new_cost = curr_cost + delta
                            if new_cost <= tmax + 1e-9:
                                score = rew / max(delta, 1e-4)
                                if best_move is None or score > best_move[0]:
                                    best_move = (score, c, r_idx, pos)
                if best_move is None:
                    break
                _, cust, r_idx, pos = best_move
                routes[r_idx].insert(pos, cust)
                routes[r_idx] = two_opt_top_route(instance, routes[r_idx])
                visited.add(cust)
                unvisited.remove(cust)
                improved = True

            # 2. 1-for-1 Swap: replace a visited customer with a higher-reward unvisited customer
            unvisited = sorted(
                (c for c in reachable if c not in visited),
                key=lambda c: float(instance.rewards[c]),
                reverse=True,
            )
            swapped = False
            for c_in in unvisited:
                rew_in = float(instance.rewards[c_in])
                for r_idx, seq in enumerate(routes):
                    for pos_out, c_out in enumerate(seq):
                        if rew_in <= float(instance.rewards[c_out]) + 1e-9:
                            continue
                        reduced = seq[:pos_out] + seq[pos_out + 1 :]
                        # Try best insertion position for c_in inside reduced route
                        best_pos = -1
                        best_cost = tmax + 1.0
                        for pos_in in range(len(reduced) + 1):
                            cand = reduced[:pos_in] + [c_in] + reduced[pos_in:]
                            cand_cost = instance.route_cost(cand)
                            if cand_cost <= tmax + 1e-9 and cand_cost < best_cost:
                                best_cost = cand_cost
                                best_pos = pos_in
                        if best_pos != -1:
                            new_seq = reduced[:best_pos] + [c_in] + reduced[best_pos:]
                            routes[r_idx] = two_opt_top_route(instance, new_seq)
                            visited.remove(c_out)
                            visited.add(c_in)
                            improved = True
                            swapped = True
                            break
                    if swapped:
                        break
                if swapped:
                    break

        non_empty = [TOPRoute.from_customers(instance, r) for r in routes if r]
        non_empty.sort(key=lambda r: (r.reward, -r.cost), reverse=True)
        sol = TOPSolution(routes=tuple(non_empty[: instance.fleet_size]))
        sol.validate(instance)
        return sol
