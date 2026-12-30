"""Experiment runner for Activity 7 (03a/bra-tsp): Enhanced BRA for TSP.

Addresses all 4 required improvements:
1. Rotating/different starting city per iteration.
2. Sensitivity analysis over geometric parameter beta (and slide alpha = 1 - beta).
3. Analytical O(1) vs explicit O(k) geometric generation benchmark.
4. Convergence analysis vs. iterations + multi-instance TSPLIB95 comparison.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR) not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR))

import matplotlib.pyplot as plt
import numpy as np
from src.bra_knapsack import BRAKnapsackSolver, build_knapsack_benchmark_suite
from src.bra_tsp import BiasedRandomizedTSPSolver

from shared.algorithms.tsp.models import TSPInstance
from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.algorithms.tsp.plotting import plot_convergence, plot_tsp_tour
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.randomization import (
    DeterministicSampler,
    ExplicitGeometricSampler,
    GeometricSampler,
)
from shared.core.results import BenchmarkRow


def benchmark_geometric_samplers(n_candidates: int = 52, draws: int = 10_000) -> list[dict[str, float | str]]:
    """Compare O(1) analytical inverse-CDF vs O(k) explicit weights sampling speed."""
    rng1 = np.random.default_rng(1)
    rng2 = np.random.default_rng(1)
    fast = GeometricSampler(beta=0.35)
    slow = ExplicitGeometricSampler(beta=0.35)

    t0 = time.perf_counter()
    for _ in range(draws):
        fast.sample_index(n_candidates, rng1)
    fast_ms = (time.perf_counter() - t0) * 1000.0

    t1 = time.perf_counter()
    for _ in range(draws):
        slow.sample_index(n_candidates, rng2)
    slow_ms = (time.perf_counter() - t1) * 1000.0

    speedup = slow_ms / fast_ms if fast_ms > 0 else 0.0
    return [
        {"sampler": "Explicit O(k) weights", "draws": draws, "n": n_candidates, "elapsed_ms": round(slow_ms, 2), "speedup": 1.0},
        {"sampler": "Analytical O(1) log-formula", "draws": draws, "n": n_candidates, "elapsed_ms": round(fast_ms, 2), "speedup": round(speedup, 2)},
    ]


def run_beta_sensitivity(instance: TSPInstance, betas: list[float], seeds: list[int], iterations: int = 400) -> list[dict[str, float]]:
    """Sweep geometric parameter beta (where slide alpha = 1 - beta) over multiple seeds."""
    rows: list[dict[str, float]] = []
    for beta in betas:
        costs = []
        for seed in seeds:
            solver = BiasedRandomizedTSPSolver(
                sampler=GeometricSampler(beta=beta),
                iterations=iterations,
                vary_start_city=True,
            )
            res = solver.solve(instance, rng=np.random.default_rng(seed))
            costs.append(res.objective)
        rows.append(
            {
                "beta": round(beta, 2),
                "alpha_slide": round(1.0 - beta, 2),
                "best_cost": round(float(np.min(costs)), 2),
                "mean_cost": round(float(np.mean(costs)), 2),
                "std_cost": round(float(np.std(costs)), 2),
                "best_gap_pct": round(100.0 * (float(np.min(costs)) - (instance.bks or 1.0)) / (instance.bks or 1.0), 2),
            }
        )
    return rows


def plot_beta_sensitivity(rows: list[dict[str, float]], bks: float | None, output_path: Path) -> Path:
    configure_plot_style()
    betas = [r["beta"] for r in rows]
    means = [r["mean_cost"] for r in rows]
    stds = [r["std_cost"] for r in rows]
    bests = [r["best_cost"] for r in rows]

    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    ax.errorbar(betas, means, yerr=stds, fmt="-o", color=PALETTE[0], capsize=4, label="Mean +/- Std (5 seeds)")
    ax.plot(betas, bests, "--s", color=PALETTE[2], label="Best across seeds")
    if bks is not None:
        ax.axhline(bks, color="#333333", linestyle=":", linewidth=1.3, label=f"BKS ({bks:.0f})")
    ax.set_title("BRA-TSP Sensitivity to Geometric Parameter beta (berlin52)")
    ax.set_xlabel("beta (higher = greedier; slide alpha = 1 - beta)")
    ax.set_ylabel("Tour Cost")
    ax.legend()
    return save_figure(fig, output_path)


def main() -> None:
    suite = load_standard_tsp_suite(["bayg29", "eil51", "berlin52", "st70", "kroA100"])
    berlin = next(inst for inst in suite if inst.name == "berlin52")

    # 1. Geometric generation benchmark O(1) vs O(k)
    sampler_bench = benchmark_geometric_samplers()
    save_rows_csv(EXERCISE_DIR / "results" / "geometric_speedup.csv", sampler_bench)
    print("Geometric sampling speedup:", sampler_bench)

    # 2. Sensitivity sweep over beta
    betas = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90]
    sens_rows = run_beta_sensitivity(berlin, betas, seeds=[1, 2, 3, 4, 5], iterations=400)
    save_rows_csv(EXERCISE_DIR / "results" / "beta_sensitivity.csv", sens_rows)
    plot_beta_sensitivity(sens_rows, berlin.bks, EXERCISE_DIR / "figures" / "beta_sensitivity.png")

    best_beta = min(sens_rows, key=lambda r: r["mean_cost"])["beta"]
    print(f"Best mean beta on berlin52: {best_beta:.2f} (alpha={1.0 - best_beta:.2f})")

    # 3. Convergence comparison: Fixed start vs Variable start
    res_fixed = BiasedRandomizedTSPSolver(
        sampler=GeometricSampler(beta=best_beta), iterations=1000, vary_start_city=False
    ).solve(berlin, rng=np.random.default_rng(42))
    res_var = BiasedRandomizedTSPSolver(
        sampler=GeometricSampler(beta=best_beta), iterations=1000, vary_start_city=True
    ).solve(berlin, rng=np.random.default_rng(42))

    plot_convergence(
        {
            f"BRA Fixed Start (beta={best_beta:.2f})": res_fixed.history,
            f"BRA Variable Start (beta={best_beta:.2f})": res_var.history,
        },
        EXERCISE_DIR / "figures" / "convergence_berlin52.png",
        title="BRA-TSP Convergence on berlin52 (1,000 iterations)",
        bks=berlin.bks,
        log_x=True,
    )
    plot_tsp_tour(
        berlin,
        res_var.solution,
        EXERCISE_DIR / "figures" / "tour_berlin52_bra.png",
        title=f"berlin52 — BRA-TSP Variable Start (Cost={res_var.objective:.0f}, beta={best_beta:.2f})",
    )

    # 4. Multi-instance TSPLIB95 benchmark (Greedy vs BRA)
    bench_rows: list[BenchmarkRow] = []
    for inst in suite:
        g_res = BiasedRandomizedTSPSolver(
            sampler=DeterministicSampler(), iterations=1, vary_start_city=False
        ).solve(inst, rng=np.random.default_rng(42))
        b_res = BiasedRandomizedTSPSolver(
            sampler=GeometricSampler(beta=best_beta), iterations=800, vary_start_city=True
        ).solve(inst, rng=np.random.default_rng(42))
        for res, label in [(g_res, "Greedy-NN(start=0)"), (b_res, f"BRA-TSP(beta={best_beta:.2f}, n=800)")]:
            bench_rows.append(
                BenchmarkRow(
                    instance=inst.name,
                    algorithm=label,
                    objective=res.objective,
                    bks=inst.bks,
                    gap_pct=res.gap_pct(inst.bks),
                    elapsed_ms=res.elapsed_ms,
                    seed=42,
                )
            )
    save_rows_csv(EXERCISE_DIR / "results" / "tsplib_comparison.csv", [r.to_dict() for r in bench_rows])
    for r in bench_rows:
        print(f"{r.instance:<10} {r.algorithm:<28} cost={r.objective:>8.1f} gap={r.gap_pct:>6.2f}% ({r.elapsed_ms:.1f} ms)")

    # 5. Optional Extension: BRA on a second optimization problem (0-1 Knapsack)
    kp_suite = build_knapsack_benchmark_suite()
    kp_rows: list[dict[str, object]] = []
    for kp in kp_suite:
        det_res = BRAKnapsackSolver(sampler=DeterministicSampler(), iterations=1).solve(kp, rng=np.random.default_rng(42))
        br_res = BRAKnapsackSolver(sampler=GeometricSampler(beta=0.35), iterations=300).solve(
            kp, rng=np.random.default_rng(42)
        )
        opt = int(round(kp.optimum)) if kp.optimum is not None else 1
        det_gap = 100.0 * (opt - det_res.objective) / opt
        br_gap = 100.0 * (opt - br_res.objective) / opt
        kp_rows.append(
            {
                "instance": kp.name,
                "n_items": kp.n_items,
                "capacity": kp.capacity,
                "exact_opt": opt,
                "greedy_val": int(det_res.objective),
                "greedy_gap_pct": round(det_gap, 2),
                "bra_val": int(br_res.objective),
                "bra_gap_pct": round(br_gap, 2),
                "bra_ms": round(br_res.elapsed_ms, 2),
            }
        )
    save_rows_csv(EXERCISE_DIR / "results" / "knapsack_bra.csv", kp_rows)
    print("\nOptional Extension — 0-1 Knapsack (Greedy vs BRA, beta=0.35, 300 iters):")
    for kr in kp_rows:
        print(
            f"{kr['instance']:<14} opt={kr['exact_opt']:>5} "
            f"greedy={kr['greedy_val']:>5} ({kr['greedy_gap_pct']:>5.2f}%) "
            f"bra={kr['bra_val']:>5} ({kr['bra_gap_pct']:>5.2f}%) ({kr['bra_ms']} ms)"
        )

    configure_plot_style()
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    names = [str(r["instance"]) for r in kp_rows]
    x = np.arange(len(names))
    w = 0.36
    ax.bar(x - w / 2, [float(r["greedy_gap_pct"]) for r in kp_rows], w, label="Deterministic Ratio-Greedy", color=PALETTE[0])
    ax.bar(x + w / 2, [float(r["bra_gap_pct"]) for r in kp_rows], w, label="BRA-KP (beta=0.35, n=300)", color=PALETTE[2])
    ax.set_title("Optional Extension: 0-1 Knapsack Optimality Gap vs. Exact DP (%)")
    ax.set_ylabel("Optimality Gap (%)")
    ax.set_xticks(x, names, rotation=20, ha="right")
    ax.legend()
    save_figure(fig, EXERCISE_DIR / "figures" / "knapsack_bra_comparison.png")


if __name__ == "__main__":
    main()
