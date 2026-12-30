"""v1 contra v2 con el mismo tiempo de cálculo: v2 tarda más por construcción, así que v1 hace más construcciones.

    python equal_time.py   # → results/equal_time.csv (mejor DRC de 5 semillas; v2 con 100 construcciones, v1 con 151)
"""

import time
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np
from ablation import FULL_SAVINGS, FULL_SEARCH, VARIANTS, one_direction_savings
from main import DATA_DIR, N_ITER, RESULTS_DIR, SEEDS, P
from src.dynamic import d_br_cws as d
from src.dynamic.black_box import BlackBox
from src.dynamic.white_box import WhiteBox
from src.utils import cvrplib
from src.utils.output import write_csv

V1_ITERATIONS = 151


def run(task: tuple[str, tuple[str, int], int]) -> tuple[float, float]:
    name, (variant, iterations), seed = task
    both, two_opt = VARIANTS[variant]
    d.compute_savings = FULL_SAVINGS if both else one_direction_savings
    d.local_search = FULL_SEARCH if two_opt else lambda *_: None
    inst = cvrplib.read_instance(DATA_DIR / f"{name}.vrp")
    start = time.process_time()
    cost = d.multi_start(inst, P, iterations, seed, BlackBox(inst, seed), WhiteBox(inst.capacity)).cost
    return cost, time.process_time() - start


def main() -> None:
    methods = [("v1", V1_ITERATIONS), ("v2", N_ITER)]
    with ProcessPoolExecutor() as pool:
        out = np.array(list(pool.map(run, product(cvrplib.INSTANCES, methods, SEEDS))))
    out = out.reshape(len(cvrplib.INSTANCES), 2, len(SEEDS), 2)
    best, seconds = out[..., 0].min(axis=2), out[..., 1].sum(axis=2)
    rows = [
        {
            "instance": name,
            "v1": round(b[0], 2),
            "v2": round(b[1], 2),
            "v2_vs_v1_pct": round(100 * (b[1] / b[0] - 1), 2),
            "v1_s": round(s[0], 2),
            "v2_s": round(s[1], 2),
        }
        for name, b, s in zip(cvrplib.INSTANCES, best, seconds, strict=True)
    ]
    write_csv(rows, RESULTS_DIR / "equal_time.csv")
    change = [r["v2_vs_v1_pct"] for r in rows]
    wins = int(np.sum(out[:, 1, :, 0] < out[:, 0, :, 0]))
    print(f"mean {np.mean(change):.2f} % (from {max(change)} to {min(change)}), v2 wins {wins} of {len(rows) * len(SEEDS)} runs")
    print(f"total time v1 {seconds[:, 0].sum():.0f} s, v2 {seconds[:, 1].sum():.0f} s")


if __name__ == "__main__":
    main()
