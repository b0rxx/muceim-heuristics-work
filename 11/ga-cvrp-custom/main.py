"""Experiment runner for Activity 28 (11/ga-cvrp-custom): Custom CVRP GA (no DEAP)."""

from __future__ import annotations

import sys
from collections.abc import Iterable
from dataclasses import replace
from itertools import product
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR) not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR))

import matplotlib.pyplot as plt
import numpy as np
from src.crossovers import (
    CVRPCrossoverOperator,
    OrderSplitCrossover,
    RouteExchangeCrossover,
    TwoPointRepairCrossover,
)
from src.cvrp_ga import CustomCVRPGAConfig, CustomCVRPGASolver

from shared.algorithms.tsp.plotting import plot_convergence
from shared.algorithms.vrp.models import CVRPSolution
from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.algorithms.vrp.plotting import plot_cvrp_solution
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.results import SolveResult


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

    # 3. Compare the 3 crossover operators, each with its own tuned rates, on seeds not used for tuning
    comp_rows: list[dict[str, object]] = []
    curves: dict[str, tuple[tuple[int, float], ...]] = {}
    overall_best = None

    def solve_all(op: CVRPCrossoverOperator, cfg: CustomCVRPGAConfig, run_seeds: Iterable[int]) -> list[SolveResult[CVRPSolution]]:
        solver = CustomCVRPGASolver(config=cfg, crossover_op=op)
        return [solver.solve(inst, rng=np.random.default_rng(s)) for s in run_seeds]

    # BCRC needs more time per generation, so it runs a second time with fewer generations (similar time to the others)
    for op, generations in [
        (TwoPointRepairCrossover(), 180),
        (OrderSplitCrossover(), 180),
        (RouteExchangeCrossover(), 180),
        (RouteExchangeCrossover(), 105),
    ]:
        if generations == 180:
            grid = [
                CustomCVRPGAConfig(population_size=140, generations=180, crossover_rate=cx, mutation_rate=pm, tournament_size=3, elitism_count=5)
                for cx, pm in product((0.60, 0.70, 0.85, 1.00), (0.15, 0.25, 0.30))
            ]
            best_cfg = min(grid, key=lambda cfg: np.mean([r.objective for r in solve_all(op, cfg, seeds)]))
        runs = solve_all(op, replace(best_cfg, generations=generations), range(100, 130))
        costs = [r.objective for r in runs]
        best_run = min(runs, key=lambda r: r.objective)
        if generations == 180:
            curves[op.name] = best_run.history
        if overall_best is None or best_run.objective < overall_best.objective:
            overall_best = best_run

        comp_rows.append(
            {
                "operator": op.name,
                "generations": generations,
                "crossover_rate": best_cfg.crossover_rate,
                "mutation_rate": best_cfg.mutation_rate,
                "seeds": len(runs),
                "best_cost": round(float(np.min(costs)), 2),
                "mean_cost": round(float(np.mean(costs)), 2),
                "std_cost": round(float(np.std(costs, ddof=1)), 2),
                "gap_mean_pct": round(100.0 * (float(np.mean(costs)) - inst.bks) / inst.bks, 2),
                "mean_ms": round(float(np.mean([r.elapsed_ms for r in runs])), 1),
            }
        )

    save_rows_csv(EXERCISE_DIR / "results" / "crossover_comparison.csv", comp_rows)
    plot_convergence(
        curves,
        EXERCISE_DIR / "figures" / "crossover_convergence_A-n32-k5.png",
        title="Custom CVRP GA Crossover Comparison on A-n32-k5 (best of 30 seeds)",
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
        print(f"  {r['operator']:<22} G={r['generations']} best={r['best_cost']:>7.2f} mean={r['mean_cost']:>7.2f} gap={r['gap_mean_pct']:>5.2f}% ({r['mean_ms']} ms)")


if __name__ == "__main__":
    main()
