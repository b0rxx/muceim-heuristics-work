"""Experiment runner for Activity 22a (10/deh): reproduction of the self-learning BR-DEH of Martin et al. (2024)
for the RCPSP on the PSPLIB sets j30, j60 and j120."""

from __future__ import annotations

import argparse
import csv
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np

from shared.algorithms.rcpsp.deh import SelfLearningBRDEH
from shared.algorithms.rcpsp.parser import load_psplib_set
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

SETS = ("j30", "j60", "j120")
ITERATIONS = 5_000
CHECKPOINTS = (1_000, 5_000)
SEEDS = tuple(range(8))  # the paper uses 32 seeds; 8 keep the full run under 20 minutes on 8 cores
ABLATION_SET = "j60"
VARIANTS = {
    "SL-BR-DEH": SelfLearningBRDEH(ITERATIONS, CHECKPOINTS),
    "BR-DEH fixed beta=0.3": SelfLearningBRDEH(ITERATIONS, CHECKPOINTS, adaptive=False, fixed_beta=0.3, label="fixed-beta"),
    "SL-BR-DEH without FBI": SelfLearningBRDEH(ITERATIONS, CHECKPOINTS, fbi=False, label="no-FBI"),
}
# Tables 2 (BEST gap, %) and 3 (AVG gap, %) of Martin et al. (2024), 32 seeds, Julia, Intel Xeon E5-2630 v4.
# j30: deviation from the optimum; j60, j120: deviation from the critical-path lower bound.
PAPER_BEST = {"j30": {1000: 0.02, 5000: 0.01, 50000: 0.00}, "j60": {1000: 11.10, 5000: 10.91, 50000: 10.70},
              "j120": {1000: 33.34, 5000: 32.55, 50000: 32.22}}
PAPER_AVG = {"j30": {1000: 0.13, 5000: 0.04, 50000: 0.02}, "j60": {1000: 11.63, 5000: 11.23, 50000: 11.08},
             "j120": {1000: 34.58, 5000: 33.65, 50000: 33.28}}
PAPER_CPU_BEST = {"j30": {1000: 0.03, 5000: 0.15}, "j60": {1000: 0.07, 5000: 0.34}, "j120": {1000: 0.32, 5000: 1.27}}
WORKERS = 8
RUNS_CSV = EXERCISE_DIR / "results" / "runs.csv"


@cache
def _instances(set_name: str) -> list:
    return load_psplib_set(set_name)


def _run_task(task: tuple[str, str, int]) -> list[dict[str, object]]:
    variant, set_name, index = task
    inst = _instances(set_name)[index]
    rows = []
    for seed in SEEDS:
        t0 = time.perf_counter()
        res = VARIANTS[variant].solve(inst, np.random.default_rng(1000 * index + seed))
        ref = inst.optimum if inst.optimum is not None else inst.critical_path_length
        row = {"variant": variant, "set": set_name, "instance": inst.name, "seed": seed, "reference": ref,
               "reference_type": "optimum" if inst.optimum is not None else "cpm_lb", "makespan": int(res.objective),
               "time_s": round(time.perf_counter() - t0, 4), "time_to_best_s": round(res.metadata["time_to_best_s"], 4),
               "final_beta": round(res.metadata["beta"], 4), "best_policy": res.metadata["policy"]}
        for c in CHECKPOINTS:
            row[f"best_at_{c}"] = int(res.metadata["checkpoints"].get(c, res.objective))
        rows.append(row)
    return rows


def run_experiments() -> None:
    warm = load_psplib_set("j30")[0]
    for v in VARIANTS.values():
        v.solve(warm)  # compile the Numba kernels once before forking
    tasks = [("SL-BR-DEH", s, i) for s in SETS for i in range(len(_instances(s)))]
    tasks += [(v, ABLATION_SET, i) for v in VARIANTS if v != "SL-BR-DEH" for i in range(480)]
    tasks.sort(key=lambda t: (-int(t[1][1:]), t[2]))
    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        rows = [r for chunk in pool.map(_run_task, tasks, chunksize=4) for r in chunk]
    print(f"{len(rows)} runs in {(time.perf_counter() - start) / 60:.1f} min")
    save_rows_csv(RUNS_CSV, rows)


