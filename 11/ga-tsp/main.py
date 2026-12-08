"""Experiment runner for Activity 26 (11/ga-tsp): DEAP GA, fine-tuning, and multi-seed scaling."""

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
from src.tsp_ga import DEAPTSPSolver, GATSPConfig

from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.algorithms.tsp.plotting import plot_tsp_tour
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def plot_ga_statistics(
    results_map: dict[str, tuple[list[tuple[int, float]], list[tuple[int, float]]]],
    bks: float | None,
    output_path: Path,
    title: str,
) -> Path:
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    for idx, (label, (min_h, avg_h)) in enumerate(results_map.items()):
        color = PALETTE[idx % len(PALETTE)]
        ax.plot([p[0] for p in min_h], [p[1] for p in min_h], color=color, linewidth=2.0, label=f"{label} (min)")
        ax.plot([p[0] for p in avg_h], [p[1] for p in avg_h], color=color, linewidth=1.1, linestyle="--", alpha=0.65, label=f"{label} (avg)")
    if bks is not None:
        ax.axhline(bks, color="#222222", linestyle=":", linewidth=1.3, label=f"BKS ({bks:.0f})")
    ax.set_title(title)
    ax.set_xlabel("Generation")
    ax.set_ylabel("Tour Cost")
    ax.legend(fontsize=8)
    return save_figure(fig, output_path)


def plot_multiseed_scaling(rows: list[dict[str, float]], bks: float | None, output_path: Path) -> Path:
    """Plot Time vs. Number of Independent Runs vs. Best Result (required by Act. 26)."""
    configure_plot_style()
    runs = [r["num_runs"] for r in rows]
    best_costs = [r["best_cost"] for r in rows]
    seq_ms = [r["seq_time_ms"] for r in rows]
    par_ms = [r["parallel_wall_ms"] for r in rows]

    fig, ax1 = plt.subplots(figsize=(8.5, 4.8))
    ax1.plot(runs, best_costs, "-o", color=PALETTE[0], linewidth=2.0, label="Best tour cost")
    if bks is not None:
        ax1.axhline(bks, color="#222222", linestyle=":", linewidth=1.3, label=f"BKS ({bks:.0f})")
    ax1.set_xlabel("Number of Independent Runs (Seeds)")
    ax1.set_ylabel("Best Tour Cost", color=PALETTE[0])
    ax1.tick_params(axis="y", labelcolor=PALETTE[0])

    ax2 = ax1.twinx()
    ax2.plot(runs, seq_ms, "--s", color=PALETTE[1], linewidth=1.5, label="Sequential time (ms)")
    ax2.plot(runs, par_ms, "-.^", color=PALETTE[2], linewidth=1.6, label="Simulated parallel wall time (ms)")
    ax2.set_ylabel("Execution Time (ms)", color=PALETTE[1])
    ax2.spines["right"].set_visible(True)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", fontsize=8)
    ax1.set_title("GA-TSP Multi-Seed Scaling: Execution Time vs. Runs vs. Best Cost (bayg29)")
    return save_figure(fig, output_path)


