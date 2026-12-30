"""Activity 15 (06/grasp-ils-bra): acceptance rule and cache compared with equal iterations, 10 seeds."""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR) not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR))

import numpy as np
from src.br_ils import BRILSCVRPSolver, DemonCreditAcceptance, SimulatedAnnealingAcceptance

from shared.algorithms.vrp.models import CVRPInstance
from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.core.io import save_rows_csv

SEEDS = range(100, 110)
ACCEPTANCE = {"SA": SimulatedAnnealingAcceptance(initial_temp=15.0), "Demon": DemonCreditAcceptance()}


def gap(task: tuple[CVRPInstance, str, bool, int, int]) -> float:
    inst, rule, cache, iterations, seed = task
    solver = BRILSCVRPSolver(
        iterations=iterations, beta=0.28, destroy_fraction=0.40, acceptance=ACCEPTANCE[rule], use_route_cache=cache
    )
    return solver.solve(inst, rng=np.random.default_rng(seed)).gap_pct(inst.bks)


def main() -> None:
    suite = load_standard_cvrp_suite(["A-n32-k5", "A-n38-k5", "A-n55-k9", "A-n60-k9", "A-n80-k10", "B-n50-k7", "E-n51-k5"])
    rows: list[dict[str, object]] = []
    with ProcessPoolExecutor() as pool:
        for iterations in (70, 150):
            for rule in ACCEPTANCE:
                for cache in (False, True):
                    tasks = [(inst, rule, cache, iterations, s) for inst in suite for s in SEEDS]
                    mean = float(np.mean(list(pool.map(gap, tasks))))
                    rows.append({"iterations": iterations, "acceptance": rule, "cache": cache, "mean_gap_pct": round(mean, 2)})
                    print(rows[-1])
    save_rows_csv(EXERCISE_DIR / "results" / "equal_iterations.csv", rows)


if __name__ == "__main__":
    main()
