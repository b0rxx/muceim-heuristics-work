"""Experiment runner for Activity 28 (11/ga-cvrp-custom): Custom CVRP GA (no DEAP)."""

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
from src.crossovers import OrderSplitCrossover, RouteExchangeCrossover, TwoPointRepairCrossover
from src.cvrp_ga import CustomCVRPGAConfig, CustomCVRPGASolver

from shared.algorithms.tsp.plotting import plot_convergence
from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.algorithms.vrp.plotting import plot_cvrp_solution
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def plot_crossover_rate_study(rows: list[dict[str, float]], bks: float | None, output_path: Path) -> Path:
    configure_plot_style()
    rates = [r["crossover_rate"] for r in rows]
    means = [r["mean_cost"] for r in rows]
    bests = [r["best_cost"] for r in rows]

    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    ax.plot(rates, means, "-o", color=PALETTE[0], linewidth=1.8, label="Mean cost (3 seeds)")
    ax.plot(rates, bests, "--s", color=PALETTE[2], linewidth=1.6, label="Best cost")
    if bks is not None:
        ax.axhline(bks, color="#222222", linestyle=":", linewidth=1.3, label=f"BKS ({bks:.0f})")
    ax.set_title("Effect of Crossover Rate on Custom CVRP GA (A-n32-k5, BCRC)")
    ax.set_xlabel("Crossover Rate (p_cx)")
    ax.set_ylabel("Total Route Cost")
    ax.legend()
    return save_figure(fig, output_path)


def main() -> None:
    inst = load_standard_cvrp_suite(["A-n32-k5"], rounded_dist=False)[0]
    seeds = [11, 22, 33]

    # 1. Fine-tuning basic parameters with TwoPoint baseline
    tuning_grid = [
        ("base_pop60_mut15", CustomCVRPGAConfig(population_size=60, generations=120, crossover_rate=1.0, mutation_rate=0.15, tournament_size=2, elitism_count=2)),
        ("tuned_pop100_mut25", CustomCVRPGAConfig(population_size=100, generations=160, crossover_rate=0.85, mutation_rate=0.25, tournament_size=3, elitism_count=4)),
        ("tuned_pop140_mut30", CustomCVRPGAConfig(population_size=140, generations=180, crossover_rate=0.85, mutation_rate=0.30, tournament_size=3, elitism_count=5)),
    ]
    tuning_rows: list[dict[str, object]] = []
    for label, cfg in tuning_grid:
        costs, times = [], []
        for s in seeds:
            r = CustomCVRPGASolver(config=cfg, crossover_op=TwoPointRepairCrossover()).solve(
                inst, rng=np.random.default_rng(s)
            )
            costs.append(r.objective)
            times.append(r.elapsed_ms)
        tuning_rows.append(
            {
                "config": label,
                "pop": cfg.population_size,
                "gens": cfg.generations,
                "cx_rate": cfg.crossover_rate,
                "mut_rate": cfg.mutation_rate,
                "best_cost": round(float(np.min(costs)), 2),
                "mean_cost": round(float(np.mean(costs)), 2),
                "gap_best_pct": round(100.0 * (float(np.min(costs)) - inst.bks) / inst.bks, 2),
                "mean_ms": round(float(np.mean(times)), 1),
            }
        )
    save_rows_csv(EXERCISE_DIR / "results" / "tuning.csv", tuning_rows)

    # 2. Crossover rate experiment (using BCRC)
    rate_rows: list[dict[str, float]] = []
    for rate in [0.60, 0.70, 0.80, 0.90, 1.00]:
        cfg = CustomCVRPGAConfig(population_size=100, generations=150, crossover_rate=rate, mutation_rate=0.25, tournament_size=3, elitism_count=4)
        costs = [
            CustomCVRPGASolver(config=cfg, crossover_op=RouteExchangeCrossover()).solve(
                inst, rng=np.random.default_rng(s)
            ).objective
            for s in seeds
        ]
        rate_rows.append(
            {
                "crossover_rate": rate,
                "best_cost": round(float(np.min(costs)), 2),
                "mean_cost": round(float(np.mean(costs)), 2),
                "std_cost": round(float(np.std(costs)), 2),
            }
        )
    save_rows_csv(EXERCISE_DIR / "results" / "crossover_rate.csv", rate_rows)
    plot_crossover_rate_study(rate_rows, inst.bks, EXERCISE_DIR / "figures" / "crossover_rate_study.png")

    best_rate = min(rate_rows, key=lambda r: r["mean_cost"])["crossover_rate"]

    # 3. Compare all 3 crossover operators (TwoPoint+Repair vs OX vs BCRC)
    operators = [
        TwoPointRepairCrossover(),
        OrderSplitCrossover(),
        RouteExchangeCrossover(),
    ]
    comp_cfg = CustomCVRPGAConfig(
        population_size=120,
        generations=180,
        crossover_rate=best_rate,
        mutation_rate=0.25,
        tournament_size=3,
        elitism_count=4,
    )
    comp_rows: list[dict[str, object]] = []
    curves: dict[str, tuple[tuple[int, float], ...]] = {}
    overall_best = None

    for op in operators:
        costs, times = [], []
        best_op_res = None
        for s in seeds:
            r = CustomCVRPGASolver(config=comp_cfg, crossover_op=op).solve(
                inst, rng=np.random.default_rng(s)
            )
            costs.append(r.objective)
            times.append(r.elapsed_ms)
            if best_op_res is None or r.objective < best_op_res.objective:
                best_op_res = r
        assert best_op_res is not None
        curves[op.name] = best_op_res.history
        if overall_best is None or best_op_res.objective < overall_best.objective:
            overall_best = best_op_res

        comp_rows.append(
            {
                "operator": op.name,
                "crossover_rate": best_rate,
                "best_cost": round(float(np.min(costs)), 2),
                "mean_cost": round(float(np.mean(costs)), 2),
                "std_cost": round(float(np.std(costs)), 2),
                "gap_best_pct": round(100.0 * (float(np.min(costs)) - inst.bks) / inst.bks, 2),
                "mean_ms": round(float(np.mean(times)), 1),
            }
        )

    save_rows_csv(EXERCISE_DIR / "results" / "crossover_comparison.csv", comp_rows)
    plot_convergence(
        curves,
        EXERCISE_DIR / "figures" / "crossover_convergence_A-n32-k5.png",
        title=f"Custom CVRP GA Crossover Comparison on A-n32-k5 (p_cx={best_rate:.2f})",
        bks=inst.bks,
        xlabel="Generation",
        ylabel="Best Route Cost",
    )
    assert overall_best is not None
    plot_cvrp_solution(
        inst,
        overall_best.solution,
        EXERCISE_DIR / "figures" / "routes_A-n32-k5_custom_ga.png",
    )

    print("Crossover operator comparison on A-n32-k5 (BKS=784):")
    for r in comp_rows:
        print(f"  {r['operator']:<22} best={r['best_cost']:>7.2f} mean={r['mean_cost']:>7.2f} gap={r['gap_best_pct']:>5.2f}% ({r['mean_ms']} ms)")


if __name__ == "__main__":
    main()
