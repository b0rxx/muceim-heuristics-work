"""Experiment runner for Activity 21 (09/learnheuristics): reproduction of the sim-learnheuristic of Tobar-Fernandez
et al. (2026) for the TOP with stochastic, context-aware travel times (metaheuristic vs simheuristic vs SLH)."""

from __future__ import annotations

import argparse
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np

from shared.algorithms.stochastic_top.context import CONTEXTS, ContextLearner, multiplier
from shared.algorithms.stochastic_top.grasp import ContextGRASP, stochastic_reward
from shared.algorithms.top.parser import load_top_instance
from shared.core.io import TOP_DATA_DIR, save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.data.fetchers import ChaoTOPFetcher

# Table 3 of Tobar-Fernandez et al. (2026): average StoDyn(1000) score over the contexts (MH, SH, SLH).
PAPER = {
    "p2.3.g": (115.34, 137.71, 165.61), "p2.3.k": (146.76, 179.94, 237.98), "p1.3.k": (104.00, 101.50, 134.66),
    "p1.4.b": (0.00, 0.00, 1.55), "p3.2.i": (357.87, 382.76, 403.80), "p3.2.j": (393.39, 393.86, 427.88),
    "p6.4.a": (0.00, 0.00, 0.00), "p6.4.n": (460.76, 540.72, 593.06), "p4.3.r": (394.31, 655.97, 683.60),
    "p4.3.i": (306.14, 411.74, 447.70), "p7.2.j": (305.90, 379.94, 414.60), "p7.3.j": (287.94, 349.00, 390.48),
}
APPROACHES = {"MH": ContextGRASP("MH", simulate=False), "SH": ContextGRASP("SH", simulate=True),
              "SLH": ContextGRASP("SLH", simulate=True)}
SEEDS = (0, 1, 2)
EVAL_RUNS, EVAL_SEED = 1_000, 4242  # StoDyn(1000): independent validation scenarios of the true context
WORKERS = 8
RUNS_CSV = EXERCISE_DIR / "results" / "runs.csv"


@cache
def learner() -> ContextLearner:
    return ContextLearner(seed=0)


def _run_task(task: tuple[str, str, int]) -> list[dict[str, object]]:
    name, ctx_name, seed = task
    inst = load_top_instance(TOP_DATA_DIR / f"{name}.txt")
    base = inst.dist_matrix
    ctx = CONTEXTS[ctx_name]
    true_t = base * multiplier(ctx)
    ml = learner()
    planning = {"MH": base * ml.historical_mean, "SH": base * ml.historical_mean, "SLH": base * ml.predict(ctx)}
    rows = []
    for k, (label, solver) in enumerate(APPROACHES.items()):
        routes, meta = solver.solve(inst, planning[label], np.random.default_rng(1000 * seed + k))
        score = stochastic_reward(inst, true_t, routes, EVAL_RUNS, EVAL_SEED)
        rows.append({"instance": name, "context": ctx_name, "seed": seed, "approach": label,
                     "planned_value": round(meta["planned_value"], 3), "stodyn_1000": round(float(score.mean()), 3),
                     "stodyn_std": round(float(score.std()), 3), "time_s": round(meta["time_s"], 3),
                     "true_multiplier": round(multiplier(ctx), 4), "predicted_multiplier": round(ml.predict(ctx), 4),
                     "historical_multiplier": round(ml.historical_mean, 4),
                     "visited": sum(len(r) for r in routes)})
    return rows


def summarize() -> None:
    with RUNS_CSV.open(encoding="utf-8") as fh:
        runs = list(csv.DictReader(fh))
    rows = []
    for name, paper in PAPER.items():
        row: dict[str, object] = {"instance": name}
        for k, label in enumerate(APPROACHES):
            vals = [float(r["stodyn_1000"]) for r in runs if r["instance"] == name and r["approach"] == label]
            row[f"ours_{label}"] = round(float(np.mean(vals)), 2)
            row[f"paper_{label}"] = paper[k]
        rows.append(row)
    avg = {"instance": "Averages"} | {k: round(float(np.mean([float(r[k]) for r in rows])), 2) for k in rows[0] if k != "instance"}
    save_rows_csv(EXERCISE_DIR / "results" / "table3_reproduction.csv", rows + [avg])
    by_ctx = []
    for ctx in CONTEXTS:
        r = {"context": ctx, "true_multiplier": round(multiplier(CONTEXTS[ctx]), 4), "predicted_multiplier": round(learner().predict(CONTEXTS[ctx]), 4)}
        for label in APPROACHES:
            r[label] = round(float(np.mean([float(x["stodyn_1000"]) for x in runs if x["context"] == ctx and x["approach"] == label])), 2)
        by_ctx.append(r)
    save_rows_csv(EXERCISE_DIR / "results" / "by_context.csv", by_ctx)

    configure_plot_style()
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    x = np.arange(len(CONTEXTS))
    for k, label in enumerate(APPROACHES):
        ax.bar(x + (k - 1) * 0.27, [r[label] for r in by_ctx], 0.27, color=PALETTE[k], label=label)
    ax.set_xticks(x, [f"{r['context']}\n(x{r['true_multiplier']:.2f})" for r in by_ctx])
    ax.set_ylabel("Mean StoDyn(1000) reward (12 instances)")
    ax.set_title("Reward by operating context")
    ax.legend(fontsize=8)
    save_figure(fig, EXERCISE_DIR / "figures" / "by_context.png")
    for r in rows + [avg] + by_ctx:
        print(r)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    if not args.summarize_only:
        ChaoTOPFetcher().fetch(list(PAPER))
        tasks = [(n, c, s) for n in PAPER for c in CONTEXTS for s in SEEDS]
        with ProcessPoolExecutor(max_workers=WORKERS) as pool:
            rows = [r for chunk in pool.map(_run_task, tasks) for r in chunk]
        save_rows_csv(RUNS_CSV, rows)
    summarize()


if __name__ == "__main__":
    main()
