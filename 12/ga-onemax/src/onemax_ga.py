"""Reproduction of One-Max_GA.py from slides "10 Genetic Algorithms I" (Prof. A. A. Juan): a GA without DEAP."""

from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class SimpleGAConfig:
    """Parameters of the slide GA (slide 22: pop 100, 100 generations, mutation 0.001, 20 bits)."""

    pop_size: int = 100  # has to be even to select pairs of parents
    num_generations: int = 100
    mutation_rate: float = 0.001
    string_length: int = 20


@dataclass(frozen=True)
class SimpleGAResult:
    """Best solution and per-generation statistics of one run of the slide GA."""

    best_sol: tuple[int, ...]
    best_value: int
    average_values: tuple[float, ...]
    best_values: tuple[int, ...]

    def validate(self, config: SimpleGAConfig) -> None:
        """Check that the solution is binary, has the right length and its value is consistent."""
        if len(self.best_sol) != config.string_length:
            raise ValueError("Solution length differs from the configured string length")
        if not set(self.best_sol) <= {0, 1}:
            raise ValueError("Solution is not binary")
        if self.best_value != fitness_function(self.best_sol):
            raise ValueError("Reported value differs from the re-evaluated one")
        if not len(self.average_values) == len(self.best_values) == config.num_generations:
            raise ValueError("History length differs from the number of generations")


def fitness_function(sol: list[int] | tuple[int, ...]) -> int:
    """One-Max fitness: number of ones (sum of the digits)."""
    return sum(sol)


def mutate(sol: list[int] | tuple[int, ...], mutation_rate: float, rnd: random.Random) -> list[int]:
    """Flip every bit independently with probability mutation_rate."""
    mutated_sol = list(sol)
    for i in range(len(mutated_sol)):
        if rnd.random() < mutation_rate:
            mutated_sol[i] = 1 - mutated_sol[i]
    return mutated_sol


def run_simple_ga(config: SimpleGAConfig, seed: int, verbose: bool = False) -> SimpleGAResult:
    """Run the GA of the slides: roulette-wheel selection, one-point crossover (always), bit-flip mutation."""
    rnd = random.Random(seed)  # explicit generator instead of the module-level state used in the slides
    best_sol: list[int] | None = None
    best_value = 0
    average_values: list[float] = []
    best_values: list[int] = []

    # 1. Initialize population and compute fitness of each solution
    population = [rnd.choices([0, 1], k=config.string_length) for _ in range(config.pop_size)]
    fitness_values = [fitness_function(sol) for sol in population]

    # 3. Evolve the population
    for _ in range(config.num_generations):
        # 3a. Select parents using roulette wheel selection
        # FIX vs. slides: random.choices raises ValueError if all weights are 0 (all-zero population).
        weights = fitness_values if sum(fitness_values) > 0 else None
        parents = rnd.choices(population, weights=weights, k=config.pop_size)

        # 3b. Create new generation through crossover and mutation
        children: list[list[int]] = []
        for i in range(0, config.pop_size, 2):
            parent1, parent2 = parents[i], parents[i + 1]
            crossover_point = rnd.randint(1, config.string_length - 1)
            child1 = parent1[:crossover_point] + parent2[crossover_point:]
            child2 = parent2[:crossover_point] + parent1[crossover_point:]
            children.extend([mutate(child1, config.mutation_rate, rnd), mutate(child2, config.mutation_rate, rnd)])

        # 3c. Replace old population with new generation for the next iteration
        population = children

        # 3d. Evaluate fitness for each solution in population
        fitness_values = [fitness_function(sol) for sol in population]

        # 3e. Return the best solution in the current generation
        best_index = fitness_values.index(max(fitness_values))
        gen_best_sol, gen_best_value = population[best_index], fitness_values[best_index]
        # 3f. Update best global solution if appropriate
        if gen_best_value > best_value:
            best_sol, best_value = gen_best_sol, gen_best_value
            if verbose:
                print(f"New best value: {best_value}")
        # 3g. Compute average value of the current generation and update lists
        average_values.append(sum(fitness_values) / len(fitness_values))
        best_values.append(best_value)

    assert best_sol is not None
    result = SimpleGAResult(tuple(best_sol), best_value, tuple(average_values), tuple(best_values))
    result.validate(config)
    return result
