"""Pure Python/NumPy Genetic Algorithm for CVRP (no DEAP; solve-vrp-25.py extended)."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
from src.crossovers import (
    CVRPCrossoverOperator,
    TwoPointRepairCrossover,
    repair_and_clean_chromosome,
    split_customers_into_routes,
)

from shared.algorithms.vrp.models import CVRPInstance, CVRPSolution, Route
from shared.core.results import SolveResult


def decode_chromosome(chrom: list[int], instance: CVRPInstance) -> CVRPSolution:
    """Convert 0-delimited chromosome into a validated CVRPSolution."""
    routes: list[Route] = []
    curr: list[int] = []
    for g in chrom:
        if g == 0:
            if curr:
                routes.append(Route.from_customers(instance, curr))
                curr = []
        else:
            curr.append(g)
    if curr:
        routes.append(Route.from_customers(instance, curr))
    return CVRPSolution(routes=tuple(routes))


def evaluate_chromosome(chrom: list[int], instance: CVRPInstance) -> float:
    """Evaluate total distance of a 0-delimited chromosome."""
    dm = instance.dist_matrix
    total = 0.0
    for i in range(len(chrom) - 1):
        total += float(dm[chrom[i], chrom[i + 1]])
    return total


def mutate_chromosome(chrom: list[int], instance: CVRPInstance, rng: np.random.Generator) -> list[int]:
    """Swap or reverse a sub-sequence of customers and re-split into feasible routes."""
    customers = [g for g in chrom if g != 0]
    n = len(customers)
    if n < 3:
        return list(chrom)
    a, b = sorted(rng.choice(range(n), size=2, replace=False).tolist())
    if float(rng.random()) < 0.5:
        customers[a], customers[b] = customers[b], customers[a]
    else:
        customers[a : b + 1] = reversed(customers[a : b + 1])
    return split_customers_into_routes(customers, instance)


@dataclass(frozen=True)
class CustomCVRPGAConfig:
    population_size: int = 120
    generations: int = 200
    crossover_rate: float = 0.85
    mutation_rate: float = 0.25
    tournament_size: int = 3
    elitism_count: int = 4


@dataclass(frozen=True)
class CustomCVRPGASolver:
    """Custom CVRP GA (no DEAP) with injectable crossover strategy & explicit crossover_rate."""

    config: CustomCVRPGAConfig = CustomCVRPGAConfig()
    crossover_op: CVRPCrossoverOperator = field(default_factory=TwoPointRepairCrossover)

    @property
    def name(self) -> str:
        c = self.config
        return (
            f"CustomGA-CVRP({self.crossover_op.name}, cx={c.crossover_rate:.2f}, "
            f"mut={c.mutation_rate:.2f}, pop={c.population_size})"
        )

    def _select_parent(
        self,
        population: list[list[int]],
        fitnesses: list[float],
        rng: np.random.Generator,
    ) -> list[int]:
        idxs = rng.choice(len(population), size=self.config.tournament_size, replace=False)
        winner = min(idxs, key=lambda i: fitnesses[int(i)])
        return population[int(winner)]

    def solve(
        self,
        instance: CVRPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[CVRPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()
        cfg = self.config

        # Initialize population with random customer permutations split by capacity
        base_customers = list(range(1, instance.dimension))
        population: list[list[int]] = []
        for _ in range(cfg.population_size):
            perm = list(base_customers)
            generator.shuffle(perm)
            population.append(split_customers_into_routes(perm, instance))

        fitnesses = [evaluate_chromosome(ind, instance) for ind in population]
        best_idx = int(np.argmin(fitnesses))
        best_chrom = list(population[best_idx])
        best_cost = fitnesses[best_idx]
        history: list[tuple[int, float]] = [(0, best_cost)]

        for gen in range(1, cfg.generations + 1):
            order = np.argsort(fitnesses)
            next_pop = [list(population[int(i)]) for i in order[: cfg.elitism_count]]

            while len(next_pop) < cfg.population_size:
                p1 = self._select_parent(population, fitnesses, generator)
                p2 = self._select_parent(population, fitnesses, generator)

                if float(generator.random()) < cfg.crossover_rate:
                    c1, c2 = self.crossover_op.crossover(p1, p2, instance, generator)
                else:
                    c1, c2 = list(p1), list(p2)

                if float(generator.random()) < cfg.mutation_rate:
                    c1 = mutate_chromosome(c1, instance, generator)
                if float(generator.random()) < cfg.mutation_rate:
                    c2 = mutate_chromosome(c2, instance, generator)

                next_pop.append(repair_and_clean_chromosome(c1, instance))
                if len(next_pop) < cfg.population_size:
                    next_pop.append(repair_and_clean_chromosome(c2, instance))

            population = next_pop
            fitnesses = [evaluate_chromosome(ind, instance) for ind in population]
            gen_best_idx = int(np.argmin(fitnesses))
            if fitnesses[gen_best_idx] < best_cost - 1e-9:
                best_cost = fitnesses[gen_best_idx]
                best_chrom = list(population[gen_best_idx])
                history.append((gen, best_cost))

        if history[-1][0] != cfg.generations:
            history.append((cfg.generations, best_cost))

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        solution = decode_chromosome(best_chrom, instance)
        solution.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=solution,
            objective=solution.total_cost,
            elapsed_ms=elapsed_ms,
            history=tuple(history),
            metadata={"num_routes": solution.num_routes},
        )
