"""Experiment runner for Activity 14 (05/pfsp-neh): reproduction of the ILS-ESP of Juan et al. (2014) on Taillard's PFSP."""

from __future__ import annotations

import argparse
import csv
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np

from shared.algorithms.pfsp.ils import best_at, ils_esp, ils_esp_neh, iterated_greedy
from shared.algorithms.pfsp.neh import NEHSolver
from shared.algorithms.pfsp.parser import load_taillard_set
from shared.algorithms.pfsp.plotting import plot_agents_curve, plot_gap_by_set
from shared.core.io import save_rows_csv

SETS: tuple[tuple[int, int], ...] = ((20, 5), (20, 10), (20, 20), (50, 5), (50, 10), (50, 20), (100, 5), (100, 10), (100, 20))
AGENTS_SET = (50, 20)  # the hard set of Section 6.1 of the paper
REPLICAS = 10  # BEST10 / AVG10 of Section 5
AGENT_REPLICAS = 30  # BEST(n), n = 1..30, on the 50x20 set
TIME_FACTOR = 0.01  # t_max = 0.01 s x n x m, as in the paper
CHECKPOINTS = (0.1, 0.25, 0.5, 1.0)  # fractions of t_max at which the best-so-far value is stored
WORKERS = 8  # one process per physical core, so each run owns a core during its time limit
SOLVERS = {s.name: s for s in (ils_esp(TIME_FACTOR), iterated_greedy(time_factor=TIME_FACTOR),
                               iterated_greedy(randomized=True, time_factor=TIME_FACTOR), ils_esp_neh(TIME_FACTOR))}
FULL_BENCHMARK = ("ILS-ESP", "IG-D4T04", "RandIG-D4T04")  # all nine sets
ABLATION_ONLY = ("ILS-ESP(NEH)",)  # deterministic NEH start, run on the 50x20 set only
# Gaps (%) to the BKS reported in Tables 1 (BEST10) and 2 (AVG10) of Juan et al. (2014), Java, 2.0 GHz Xeon.
PAPER_BEST10 = {
    "ILS-ESP": (0.00, 0.00, 0.00, 0.00, 0.47, 0.71, 0.00, 0.10, 1.13),
    "IG-D4T04": (0.04, 0.00, 0.01, 0.00, 0.48, 0.66, 0.01, 0.07, 1.04),
    "RandIG-D4T04": (0.00, 0.00, 0.00, 0.00, 0.38, 0.62, 0.00, 0.10, 0.94),
}
PAPER_AVG10 = {
    "ILS-ESP": (0.05, 0.06, 0.06, 0.01, 0.78, 1.08, 0.02, 0.32, 1.55),
    "IG-D4T04": (0.04, 0.05, 0.05, 0.01, 0.69, 1.04, 0.01, 0.27, 1.47),
    "RandIG-D4T04": (0.04, 0.05, 0.04, 0.00, 0.71, 1.02, 0.02, 0.28, 1.46),
}
RUNS_CSV = EXERCISE_DIR / "results" / "runs.csv"


def _run_task(task: tuple[str, int, int, int, int]) -> dict[str, object]:
    solver_name, n, m, index, seed = task
    inst = load_taillard_set(n, m, (index,))[0]
    result = SOLVERS[solver_name].solve(inst, np.random.default_rng(seed))
    t_max_ms = 1000.0 * SOLVERS[solver_name].time_limit_s(inst)
    row: dict[str, object] = {
        "algorithm": solver_name, "set": inst.size_label, "instance": inst.name, "seed": seed, "bks": inst.bks,
        "initial": result.metadata["initial"], "makespan": int(result.objective),
        "gap_pct": round(float(inst.gap_pct(result.objective)), 4), "iterations": result.metadata["iterations"],
        "time_ms": round(result.elapsed_ms, 1),
    }
    for frac in CHECKPOINTS:
        row[f"best_at_{frac:g}"] = int(best_at(result.history, frac * t_max_ms))
    return row


def build_tasks() -> list[tuple[str, int, int, int, int]]:
    tasks = []
    for n, m in SETS:
        replicas = AGENT_REPLICAS if (n, m) == AGENTS_SET else REPLICAS
        names = FULL_BENCHMARK + (ABLATION_ONLY if (n, m) == AGENTS_SET else ())
        tasks += [(name, n, m, k, seed) for name in names for k in range(10) for seed in range(replicas)]
    return sorted(tasks, key=lambda t: -t[1] * t[2])  # longest first, for a balanced pool


def run_experiments() -> None:
    warm = load_taillard_set(20, 5, (0,))[0]
    for solver in SOLVERS.values():  # compile (and cache) the Numba kernels once before forking workers
        solver.solve(warm, np.random.default_rng(0))
    tasks = build_tasks()
    print(f"Running {len(tasks)} runs on {WORKERS} workers ...")
    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        rows = list(pool.map(_run_task, tasks, chunksize=1))
    print(f"Done in {(time.perf_counter() - start) / 60:.1f} min")
    save_rows_csv(RUNS_CSV, sorted(rows, key=lambda r: (r["algorithm"], r["instance"], r["seed"])))


def neh_speed_rows() -> list[dict[str, object]]:
    """Optional Activity 2: NEH time with the interpreted kernels versus the Numba-compiled ones."""
    fast, slow = NEHSolver(), NEHSolver(use_numba=False)
    rows = []
    for n, m in SETS:
        inst = load_taillard_set(n, m, (0,))[0]
        fast.solve(inst)
        t_fast = float(np.median([fast.solve(inst).elapsed_ms for _ in range(20)]))
        t_slow = float(np.median([slow.solve(inst).elapsed_ms for _ in range(3)]))
        rows.append({"instance": inst.name, "set": inst.size_label, "neh_makespan": int(fast.solve(inst).objective),
                     "neh_gap_pct": round(float(inst.gap_pct(fast.solve(inst).objective)), 3),
                     "python_ms": round(t_slow, 3), "numba_ms": round(t_fast, 4), "speedup": round(t_slow / t_fast, 1)})
    return rows


