"""Experiment runner for Activity 9 (03c/bra-selected-app): SR-GCWS-CS for CVRP."""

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
from src.br_cws_cache import CachedBRCWSSolver

from shared.algorithms.tsp.plotting import plot_convergence
from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.algorithms.vrp.plotting import plot_cvrp_solution
from shared.algorithms.vrp.savings import ClarkeWrightSolver
from shared.core.io import save_rows_csv
from shared.core.randomization import DeterministicSampler, GeometricSampler
from shared.core.results import BenchmarkRow


def main() -> None:
    target_names = ["A-n32-k5", "A-n38-k5", "A-n55-k9", "A-n60-k9", "A-n80-k10", "B-n50-k7", "E-n51-k5", "E-n101-k14"]
    suite = load_standard_cvrp_suite(target_names, rounded_dist=False)

    solvers = [
        ClarkeWrightSolver(sampler=DeterministicSampler(), iterations=1),
        ClarkeWrightSolver(sampler=GeometricSampler(beta=0.25), iterations=400),
        CachedBRCWSSolver(sampler=GeometricSampler(beta=0.25), iterations=400),
    ]

    rows: list[BenchmarkRow] = []
    for inst in suite:
        curves: dict[str, tuple[tuple[int, float], ...]] = {}
        for solver in solvers:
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
                    notes=f"routes={res.solution.num_routes}",
                )
            )
            if res.history:
                curves[solver.name] = res.history
            if inst.name in ("A-n80-k10", "E-n51-k5") and isinstance(solver, CachedBRCWSSolver):
                plot_cvrp_solution(
                    inst,
                    res.solution,
                    EXERCISE_DIR / "figures" / f"sr_gcws_{inst.name}.png",
                )
        if inst.name == "A-n80-k10":
            plot_convergence(
                curves,
                EXERCISE_DIR / "figures" / "convergence_A-n80-k10.png",
                title="BR-CWS vs. SR-GCWS-CS Convergence on A-n80-k10",
                bks=inst.bks,
                ylabel="Total Route Cost",
            )

    save_rows_csv(EXERCISE_DIR / "results" / "sr_gcws_benchmark.csv", [r.to_dict() for r in rows])
    for r in rows:
        print(f"{r.instance:<11} {r.algorithm:<44} cost={r.objective:>8.2f} gap={r.gap_pct:>6.2f}% ({r.elapsed_ms:.1f} ms)")


if __name__ == "__main__":
    main()
