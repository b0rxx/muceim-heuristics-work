"""Experiment runner for Activity 1 (01a/portfolio-qp): Markowitz QP efficient frontiers for port1-port5."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np

from shared.algorithms.portfolio.benchmark import frontier_deviation
from shared.algorithms.portfolio.parser import load_benchmark_frontier, load_standard_portfolio_suite
from shared.algorithms.portfolio.plotting import plot_frontier_grid
from shared.algorithms.portfolio.qp import HiGHSBackend, MarkowitzFrontierSolver, OSQPBackend, QPBackend
from shared.core.io import PORTFOLIO_DATA_DIR, save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

N_POINTS = 100
REPETITIONS = 5
BACKENDS: dict[str, type[QPBackend]] = {"OSQP": OSQPBackend, "HiGHS": HiGHSBackend}
INSTANCE_LABELS = {
    "port1": "Hang Seng",
    "port2": "DAX",
    "port3": "FTSE",
    "port4": "S&P",
    "port5": "Nikkei",
}


def plot_solver_times(rows: list[dict[str, object]], output_path: Path) -> Path:
    configure_plot_style()
    names = sorted({str(r["instance"]) for r in rows})
    x = np.arange(len(names))
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
    for k, backend in enumerate(BACKENDS):
        sub = {str(r["instance"]): r for r in rows if r["backend"] == backend}
        axes[0].bar(x + (k - 0.5) * 0.38, [float(sub[n]["total_ms"]) for n in names], 0.38, color=PALETTE[k], label=backend)
        axes[1].bar(x + (k - 0.5) * 0.38, [float(sub[n]["ms_per_qp"]) for n in names], 0.38, color=PALETTE[k], label=backend)
    for ax, title in zip(axes, ("Total frontier time (99 QPs + vertex)", "Mean time per QP"), strict=True):
        ax.set_yscale("log")
        ax.set_xticks(x, [f"{n}\n({INSTANCE_LABELS[n]})" for n in names])
        ax.set_ylabel("Time (ms, log scale)")
        ax.set_title(title)
        ax.legend()
    return save_figure(fig, output_path)


def main() -> None:
    suite = load_standard_portfolio_suite()
    summary: list[dict[str, object]] = []
    panels = []

    for inst in suite:
        bench = load_benchmark_frontier(PORTFOLIO_DATA_DIR / f"portf{inst.name.removeprefix('port')}.txt")
        variances_by_backend: dict[str, np.ndarray] = {}
        frontier_points = None

        for backend_name, backend_cls in BACKENDS.items():
            totals: list[float] = []
            for _ in range(REPETITIONS):
                # Fresh backend per repetition so that model set-up is included in the timing.
                res = MarkowitzFrontierSolver(backend_cls(), n_points=N_POINTS).solve(inst)
                res.solution.validate(inst)
                totals.append(res.elapsed_ms)
            points = res.solution.points(inst)
            variances_by_backend[backend_name] = np.array([p.variance for p in points])
            dev = frontier_deviation(points, bench)
            total_ms = float(np.mean(totals))
            n_qps = int(res.metadata["n_qps"])  # the max-return vertex is analytic, not a QP
            summary.append(
                {
                    "instance": inst.name,
                    "n_assets": inst.n_assets,
                    "backend": backend_name,
                    "n_points": len(points),
                    "total_ms": round(total_ms, 3),
                    "n_qps": n_qps,
                    "ms_per_qp": round(total_ms / n_qps, 3),
                    "repetitions": REPETITIONS,
                    "mean_abs_dev_variance": f"{dev.mean_abs:.3e}",
                    "max_abs_dev_variance": f"{dev.max_abs:.3e}",
                    "mean_rel_dev_pct": f"{dev.mean_rel_pct:.3e}",
                    "max_rel_dev_pct": f"{dev.max_rel_pct:.3e}",
                    "max_obj_diff_osqp_highs": "",
                }
            )
            if backend_name == "OSQP":
                frontier_points = points
                save_rows_csv(
                    EXERCISE_DIR / "results" / f"frontier_{inst.name}.csv",
                    [
                        {"expected_return": f"{p.expected_return:.8f}", "variance": f"{p.variance:.10f}",
                         "std_dev": f"{p.std_dev:.8f}"}
                        for p in points
                    ],
                )

        max_diff = float(np.max(np.abs(variances_by_backend["OSQP"] - variances_by_backend["HiGHS"])))
        for row in summary[-len(BACKENDS):]:
            row["max_obj_diff_osqp_highs"] = f"{max_diff:.3e}"
        assert frontier_points is not None
        panels.append((f"{inst.name} — {INSTANCE_LABELS[inst.name]} ({inst.n_assets} assets)", frontier_points, bench))

    save_rows_csv(EXERCISE_DIR / "results" / "frontier_summary.csv", summary)
    plot_frontier_grid(panels, EXERCISE_DIR / "figures" / "frontiers_all.png")
    plot_solver_times(summary, EXERCISE_DIR / "figures" / "solver_times.png")

    print(f"{'Instance':<8} {'N':>4} {'Backend':<6} {'Total(ms)':>10} {'ms/QP':>8} {'MeanDev%':>9} {'MaxDev%':>9} {'|OSQP-HiGHS|':>13}")
    print("-" * 74)
    for r in summary:
        print(
            f"{r['instance']:<8} {r['n_assets']:>4} {r['backend']:<6} {r['total_ms']:>10.2f} {r['ms_per_qp']:>8.3f} "
            f"{r['mean_rel_dev_pct']:>9} {r['max_rel_dev_pct']:>9} {r['max_obj_diff_osqp_highs']:>13}"
        )


if __name__ == "__main__":
    main()
