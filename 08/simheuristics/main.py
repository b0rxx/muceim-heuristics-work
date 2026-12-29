"""Experiment runner for Activity 20 (08/simheuristics): reproduction of the stochastic scenario of Castaneda et al.
(2022), PFSP with log-normal processing times, comparing the deterministic BR-ILS with a simheuristic Sim-ILS."""

from __future__ import annotations

import argparse
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from shared.algorithms.pfsp.ils import ils_esp
from shared.algorithms.pfsp.parser import TAILLARD_SETS, load_taillard_set
from shared.algorithms.pfsp.simheuristic import LognormalTimes, SimILS, evaluate
from shared.algorithms.simulation.statistics import anderson_darling
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

# Table 2 of Castaneda et al. (2022): instance, BKS (1), BR-ILS (2), BR-ILS under the stochastic scenario (3),
# Sim BR-ILS (4). Python 3.9, Intel i5 1.60 GHz.
PAPER = (
    ("ta002", 1359, 1359, 1371.38, 1369.77), ("ta010", 1108, 1108, 1133.81, 1129.65),
    ("ta017", 1484, 1484, 1517.35, 1505.46), ("ta018", 1538, 1538, 1576.16, 1575.23),
    ("ta020", 1591, 1591, 1636.77, 1634.26), ("ta031", 2724, 2724, 2746.91, 2742.10),
    ("ta034", 2751, 2751, 2797.29, 2785.58), ("ta035", 2863, 2863, 2888.09, 2876.81),
    ("ta036", 2829, 2829, 2865.12, 2861.57), ("ta039", 2552, 2552, 2589.39, 2586.07),
    ("ta040", 2782, 2782, 2814.79, 2798.58), ("ta041", 2991, 3037, 3103.37, 3098.23),
    ("ta042", 2867, 2923, 2993.04, 2991.07), ("ta046", 3006, 3031, 3100.32, 3098.08),
    ("ta049", 2897, 2924, 2986.59, 2974.89), ("ta053", 3591, 3640, 3714.60, 3709.35),
    ("ta069", 5448, 5448, 5492.12, 5487.66), ("ta073", 5676, 5689, 5774.57, 5768.57),
    ("ta074", 5781, 5832, 5939.19, 5922.87), ("ta076", 5303, 5321, 5402.84, 5394.99),
    ("ta077", 5595, 5621, 5707.56, 5704.90), ("ta081", 6106, 6202, 6297.16, 6262.59),
    ("ta085", 6262, 6314, 6406.03, 6394.65), ("ta093", 10922, 11045, 11115.86, 11102.08),
    ("ta103", 11281, 11411, 11544.97, 11524.49), ("ta105", 11259, 11340, 11392.55, 11383.12),
    ("ta107", 11337, 11360, 11437.28, 11423.71), ("ta108", 11301, 11455, 11494.95, 11489.36),
    ("ta112", 26500, 26702, 26796.92, 26792.43), ("ta118", 26560, 26654, 26752.67, 26745.54),
)
SEEDS = (0, 1, 2)
TIME_FACTOR = 0.01  # t_max = 0.01 s x n x m for both algorithms (same budget)
EVAL_RUNS, EVAL_SEED = 10_000, 777  # independent final evaluation, common random numbers for both algorithms
SURVIVAL_TARGETS = (1356.0, 1371.2, 1386.0)  # ta002 targets of Figure 8 (paper probabilities 0.75, 0.50, 0.25)
WORKERS = 8
RUNS_CSV = EXERCISE_DIR / "results" / "runs.csv"


