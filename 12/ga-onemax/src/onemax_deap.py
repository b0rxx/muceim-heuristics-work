"""Reproduction of the DEAP One-Max GA (eaSimple + Statistics + HallOfFame) from slides "10 Genetic Algorithms I" (Prof. A. A. Juan)."""

from __future__ import annotations

import array
import random
import time
from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import partial
from typing import Any

import numpy as np
from deap import algorithms, base, creator, tools

# Slide 27 uses the generic names "FitnessMax" / "Individual"; suffixed, guarded names avoid clashes with other modules.
if not hasattr(creator, "FitnessMaxOneMax"):
    creator.create("FitnessMaxOneMax", base.Fitness, weights=(1.0,))
if not hasattr(creator, "IndividualOneMax"):
    creator.create("IndividualOneMax", array.array, typecode="b", fitness=creator.FitnessMaxOneMax)

SelectionFactory = Callable[["OneMaxConfig"], Callable[..., Any]]

# Selection strategies are injected through this registry (no if/elif chain on names).
SELECTIONS: dict[str, SelectionFactory] = {
    "tournament": lambda cfg: partial(tools.selTournament, tournsize=cfg.tourn_size),
    "roulette": lambda cfg: tools.selRoulette,
}


@dataclass(frozen=True)
class OneMaxConfig:
    """GA parameters; defaults are the slide values (slide 27), with the mutation rate used both as mutpb and indpb."""

    pop_size: int = 100
    num_generations: int = 50
    crossover_rate: float = 0.9
    mutation_rate: float = 0.1  # probability that an individual is mutated (mutpb)
    indpb: float = 0.1  # probability that each bit of a mutated individual is flipped
    string_length: int = 20
    tourn_size: int = 3
    hof_size: int = 5
    selection: str = "tournament"

    def with_(self, **changes: Any) -> OneMaxConfig:
        """Return a copy with some fields replaced."""
        return replace(self, **changes)


@dataclass(frozen=True)
class OneMaxRun:
    """Outcome of one DEAP run: best individual, per-generation statistics and cost measures."""

    best: tuple[int, ...]
    best_fitness: int
    avg: tuple[float, ...]
    max: tuple[float, ...]
    nevals: tuple[int, ...]
    elapsed_ms: float

    @property
    def generations_to_optimum(self) -> int | None:
        """First generation whose best fitness equals the string length (None if never reached)."""
        for gen, value in enumerate(self.max):
            if value >= len(self.best):
                return gen
        return None

    @property
    def evaluations_to_optimum(self) -> int | None:
        """Cumulative fitness evaluations up to and including the generation where the optimum appears."""
        gen = self.generations_to_optimum
        return None if gen is None else int(sum(self.nevals[: gen + 1]))

    def validate(self, config: OneMaxConfig) -> None:
        """Check length, binary alphabet, value consistency and logbook size."""
        if len(self.best) != config.string_length:
            raise ValueError("Solution length differs from the configured string length")
        if not set(self.best) <= {0, 1}:
            raise ValueError("Solution is not binary")
        if self.best_fitness != eval_one_max(self.best)[0]:
            raise ValueError("Reported fitness differs from the re-evaluated one")
        if not len(self.max) == len(self.avg) == len(self.nevals) == config.num_generations + 1:
            raise ValueError("Logbook size differs from the number of generations")


def eval_one_max(individual: Any) -> tuple[int]:
    """One-Max fitness as a DEAP tuple (slide 28: evalOneMax)."""
    return (sum(individual),)


def build_toolbox(config: OneMaxConfig) -> base.Toolbox:
    """Register the DEAP operators of slide 28."""
    toolbox = base.Toolbox()
    toolbox.register("attr_bool", random.randint, 0, 1)
    toolbox.register("individual", tools.initRepeat, creator.IndividualOneMax, toolbox.attr_bool, config.string_length)
    toolbox.register("population", tools.initRepeat, list, toolbox.individual)
    toolbox.register("evaluate", eval_one_max)
    toolbox.register("mate", tools.cxTwoPoint)
    toolbox.register("mutate", tools.mutFlipBit, indpb=config.indpb)
    toolbox.register("select", SELECTIONS[config.selection](config))
    return toolbox


def run_deap_ga(config: OneMaxConfig, seed: int, verbose: bool = False) -> OneMaxRun:
    """Run eaSimple with Statistics and HallOfFame; the seed is applied to Python's random (used by DEAP)."""
    random.seed(seed)
    np.random.seed(seed)  # not used by the operators; kept so that every source of randomness is seeded
    toolbox = build_toolbox(config)
    pop = toolbox.population(n=config.pop_size)
    hof = tools.HallOfFame(config.hof_size)
    stats = tools.Statistics(lambda ind: ind.fitness.values)
    stats.register("avg", np.mean)
    stats.register("std", np.std)
    stats.register("min", np.min)
    stats.register("max", np.max)
    start = time.perf_counter()
    pop, log = algorithms.eaSimple(
        pop, toolbox, cxpb=config.crossover_rate, mutpb=config.mutation_rate,
        ngen=config.num_generations, stats=stats, halloffame=hof, verbose=verbose,
    )
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    best = tuple(int(b) for b in hof[0])
    run = OneMaxRun(
        best, int(hof[0].fitness.values[0]),
        tuple(float(v) for v in log.select("avg")), tuple(float(v) for v in log.select("max")),
        tuple(int(v) for v in log.select("nevals")), elapsed_ms,
    )
    run.validate(config)
    return run
