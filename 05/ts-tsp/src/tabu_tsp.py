"""Tabu Search solver for the symmetric TSP with O(1) 2-opt delta & aspiration."""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from shared.algorithms.tsp.local_search import two_opt_delta
from shared.algorithms.tsp.models import TSPInstance, TSPSolution
from shared.core.results import SolveResult


def _nearest_neighbor_start(instance: TSPInstance, start: int = 0) -> list[int]:
    n = instance.dimension
    dm = instance.dist_matrix
    unvisited = set(range(n))
    unvisited.remove(start)
    tour = [start]
    curr = start
    while unvisited:
        nxt = min(unvisited, key=lambda c: float(dm[curr, c]))
        tour.append(nxt)
        unvisited.remove(nxt)
        curr = nxt
    return tour


@dataclass(frozen=True)
class TabuSearchTSPSolver:
    """Short-term memory Tabu Search over 2-opt neighborhood with aspiration criterion."""

    iterations: int = 600
    tabu_tenure: int = 15

    @property
    def name(self) -> str:
        return f"TabuSearch(tenure={self.tabu_tenure}, iters={self.iterations})"

    def solve(
        self,
        instance: TSPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSPSolution]:
        del rng
        t0 = time.perf_counter()
        n = instance.dimension
        dm = instance.dist_matrix

        current_tour = _nearest_neighbor_start(instance, start=0)
        current_cost = instance.tour_cost(current_tour)
        best_tour = list(current_tour)
        best_cost = current_cost

        # Edge-based tabu expiration table: tabu_until[u, v] = iteration when edge (u, v) leaves tabu
        tabu_until = np.zeros((n, n), dtype=np.int32)
        best_history: list[tuple[int, float]] = [(0, best_cost)]
        current_history: list[tuple[int, float]] = [(0, current_cost)]

        for it in range(1, self.iterations + 1):
            best_move: tuple[int, int] | None = None
            best_delta = float("inf")

            for i in range(n - 1):
                u_prev = current_tour[i - 1]
                u_curr = current_tour[i]
                j_limit = n - 1 if i == 0 else n
                for j in range(i + 1, j_limit):
                    delta = two_opt_delta(dm, current_tour, i, j)
                    if delta >= best_delta:
                        continue

                    v_curr = current_tour[j]
                    v_next = current_tour[(j + 1) % n]
                    # A move is tabu if BOTH added edges were recently broken
                    is_tabu = (tabu_until[u_prev, v_curr] >= it) and (tabu_until[u_curr, v_next] >= it)
                    aspiration = (current_cost + delta) < best_cost - 1e-9

                    if (not is_tabu) or aspiration:
                        best_delta = delta
                        best_move = (i, j)

            if best_move is None:
                break

            bi, bj = best_move
            a = current_tour[bi - 1]
            b = current_tour[bi]
            c = current_tour[bj]
            d = current_tour[(bj + 1) % n]

            # Mark removed edges (a, b) and (c, d) as tabu for tabu_tenure iterations
            expire = it + self.tabu_tenure
            tabu_until[a, b] = tabu_until[b, a] = expire
            tabu_until[c, d] = tabu_until[d, c] = expire

            current_tour[bi : bj + 1] = reversed(current_tour[bi : bj + 1])
            current_cost += best_delta
            current_history.append((it, current_cost))

            if current_cost < best_cost - 1e-9:
                best_cost = current_cost
                best_tour = list(current_tour)
                best_history.append((it, best_cost))

        if best_history[-1][0] != self.iterations:
            best_history.append((self.iterations, best_cost))

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        solution = TSPSolution.from_tour(instance, best_tour)
        instance.validate_tour(solution.tour)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=solution,
            objective=solution.cost,
            elapsed_ms=elapsed_ms,
            history=tuple(best_history),
            metadata={"current_history": current_history},
        )