def main() -> None:
    bayg29, berlin52 = load_standard_tsp_suite(["bayg29", "berlin52"])

    # 1. Reproduction on bayg29: basic eaSimple vs eaSimpleWithElitism
    base_cfg = GATSPConfig(population_size=150, max_generations=150, p_crossover=0.9, p_mutation=0.1, indpb=0.04, tournament_size=3, hall_of_fame_size=1, use_elitism=False)
    elite_cfg = GATSPConfig(population_size=150, max_generations=150, p_crossover=0.9, p_mutation=0.1, indpb=0.04, tournament_size=3, hall_of_fame_size=15, use_elitism=True)

    res_base = DEAPTSPSolver(base_cfg).solve(bayg29, rng=np.random.default_rng(42))
    res_elite = DEAPTSPSolver(elite_cfg).solve(bayg29, rng=np.random.default_rng(42))

    # 2. Fine-tuning grid on bayg29 (averaged across 3 seeds)
    grid = [
        ("base_no_elitism", base_cfg),
        ("base_elitism", elite_cfg),
        ("tuned_pop250_mut20", GATSPConfig(population_size=250, max_generations=180, p_crossover=0.9, p_mutation=0.20, indpb=0.05, tournament_size=3, hall_of_fame_size=20, use_elitism=True)),
        ("tuned_pop300_tourn2", GATSPConfig(population_size=300, max_generations=200, p_crossover=0.9, p_mutation=0.20, indpb=0.04, tournament_size=2, hall_of_fame_size=30, use_elitism=True)),
        ("tuned_pop300_tourn3", GATSPConfig(population_size=300, max_generations=200, p_crossover=0.9, p_mutation=0.15, indpb=0.05, tournament_size=3, hall_of_fame_size=30, use_elitism=True)),
    ]

    tuning_rows: list[dict[str, object]] = []
    best_cfg = elite_cfg
    best_mean = float("inf")
    best_tuned_res = res_elite

    for label, cfg in grid:
        costs, times = [], []
        last_res = None
        for seed in [11, 22, 33]:
            r = DEAPTSPSolver(cfg).solve(bayg29, rng=np.random.default_rng(seed))
            costs.append(r.objective)
            times.append(r.elapsed_ms)
            if last_res is None or r.objective < last_res.objective:
                last_res = r
        mean_c = float(np.mean(costs))
        best_c = float(np.min(costs))
        tuning_rows.append(
            {
                "config": label,
                "pop": cfg.population_size,
                "gens": cfg.max_generations,
                "cxpb": cfg.p_crossover,
                "mutpb": cfg.p_mutation,
                "tourn": cfg.tournament_size,
                "elitism": cfg.use_elitism,
                "hof": cfg.hall_of_fame_size,
                "best_cost": round(best_c, 1),
                "mean_cost": round(mean_c, 1),
                "gap_best_pct": round(100.0 * (best_c - bayg29.bks) / bayg29.bks, 2),
                "mean_ms": round(float(np.mean(times)), 1),
            }
        )
        if mean_c < best_mean:
            best_mean = mean_c
            best_cfg = cfg
            assert last_res is not None
            best_tuned_res = last_res

    save_rows_csv(EXERCISE_DIR / "results" / "tuning.csv", tuning_rows)

    plot_ga_statistics(
        {
            "Base (no elitism)": (list(res_base.history), res_base.metadata["avg_history"]),
            "Base + Elitism": (list(res_elite.history), res_elite.metadata["avg_history"]),
            "Fine-tuned + Elitism": (list(best_tuned_res.history), best_tuned_res.metadata["avg_history"]),
        },
        bayg29.bks,
        EXERCISE_DIR / "figures" / "ga_tsp_convergence_bayg29.png",
        title="DEAP GA-TSP Convergence on bayg29: Base vs. Elitism vs. Tuned",
    )
    plot_tsp_tour(
        bayg29,
        best_tuned_res.solution,
        EXERCISE_DIR / "figures" / "tour_bayg29_ga.png",
        title=f"bayg29 — Tuned DEAP GA (Cost={best_tuned_res.objective:.0f}, BKS={bayg29.bks:.0f})",
    )

    # 3. Multi-seed scaling experiment (12 seeds, simulating parallel execution)
    seed_results = [
        DEAPTSPSolver(best_cfg).solve(bayg29, rng=np.random.default_rng(100 + s))
        for s in range(12)
    ]
    scaling_rows: list[dict[str, float]] = []
    for k in [1, 2, 4, 6, 8, 10, 12]:
        subset = seed_results[:k]
        scaling_rows.append(
            {
                "num_runs": k,
                "best_cost": round(min(r.objective for r in subset), 1),
                "mean_cost": round(float(np.mean([r.objective for r in subset])), 1),
                "seq_time_ms": round(sum(r.elapsed_ms for r in subset), 1),
                "parallel_wall_ms": round(max(r.elapsed_ms for r in subset), 1),
            }
        )
    save_rows_csv(EXERCISE_DIR / "results" / "multiseed_scaling.csv", scaling_rows)
    plot_multiseed_scaling(scaling_rows, bayg29.bks, EXERCISE_DIR / "figures" / "multiseed_scaling.png")

    # 4. Also run tuned GA on berlin52 for comparison with Block A1
    berlin_res = DEAPTSPSolver(best_cfg).solve(berlin52, rng=np.random.default_rng(42))
    plot_tsp_tour(
        berlin52,
        berlin_res.solution,
        EXERCISE_DIR / "figures" / "tour_berlin52_ga.png",
        title=f"berlin52 — Tuned DEAP GA (Cost={berlin_res.objective:.0f}, Gap={berlin_res.gap_pct(berlin52.bks):.2f}%)",
    )
    print("GA-TSP tuning summary:")
    for row in tuning_rows:
        print(f"  {row['config']:<22} best={row['best_cost']:>6.1f} mean={row['mean_cost']:>6.1f} gap={row['gap_best_pct']:>5.2f}% ({row['mean_ms']} ms)")
    print(f"GA-TSP berlin52: cost={berlin_res.objective:.1f} gap={berlin_res.gap_pct(berlin52.bks):.2f}% ({berlin_res.elapsed_ms:.1f} ms)")


if __name__ == "__main__":
    main()
