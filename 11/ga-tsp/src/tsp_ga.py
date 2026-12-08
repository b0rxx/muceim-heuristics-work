"""DEAP Genetic Algorithm solver for the TSP (eaSimple vs eaSimpleWithElitism)."""

from __future__ import annotations

import random
import time
from dataclasses import dataclass

import numpy as np
from deap import algorithms, base, creator, tools

from shared.algorithms.ga.elitism import ea_simple_with_elitism
from shared.algorithms.tsp.models import TSPInstance, TSPSolution
from shared.core.results import SolveResult


def _ensure_deap_types() -> None:
    if not hasattr(creator, "FitnessMinTSP"):
        creator.create("FitnessMinTSP", base.Fitness, weights=(-1.0,))
    if not hasattr(creator, "IndividualTSP"):
        creator.create("IndividualTSP", list, fitness=creator.FitnessMinTSP)


@dataclass(frozen=True)
class GATSPConfig:
    """Hyperparameters for the DEAP TSP Genetic Algorithm."""

    population_size: int = 200
    max_generations: int = 180
    p_crossover: float = 0.9
    p_mutation: float = 0.15
    indpb: float = 0.05
    tournament_size: int = 3
    hall_of_fame_size: int = 10
    use_elitism: bool = True


@dataclass(frozen=True)
class DEAPTSPSolver:
    """Permutation-based GA for TSP using DEAP (cxOrdered + mutShuffleIndexes)."""

    config: GATSPConfig = GATSPConfig()

    @property
    def name(self) -> str:
        mode = f"elitism(hof={self.config.hall_of_fame_size})" if self.config.use_elitism else "no-elitism"
        return (
            f"GA-TSP(pop={self.config.population_size}, gen={self.config.max_generations}, "
            f"cx={self.config.p_crossover}, mut={self.config.p_mutation}, {mode})"
        )

    def solve(
        self,
        instance: TSPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSPSolution]:
        _ensure_deap_types()
        seed = int(rng.integers(0, 2**31 - 1)) if rng is not None else 42
        random.seed(seed)
        np.random.seed(seed)

        n = instance.dimension
        cfg = self.config
        toolbox = base.Toolbox()
        toolbox.register("indices", random.sample, range(n), n)
        toolbox.register("individual", tools.initIterate, creator.IndividualTSP, toolbox.indices)
        toolbox.register("population", tools.initRepeat, list, toolbox.individual)
        toolbox.register("evaluate", lambda ind: (instance.tour_cost(ind),))
        toolbox.register("select", tools.selTournament, tournsize=cfg.tournament_size)
        toolbox.register("mate", tools.cxOrdered)
        toolbox.register("mutate", tools.mutShuffleIndexes, indpb=cfg.indpb)

        stats = tools.Statistics(lambda ind: ind.fitness.values[0])
        stats.register("min", np.min)
        stats.register("avg", np.mean)
        hof = tools.HallOfFame(cfg.hall_of_fame_size)

        t0 = time.perf_counter()
        pop = toolbox.population(n=cfg.population_size)
        if cfg.use_elitism:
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
        else:
            _, logbook = algorithms.eaSimple(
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

        best_ind = list(hof.items[0])
        solution = TSPSolution.from_tour(instance, best_ind)
        instance.validate_tour(solution.tour)

        gens = logbook.select("gen")
        mins = logbook.select("min")
        avgs = logbook.select("avg")
        history = tuple((int(g), float(m)) for g, m in zip(gens, mins, strict=True))

        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=solution,
            objective=solution.cost,
            elapsed_ms=elapsed_ms,
            history=history,
            metadata={"avg_history": [(int(g), float(a)) for g, a in zip(gens, avgs, strict=True)]},
        )