def summarize() -> None:
    with RUNS_CSV.open(encoding="utf-8") as fh:
        runs = list(csv.DictReader(fh))
    for r in runs:
        r["makespan"], r["bks"], r["seed"] = int(r["makespan"]), int(r["bks"]), int(r["seed"])

    def gap(value: float, bks: int) -> float:
        return 100.0 * (value - bks) / bks

    neh = NEHSolver()
    set_rows, labels = [], [f"{n}x{m}" for n, m in SETS]
    for (n, m), label in zip(SETS, labels, strict=True):
        insts = load_taillard_set(n, m)
        neh_gap = float(np.mean([gap(neh.solve(i).objective, i.bks) for i in insts]))
        row: dict[str, object] = {"set": label, "time_limit_s": round(TIME_FACTOR * n * m, 2), "neh_gap_pct": round(neh_gap, 3)}
        for k, name in enumerate(FULL_BENCHMARK):
            best10, avg10 = [], []
            for inst in insts:
                values = [r["makespan"] for r in runs if r["algorithm"] == name and r["instance"] == inst.name and r["seed"] < REPLICAS]
                best10.append(gap(min(values), inst.bks))
                avg10.append(gap(float(np.mean(values)), inst.bks))
            row[f"{name}_best10_pct"] = round(float(np.mean(best10)), 3)
            row[f"{name}_avg10_pct"] = round(float(np.mean(avg10)), 3)
            row[f"{name}_paper_best10_pct"] = PAPER_BEST10[name][SETS.index((n, m))]
            row[f"{name}_paper_avg10_pct"] = PAPER_AVG10[name][SETS.index((n, m))]
            if k == 0:
                row["ILS-ESP_mean_iterations"] = round(float(np.mean(
                    [int(r["iterations"]) for r in runs if r["algorithm"] == name and r["set"] == label])), 1)
        set_rows.append(row)
    avg_row: dict[str, object] = {"set": "Averages", "time_limit_s": "", "neh_gap_pct": round(float(np.mean([r["neh_gap_pct"] for r in set_rows])), 3)}
    for key in set_rows[0]:
        if key not in avg_row:
            avg_row[key] = round(float(np.mean([float(r[key]) for r in set_rows])), 3)
    save_rows_csv(EXERCISE_DIR / "results" / "taillard_sets.csv", set_rows + [avg_row])

    agents_label = f"{AGENTS_SET[0]}x{AGENTS_SET[1]}"
    agent_insts = sorted({r["instance"] for r in runs if r["set"] == agents_label})
    agent_rows, curves = [], {}
    for name in FULL_BENCHMARK + ABLATION_ONLY:
        curve = []
        for agents in range(1, AGENT_REPLICAS + 1):
            gaps = []
            for inst in agent_insts:
                values = [r for r in runs if r["algorithm"] == name and r["instance"] == inst and r["seed"] < agents]
                gaps.append(gap(min(v["makespan"] for v in values), values[0]["bks"]))
            curve.append(float(np.mean(gaps)))
            agent_rows.append({"algorithm": name, "agents": agents, "best_gap_pct": round(curve[-1], 4)})
        curves[name] = curve
        for frac in CHECKPOINTS:
            sub = [r for r in runs if r["algorithm"] == name and r["set"] == agents_label]
            agent_rows.append({"algorithm": name, "agents": f"avg@{frac:g}tmax",
                               "best_gap_pct": round(float(np.mean([gap(int(r[f"best_at_{frac:g}"]), r["bks"]) for r in sub])), 4)})
    save_rows_csv(EXERCISE_DIR / "results" / "agents_50x20.csv", agent_rows)

    speed = neh_speed_rows()
    save_rows_csv(EXERCISE_DIR / "results" / "neh_speed.csv", speed)

    plot_gap_by_set(labels, {"NEH": [r["neh_gap_pct"] for r in set_rows]} | {
        f"{name} (AVG10)": [r[f"{name}_avg10_pct"] for r in set_rows] for name in FULL_BENCHMARK},
        EXERCISE_DIR / "figures" / "gap_by_set.png", title="Gap to BKS per Taillard set (10 instances each)")
    plot_agents_curve(range(1, AGENT_REPLICAS + 1), curves, EXERCISE_DIR / "figures" / "agents_50x20.png",
                      title=f"Best of n parallel agents, Taillard {agents_label}")

    print(f"{'Set':<8} {'tmax':>6} {'NEH%':>6} " + " ".join(f"{n[:12] + ' B/A':>18}" for n in FULL_BENCHMARK))
    for r in set_rows + [avg_row]:
        cells = " ".join(f"{r[f'{n}_best10_pct']:>8.2f}/{r[f'{n}_avg10_pct']:<8.2f}" for n in FULL_BENCHMARK)
        print(f"{r['set']:<8} {r['time_limit_s']!s:>6} {r['neh_gap_pct']:>6.2f} {cells}")
    print("\nBEST(n) on 50x20:", {k: (round(v[0], 3), round(v[9], 3), round(v[-1], 3)) for k, v in curves.items()})
    print("\nNEH speed (Python vs Numba):")
    for r in speed:
        print(f"  {r['instance']} {r['set']:<7} python {r['python_ms']:>9.2f} ms  numba {r['numba_ms']:>8.4f} ms  x{r['speedup']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summarize-only", action="store_true", help="re-use results/runs.csv")
    args = parser.parse_args()
    if not args.summarize_only:
        run_experiments()
    summarize()


if __name__ == "__main__":
    main()
