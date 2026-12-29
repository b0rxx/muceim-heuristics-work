"""Reproduction of Knapsack_GA.py from slides "10 Genetic Algorithms I" (Prof. A. A. Juan): a GA without DEAP.

The slide script is a flat module; here the same steps (0a-5) live in functions so they can be seeded,
tested and reused. The selection and crossover operators are small callables (injected into the main loop)
and the original ``isRoulette`` / ``isOnePoint`` switches only choose which of them is built.

Fixes with respect to the slides (each one is documented in the paper):
  1. Roulette selection: ``random.choices`` raises ValueError when every fitness is 0 (all individuals
     infeasible); a uniform choice is used in that case.
  2. Pairing: the slide loop reads ``parents[i + 1]`` and assumes ``population_size - elite_count`` is even;
     the number of parents is rounded up to even and the surplus child is dropped.
  3. Tournament size is clamped to the population size (``random.sample`` would fail otherwise).
  4. Seeded ``random.Random`` instance instead of the global module state; if no feasible individual with
     positive value is ever found, the empty knapsack is returned instead of ``None``.
  5. ``plt.show()`` is replaced by returning the per-generation statistics (plotted in ``main.py``).
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

Item = dict[str, int]


@dataclass(frozen=True)
class KnapsackGAConfig:
    """Parameters of the slide GA (slide 39: pop 50, 200 generations, mutation 0.1, tournament of 3, two-point)."""

    max_capacity: int = 400
    population_size: int = 50
    num_generations: int = 200
    mutation_rate: float = 0.1
    is_roulette: bool = False  # if False, tournament selection
    tournament_size: int = 3
    is_one_point: bool = False  # if False, two-point crossover

    @property
    def elite_count(self) -> int:
        return int(0.05 * self.population_size)


@dataclass(frozen=True)
class KnapsackGAResult:
    """Best solution and per-generation statistics of one run of the slide GA."""

    best_sol: tuple[int, ...]
    best_value: int
    best_weight: int
    average_values: tuple[float, ...]
    best_values: tuple[int, ...]  # best-so-far value after each generation
    gen_best_values: tuple[int, ...]  # best value inside each generation ("Best value in gen")

    def first_generation_reaching(self, target: float) -> int | None:
        """1-based generation at which the best-so-far value first reaches the target (None if never)."""
        return next((g for g, v in enumerate(self.best_values, start=1) if v >= target), None)

    def validate(self, items: Sequence[Item], config: KnapsackGAConfig) -> None:
        """Check binary length, capacity feasibility and consistency of the stored value and weight."""
        if len(self.best_sol) != len(items) or not set(self.best_sol) <= {0, 1}:
            raise ValueError("Solution is not a binary vector of the right length")
        if not self.best_weight == total_weight(self.best_sol, items) <= config.max_capacity:
            raise ValueError("Stored weight is inconsistent or exceeds the capacity")
        if self.best_value != total_value(self.best_sol, items):
            raise ValueError("Stored value differs from the re-evaluated one")
        if not len(self.average_values) == len(self.best_values) == len(self.gen_best_values) == config.num_generations:
            raise ValueError("History length differs from the number of generations")


class SelectionOperator(Protocol):
    """Strategy that picks k parents from a population given its fitness values."""

    @property
    def name(self) -> str: ...

    def __call__(self, population: list[list[int]], fitness: list[int], k: int, rnd: random.Random) -> list[list[int]]: ...


class CrossoverOperator(Protocol):
    """Strategy that recombines two parents into two children."""

    @property
    def name(self) -> str: ...

    def __call__(self, parent1: list[int], parent2: list[int], rnd: random.Random) -> tuple[list[int], list[int]]: ...


@dataclass(frozen=True)
class RouletteSelection:
    """Selection with probability proportional to fitness (slide lines 44-46)."""

    @property
    def name(self) -> str:
        return "roulette"

    def __call__(self, population: list[list[int]], fitness: list[int], k: int, rnd: random.Random) -> list[list[int]]:
        weights = fitness if sum(fitness) > 0 else None  # FIX 1: all-zero weights make random.choices fail
        return rnd.choices(population, weights=weights, k=k)


@dataclass(frozen=True)
class TournamentSelection:
    """k tournaments among ``size`` random individuals; the fittest of each tournament wins (slide lines 48-54)."""

    size: int = 3

    @property
    def name(self) -> str:
        return f"tournament-{self.size}"

    def __call__(self, population: list[list[int]], fitness: list[int], k: int, rnd: random.Random) -> list[list[int]]:
        size = min(self.size, len(population))  # FIX 3
        parents = []
        for _ in range(k):
            candidates = rnd.sample(range(len(population)), size)
            winner = candidates[[fitness[i] for i in candidates].index(max(fitness[i] for i in candidates))]
            parents.append(population[winner])
        return parents


@dataclass(frozen=True)
class OnePointCrossover:
    """Exchange the tails of the parents after one random cut (slide lines 57-61)."""

    @property
    def name(self) -> str:
        return "one-point"

    def __call__(self, parent1: list[int], parent2: list[int], rnd: random.Random) -> tuple[list[int], list[int]]:
        split = rnd.randint(1, len(parent1) - 1)
        return parent1[:split] + parent2[split:], parent2[:split] + parent1[split:]


@dataclass(frozen=True)
class TwoPointCrossover:
    """Exchange the segment between two random cuts (slide lines 63-67; the second cut may equal the first)."""

    @property
    def name(self) -> str:
        return "two-point"

    def __call__(self, parent1: list[int], parent2: list[int], rnd: random.Random) -> tuple[list[int], list[int]]:
        point1 = rnd.randint(1, len(parent1) - 1)
        point2 = rnd.randint(point1, len(parent1) - 1)
        return (
            parent1[:point1] + parent2[point1:point2] + parent1[point2:],
            parent2[:point1] + parent1[point1:point2] + parent2[point2:],
        )


def load_items(path: Path) -> list[Item]:
    """Read 'weight value' per line (slide lines 9-13)."""
    items: list[Item] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            weight, value = map(int, line.strip().split())
            items.append({"weight": weight, "value": value})
    return items


def total_weight(sol: Sequence[int], items: Sequence[Item]) -> int:
    return sum(items[i]["weight"] for i, bit in enumerate(sol) if bit)


def total_value(sol: Sequence[int], items: Sequence[Item]) -> int:
    return sum(items[i]["value"] for i, bit in enumerate(sol) if bit)


def fitness_of(sol: Sequence[int], items: Sequence[Item], max_capacity: int) -> int:
    """Slide fitness (lines 36-40): total value, or 0 for an infeasible solution (death penalty)."""
    return 0 if total_weight(sol, items) > max_capacity else total_value(sol, items)


def mutate(chromosome: Sequence[int], mutation_rate: float, rnd: random.Random) -> list[int]:
    """Flip every gene independently with probability mutation_rate (slide lines 69-74)."""
    mutated = list(chromosome)
    for i in range(len(mutated)):
        if rnd.random() < mutation_rate:
            mutated[i] = 1 - mutated[i]
    return mutated


def operators_from_flags(config: KnapsackGAConfig) -> tuple[SelectionOperator, CrossoverOperator]:
    """Build the operators selected by the slide switches isRoulette / isOnePoint."""
    selections: dict[bool, SelectionOperator] = {True: RouletteSelection(), False: TournamentSelection(config.tournament_size)}
    crossovers: dict[bool, CrossoverOperator] = {True: OnePointCrossover(), False: TwoPointCrossover()}
    return selections[config.is_roulette], crossovers[config.is_one_point]


def evolve(
    items: Sequence[Item],
    config: KnapsackGAConfig,
    rnd: random.Random,
    selection: SelectionOperator,
    crossover: CrossoverOperator,
    verbose: bool = False,
) -> KnapsackGAResult:
    """Main loop of the slides (steps 1-4) with injected selection and crossover operators."""
    n = len(items)
    best_sol: list[int] | None = None
    best_value = 0
    average_values: list[float] = []
    best_values: list[int] = []
    gen_best_values: list[int] = []

    # 1a/1b. Initialize the population and compute the fitness of each solution
    population = [rnd.choices([0, 1], k=n) for _ in range(config.population_size)]
    fitness_values = [fitness_of(sol, items, config.max_capacity) for sol in population]

    # 3. Evolve the population
    for generation in range(config.num_generations):
        # 3a. Elite solutions + parents for crossover and mutation
        elite_indices = sorted(range(len(fitness_values)), key=lambda i: fitness_values[i], reverse=True)[: config.elite_count]
        elite_solutions = [population[i] for i in elite_indices]
        n_non_elite = config.population_size - config.elite_count
        n_parents = n_non_elite + n_non_elite % 2  # FIX 2: even number of parents
        parents = elite_solutions + selection(population, fitness_values, n_parents, rnd)

        # 3b. Create the new generation through crossover and mutation
        children = list(elite_solutions)  # preserve elite solutions
        for i in range(0, n_parents, 2):
            child1, child2 = crossover(parents[i], parents[i + 1], rnd)
            children.append(mutate(child1, config.mutation_rate, rnd))
            children.append(mutate(child2, config.mutation_rate, rnd))

        # 3c. Replace the old population (FIX 2: drop the surplus child when the count was odd)
        population = children[: config.population_size]

        # 3d. Evaluate fitness
        fitness_values = [fitness_of(sol, items, config.max_capacity) for sol in population]

        # 3e. Best solution in the current generation
        best_index = fitness_values.index(max(fitness_values))
        gen_best_sol, gen_best_value = population[best_index], fitness_values[best_index]
        if verbose:
            print(f"Generation {generation + 1}: Best value in gen = {gen_best_value}")

        # 3f. Update the best global solution if appropriate
        if gen_best_value > best_value:
            best_sol, best_value = gen_best_sol, gen_best_value

        # 3g. Average value of the current generation
        average_values.append(sum(fitness_values) / len(fitness_values))
        best_values.append(best_value)
        gen_best_values.append(gen_best_value)

    final = best_sol if best_sol is not None else [0] * n  # FIX 4
    return KnapsackGAResult(
        best_sol=tuple(final),
        best_value=best_value,
        best_weight=total_weight(final, items),
        average_values=tuple(average_values),
        best_values=tuple(best_values),
        gen_best_values=tuple(gen_best_values),
    )


def run_knapsack_ga(items: Sequence[Item], config: KnapsackGAConfig, seed: int, verbose: bool = False) -> KnapsackGAResult:
    """Run the slide GA with the operators chosen by the slide switches; the result is validated."""
    selection, crossover = operators_from_flags(config)
    result = evolve(items, config, random.Random(seed), selection, crossover, verbose)
    result.validate(items, config)
    if verbose:
        print(f"Best sol overall: {list(result.best_sol)}")
        print(f"Best value overall: {result.best_value}")
    return result


