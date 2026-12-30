"""Activity 7 (03a/bra-tsp): does rotating the start city help? Same 800 iterations, 30 seeds per instance."""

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
from src.bra_tsp import BiasedRandomizedTSPSolver

from shared.algorithms.tsp.models import TSPInstance
from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.core.io import save_rows_csv
from shared.core.randomization import DeterministicSampler, GeometricSampler

SEEDS = range(30)


def gaps(task: tuple[TSPInstance, int]) -> tuple[float, float]:
    inst, seed = task
    rotating, fixed = (
        BiasedRandomizedTSPSolver(GeometricSampler(beta=0.90), iterations=800, vary_start_city=vary)
        .solve(inst, rng=np.random.default_rng(seed))
        .gap_pct(inst.bks)
        for vary in (True, False)
    )
    return rotating, fixed


def main() -> None:
    suite = load_standard_tsp_suite(["bayg29", "eil51", "berlin52", "st70", "kroA100"])
    rows: list[dict[str, object]] = []
    with ProcessPoolExecutor() as pool:
        for inst in suite:
            rotating, fixed = np.mean(list(pool.map(gaps, [(inst, s) for s in SEEDS])), axis=0)
            nn_all = BiasedRandomizedTSPSolver(DeterministicSampler(), iterations=inst.dimension).solve(inst)
            rows.append(
                {
                    "instance": inst.name,
                    "seeds": len(SEEDS),
                    "rotating_gap_pct": round(rotating, 2),
                    "fixed_gap_pct": round(fixed, 2),
                    "nn_all_starts_gap_pct": round(nn_all.gap_pct(inst.bks), 2),
                }
            )
    save_rows_csv(EXERCISE_DIR / "results" / "start_city.csv", rows)
    for r in rows:
        print(r)
    print({k: round(float(np.mean([r[k] for r in rows])), 2) for k in rows[0] if k.endswith("pct")})


if __name__ == "__main__":
    main()