def locate(name: str) -> tuple[int, int, int]:
    number = int(name[2:]) - 1
    n, m = TAILLARD_SETS[number // 10]
    return n, m, number % 10


def _run_task(task: tuple[str, int]) -> dict[str, object]:
    name, seed = task
    n, m, k = locate(name)
    inst = load_taillard_set(n, m, (k,))[0]
    det = ils_esp(TIME_FACTOR).solve(inst, np.random.default_rng(seed))
    sim = SimILS(search=ils_esp(TIME_FACTOR)).solve(inst, np.random.default_rng(seed))
    times = LognormalTimes()
    e_det = evaluate(inst, np.array(det.solution.permutation), times, EVAL_RUNS, EVAL_SEED)
    e_sim = evaluate(inst, np.array(sim.solution.permutation), times, EVAL_RUNS, EVAL_SEED)
    return {"instance": name, "seed": seed, "bks_current": inst.bks, "det_makespan": det.solution.makespan,
            "det_expected": round(e_det.mean, 3), "det_std": round(e_det.std, 3),
            "sim_makespan": sim.solution.makespan, "sim_expected": round(e_sim.mean, 3), "sim_std": round(e_sim.std, 3),
            "sim_simulated": sim.metadata["simulated"], "det_iterations": det.metadata["iterations"],
            "sim_iterations": sim.metadata["iterations"], "det_perm": " ".join(map(str, det.solution.permutation)),
            "sim_perm": " ".join(map(str, sim.solution.permutation))}


def run_experiments() -> None:
    warm = load_taillard_set(20, 5, (1,))[0]
    SimILS(search=ils_esp(0.001)).solve(warm)  # compile and cache the Numba kernels before forking
    tasks = sorted(((name, s) for name, *_ in PAPER for s in SEEDS), key=lambda t: -np.prod(locate(t[0])[:2]))
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        rows = list(pool.map(_run_task, tasks))
    save_rows_csv(RUNS_CSV, sorted(rows, key=lambda r: (r["instance"], r["seed"])))


def summarize() -> None:
    with RUNS_CSV.open(encoding="utf-8") as fh:
        runs = list(csv.DictReader(fh))
    rows = []
    for name, bks, p_det, p_det_stoch, p_sim in PAPER:
        rs = [r for r in runs if r["instance"] == name]
        f = lambda key, rs=rs: float(np.mean([float(r[key]) for r in rs]))  # noqa: E731
        sim_better = sum(float(r["sim_expected"]) < float(r["det_expected"]) - 1e-9 for r in rs)
        rows.append({"instance": name, "bks_paper": bks, "bks_current": int(rs[0]["bks_current"]),
                     "paper_det": p_det, "ours_det": round(f("det_makespan"), 2),
                     "paper_det_stochastic": p_det_stoch, "ours_det_stochastic": round(f("det_expected"), 2),
                     "paper_sim": p_sim, "ours_sim": round(f("sim_expected"), 2),
                     "paper_improvement_pct": round(100 * (p_det_stoch - p_sim) / p_det_stoch, 3),
                     "ours_improvement_pct": round(100 * (f("det_expected") - f("sim_expected")) / f("det_expected"), 3),
                     "ours_sim_det_makespan": round(f("sim_makespan"), 2), "seeds_sim_better": sim_better})
    avg = {"instance": "Averages"} | {k: round(float(np.mean([float(r[k]) for r in rows])), 3) for k in rows[0] if k != "instance"}
    avg["seeds_sim_better"] = sum(r["seeds_sim_better"] for r in rows)
    save_rows_csv(EXERCISE_DIR / "results" / "table2_reproduction.csv", rows + [avg])

    # Survival analysis of the Sim-ILS solution of ta002 (Section 7 of the paper).
    inst = load_taillard_set(20, 5, (1,))[0]
    best = min((r for r in runs if r["instance"] == "ta002"), key=lambda r: float(r["sim_expected"]))
    ev = evaluate(inst, np.array(best["sim_perm"].split(), dtype=np.int64), LognormalTimes(), 1_000, EVAL_SEED)
    shape, _, scale = stats.lognorm.fit(ev.samples, floc=0)
    fitted = stats.lognorm(shape, scale=scale)
    surv = [{"target": t, "paper_probability": p, "fitted_survival": round(float(fitted.sf(t)), 4),
             "empirical_survival": round(float(np.mean(ev.samples > t)), 4)} for t, p in zip(SURVIVAL_TARGETS, (0.75, 0.5, 0.25), strict=True)]
    surv.append({"target": "lognormal mu_log / sigma_log", "paper_probability": "7.22332 / 0.0162057",
                 "fitted_survival": round(float(np.log(scale)), 5), "empirical_survival": round(float(shape), 7)})
    surv.append({"target": "Anderson-Darling", "paper_probability": 0.626,
                 "fitted_survival": round(anderson_darling(ev.samples, fitted.cdf), 3), "empirical_survival": ""})
    save_rows_csv(EXERCISE_DIR / "results" / "survival_ta002.csv", surv)

    configure_plot_style()
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    grid = np.linspace(ev.samples.min() - 10, ev.samples.max() + 10, 300)
    ecdf_x = np.sort(ev.samples)
    ax.step(ecdf_x, 1 - np.arange(1, ecdf_x.size + 1) / ecdf_x.size, where="post", color=PALETTE[7], label="Empirical (1,000 runs)")
    ax.plot(grid, fitted.sf(grid), color=PALETTE[0], label="Fitted log-normal")
    ax.scatter(SURVIVAL_TARGETS, (0.75, 0.5, 0.25), color=PALETTE[1], zorder=3, label="Paper (Figure 8)")
    ax.set_xlabel("Makespan target t")
    ax.set_ylabel("P(makespan > t)")
    ax.set_title("Survival function of the Sim-ILS solution, ta002")
    ax.legend(fontsize=8)
    save_figure(fig, EXERCISE_DIR / "figures" / "survival_ta002.png")

    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    x = np.arange(len(rows))
    ax.bar(x - 0.2, [r["paper_improvement_pct"] for r in rows], 0.4, color=PALETTE[7], label="Castaneda et al. (2022)")
    ax.bar(x + 0.2, [r["ours_improvement_pct"] for r in rows], 0.4, color=PALETTE[0], label="Ours (mean of 3 seeds)")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_xticks(x, [r["instance"] for r in rows], rotation=90, fontsize=6)
    ax.set_ylabel("Expected-makespan reduction vs. BR-ILS (%)")
    ax.set_title("Benefit of considering uncertainty during the search")
    ax.legend(fontsize=8)
    save_figure(fig, EXERCISE_DIR / "figures" / "improvement.png")

    for r in rows + [avg]:
        print(" ".join(str(v) for v in r.values()))
    for r in surv:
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
