"""Optional Activity 27 extension: Capacitated VRP (CVRP) using DEAP and Prins Optimal Split.

Extends the uncapacitated m-VRP DEAP solver to enforce customer demands and strict
vehicle capacity constraints on CVRPLIB (neo.lcc.uma.es) instances without violating
Open/Closed principles: the chromosome remains a pure customer permutation (compatible
with ``cxOrdered`` and ``mutShuffleIndexes``), decoded optimally into capacity-feasible
routes via Prins's dynamic-programming Split algorithm.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass

import numpy as np
from deap import base, creator, tools

from shared.algorithms.ga.elitism import ea_simple_with_elitism
from shared.algorithms.vrp.models import CVRPInstance, CVRPSolution, Route
from shared.core.results import SolveResult


def _ensure_deap_cvrp_types() -> None:
    if not hasattr(creator, "FitnessMinCVRP"):
        creator.create("FitnessMinCVRP", base.Fitness, weights=(-1.0,))
    if not hasattr(creator, "IndividualCVRP"):
        creator.create("IndividualCVRP", list, fitness=creator.FitnessMinCVRP)


def split_giant_tour(instance: CVRPInstance, giant_tour: list[int]) -> tuple[float, list[list[int]]]:
    """Prins (2004) exact dynamic-programming Split of a giant tour into capacity-feasible routes."""
    n = len(giant_tour)
    dm = instance.dist_matrix
    demands = instance.demands
    cap = instance.capacity

    inf = float("inf")
    v = [inf] * (n + 1)
    pred = [0] * (n + 1)
    v[0] = 0.0

    for i in range(n):
        load = 0
        cost = 0.0
        for j in range(i, n):
            cust = giant_tour[j]
            load += int(demands[cust])
            if load > cap:
                break
            if i == j:
                cost = float(dm[0, cust]) + float(dm[cust, 0])
            else:
                prev_cust = giant_tour[j - 1]
                cost = cost - float(dm[prev_cust, 0]) + float(dm[prev_cust, cust]) + float(dm[cust, 0])
            cand = v[i] + cost
            if cand < v[j + 1]:
                v[j + 1] = cand
                pred[j + 1] = i

    routes: list[list[int]] = []
    idx = n
    while idx > 0:
        start = pred[idx]
        routes.append(giant_tour[start:idx])
        idx = start
    routes.reverse()
    return v[n], routes


def _split_cost_only(instance: CVRPInstance, giant_tour: list[int]) -> float:
    """Fast cost-only Prins Split for inner DEAP fitness evaluation."""
    n = len(giant_tour)
    dm = instance.dist_matrix
    demands = instance.demands
    cap = instance.capacity

    inf = float("inf")
    v = [inf] * (n + 1)
    v[0] = 0.0

    for i in range(n):
        vi = v[i]
        load = 0
        cost = 0.0
        for j in range(i, n):
            cust = giant_tour[j]
            load += int(demands[cust])
            if load > cap:
                break
            if i == j:
                cost = float(dm[0, cust]) + float(dm[cust, 0])
            else:
                prev_cust = giant_tour[j - 1]
                cost = cost - float(dm[prev_cust, 0]) + float(dm[prev_cust, cust]) + float(dm[cust, 0])
            cand = vi + cost
            if cand < v[j + 1]:
                v[j + 1] = cand
    return v[n]


def _two_opt_cvrp_route(instance: CVRPInstance, customers: list[int]) -> list[int]:
    """First-improvement intra-route 2-opt preserving depot 0 at both ends."""
    n = len(customers)
    if n < 2:
        return list(customers)
    dm = instance.dist_matrix
    seq = list(customers)
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            a = 0 if i == 0 else seq[i - 1]
            b = seq[i]
            for j in range(i + 1, n):
                c = seq[j]
                d = 0 if j == n - 1 else seq[j + 1]
                if (dm[a, c] + dm[b, d]) - (dm[a, b] + dm[c, d]) < -1e-9:
                    seq[i : j + 1] = reversed(seq[i : j + 1])
                    improved = True
                    break
            if improved:
                break
    return seq


@dataclass(frozen=True)
class DEAPCVRPConfig:
    population_size: int = 250
    max_generations: int = 250
    p_crossover: float = 0.90
    p_mutation: float = 0.25
    indpb: float = 0.04
    tournament_size: int = 3
    hall_of_fame_size: int = 25
    polish_two_opt: bool = True


@dataclass(frozen=True)
class DEAPCVRPSolver:
    """DEAP elitist Genetic Algorithm with Prins Optimal Split for the CVRP."""

    config: DEAPCVRPConfig = DEAPCVRPConfig()

    @property
    def name(self) -> str:
        c = self.config
        return f"GA-CVRP-DEAP(pop={c.population_size}, gen={c.max_generations})"

    def solve(
        self,
        instance: CVRPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[CVRPSolution]:
        _ensure_deap_cvrp_types()
        seed = int(rng.integers(0, 2**31 - 1)) if rng is not None else 42
        random.seed(seed)
        np.random.seed(seed)

        cfg = self.config
        n_cust = instance.num_customers

        # Genes are 0..n_cust-1 (required by DEAP cxOrdered); map to customer IDs 1..n_cust
        def eval_ind(ind: list[int]) -> tuple[float]:
            giant = [g + 1 for g in ind]
            return (_split_cost_only(instance, giant),)

        toolbox = base.Toolbox()
        toolbox.register("indices", random.sample, range(n_cust), n_cust)
        toolbox.register("individual", tools.initIterate, creator.IndividualCVRP, toolbox.indices)
        toolbox.register("population", tools.initRepeat, list, toolbox.individual)
        toolbox.register("evaluate", eval_ind)
        toolbox.register("select", tools.selTournament, tournsize=cfg.tournament_size)
        toolbox.register("mate", tools.cxOrdered)
        toolbox.register("mutate", tools.mutShuffleIndexes, indpb=cfg.indpb)

        stats = tools.Statistics(lambda ind: ind.fitness.values[0])
        stats.register("min", np.min)
        stats.register("avg", np.mean)
        hof = tools.HallOfFame(cfg.hall_of_fame_size)

        t0 = time.perf_counter()
        pop = toolbox.population(n=cfg.population_size)
        _, logbook = ea_simple_with_elitism(
            pop,
            toolbox,
            cxpb=cfg.p_crossover,
            mutpb=cfg.p_mutation,
            ngen=cfg.max_generations,
            stats=stats,
            halloffame=hof,
            verbose=False,
        )

        best_giant = [g + 1 for g in hof.items[0]]
        _, raw_routes = split_giant_tour(instance, best_giant)
        if cfg.polish_two_opt:
            raw_routes = [_two_opt_cvrp_route(instance, r) for r in raw_routes]

        sol = CVRPSolution(routes=tuple(Route.from_customers(instance, r) for r in raw_routes))
        sol.validate(instance)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        gens = logbook.select("gen")
        mins = logbook.select("min")
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=sol,
            objective=sol.total_cost,
            elapsed_ms=elapsed_ms,
            history=tuple((int(g), float(m)) for g, m in zip(gens, mins, strict=True)),
            metadata={"num_routes": len(sol.routes)},
        )
