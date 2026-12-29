"""GRASP with hierarchical local search for the TOP and its stochastic evaluation with route truncation
(Tobar-Fernandez et al., 2026): metaheuristic (MH), simheuristic (SH) and sim-learnheuristic (SLH) variants."""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from shared.algorithms.stochastic_top.context import lognormal_params
from shared.algorithms.top.models import TOPInstance

Routes = list[list[int]]


def route_time(t: np.ndarray, route: list[int], start: int, end: int) -> float:
    nodes = [start, *route, end]
    return float(sum(t[a, b] for a, b in zip(nodes[:-1], nodes[1:], strict=True)))


def best_insertion(t: np.ndarray, route: list[int], node: int, start: int, end: int) -> tuple[int, float]:
    """Position and incremental time of the cheapest insertion of ``node`` into ``route``."""
    nodes = [start, *route, end]
    best_pos, best_inc = 0, float("inf")
    for k in range(len(nodes) - 1):
        a, b = nodes[k], nodes[k + 1]
        inc = t[a, node] + t[node, b] - t[a, b]
        if inc < best_inc:
            best_pos, best_inc = k, inc
    return best_pos, float(best_inc)


def grasp_construct(inst: TOPInstance, t: np.ndarray, alpha: float, rng: np.random.Generator) -> Routes:
    """Algorithm 3: routes built one after another; each step appends a random node of the RCL of feasible nodes
    whose reward is at least max - alpha (max - min)."""
    s, e = inst.start_depot, inst.end_depot
    free = set(range(1, e))
    routes: Routes = []
    for _ in range(inst.fleet_size):
        route: list[int] = []
        last, used = s, 0.0
        while True:
            cl = [c for c in free if used + t[last, c] + t[c, e] <= inst.tmax + 1e-9]
            if not cl:
                break
            r = inst.rewards[cl]
            threshold = r.max() - alpha * (r.max() - r.min())
            rcl = [c for c, rc in zip(cl, r, strict=True) if rc >= threshold - 1e-12]
            c = int(rcl[int(rng.integers(len(rcl)))])
            used += t[last, c]
            route.append(c)
            free.remove(c)
            last = c
        routes.append(route)
    return routes


def hierarchical_local_search(inst: TOPInstance, t: np.ndarray, routes: Routes, max_iterations: int = 50) -> Routes:
    """Algorithm 4: N1 = insert an unvisited node or swap it with a visited node of lower reward (best improvement in
    reward); if N1 fails, N2 = swap nodes of two routes to reduce travel time and create slack."""
    s, e = inst.start_depot, inst.end_depot
    routes = [list(r) for r in routes]
    times = [route_time(t, r, s, e) for r in routes]
    for _ in range(max_iterations):
        visited = {c for r in routes for c in r}
        unvisited = [c for c in range(1, e) if c not in visited]
        best_gain, best_move = 0.0, None
        for u in unvisited:
            for ri, r in enumerate(routes):
                pos, inc = best_insertion(t, r, u, s, e)
                if times[ri] + inc <= inst.tmax + 1e-9 and inst.rewards[u] > best_gain:
                    best_gain, best_move = float(inst.rewards[u]), ("ins", u, ri, pos, None)
                for k, a in enumerate(r):
                    gain = float(inst.rewards[u] - inst.rewards[a])
                    if gain <= best_gain:
                        continue
                    reduced = r[:k] + r[k + 1 :]
                    pos2, inc2 = best_insertion(t, reduced, u, s, e)
                    if route_time(t, reduced, s, e) + inc2 <= inst.tmax + 1e-9:
                        best_gain, best_move = gain, ("swap", u, ri, pos2, k)
        if best_move is not None:
            kind, u, ri, pos, k = best_move
            if kind == "swap":
                routes[ri] = routes[ri][:k] + routes[ri][k + 1 :]
            routes[ri].insert(pos, u)
            times[ri] = route_time(t, routes[ri], s, e)
            continue
        best_saving, swap = 1e-9, None
        for r1 in range(len(routes)):
            for r2 in range(r1 + 1, len(routes)):
                for i, a in enumerate(routes[r1]):
                    for j, b in enumerate(routes[r2]):
                        n1 = routes[r1][:i] + routes[r1][i + 1 :]
                        n2 = routes[r2][:j] + routes[r2][j + 1 :]
                        p1, i1 = best_insertion(t, n1, b, s, e)
                        p2, i2 = best_insertion(t, n2, a, s, e)
                        t1, t2 = route_time(t, n1, s, e) + i1, route_time(t, n2, s, e) + i2
                        saving = times[r1] + times[r2] - t1 - t2
                        if t1 <= inst.tmax + 1e-9 and t2 <= inst.tmax + 1e-9 and saving > best_saving:
                            best_saving, swap = saving, (r1, r2, n1[:p1] + [b] + n1[p1:], n2[:p2] + [a] + n2[p2:], t1, t2)
        if swap is None:
            break
        r1, r2, new1, new2, t1, t2 = swap
        routes[r1], routes[r2], times[r1], times[r2] = new1, new2, t1, t2
    return routes


