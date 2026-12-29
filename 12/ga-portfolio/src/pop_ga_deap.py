"""Reproduction of POP_GA_DEAP.py from slides "10 Genetic Algorithms I" (Prof. A. A. Juan): DEAP GA with restart and HoF.

The slide script is flat; here the same steps (read data, evaluation with soft constraints and penalty, DEAP
toolbox, evolution with restart every ``restart_interval`` generations, statistics, best solution) live in
functions so that they can be seeded, tested and run on many seeds.

Differences with respect to the slides (each one is documented in the paper):
  1. Restart bug: the slide re-draws ``gene_mutation_rate`` at every restart, but ``toolbox.register("mutate",
     ..., indpb=gene_mutation_rate)`` froze the first value (0.2), so the new draw never reached the operator.
     Here ``mutate`` is registered again after each restart (``PopGAConfig.rebind_gene_rate=False`` restores
     the slide behaviour for comparison).
  2. Seeding: DEAP draws from Python's global ``random`` and the restart parameters from ``np.random``; both
     global generators are seeded at the start of every run (DEAP offers no generator argument).
  3. ``plt.show()`` is replaced by returning the per-generation statistics (plotted in ``main.py``).
  4. The creator classes are called ``PopFitness`` / ``PopIndividual`` so they cannot clash with the
     ``Individual`` class of other DEAP exercises loaded in the same interpreter.
  5. The input file is a parameter instead of the hard-coded ``rpop_data_2.txt``.
"""

from __future__ import annotations

import random
import time
from dataclasses import dataclass, replace
from typing import Any

import numpy as np
from deap import algorithms, base, creator, tools

from shared.algorithms.portfolio.parser import RpopProblem
from shared.core.results import SolveResult

# Slide line 56-57: single-objective minimisation of the (penalised) risk.
creator.create("PopFitness", base.Fitness, weights=(-1.0,))
creator.create("PopIndividual", list, fitness=creator.PopFitness)


@dataclass(frozen=True)
class PopGAConfig:
    """GA parameters; defaults are the slide values (lines 22-30 of POP_GA_DEAP.py)."""

    n_generations: int = 1000
    restart_interval: int = 10  # number of generations before a restart
    pop_size: int = 300
    crossover_rate: float = 0.7
    mutation_rate: float = 0.2  # probability of mutating each individual (mutpb)
    gene_mutation_rate: float = 0.2  # probability of mutating each gene (indpb)
    tourn_size: int = 3
    hof_size: int = 2
    penalty: float = 100.0  # large to discourage infeasible solutions, but not too large
    sigma: float = 0.2  # standard deviation of the Gaussian mutation (slide line 66)
    rebind_gene_rate: bool = True  # fix 1: apply the gene mutation rate re-drawn at every restart

    def with_(self, **changes: Any) -> PopGAConfig:
        """Return a copy with some fields replaced."""
        return replace(self, **changes)


@dataclass(frozen=True)
class PopRun:
    """Outcome of one run: best individual, per-generation best fitness and feasible best-so-far risk."""

    weights: tuple[float, ...]
    fitness: float  # penalised risk of the best individual (equals the risk if it is feasible)
    gen_best: tuple[float, ...]  # best fitness found inside each generation (slide: gen_best_fitness)
    best_so_far: tuple[float, ...]  # feasible best risk so far, NaN while none is feasible (slide: plotted_best_fitness)
    feasible: bool  # True when the best individual carries no penalty
    n_evaluations: int
    elapsed_ms: float

    def validate(self, problem: RpopProblem, config: PopGAConfig, tol: float = 1e-9) -> None:
        """Check the GA's own constraints (0 <= x <= 1, sum x <= 1, return >= target) and the reported fitness."""
        x = np.array(self.weights)
        if x.shape != (problem.instance.n_assets,):
            raise ValueError(f"Expected {problem.instance.n_assets} weights, got {x.shape}")
        if self.feasible:  # feasible solution: all constraints must hold
            if x.min() < -tol or x.max() > 1.0 + tol or x.sum() > 1.0 + tol:
                raise ValueError(f"Feasible individual violates the weight constraints: {x}")
            if float(problem.instance.mu @ x) < problem.target_return - tol:
                raise ValueError("Feasible individual does not reach the target return")
        if abs(evaluate_portfolio(self.weights, problem, config.penalty)[0] - self.fitness) > 1e-12:
            raise ValueError("Reported fitness differs from the re-evaluated one")


