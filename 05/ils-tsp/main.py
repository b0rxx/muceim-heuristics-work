"""Experiment runner for Activity 12 (05/ils-tsp): ILS for TSP on TSPLIB95."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR) not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR))

import numpy as np
from src.ils_tsp import ILSTSPSolver

from shared.algorithms.tsp.local_search import (
    DoubleBridgePerturbation,
    StochasticTwoOptSearch,
    TwoOptLocalSearch,
)
from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.algorithms.tsp.plotting import plot_convergence, plot_tsp_tour
from shared.core.io import save_rows_csv
from shared.core.results import BenchmarkRow


def main() -> None:
    suite = load_standard_tsp_suite(["bayg29", "eil51", "berlin52", "st70", "kroA100"])
    berlin = next(inst for inst in suite if inst.name == "berlin52")

    variants = [
        ILSTSPSolver(
            iterations=250,
            local_search=StochasticTwoOptSearch(max_no_improv=50),
            perturbation=DoubleBridgePerturbation(),
        ),
        ILSTSPSolver(
            iterations=250,
            local_search=TwoOptLocalSearch(first_improvement=True),
            perturbation=DoubleBridgePerturbation(),
        ),
        ILSTSPSolver(
            iterations=250,
            local_search=TwoOptLocalSearch(first_improvement=True),
            perturbation=DoubleBridgePerturbation(),
            sa_acceptance_temp=25.0,
        ),
    ]

    curves: dict[str, tuple[tuple[int, float], ...]] = {}
    best_berlin_res = None
    for solver in variants:
        res = solver.solve(berlin, rng=np.random.default_rng(42))
        curves[solver.name] = res.history
        if best_berlin_res is None or res.objective < best_berlin_res.objective:
            best_berlin_res = res

    plot_convergence(
        curves,
        EXERCISE_DIR / "figures" / "ils_convergence_berlin52.png",
        title="ILS Variants Convergence on berlin52 (250 iterations)",
        bks=berlin.bks,
        log_x=True,
    )
    assert best_berlin_res is not None
    plot_tsp_tour(
        berlin,
        best_berlin_res.solution,
        EXERCISE_DIR / "figures" / "tour_berlin52_ils.png",
        title=f"berlin52 — {best_berlin_res.algorithm} (Cost={best_berlin_res.objective:.0f})",
    )

    rows: list[BenchmarkRow] = []
    for inst in suite:
        for solver in variants:
            res = solver.solve(inst, rng=np.random.default_rng(42))
            rows.append(
                BenchmarkRow(
                    instance=inst.name,
                    algorithm=solver.name,
                    objective=res.objective,
                    bks=inst.bks,
                    gap_pct=res.gap_pct(inst.bks),
                    elapsed_ms=res.elapsed_ms,
                    seed=42,
                )
            )
    save_rows_csv(EXERCISE_DIR / "results" / "ils_tsplib.csv", [r.to_dict() for r in rows])
    for r in rows:
        print(f"{r.instance:<10} {r.algorithm:<54} cost={r.objective:>8.1f} gap={r.gap_pct:>6.2f}% ({r.elapsed_ms:.1f} ms)")


if __name__ == "__main__":
    main()
