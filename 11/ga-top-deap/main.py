"""Experiment runner for Activity 28 Extension (11/ga-top-deap): DEAP GA for TOP.

Compares:
- Deterministic PJS (alpha=0.7)
- Pure DEAP GA-TOP (baseline)
- LS-Polished DEAP GA-TOP (TOPLocalSearch from slides 06e)
- BR-PJS Seeded + LS DEAP GA-TOP (our proposed enhancement combining slides 04, 03a, 06e, 13)
"""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR) not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR))

import matplotlib.pyplot as plt
import numpy as np
from src.top_deap import DEAPTOPConfig, DEAPTOPSolver

from shared.algorithms.top.parser import TOP_BKS, load_standard_top_suite
from shared.algorithms.top.pjs import ParallelJuanSavingsSolver
from shared.algorithms.top.plotting import plot_top_solution
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.randomization import DeterministicSampler


def plot_ga_top_convergence(base_res, tuned_res, seeded_res, bks: float | None, output_path: Path) -> Path:
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    series = [
        ("Base DEAP-TOP", base_res),
        ("Tuned DEAP-TOP", tuned_res),
        ("BR-PJS Seeded DEAP-TOP", seeded_res),
    ]
    for idx, (label, res) in enumerate(series):
        c = PALETTE[idx]
        ax.plot([p[0] for p in res.history], [p[1] for p in res.history], color=c, linewidth=2.0, label=f"{label} (max)")
        avg_h = res.metadata["avg_history"]
        ax.plot([p[0] for p in avg_h], [p[1] for p in avg_h], color=c, linestyle="--", alpha=0.55, linewidth=1.0, label=f"{label} (avg)")
    if bks is not None:
        ax.axhline(bks, color="#333333", linestyle=":", linewidth=1.3, label=f"Published BKS ({bks:.0f})")
    ax.set_title("DEAP GA-TOP Convergence on p3.2.l: Base vs. Tuned vs. BR-PJS Seeded")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Fitness (Collected Reward)")
    ax.legend(ncol=2, fontsize=7.5)
    return save_figure(fig, output_path)


def plot_ga_top_comparison(bench_rows: list[dict[str, object]], output_path: Path) -> Path:
    configure_plot_style()
    names = [str(r["instance"]) for r in bench_rows]
    pjs_r = [float(r["pjs_reward"]) for r in bench_rows]
    ga_r = [float(r["ga_deap_reward"]) for r in bench_rows]
    mem_r = [float(r["memetic_deap_reward"]) for r in bench_rows]
    seed_r = [float(r["seeded_deap_reward"]) for r in bench_rows]
    bks_r = [float(r["bks"]) for r in bench_rows]

    x = np.arange(len(names))
    w = 0.16
    fig, ax = plt.subplots(figsize=(11.4, 4.6))
    ax.bar(x - 2 * w, pjs_r, w, label="Deterministic PJS (a=0.7)", color=PALETTE[0])
    ax.bar(x - 1 * w, ga_r, w, label="Pure DEAP GA-TOP", color=PALETTE[4])
    ax.bar(x + 0 * w, mem_r, w, label="DEAP GA-TOP + LS", color=PALETTE[1])
    ax.bar(x + 1 * w, seed_r, w, label="BR-PJS Seeded DEAP + LS", color=PALETTE[2])
    ax.bar(x + 2 * w, bks_r, w, label="Published BKS", color=PALETTE[7], alpha=0.65)
    ax.set_title("DEAP GA-TOP vs. BR-PJS Seeded Enhancement across 11 Chao TOP Instances")
    ax.set_ylabel("Collected Reward")
    ax.set_xticks(x, names, rotation=25, ha="right")
    ax.legend(ncol=3, fontsize=7.8)
    return save_figure(fig, output_path)


