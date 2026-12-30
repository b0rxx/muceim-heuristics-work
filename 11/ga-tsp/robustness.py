"""Activity 26 (11/ga-tsp): how often does one run find the optimum of bayg29? The two best tuned settings, 30 new seeds."""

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
from src.tsp_ga import DEAPTSPSolver, GATSPConfig

from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.core.io import save_rows_csv

SEEDS = range(100, 130)
COMMON = {"population_size": 300, "max_generations": 200, "p_crossover": 0.9, "hall_of_fame_size": 30, "use_elitism": True}
CONFIGS = {
    "tuned_pop300_tourn2": GATSPConfig(p_mutation=0.20, indpb=0.04, tournament_size=2, **COMMON),
    "tuned_pop300_tourn3": GATSPConfig(p_mutation=0.15, indpb=0.05, tournament_size=3, **COMMON),
}


def cost(task: tuple[str, int]) -> float:
    config, seed = task
    bayg29 = load_standard_tsp_suite(["bayg29"])[0]
    return DEAPTSPSolver(CONFIGS[config]).solve(bayg29, rng=np.random.default_rng(seed)).objective


def main() -> None:
    bks = load_standard_tsp_suite(["bayg29"])[0].bks
    rows: list[dict[str, object]] = []
    with ProcessPoolExecutor() as pool:
        for config in CONFIGS:
            costs = np.array(list(pool.map(cost, [(config, s) for s in SEEDS])))
            rows.append(
                {
                    "config": config,
                    "seeds": len(SEEDS),
                    "optimum_found": int(np.sum(costs <= bks)),
                    "mean_cost": round(float(costs.mean()), 1),
                    "mean_gap_pct": round(100.0 * (float(costs.mean()) - bks) / bks, 2),
                }
            )
            print(rows[-1])
    save_rows_csv(EXERCISE_DIR / "results" / "seed_success.csv", rows)


if __name__ == "__main__":
    main()
