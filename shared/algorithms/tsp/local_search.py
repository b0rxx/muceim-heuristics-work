"""Reusable TSP local search and perturbation operators (OCP & DIP)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from shared.algorithms.tsp.models import TSPInstance, TSPSolution


def two_opt_delta(dist_matrix: np.ndarray, tour: list[int], i: int, j: int) -> float:
    """Compute exact O(1) cost delta of reversing segment tour[i:j+1]."""
    n = len(tour)
    if i == 0 and j == n - 1:
        return 0.0
    a = tour[i - 1]
    b = tour[i]
    c = tour[j]
    d = tour[(j + 1) % n]
    removed = float(dist_matrix[a, b] + dist_matrix[c, d])
    added = float(dist_matrix[a, c] + dist_matrix[b, d])
    return added - removed


def apply_two_opt_move(tour: list[int], i: int, j: int) -> list[int]:
    """Return a new tour with segment [i..j] reversed."""
    new_tour = list(tour)
    new_tour[i : j + 1] = reversed(new_tour[i : j + 1])
    return new_tour


def stochastic_two_opt_step(tour: list[int], rng: np.random.Generator) -> list[int]:
    """Perform a single stochastic 2-opt move avoiding adjacent/identical edges.

    Hidden logic (as studied in slides 04 & 05):
    - Pick cut point c1 uniformly in [0, n-1].
    - Exclude {c1, (c1 - 1) % n, (c1 + 1) % n} so that the second cut point c2
      cannot form a degenerate reversal of 0 or 1 edges (including wrap-around
      between index 0 and n-1).
    - Order indices so c1 < c2 and reverse tour[c1:c2].
    """
    n = len(tour)
    if n < 4:
        return list(tour)
    c1 = int(rng.integers(0, n))
    excluded = {c1, (c1 - 1) % n, (c1 + 1) % n}
    c2 = int(rng.integers(0, n))
    while c2 in excluded:
        c2 = int(rng.integers(0, n))
    if c2 < c1:
        c1, c2 = c2, c1
    result = list(tour)
    result[c1:c2] = reversed(result[c1:c2])
    return result


@dataclass(frozen=True)
class StochasticTwoOptSearch:
    """Stochastic 2-opt local search matching the GRASP/ILS course slides."""

    max_no_improv: int = 50

    @property
    def name(self) -> str:
        return f"stochastic-2opt(max_no_improv={self.max_no_improv})"

    def improve(
        self,
        instance: TSPInstance,
        solution: TSPSolution,
        rng: np.random.Generator | None = None,
    ) -> TSPSolution:
        generator = rng if rng is not None else np.random.default_rng()
        best_tour = list(solution.tour)
        best_cost = solution.cost
        no_improv = 0
        while no_improv < self.max_no_improv:
            cand_tour = stochastic_two_opt_step(best_tour, generator)
            cand_cost = instance.tour_cost(cand_tour)
            if cand_cost < best_cost - 1e-9:
                best_tour, best_cost = cand_tour, cand_cost
                no_improv = 0
            else:
                no_improv += 1
        return TSPSolution(tour=tuple(best_tour), cost=best_cost)


@dataclass(frozen=True)
class TwoOptLocalSearch:
    """Deterministic full 2-opt local search with O(1) delta evaluation."""

    first_improvement: bool = True

    @property
    def name(self) -> str:
        mode = "first" if self.first_improvement else "best"
        return f"2opt-{mode}"

    def improve(
        self,
        instance: TSPInstance,
        solution: TSPSolution,
        rng: np.random.Generator | None = None,
    ) -> TSPSolution:
        del rng
        tour = list(solution.tour)
        cost = solution.cost
        dm = instance.dist_matrix
        n = len(tour)
        improved = True

        while improved:
            improved = False
            best_delta = -1e-9
            best_pair: tuple[int, int] | None = None

            for i in range(n - 1):
                j_limit = n - 1 if i == 0 else n
                for j in range(i + 1, j_limit):
                    delta = two_opt_delta(dm, tour, i, j)
                    if delta < best_delta:
                        if self.first_improvement:
                            tour[i : j + 1] = reversed(tour[i : j + 1])
                            cost += delta
                            improved = True
                            break
                        best_delta = delta
                        best_pair = (i, j)
                if improved and self.first_improvement:
                    break

            if not self.first_improvement and best_pair is not None:
                bi, bj = best_pair
                tour[bi : bj + 1] = reversed(tour[bi : bj + 1])
                cost += best_delta
                improved = True

        return TSPSolution(tour=tuple(tour), cost=instance.tour_cost(tour))


@dataclass(frozen=True)
class DoubleBridgePerturbation:
    """Classic non-sequential 4-opt double-bridge perturbation for ILS."""

    @property
    def name(self) -> str:
        return "double-bridge"

    def perturb(
        self,
        instance: TSPInstance,
        solution: TSPSolution,
        rng: np.random.Generator,
    ) -> TSPSolution:
        tour = list(solution.tour)
        n = len(tour)
        if n < 8:
            perturbed = stochastic_two_opt_step(tour, rng)
            return TSPSolution.from_tour(instance, perturbed)

        # Partition tour into 4 non-empty slices: [0:p1], [p1:p2], [p2:p3], [p3:n]
        cuts = sorted(rng.choice(range(1, n), size=3, replace=False).tolist())
        p1, p2, p3 = cuts[0], cuts[1], cuts[2]
        a, b, c, d = tour[:p1], tour[p1:p2], tour[p2:p3], tour[p3:]
        new_tour = a + d + c + b
        return TSPSolution.from_tour(instance, new_tour)
