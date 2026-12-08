"""Clean implementation of DEAP eaSimpleWithElitism shared by 11/ga-tsp and 11/ga-vrp-deap."""

from __future__ import annotations

from typing import Any

from deap import algorithms, tools


def ea_simple_with_elitism(
    population: list[Any],
    toolbox: Any,
    cxpb: float,
    mutpb: float,
    ngen: int,
    stats: tools.Statistics | None = None,
    halloffame: tools.HallOfFame | None = None,
    verbose: bool = False,
) -> tuple[list[Any], tools.Logbook]:
    """Run eaSimple preserving HallOfFame elites at every generation."""
    logbook = tools.Logbook()
    logbook.header = ["gen", "nevals", *(stats.fields if stats else [])]

    invalid_ind = [ind for ind in population if not ind.fitness.valid]
    for ind, fit in zip(invalid_ind, toolbox.map(toolbox.evaluate, invalid_ind), strict=True):
        ind.fitness.values = fit

    if halloffame is None:
        raise ValueError("halloffame must not be None when using elitism.")

    halloffame.update(population)
    hof_size = len(halloffame.items)

    record = stats.compile(population) if stats else {}
    logbook.record(gen=0, nevals=len(invalid_ind), **record)
    if verbose:
        print(logbook.stream)

    for gen in range(1, ngen + 1):
        offspring = toolbox.select(population, len(population) - hof_size)
        offspring = algorithms.varAnd(offspring, toolbox, cxpb, mutpb)

        invalid_ind = [ind for ind in offspring if not ind.fitness.valid]
        for ind, fit in zip(invalid_ind, toolbox.map(toolbox.evaluate, invalid_ind), strict=True):
            ind.fitness.values = fit

        offspring.extend(toolbox.clone(elite) for elite in halloffame.items)
        halloffame.update(offspring)
        population[:] = offspring

        record = stats.compile(population) if stats else {}
        logbook.record(gen=gen, nevals=len(invalid_ind), **record)
        if verbose:
            print(logbook.stream)

    return population, logbook
