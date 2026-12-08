"""Experiment runner for Activity 2 (01b/greedy-tsp): Greedy TSP on TSPLIB95."""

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
from src.greedy_tsp import MultiStartNearestNeighborSolver, NearestNeighborSolver

from shared.algorithms.tsp.models import TSPInstance, TSPSolution
from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.algorithms.tsp.plotting import plot_tsp_tour
from shared.core.interfaces import Solver
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.results import BenchmarkRow


def plot_gap_and_time_summary(rows: list[BenchmarkRow], output_path: Path) -> Path:
    """Plot side-by-side optimality gap (%) and runtime (ms) across instances."""
    configure_plot_style()
    instances = list(dict.fromkeys(r.instance for r in rows))
    algos = list(dict.fromkeys(r.algorithm for r in rows))
    x = np.arange(len(instances))
    width = 0.36

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    for idx, algo in enumerate(algos):
        subset = {r.instance: r for r in rows if r.algorithm == algo}
        gaps = [subset[name].gap_pct or 0.0 for name in instances]
        times = [subset[name].elapsed_ms for name in instances]
        offset = (idx - 0.5) * width
        ax1.bar(x + offset, gaps, width, label=algo, color=PALETTE[idx])
        ax2.bar(x + offset, times, width, label=algo, color=PALETTE[idx])

    ax1.set_title("Optimality Gap vs. TSPLIB95 BKS (%)")
    ax1.set_ylabel("Gap (%)")
    ax1.set_xticks(x, instances, rotation=25)
    ax1.legend()

    ax2.set_title("Computational Time (ms)")
    ax2.set_ylabel("Time (ms)")
    ax2.set_xticks(x, instances, rotation=25)
    ax2.set_yscale("log")
    ax2.legend()

    fig.tight_layout()
    return save_figure(fig, output_path)


def run_experiments() -> list[BenchmarkRow]:
    suite = load_standard_tsp_suite()
    solvers: list[Solver[TSPInstance, TSPSolution]] = [
        NearestNeighborSolver(start_city=0),
        MultiStartNearestNeighborSolver(),
    ]

    rows: list[BenchmarkRow] = []
    featured = {"berlin52", "kroA100", "ch150"}

    for inst in suite:
        for solver in solvers:
            # Average timing over 5 warm runs for stable sub-ms measurement
            result = solver.solve(inst)
            timings = [result.elapsed_ms] + [solver.solve(inst).elapsed_ms for _ in range(4)]
            avg_ms = float(np.mean(timings))
            gap = result.gap_pct(inst.bks)
            rows.append(
                BenchmarkRow(
                    instance=inst.name,
                    algorithm=solver.name,
                    objective=result.objective,
                    bks=inst.bks,
                    gap_pct=gap,
                    elapsed_ms=avg_ms,
                    notes=f"n={inst.dimension}",
                )
            )
            if inst.name in featured and isinstance(solver, MultiStartNearestNeighborSolver):
                plot_tsp_tour(
                    inst,
                    result.solution,
                    EXERCISE_DIR / "figures" / f"tour_{inst.name}_multistart_nn.png",
                    title=f"{inst.name} — Multi-Start NN (Cost={result.objective:.0f}, Gap={gap:.2f}%)",
                )

    save_rows_csv(EXERCISE_DIR / "results" / "summary.csv", [r.to_dict() for r in rows])
    plot_gap_and_time_summary(rows, EXERCISE_DIR / "figures" / "gap_and_runtime.png")
    return rows


def main() -> None:
    rows = run_experiments()
    print(f"{'Instance':<12} {'Algorithm':<22} {'Cost':>9} {'BKS':>8} {'Gap%':>7} {'Time(ms)':>10}")
    print("-" * 74)
    for r in rows:
        gap_s = f"{r.gap_pct:.2f}%" if r.gap_pct is not None else "N/A"
        bks_s = f"{r.bks:.0f}" if r.bks is not None else "N/A"
        print(f"{r.instance:<12} {r.algorithm:<22} {r.objective:>9.1f} {bks_s:>8} {gap_s:>7} {r.elapsed_ms:>10.3f}")


if __name__ == "__main__":
    main()
