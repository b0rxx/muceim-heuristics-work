"""Activity 27 (11/ga-vrp-deap): the BR-CWS-seeded CVRP GA against BR-CWS alone with the same running time, 10 seeds."""

from __future__ import annotations

import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR) not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR))

import numpy as np
from src.cvrp_deap import DEAPCVRPConfig, DEAPCVRPSolver

from shared.algorithms.vrp.models import CVRPInstance
from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.algorithms.vrp.savings import ClarkeWrightSolver
from shared.core.io import save_rows_csv
from shared.core.randomization import GeometricSampler

SEEDS = range(100, 110)
SEEDED_GA = DEAPCVRPConfig(
    population_size=260,
    max_generations=280,
    p_crossover=0.90,
    p_mutation=0.25,
    indpb=0.04,
    tournament_size=3,
    hall_of_fame_size=26,
    lagrange_lambda=120.0,
    extra_vehicles=2,
    br_cws_seed_fraction=0.15,
    polish_two_opt=True,
)


def gaps(task: tuple[CVRPInstance, int]) -> tuple[float, float]:
    inst, seed = task
    ga = DEAPCVRPSolver(SEEDED_GA).solve(inst, rng=np.random.default_rng(seed))
    rng = np.random.default_rng(1000 + seed)
    br_cws = ClarkeWrightSolver(sampler=GeometricSampler(beta=0.30), iterations=20)
    best = float("inf")
    start = time.perf_counter()
    while (time.perf_counter() - start) * 1000.0 < ga.elapsed_ms:
        best = min(best, br_cws.solve(inst, rng=rng).objective)
    return ga.gap_pct(inst.bks), 100.0 * (best - inst.bks) / inst.bks


def main() -> None:
    suite = load_standard_cvrp_suite(["E-n22-k4", "A-n32-k5", "B-n35-k5", "A-n38-k5"])
    rows: list[dict[str, object]] = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        for inst in suite:
            result = np.array(list(pool.map(gaps, [(inst, s) for s in SEEDS])))
            ga, br = result[:, 0], result[:, 1]
            rows.append(
                {
                    "instance": inst.name,
                    "runs": len(SEEDS),
                    "seeded_ga_mean_gap_pct": round(float(ga.mean()), 2),
                    "br_cws_mean_gap_pct": round(float(br.mean()), 2),
                    "br_cws_better": int(np.sum(br < ga - 1e-9)),
                    "br_cws_equal": int(np.sum(np.abs(br - ga) <= 1e-9)),
                }
            )
            print(rows[-1])
    save_rows_csv(EXERCISE_DIR / "results" / "cvrp_equal_time.csv", rows)


if __name__ == "__main__":
    main()
