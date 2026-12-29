"""SOLID adapter that runs the Knapsack_GA.py operators on shared knapsack instances (real-valued data allowed)."""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, field

import numpy as np
from knapsack_ga import (
    CrossoverOperator,
    KnapsackGAConfig,
    SelectionOperator,
    TournamentSelection,
    TwoPointCrossover,
    mutate,
)

from shared.algorithms.knapsack.models import KnapsackInstance, KnapsackSolution
from shared.core.results import SolveResult


def _fitness(sol: list[int], values: list[float], weights: list[float], capacity: float) -> float:
    """Total value of a selection, or 0 when it exceeds the capacity (same death penalty as the slides)."""
    if sum(w for w, bit in zip(weights, sol, strict=True) if bit) > capacity:
        return 0.0
    return sum(v for v, bit in zip(values, sol, strict=True) if bit)


@dataclass(frozen=True)
class KnapsackGASolver:
    """Generational GA with elitism; selection and crossover are injected (Solver protocol)."""

    population_size: int = 50
    num_generations: int = 200
    mutation_rate: float = 0.1
    selection: SelectionOperator = field(default_factory=lambda: TournamentSelection(3))
    crossover: CrossoverOperator = field(default_factory=TwoPointCrossover)

    def __post_init__(self) -> None:
        if self.population_size < 2 or self.num_generations <= 0:
            raise ValueError("population_size must be >= 2 and num_generations positive")

    @classmethod
    def from_config(cls, config: KnapsackGAConfig, selection: SelectionOperator, crossover: CrossoverOperator) -> KnapsackGASolver:
        """Build a solver with the numeric parameters of a slide configuration."""
        return cls(config.population_size, config.num_generations, config.mutation_rate, selection, crossover)

    @property
    def name(self) -> str:
        return f"ga-{self.selection.name}-{self.crossover.name}"

    @property
    def elite_count(self) -> int:
        return int(0.05 * self.population_size)

    def solve(self, instance: KnapsackInstance, rng: np.random.Generator | None = None) -> SolveResult[KnapsackSolution]:
        rng = rng if rng is not None else np.random.default_rng(0)
        rnd = random.Random(int(rng.integers(0, 2**31 - 1)))  # the slide operators draw from random.Random
        start = time.perf_counter()
        values, weights = [float(v) for v in instance.values], [float(w) for w in instance.weights]
        n = instance.n_items

        def fit(sol: list[int]) -> float:
            return _fitness(sol, values, weights, instance.capacity)

        population = [rnd.choices([0, 1], k=n) for _ in range(self.population_size)]
        fitness = [fit(s) for s in population]
        best_sol, best_value = [0] * n, 0.0
        history: list[tuple[int, float]] = [(1, 0.0)]
        first_best_gen = 0
        n_non_elite = self.population_size - self.elite_count
        n_parents = n_non_elite + n_non_elite % 2
        for generation in range(1, self.num_generations + 1):
            elite_idx = sorted(range(len(fitness)), key=lambda i: fitness[i], reverse=True)[: self.elite_count]
            elite = [population[i] for i in elite_idx]
            parents = elite + self.selection(population, fitness, n_parents, rnd)
            children = list(elite)
            for i in range(0, n_parents, 2):
                c1, c2 = self.crossover(parents[i], parents[i + 1], rnd)
                children += [mutate(c1, self.mutation_rate, rnd), mutate(c2, self.mutation_rate, rnd)]
            population = children[: self.population_size]
            fitness = [fit(s) for s in population]
            top = max(range(len(fitness)), key=fitness.__getitem__)
            if fitness[top] > best_value:
                best_sol, best_value, first_best_gen = list(population[top]), fitness[top], generation
                history.append((generation, best_value))
        solution = KnapsackSolution.from_selection(instance, np.array(best_sol))
        solution.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=solution,
            objective=solution.value,
            elapsed_ms=(time.perf_counter() - start) * 1000.0,
            history=tuple(history),
            metadata={"generation_of_best": first_best_gen, "evaluations": self.population_size * (self.num_generations + 1)},
        )