def main() -> None:
    suite = load_standard_top_suite(list(TOP_BKS))
    p3_l = next(inst for inst in suite if inst.name == "p3.2.l")

    # 1. Hyperparameter fine-tuning & enhancement ablation on p3.2.l (BKS=590)
    tuning_configs = [
        ("base_pop120_gen100", DEAPTOPConfig(population_size=120, max_generations=100, p_crossover=0.85, p_mutation=0.15, indpb=0.05, tournament_size=2, hall_of_fame_size=12, polish_elites_ls=False, br_pjs_seed_fraction=0.0)),
        ("tuned_pop200_gen180", DEAPTOPConfig(population_size=200, max_generations=180, p_crossover=0.90, p_mutation=0.25, indpb=0.04, tournament_size=3, hall_of_fame_size=20, polish_elites_ls=False, br_pjs_seed_fraction=0.0)),
        ("elites_ls_pop200", DEAPTOPConfig(population_size=200, max_generations=180, p_crossover=0.90, p_mutation=0.25, indpb=0.04, tournament_size=3, hall_of_fame_size=20, polish_elites_ls=True, br_pjs_seed_fraction=0.0)),
        ("brpjs_seeded_ls", DEAPTOPConfig(population_size=200, max_generations=180, p_crossover=0.90, p_mutation=0.25, indpb=0.04, tournament_size=3, hall_of_fame_size=20, polish_elites_ls=True, br_pjs_seed_fraction=0.15)),
    ]

    tuning_rows: list[dict[str, object]] = []
    base_res = tuned_res = seeded_res = None
    print("=== Fine-Tuning DEAP GA-TOP on p3.2.l (BKS=590, 3 seeds) ===")
    for label, cfg in tuning_configs:
        rews, times = [], []
        best_local = None
        for seed in [10, 20, 30]:
            r = DEAPTOPSolver(cfg).solve(p3_l, rng=np.random.default_rng(seed))
            rews.append(r.objective)
            times.append(r.elapsed_ms)
            if best_local is None or r.objective > best_local.objective:
                best_local = r
        assert best_local is not None
        if label == "base_pop120_gen100":
            base_res = best_local
        elif label == "tuned_pop200_gen180":
            tuned_res = best_local
        elif label == "brpjs_seeded_ls":
            seeded_res = best_local

        gap_best = 100.0 * ((p3_l.bks or 1.0) - float(np.max(rews))) / (p3_l.bks or 1.0)
        tuning_rows.append(
            {
                "config": label,
                "pop": cfg.population_size,
                "gens": cfg.max_generations,
                "seed_frac": cfg.br_pjs_seed_fraction,
                "ls": cfg.polish_elites_ls,
                "best_reward": int(np.max(rews)),
                "mean_reward": round(float(np.mean(rews)), 1),
                "best_gap_pct": round(gap_best, 2),
                "mean_ms": round(float(np.mean(times)), 1),
            }
        )
        print(
            f"{label:<22} best={int(np.max(rews)):>3} mean={float(np.mean(rews)):>5.1f} "
            f"gap={gap_best:>5.2f}% ({float(np.mean(times)):.1f} ms)"
        )

    save_rows_csv(EXERCISE_DIR / "results" / "tuning_top_deap.csv", tuning_rows)
    assert base_res is not None and tuned_res is not None and seeded_res is not None
    plot_ga_top_convergence(base_res, tuned_res, seeded_res, p3_l.bks, EXERCISE_DIR / "figures" / "ga_top_convergence.png")

    # 2. Multi-instance Chao TOP benchmark (11 instances)
    target_names = [
        "p1.2.h", "p1.2.l", "p1.2.r", "p1.3.r", "p1.4.r",
        "p2.2.k", "p2.3.g", "p2.4.k", "p3.2.d", "p3.2.h", "p3.2.l",
    ]
    bench_suite = [inst for inst in suite if inst.name in target_names]

    pure_cfg = DEAPTOPConfig(
        population_size=200, max_generations=180, p_crossover=0.90, p_mutation=0.25,
        indpb=0.04, tournament_size=3, hall_of_fame_size=20, polish_elites_ls=False, br_pjs_seed_fraction=0.0,
    )
    mem_cfg = DEAPTOPConfig(
        population_size=200, max_generations=180, p_crossover=0.90, p_mutation=0.25,
        indpb=0.04, tournament_size=3, hall_of_fame_size=20, polish_elites_ls=True, br_pjs_seed_fraction=0.0,
    )
    seeded_cfg = DEAPTOPConfig(
        population_size=200, max_generations=180, p_crossover=0.90, p_mutation=0.25,
        indpb=0.04, tournament_size=3, hall_of_fame_size=20, polish_elites_ls=True, br_pjs_seed_fraction=0.15,
    )

    bench_rows: list[dict[str, object]] = []
    print("\n=== Benchmark across 11 Chao TOP Instances ===")
    for inst in bench_suite:
        pjs_res = ParallelJuanSavingsSolver(alpha=0.7, sampler=DeterministicSampler()).solve(inst)
        ga_res = DEAPTOPSolver(pure_cfg).solve(inst, rng=np.random.default_rng(42))
        mem_res = DEAPTOPSolver(mem_cfg).solve(inst, rng=np.random.default_rng(42))
        seed_res = DEAPTOPSolver(seeded_cfg).solve(inst, rng=np.random.default_rng(42))

        gap_pjs = pjs_res.gap_pct(inst.bks, maximize=True)
        gap_ga = ga_res.gap_pct(inst.bks, maximize=True)
        gap_mem = mem_res.gap_pct(inst.bks, maximize=True)
        gap_seed = seed_res.gap_pct(inst.bks, maximize=True)

        bench_rows.append(
            {
                "instance": inst.name,
                "fleet": inst.fleet_size,
                "tmax": inst.tmax,
                "bks": int(inst.bks) if inst.bks is not None else "",
                "pjs_reward": int(pjs_res.objective),
                "pjs_gap_pct": round(gap_pjs, 2) if gap_pjs is not None else "",
                "ga_deap_reward": int(ga_res.objective),
                "ga_deap_gap_pct": round(gap_ga, 2) if gap_ga is not None else "",
                "ga_deap_ms": round(ga_res.elapsed_ms, 1),
                "memetic_deap_reward": int(mem_res.objective),
                "memetic_deap_gap_pct": round(gap_mem, 2) if gap_mem is not None else "",
                "memetic_deap_ms": round(mem_res.elapsed_ms, 1),
                "seeded_deap_reward": int(seed_res.objective),
                "seeded_deap_gap_pct": round(gap_seed, 2) if gap_seed is not None else "",
                "seeded_deap_ms": round(seed_res.elapsed_ms, 1),
            }
        )
        print(
            f"{inst.name:<8} BKS={int(inst.bks or 0):>3} PJS={int(pjs_res.objective):>3} ({gap_pjs:>5.2f}%) "
            f"GA={int(ga_res.objective):>3} ({gap_ga:>5.2f}%) "
            f"LS={int(mem_res.objective):>3} ({gap_mem:>5.2f}%) "
            f"Seeded+LS={int(seed_res.objective):>3} ({gap_seed:>5.2f}%, {seed_res.elapsed_ms:.0f} ms)"
        )
        if inst.name in ("p1.2.r", "p3.2.l"):
            plot_top_solution(inst, seed_res.solution, EXERCISE_DIR / "figures" / f"ga_top_routes_{inst.name}.png")

    save_rows_csv(EXERCISE_DIR / "results" / "benchmark_top_deap.csv", bench_rows)
    plot_ga_top_comparison(bench_rows, EXERCISE_DIR / "figures" / "ga_top_comparison.png")
    print(
        f"Mean Gaps -> PJS(0.7): {np.mean([float(r['pjs_gap_pct']) for r in bench_rows]):.2f}% | "
        f"Pure GA: {np.mean([float(r['ga_deap_gap_pct']) for r in bench_rows]):.2f}% | "
        f"GA+LS: {np.mean([float(r['memetic_deap_gap_pct']) for r in bench_rows]):.2f}% | "
        f"BR-PJS Seeded+LS: {np.mean([float(r['seeded_deap_gap_pct']) for r in bench_rows]):.2f}%"
    )


if __name__ == "__main__":
    main()