def summarize() -> None:
    with RUNS_CSV.open(encoding="utf-8") as fh:
        runs = list(csv.DictReader(fh))
    for r in runs:
        r["reference"] = int(r["reference"])

    def gap(v: float, ref: int) -> float:
        return 100.0 * (v - ref) / ref

    rows = []
    for variant in VARIANTS:
        for set_name in SETS:
            sub = [r for r in runs if r["variant"] == variant and r["set"] == set_name]
            if not sub:
                continue
            insts = sorted({r["instance"] for r in sub})
            for c in CHECKPOINTS:
                best, avg, std, hits = [], [], [], 0
                for inst in insts:
                    vals = [int(r[f"best_at_{c}"]) for r in sub if r["instance"] == inst]
                    ref = next(r["reference"] for r in sub if r["instance"] == inst)
                    best.append(gap(min(vals), ref))
                    g = [gap(v, ref) for v in vals]
                    avg.append(float(np.mean(g)))
                    std.append(float(np.std(g)))
                    hits += min(vals) == ref
                rows.append({"variant": variant, "set": set_name, "iterations": c, "instances": len(insts),
                             "seeds": len({r["seed"] for r in sub}), "best_gap_pct": round(float(np.mean(best)), 3),
                             "avg_gap_pct": round(float(np.mean(avg)), 3), "within_instance_std_pct": round(float(np.mean(std)), 3),
                             "reference_reached": hits,
                             "paper_best_gap_pct": PAPER_BEST[set_name][c] if variant == "SL-BR-DEH" else "",
                             "paper_avg_gap_pct": PAPER_AVG[set_name][c] if variant == "SL-BR-DEH" else "",
                             "mean_time_s": round(float(np.mean([float(r["time_s"]) for r in sub])), 3),
                             "mean_time_to_best_s": round(float(np.mean([float(r["time_to_best_s"]) for r in sub])), 3),
                             "paper_cpu_best_s": PAPER_CPU_BEST[set_name][c] if variant == "SL-BR-DEH" else ""})
    save_rows_csv(EXERCISE_DIR / "results" / "summary.csv", rows)

    main_rows = [r for r in runs if r["variant"] == "SL-BR-DEH"]
    policies = {}
    for r in main_rows:
        policies[(r["set"], r["best_policy"])] = policies.get((r["set"], r["best_policy"]), 0) + 1
    save_rows_csv(EXERCISE_DIR / "results" / "policies.csv",
                  [{"set": s, "policy": p, "runs": n} for (s, p), n in sorted(policies.items())])

    configure_plot_style()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.2))
    for ax, set_name in zip(axes, ("j60", "j120"), strict=True):
        gaps = [gap(min(int(r["best_at_5000"]) for r in main_rows if r["instance"] == inst), next(r["reference"] for r in main_rows if r["instance"] == inst))
                for inst in sorted({r["instance"] for r in main_rows if r["set"] == set_name})]
        ax.hist(gaps, bins=30, color=PALETTE[0], alpha=0.8)
        ax.axvline(np.mean(gaps), color=PALETTE[1], linestyle="--", label=f"mean {np.mean(gaps):.2f}%")
        ax.axvline(PAPER_BEST[set_name][5000], color="black", linestyle=":", label=f"paper {PAPER_BEST[set_name][5000]:.2f}%")
        ax.set_title(f"{set_name}: best of {len(SEEDS)} seeds")
        ax.set_xlabel("Gap to the critical-path lower bound (%)")
        ax.legend(fontsize=8)
    axes[0].set_ylabel("Instances")
    save_figure(fig, EXERCISE_DIR / "figures" / "gap_distribution.png")

    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    betas = [float(r["final_beta"]) for r in main_rows if r["set"] == "j120"]
    ax.hist(betas, bins=25, color=PALETTE[2], alpha=0.8)
    ax.set_xlabel("Final self-learned beta (j120 runs)")
    ax.set_ylabel("Runs")
    ax.set_title("Self-adaptive biased-randomization parameter")
    save_figure(fig, EXERCISE_DIR / "figures" / "beta_distribution.png")

    for r in rows:
        print(r)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    if not args.summarize_only:
        run_experiments()
    summarize()


if __name__ == "__main__":
    main()
