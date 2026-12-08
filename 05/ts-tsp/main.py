"""Experiment runner for Activity 13 (05/ts-tsp): Tabu Search on TSPLIB95."""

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
from src.tabu_tsp import TabuSearchTSPSolver

from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.algorithms.tsp.plotting import plot_tsp_tour
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.results import BenchmarkRow


def plot_tabu_trajectory(
    best_hist: tuple[tuple[int, float], ...],
    curr_hist: list[tuple[int, float]],
    bks: float | None,
    output_path: Path,
    title: str,
) -> Path:
    """Plot current vs. best-so-far cost showing non-improving escape moves."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    ax.plot(
        [p[0] for p in curr_hist],
        [p[1] for p in curr_hist],
        color=PALETTE[7],
        alpha=0.55,
        linewidth=1.1,
        label="Current solution (escapes local optima)",
    )
    ax.step(
        [p[0] for p in best_hist],
        [p[1] for p in best_hist],
        where="post",
        color=PALETTE[0],
        linewidth=2.0,
        label="Best-so-far solution",
    )
    if bks is not None:
        ax.axhline(bks, color="#333333", linestyle=":", linewidth=1.3, label=f"BKS ({bks:.0f})")
    ax.set_title(title)
    ax.set_xlabel("Iteration")
    ax.set_ylabel("Tour Cost")
    ax.legend()
    return save_figure(fig, output_path)


def main() -> None:
    suite = load_standard_tsp_suite(["bayg29", "eil51", "berlin52", "st70", "kroA100"])
    berlin = next(inst for inst in suite if inst.name == "berlin52")

    # 1. Tabu tenure sensitivity on berlin52
    tenures = [7, 15, 25, 35]
    tenure_rows: list[BenchmarkRow] = []
    best_berlin_res = None
    for tenure in tenures:
        res = TabuSearchTSPSolver(iterations=500, tabu_tenure=tenure).solve(berlin)
        tenure_rows.append(
            BenchmarkRow(
                instance=berlin.name,
                algorithm=res.algorithm,
                objective=res.objective,
                bks=berlin.bks,
                gap_pct=res.gap_pct(berlin.bks),
                elapsed_ms=res.elapsed_ms,
            )
        )
        if best_berlin_res is None or res.objective < best_berlin_res.objective:
            best_berlin_res = res

    save_rows_csv(EXERCISE_DIR / "results" / "tenure_sensitivity.csv", [r.to_dict() for r in tenure_rows])
    assert best_berlin_res is not None
    plot_tabu_trajectory(
        best_berlin_res.history,
        best_berlin_res.metadata["current_history"],
        berlin.bks,
        EXERCISE_DIR / "figures" / "tabu_trajectory_berlin52.png",
        title=f"Tabu Search Trajectory on berlin52 ({best_berlin_res.algorithm})",
    )
    plot_tsp_tour(
        berlin,
        best_berlin_res.solution,
        EXERCISE_DIR / "figures" / "tour_berlin52_tabu.png",
        title=f"berlin52 — {best_berlin_res.algorithm} (Cost={best_berlin_res.objective:.0f})",
    )

    # 2. Multi-instance TSPLIB95 benchmark
    bench_rows: list[BenchmarkRow] = []
    for inst in suite:
        tenure = max(7, int(inst.dimension * 0.3))
        iters = 400 if inst.dimension <= 70 else 250
        res = TabuSearchTSPSolver(iterations=iters, tabu_tenure=tenure).solve(inst)
        bench_rows.append(
            BenchmarkRow(
                instance=inst.name,
                algorithm=res.algorithm,
                objective=res.objective,
                bks=inst.bks,
                gap_pct=res.gap_pct(inst.bks),
                elapsed_ms=res.elapsed_ms,
            )
        )
    save_rows_csv(EXERCISE_DIR / "results" / "tabu_tsplib.csv", [r.to_dict() for r in bench_rows])
    for r in bench_rows:
        print(f"{r.instance:<10} {r.algorithm:<34} cost={r.objective:>8.1f} gap={r.gap_pct:>6.2f}% ({r.elapsed_ms:.1f} ms)")


if __name__ == "__main__":
    main()
