"""Activity 22a (10/deh): is the self-learned beta better than a well-chosen fixed one? beta = 0.8 on j60, same seeds as main.py."""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np

from shared.algorithms.rcpsp.deh import SelfLearningBRDEH
from shared.algorithms.rcpsp.parser import load_psplib_set
from shared.core.io import save_rows_csv

CHECKPOINTS = (1_000, 5_000)
SEEDS = range(8)
SOLVER = SelfLearningBRDEH(CHECKPOINTS[-1], CHECKPOINTS, adaptive=False, fixed_beta=0.8, label="fixed-beta-0.8")


load_set = cache(load_psplib_set)


def gaps(index: int) -> list[list[float]]:
    """Deviation (%) from the critical-path bound, one row per seed and one column per checkpoint."""
    inst = load_set("j60")[index]
    rows = []
    for seed in SEEDS:
        res = SOLVER.solve(inst, np.random.default_rng(1000 * index + seed))
        found = res.metadata["checkpoints"]
        rows.append([100.0 * (int(found.get(c, res.objective)) / inst.critical_path_length - 1.0) for c in CHECKPOINTS])
    return rows


def main() -> None:
    SOLVER.solve(load_psplib_set("j30")[0])  # compile the Numba kernels once before forking
    load_set("j60")  # download the set once before forking
    with ProcessPoolExecutor() as pool:
        table = np.array(list(pool.map(gaps, range(480), chunksize=4)))  # instance x seed x checkpoint
    rows = [
        {
            "variant": "BR-DEH fixed beta=0.8",
            "set": "j60",
            "iterations": c,
            "best_gap_pct": round(float(table[:, :, k].min(axis=1).mean()), 2),
            "avg_gap_pct": round(float(table[:, :, k].mean()), 2),
        }
        for k, c in enumerate(CHECKPOINTS)
    ]
    for row in rows:
        print(row)
    save_rows_csv(EXERCISE_DIR / "results" / "fixed_beta.csv", rows)


if __name__ == "__main__":
    main()
