"""One-factor-at-a-time fine tuning of the DEAP One-Max GA (mirrors slides 30-34) and the combined tuned configuration."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from onemax_deap import OneMaxConfig, OneMaxRun, run_deap_ga

# One entry per parameter swept in the slides: (config field, candidate values).
SWEEPS: dict[str, tuple[str, Sequence[object]]] = {
    "pop_size": ("pop_size", (25, 50, 100, 200, 400)),
    "crossover_rate": ("crossover_rate", (0.0, 0.3, 0.6, 0.9, 1.0)),
    "indpb": ("indpb", (0.005, 0.01, 0.02, 0.05, 0.1, 0.2)),
    "mutation_rate": ("mutation_rate", (0.05, 0.1, 0.3, 0.6, 1.0)),
    "tourn_size": ("tourn_size", (2, 3, 5, 10, 20, 50, 100)),
    "selection": ("selection", ("tournament", "roulette")),
}


@dataclass(frozen=True)
class CellSummary:
    """Aggregated metrics of one configuration over several seeds."""

    success_rate: float
    mean_best: float
    mean_gens: float | None
    mean_evals: float | None
    mean_ms: float

    @property
    def rank_key(self) -> tuple[float, float, float]:
        """Ordering key: higher success first, then fewer evaluations to the optimum, then higher mean best fitness."""
        return (-self.success_rate, self.mean_evals if self.mean_evals is not None else float("inf"), -self.mean_best)


def summarize_runs(runs: Sequence[OneMaxRun]) -> CellSummary:
    """Aggregate best fitness, success rate, generations/evaluations to optimum and runtime."""
    gens = [r.generations_to_optimum for r in runs if r.generations_to_optimum is not None]
    evals = [r.evaluations_to_optimum for r in runs if r.evaluations_to_optimum is not None]
    return CellSummary(
        success_rate=len(gens) / len(runs),
        mean_best=float(np.mean([r.best_fitness for r in runs])),
        mean_gens=float(np.mean(gens)) if gens else None,
        mean_evals=float(np.mean(evals)) if evals else None,
        mean_ms=float(np.mean([r.elapsed_ms for r in runs])),
    )


def evaluate_config(config: OneMaxConfig, seeds: Sequence[int]) -> CellSummary:
    """Run the DEAP GA once per seed and summarize."""
    return summarize_runs([run_deap_ga(config, s) for s in seeds])


def sweep_parameter(base: OneMaxConfig, name: str, seeds: Sequence[int]) -> list[tuple[object, CellSummary]]:
    """Vary one parameter keeping the rest at the baseline (slides 30-34)."""
    field_name, values = SWEEPS[name]
    return [(v, evaluate_config(base.with_(**{field_name: v}), seeds)) for v in values]


def combine_best(base: OneMaxConfig, sweeps: dict[str, list[tuple[object, CellSummary]]]) -> OneMaxConfig:
    """Build the tuned configuration taking, for each parameter, the value with the best rank_key."""
    changes = {
        SWEEPS[name][0]: min(cells, key=lambda cell: cell[1].rank_key)[0]
        for name, cells in sweeps.items()
    }
    return base.with_(**changes)


def refine(
    start: OneMaxConfig, seeds: Sequence[int], order: Sequence[str] = tuple(SWEEPS)
) -> tuple[OneMaxConfig, dict[str, list[tuple[object, CellSummary]]]]:
    """One pass of coordinate descent: re-sweep every parameter around the combined configuration, keeping the best value."""
    current = start
    sweeps: dict[str, list[tuple[object, CellSummary]]] = {}
    for name in order:
        cells = sweep_parameter(current, name, seeds)
        sweeps[name] = cells
        current = current.with_(**{SWEEPS[name][0]: min(cells, key=lambda cell: cell[1].rank_key)[0]})
    return current, sweeps