def evaluate_portfolio(individual: Any, problem: RpopProblem, penalty: float) -> tuple[float]:
    """Slide lines 33-53: risk x'Cx plus ``penalty`` per violated constraint (sum > 1, return < target, bounds)."""
    x = np.array(individual)
    portfolio_return = np.dot(x, problem.instance.mu)
    portfolio_risk = np.dot(np.dot(x, problem.instance.cov), x)
    sum_of_weights_cons = 1 if np.sum(x) > 1.0 else 0
    return_cons = 1 if portfolio_return < problem.target_return else 0
    weight_cons = 1 if (np.any(x < 0.0) or np.any(x > 1.0)) else 0
    n_violations = sum_of_weights_cons + return_cons + weight_cons
    return (float(portfolio_risk + n_violations * penalty),)


def build_toolbox(problem: RpopProblem, config: PopGAConfig, gene_mutation_rate: float) -> base.Toolbox:
    """Register the DEAP operators of slides lines 55-68."""
    toolbox = base.Toolbox()
    toolbox.register("attr_float", random.uniform, 0, 1)
    toolbox.register("individual", tools.initRepeat, creator.PopIndividual, toolbox.attr_float, n=problem.instance.n_assets)
    toolbox.register("population", tools.initRepeat, list, toolbox.individual)
    toolbox.register("mate", tools.cxTwoPoint)
    toolbox.register("mutate", tools.mutGaussian, mu=0, sigma=config.sigma, indpb=gene_mutation_rate)
    toolbox.register("select", tools.selTournament, tournsize=config.tourn_size)
    toolbox.register("evaluate", evaluate_portfolio, problem=problem, penalty=config.penalty)
    return toolbox


def run_pop_ga(problem: RpopProblem, config: PopGAConfig, seed: int) -> PopRun:
    """Run the slide GA (eaSimple one generation at a time, with restarts and Hall of Fame)."""
    random.seed(seed)
    np.random.seed(seed)
    crossover_rate, mutation_rate, gene_mutation_rate = config.crossover_rate, config.mutation_rate, config.gene_mutation_rate
    toolbox = build_toolbox(problem, config, gene_mutation_rate)
    stats = tools.Statistics(lambda ind: ind.fitness.values[0])
    stats.register("min", np.min)
    population = toolbox.population(n=config.pop_size)
    hof = tools.HallOfFame(config.hof_size)
    n_evaluations = 0
    gen_best: list[float] = []
    start = time.perf_counter()
    for gen in range(1, config.n_generations + 1):
        if gen % config.restart_interval == 0:  # restart: new random individuals except the Hall of Fame
            new_population = [toolbox.individual() for _ in range(config.pop_size - config.hof_size)]
            new_population.extend(hof)
            hof.update(population)
            population = new_population
            crossover_rate = np.random.uniform(0.5, 1)
            mutation_rate = np.random.uniform(0.0, 0.5)
            gene_mutation_rate = random.uniform(0.0, 0.5)
            if config.rebind_gene_rate:  # fix 1
                toolbox.register("mutate", tools.mutGaussian, mu=0, sigma=config.sigma, indpb=gene_mutation_rate)
        population, log = algorithms.eaSimple(
            population, toolbox, cxpb=crossover_rate, mutpb=mutation_rate, ngen=1, stats=stats, halloffame=hof, verbose=False
        )
        n_evaluations += sum(int(n) for n in log.select("nevals"))
        gen_best.append(min(log.select("min")))
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    best_so_far, plotted = config.penalty, []  # slide lines 107-117: only feasible values are plotted
    for value in gen_best:
        best_so_far = min(best_so_far, value)
        plotted.append(best_so_far if best_so_far < config.penalty else float("nan"))
    best = hof[0]
    run = PopRun(
        tuple(float(w) for w in best), float(best.fitness.values[0]), tuple(gen_best), tuple(plotted),
        float(best.fitness.values[0]) < config.penalty, n_evaluations, elapsed_ms
    )
    run.validate(problem, config)
    return run


class PopGASolver:
    """Solver-protocol adapter: runs the slide GA with a seed drawn from the injected NumPy generator."""

    def __init__(self, config: PopGAConfig | None = None) -> None:
        self._config = config or PopGAConfig()

    @property
    def name(self) -> str:
        return "ga-deap-restart"

    def solve(self, instance: RpopProblem, rng: np.random.Generator | None = None) -> SolveResult[PopRun]:
        rng = rng if rng is not None else np.random.default_rng(0)
        run = run_pop_ga(instance, self._config, int(rng.integers(0, 2**31 - 1)))
        history = tuple((i + 1, v) for i, v in enumerate(run.best_so_far) if not np.isnan(v))
        return SolveResult(self.name, instance.instance.name, run, run.fitness, run.elapsed_ms, history, {"n_evaluations": run.n_evaluations})