def deterministic_reward(inst: TOPInstance, t: np.ndarray, routes: Routes) -> float:
    return float(sum(inst.rewards[r].sum() for r in routes if r and route_time(t, r, inst.start_depot, inst.end_depot) <= inst.tmax + 1e-9))


def stochastic_reward(inst: TOPInstance, mean_t: np.ndarray, routes: Routes, n_runs: int, seed: int) -> np.ndarray:
    """Collected reward per scenario when travel times are log-normal around ``mean_t`` and each route is truncated
    (last nodes dropped, Algorithm 1 of the paper) until it fits within tmax."""
    rng = np.random.default_rng(seed)
    s, e = inst.start_depot, inst.end_depot
    total = np.zeros(n_runs)
    for route in routes:
        if not route:
            continue
        nodes = [s, *route]
        arcs = np.array([mean_t[a, b] for a, b in zip(nodes[:-1], nodes[1:], strict=True)])
        back = np.array([mean_t[c, e] for c in route])
        mu_a, sg_a = lognormal_params(arcs)
        mu_b, sg_b = lognormal_params(back)
        ta = np.exp(mu_a + sg_a * rng.standard_normal((n_runs, arcs.size)))
        tb = np.exp(mu_b + sg_b * rng.standard_normal((n_runs, back.size)))
        prefix = np.cumsum(ta, axis=1) + tb  # time of the route truncated after its k-th node
        ok = prefix <= inst.tmax + 1e-9
        keep = np.where(ok.any(axis=1), ok.shape[1] - np.argmax(ok[:, ::-1], axis=1), 0)  # longest feasible prefix
        cum_reward = np.concatenate([[0.0], np.cumsum(inst.rewards[route])])
        total += cum_reward[keep]
    return total


@dataclass(frozen=True)
class ContextGRASP:
    """GRASP + hierarchical LS planned on ``planning_t``; MH keeps the best deterministic reward, SH/SLH keep the best
    expected reward under log-normal times around ``planning_t`` (short simulation with common random numbers)."""

    label: str
    simulate: bool
    alpha: float = 0.9964  # irace value of the paper (highly randomized construction)
    iterations: int = 100
    short_runs: int = 100

    def solve(self, inst: TOPInstance, planning_t: np.ndarray, rng: np.random.Generator) -> tuple[Routes, dict[str, float]]:
        start = time.perf_counter()
        seed = int(rng.integers(1, 2**31 - 1))
        best, best_val = None, -1.0
        for _ in range(self.iterations):
            routes = hierarchical_local_search(inst, planning_t, grasp_construct(inst, planning_t, self.alpha, rng))
            val = (float(stochastic_reward(inst, planning_t, routes, self.short_runs, seed).mean()) if self.simulate
                   else deterministic_reward(inst, planning_t, routes))
            if val > best_val:
                best, best_val = routes, val
        assert best is not None
        return best, {"planned_value": best_val, "time_s": time.perf_counter() - start}
