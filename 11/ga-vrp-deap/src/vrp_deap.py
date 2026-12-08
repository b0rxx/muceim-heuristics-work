"""DEAP Genetic Algorithm for Uncapacitated Multi-Vehicle VRP (slides Part V: vrp.py)."""

from __future__ import annotations

import random
import time
from dataclasses import dataclass

import numpy as np
from deap import base, creator, tools

from shared.algorithms.ga.elitism import ea_simple_with_elitism
from shared.algorithms.tsp.models import TSPInstance
from shared.core.results import SolveResult


def _ensure_deap_vrp_types() -> None:
    if not hasattr(creator, "FitnessMinMVRP"):
        creator.create("FitnessMinMVRP", base.Fitness, weights=(-1.0,))
    if not hasattr(creator, "IndividualMVRP"):
        creator.create("IndividualMVRP", list, fitness=creator.FitnessMinMVRP)


@dataclass(frozen=True)
class MultiVehicleVRPSolution:
    """Decoded multi-vehicle routes starting and ending at depot_index."""

    depot_index: int
    routes: tuple[tuple[int, ...], ...]
    total_distance: float
    max_distance: float


@dataclass(frozen=True)
class UncapacitatedVRPProblem:
    """Adapter converting a TSPLIB instance into an m-vehicle uncapacitated VRP (Part V)."""

    tsp: TSPInstance
    num_vehicles: int = 3
    depot_index: int = 12

    @property
    def chromosome_length(self) -> int:
        # All nodes except depot (n - 1) plus (m - 1) separator tokens?
        # Following slide 41 exactly: permutation of n + (m - 1) integers where
        # values >= n split the permutation into m routes and depot is stripped/re-added.
        return self.tsp.dimension + self.num_vehicles - 1

    def get_routes(self, indices: list[int]) -> list[list[int]]:
        """Decode permutation with separator tokens >= n into m routes."""
        n = self.tsp.dimension
        routes: list[list[int]] = []
        current: list[int] = []
        for val in indices:
            if val >= n:
                routes.append(current)
                current = []
            elif val != self.depot_index:
                current.append(val)
        routes.append(current)
        return routes

    def route_distance(self, route: list[int]) -> float:
        if not route:
            return 0.0
        dm = self.tsp.dist_matrix
        d = self.depot_index
        total = float(dm[d, route[0]])
        for i in range(len(route) - 1):
            total += float(dm[route[i], route[i + 1]])
        total += float(dm[route[-1], d])
        return total

    def decode(self, indices: list[int]) -> MultiVehicleVRPSolution:
        routes = self.get_routes(indices)
        dists = [self.route_distance(r) for r in routes]
        return MultiVehicleVRPSolution(
            depot_index=self.depot_index,
            routes=tuple(tuple(r) for r in routes),
            total_distance=sum(dists),
            max_distance=max(dists) if dists else 0.0,
        )

    def evaluate_fitness(self, indices: list[int]) -> tuple[float]:
        """Min-max balanced VRP fitness matching slide 40 (min max route + small total tie-break)."""
        sol = self.decode(indices)
        return (sol.max_distance + 0.01 * sol.total_distance,)


@dataclass(frozen=True)
class DEAPVRPConfig:
    population_size: int = 250
    max_generations: int = 250
    p_crossover: float = 0.9
    p_mutation: float = 0.2
    indpb: float = 0.05
    tournament_size: int = 2
    hall_of_fame_size: int = 25


@dataclass(frozen=True)
class DEAPVRPSolver:
    """DEAP elitist GA solver for the uncapacitated m-VRP."""

    config: DEAPVRPConfig = DEAPVRPConfig()

    @property
    def name(self) -> str:
        c = self.config
        return f"GA-VRP-DEAP(pop={c.population_size}, gen={c.max_generations}, cx={c.p_crossover}, mut={c.p_mutation})"

    def solve(
        self,
        problem: UncapacitatedVRPProblem,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[MultiVehicleVRPSolution]:
        _ensure_deap_vrp_types()
        seed = int(rng.integers(0, 2**31 - 1)) if rng is not None else 42
        random.seed(seed)
        np.random.seed(seed)

        cfg = self.config
        chrom_len = problem.chromosome_length

        toolbox = base.Toolbox()
        toolbox.register("indices", random.sample, range(chrom_len), chrom_len)
        toolbox.register("individual", tools.initIterate, creator.IndividualMVRP, toolbox.indices)
        toolbox.register("population", tools.initRepeat, list, toolbox.individual)
        toolbox.register("evaluate", problem.evaluate_fitness)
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
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        best_sol = problem.decode(list(hof.items[0]))
        gens = logbook.select("gen")
        mins = logbook.select("min")
        avgs = logbook.select("avg")

        return SolveResult(
            algorithm=self.name,
            instance_name=f"{problem.tsp.name}-m{problem.num_vehicles}",
            solution=best_sol,
            objective=best_sol.max_distance,
            elapsed_ms=elapsed_ms,
            history=tuple((int(g), float(m)) for g, m in zip(gens, mins, strict=True)),
            metadata={
                "total_distance": best_sol.total_distance,
                "max_distance": best_sol.max_distance,
                "avg_history": [(int(g), float(a)) for g, a in zip(gens, avgs, strict=True)],
            },
        )
