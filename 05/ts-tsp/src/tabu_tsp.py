"""Tabu Search solvers for the symmetric TSP (Baseline STM + Enhanced LTM & Path Relinking).

Implements:
1. ``TabuSearchTSPSolver``: Short-Term Memory (recency edge expiration + global aspiration),
   reproducing Part III of slides 05 and Pillar 1 of slides 05b.
2. ``AdaptiveTabuSearchTSPSolver``: Our proposed enhancement grounded in slides 05b
   (Long-Term Memory frequency penalties on non-improving moves, randomized tenure,
   stagnation diversification via double-bridge kick, and elite Path Relinking).
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from shared.algorithms.tsp.local_search import (
    DoubleBridgePerturbation,
    TwoOptLocalSearch,
    two_opt_delta,
)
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


def path_relink_tsp(
    instance: TSPInstance,
    initiating: list[int],
    guiding: list[int],
) -> list[int]:
    """Path Relinking between two elite TSP tours (slides 05b, Pillars 4).

    Builds a trajectory from ``initiating`` toward ``guiding`` by aligning city positions
    one step at a time using the lowest-cost position-fixing move, returning the best
    intermediate tour (polished via 2-opt).
    """
    n = len(initiating)
    curr = list(initiating)
    # Normalize orientation so curr[0] == guiding[0]
    start_pos = curr.index(guiding[0])
    curr = curr[start_pos:] + curr[:start_pos]

    best_tour = list(curr)
    best_cost = instance.tour_cost(curr)
    pos_of = {city: idx for idx, city in enumerate(curr)}

    for k in range(1, n - 1):
        target = guiding[k]
        idx = pos_of[target]
        if idx == k:
            continue
        # Compare direct swap vs. segment reversal (2-opt aligned to guiding[k])
        cand_swap = list(curr)
        cand_swap[k], cand_swap[idx] = cand_swap[idx], cand_swap[k]
        cost_swap = instance.tour_cost(cand_swap)

        cand_rev = list(curr)
        cand_rev[k : idx + 1] = reversed(cand_rev[k : idx + 1])
        cost_rev = instance.tour_cost(cand_rev)

        if cost_rev <= cost_swap:
            curr = cand_rev
            curr_cost = cost_rev
        else:
            curr = cand_swap
            curr_cost = cost_swap

        pos_of = {city: p for p, city in enumerate(curr)}
        if curr_cost < best_cost - 1e-9:
            best_cost = curr_cost
            best_tour = list(curr)

    polished = TwoOptLocalSearch(first_improvement=True).improve(
        instance, TSPSolution.from_tour(instance, best_tour)
    )
    return list(polished.tour)


@dataclass(frozen=True)
class TabuSearchTSPSolver:
    """Baseline Short-Term Memory Tabu Search over 2-opt neighborhood with aspiration."""

    iterations: int = 600
    tabu_tenure: int = 15

    @property
    def name(self) -> str:
        return f"TabuSearch-STM(tenure={self.tabu_tenure}, iters={self.iterations})"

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


@dataclass(frozen=True)
class AdaptiveTabuSearchTSPSolver:
    """Enhanced Tabu Search implementing slides 05b Pillars 1, 2, and 4.

    Combines:
    - Pillar 1 (STM): edge-based recency memory with randomized tenure [t_min, t_max]
      and global aspiration override.
    - Pillar 2 (LTM): edge transition-frequency penalties applied strictly to
      non-improving moves (delta >= 0), plus diversified restarts on stagnation.
    - Pillar 4 (Path Relinking): bridges elite local optima discovered during search.
    """

    iterations: int = 500
    tenure_min: int = 7
    tenure_max: int = 20
    ltm_weight: float = 0.25
    stagnation_limit: int = 70
    elite_pool_size: int = 5

    @property
    def name(self) -> str:
        return f"Adaptive-TS(LTM+PR, iters={self.iterations})"

    def _select_move(
        self,
        dm: np.ndarray,
        tour: list[int],
        current_cost: float,
        best_cost: float,
        tabu_until: np.ndarray,
        edge_freq: np.ndarray,
        it: int,
        scale: float,
    ) -> tuple[tuple[int, int] | None, float]:
        """Choose the best admissible 2-opt move using STM recency, aspiration, and LTM penalty."""
        n = len(tour)
        best_move: tuple[int, int] | None = None
        best_score = float("inf")
        best_true_delta = float("inf")
        for i in range(n - 1):
            u_prev = tour[i - 1]
            u_curr = tour[i]
            j_limit = n - 1 if i == 0 else n
            for j in range(i + 1, j_limit):
                delta = two_opt_delta(dm, tour, i, j)
                v_curr = tour[j]
                v_next = tour[(j + 1) % n]
                # Pillar 2 rule: never penalize improving moves (delta < 0)
                if delta < 0.0:
                    score = delta
                else:
                    freq_pen = float(edge_freq[u_prev, v_curr] + edge_freq[u_curr, v_next])
                    score = delta + scale * freq_pen
                if score >= best_score:
                    continue
                is_tabu = (tabu_until[u_prev, v_curr] >= it) and (tabu_until[u_curr, v_next] >= it)
                aspiration = (current_cost + delta) < best_cost - 1e-9
                if (not is_tabu) or aspiration:
                    best_score = score
                    best_true_delta = delta
                    best_move = (i, j)
        return best_move, best_true_delta

    def _record_elite(self, elites: list[tuple[float, list[int]]], cost: float, tour: list[int]) -> list[tuple[float, list[int]]]:
        """Insert a distinct tour into the bounded elite pool sorted by cost."""
        if all(abs(cost - c_e) > 1e-6 for c_e, _ in elites):
            elites.append((cost, list(tour)))
            elites.sort(key=lambda item: item[0])
            return elites[: self.elite_pool_size]
        return elites

    def solve(
        self,
        instance: TSPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()
        n = instance.dimension
        dm = instance.dist_matrix
        avg_edge = float(np.mean(dm[dm > 0])) if np.any(dm > 0) else 1.0

        current_tour = _nearest_neighbor_start(instance, start=0)
        current_cost = instance.tour_cost(current_tour)
        best_tour = list(current_tour)
        best_cost = current_cost

        tabu_until = np.zeros((n, n), dtype=np.int32)
        edge_freq = np.zeros((n, n), dtype=np.int32)
        perturber = DoubleBridgePerturbation()
        two_opt = TwoOptLocalSearch(first_improvement=True)

        elites: list[tuple[float, list[int]]] = [(best_cost, list(best_tour))]
        best_history: list[tuple[int, float]] = [(0, best_cost)]
        current_history: list[tuple[int, float]] = [(0, current_cost)]
        since_improve = 0

        for it in range(1, self.iterations + 1):
            scale = self.ltm_weight * avg_edge / max(it, 1)
            best_move, best_true_delta = self._select_move(
                dm, current_tour, current_cost, best_cost, tabu_until, edge_freq, it, scale
            )
            if best_move is None:
                break

            bi, bj = best_move
            a, b = current_tour[bi - 1], current_tour[bi]
            c, d = current_tour[bj], current_tour[(bj + 1) % n]

            expire = it + int(generator.integers(self.tenure_min, self.tenure_max + 1))
            tabu_until[a, b] = tabu_until[b, a] = expire
            tabu_until[c, d] = tabu_until[d, c] = expire
            edge_freq[a, c] += 1
            edge_freq[c, a] += 1
            edge_freq[b, d] += 1
            edge_freq[d, b] += 1

            current_tour[bi : bj + 1] = reversed(current_tour[bi : bj + 1])
            current_cost += best_true_delta
            current_history.append((it, current_cost))

            if current_cost < best_cost - 1e-9:
                best_cost, best_tour, since_improve = current_cost, list(current_tour), 0
                best_history.append((it, best_cost))
                elites = self._record_elite(elites, best_cost, best_tour)
            else:
                since_improve += 1

            # Pillar 2 diversified restart on stagnation (double-bridge kick from best)
            if since_improve >= self.stagnation_limit:
                elites = self._record_elite(elites, current_cost, current_tour)
                kicked = perturber.perturb(instance, TSPSolution.from_tour(instance, best_tour), generator)
                restarted = two_opt.improve(instance, kicked)
                current_tour, current_cost, since_improve = list(restarted.tour), restarted.cost, 0
                tabu_until.fill(0)
                if current_cost < best_cost - 1e-9:
                    best_cost, best_tour = current_cost, list(current_tour)
                    best_history.append((it, best_cost))
                elites = self._record_elite(elites, current_cost, current_tour)

        # Pillar 4: Path Relinking across elite pairs
        for idx_a in range(len(elites)):
            for idx_b in range(idx_a + 1, len(elites)):
                relinked = path_relink_tsp(instance, elites[idx_b][1], elites[idx_a][1])
                rel_cost = instance.tour_cost(relinked)
                if rel_cost < best_cost - 1e-9:
                    best_cost, best_tour = rel_cost, relinked
                    best_history.append((self.iterations, best_cost))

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
            metadata={"current_history": current_history, "elites_collected": len(elites)},
        )
