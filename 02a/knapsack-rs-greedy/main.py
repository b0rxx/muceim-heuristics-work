"""Experiment runner for Activity 4 (02a/knapsack-rs-greedy): random search and greedy on Pisinger's knapsack instances."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np

from shared.algorithms.knapsack.greedy import (
    BestOfGreedyAndSingleItemSolver,
    GreedySolver,
    LightestOrdering,
    RatioOrdering,
    ValueOrdering,
)
from shared.algorithms.knapsack.models import KnapsackInstance
from shared.algorithms.knapsack.parser import load_standard_knapsack_suite
from shared.algorithms.knapsack.plotting import plot_convergence, plot_gap_bars
from shared.algorithms.knapsack.random_search import (
    DropWorstRatioRepair,
    RandomSearchSolver,
    history_value_at,
)
from shared.core.io import save_rows_csv

SEEDS = tuple(range(30))
BUDGETS = (100, 1_000, 10_000)
GREEDY_REPETITIONS = 30  # deterministic heuristics: only the timing is averaged
GREEDY_SOLVERS = (
    GreedySolver(RatioOrdering()),
    GreedySolver(ValueOrdering()),
    GreedySolver(LightestOrdering()),
    BestOfGreedyAndSingleItemSolver(GreedySolver(RatioOrdering())),
)
RANDOM_SOLVERS = tuple(RandomSearchSolver(n) for n in BUDGETS) + (
    RandomSearchSolver(BUDGETS[-1], DropWorstRatioRepair()),
)
RS_LABELS = {s.name: f"random-search-{s.n_samples}" for s in RANDOM_SOLVERS[:-1]} | {
    RANDOM_SOLVERS[-1].name: f"random-search-{BUDGETS[-1]}-worst-ratio"
}
FIGURE_ALGORITHMS = ("greedy-ratio", "greedy-ratio+best-item", "random-search-100", "random-search-1000", "random-search-10000")
CONVERGENCE_GRID = np.unique(np.round(np.logspace(0, np.log10(BUDGETS[-1]), 80)).astype(int))


def summarize(inst: KnapsackInstance, label: str, values: list[float], times: list[float]) -> dict[str, object]:
    best, mean = max(values), float(np.mean(values))
    return {
        "instance": inst.name,
        "n": inst.n_items,
        "capacity": f"{inst.capacity:g}",
        "optimum": f"{inst.optimum:g}",
        "search_space": 2**inst.n_items,
        "algorithm": label,
        "best": round(best, 4),
        "mean": round(mean, 4),
        "gap_pct": round(inst.gap_pct(best), 4),
        "mean_gap_pct": round(inst.gap_pct(mean), 4),
        "hit_rate": round(sum(inst.reaches_optimum(v) for v in values) / len(values), 4),
        "time_ms": round(float(np.mean(times)), 4),
    }


def main() -> None:
    suite = load_standard_knapsack_suite()
    rows: list[dict[str, object]] = []
    histories: dict[str, dict[str, list[np.ndarray]]] = {}

    for inst in suite:
        for solver in GREEDY_SOLVERS:
            runs = [solver.solve(inst) for _ in range(GREEDY_REPETITIONS)]
            runs[0].solution.validate(inst)
            rows.append(summarize(inst, solver.name, [runs[0].objective], [r.elapsed_ms for r in runs]))
        for solver in RANDOM_SOLVERS:
            runs = []
            for seed in SEEDS:
                run = solver.solve(inst, np.random.default_rng(seed))
                run.solution.validate(inst)
                runs.append(run)
            label = RS_LABELS[solver.name]
            rows.append(summarize(inst, label, [r.objective for r in runs], [r.elapsed_ms for r in runs]))
            if solver.n_samples == BUDGETS[-1]:
                histories.setdefault(inst.name, {})[label] = [history_value_at(r.history, CONVERGENCE_GRID) for r in runs]

    save_rows_csv(EXERCISE_DIR / "results" / "knapsack_results.csv", rows)

    # Hardest instance: largest mean gap of random search with the largest budget.
    rs_label = RS_LABELS[RANDOM_SOLVERS[-2].name]
    hardest = max(suite, key=lambda i: next(r["mean_gap_pct"] for r in rows if r["instance"] == i.name and r["algorithm"] == rs_label))
    conv_rows: list[dict[str, object]] = []
    curves = {}
    for label, curve_list in histories[hardest.name].items():
        stack = np.vstack(curve_list)
        mean, low, high = stack.mean(axis=0), stack.min(axis=0), stack.max(axis=0)
        curves[label] = (mean, low, high)
        conv_rows += [
            {"instance": hardest.name, "algorithm": label, "samples": int(s), "mean_best": round(float(m), 4),
             "min_best": round(float(lo), 4), "max_best": round(float(hi), 4)}
            for s, m, lo, hi in zip(CONVERGENCE_GRID, mean, low, high, strict=True)
        ]
    save_rows_csv(EXERCISE_DIR / "results" / "rs_convergence.csv", conv_rows)

    greedy_value = next(r["best"] for r in rows if r["instance"] == hardest.name and r["algorithm"] == "greedy-ratio")
    short = [i.name.split("_")[0] for i in suite]
    plot_gap_bars(
        short,
        {a: [float(r["mean_gap_pct"]) for r in rows if r["algorithm"] == a] for a in FIGURE_ALGORITHMS},
        EXERCISE_DIR / "figures" / "gap_per_instance.png",
        title="Gap to optimum per instance",
    )
    plot_convergence(
        CONVERGENCE_GRID,
        curves,
        hardest.optimum,
        EXERCISE_DIR / "figures" / "rs_convergence.png",
        title=f"Random search on {hardest.name.split('_')[0]} (n={hardest.n_items}, 30 seeds)",
        reference_lines={"Greedy (ratio)": float(greedy_value)},
    )

    print(f"{'Instance':<8} {'n':>3} {'Optimum':>9} {'Algorithm':<30} {'Best':>9} {'Mean':>9} {'Gap%':>7} {'MeanGap%':>8} {'Hit':>5} {'ms':>8}")
    print("-" * 104)
    for r in rows:
        print(
            f"{str(r['instance']).split('_')[0]:<8} {r['n']:>3} {r['optimum']:>9} {r['algorithm']:<30} {r['best']:>9.2f} {r['mean']:>9.2f} "
            f"{r['gap_pct']:>7.3f} {r['mean_gap_pct']:>8.3f} {r['hit_rate']:>5.2f} {r['time_ms']:>8.3f}"
        )
    print(f"\nHardest instance for random search (largest mean gap at {BUDGETS[-1]} samples): {hardest.name}")


if __name__ == "__main__":
    main()
