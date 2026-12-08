"""Experiment runner for Activity 5 (02b/cws-vrp): Clarke & Wright Savings for CVRP."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np

from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.algorithms.vrp.plotting import plot_cvrp_solution
from shared.algorithms.vrp.savings import ClarkeWrightSolver
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.randomization import DeterministicSampler
from shared.core.results import BenchmarkRow

# Published JORS / Juan et al. reference CWS values (continuous Euclidean distances)
JORS_CWS_REF: dict[str, float] = {
    "A-n32-k5": 843.69,
    "A-n38-k5": 768.25,
    "A-n55-k9": 1102.67,
    "A-n60-k9": 1419.50,
    "A-n61-k9": 1100.37,
    "A-n65-k9": 1246.30,
    "A-n80-k10": 1860.94,
    "E-n22-k4": 388.77,
    "E-n51-k5": 584.64,
    "E-n101-k14": 1134.81,
}


def plot_cws_vs_bks(rows: list[BenchmarkRow], output_path: Path) -> Path:
    configure_plot_style()
    names = [r.instance for r in rows]
    gaps = [r.gap_pct or 0.0 for r in rows]
    x = np.arange(len(names))

    fig, ax = plt.subplots(figsize=(10.5, 4.4))
    ax.bar(x, gaps, color=PALETTE[0], width=0.6)
    ax.axhline(float(np.mean(gaps)), color=PALETTE[1], linestyle="--", linewidth=1.4, label=f"Mean gap ({np.mean(gaps):.2f}%)")
    ax.set_title("Classical Clarke & Wright Savings — Gap vs. CVRPLIB BKS (%)")
    ax.set_ylabel("Gap (%)")
    ax.set_xticks(x, names, rotation=30, ha="right")
    ax.legend()
    return save_figure(fig, output_path)


def main() -> None:
    target_names = [
        "A-n32-k5",
        "A-n38-k5",
        "A-n55-k9",
        "A-n60-k9",
        "A-n61-k9",
        "A-n65-k9",
        "A-n80-k10",
        "B-n35-k5",
        "B-n50-k7",
        "B-n78-k10",
        "E-n22-k4",
        "E-n51-k5",
        "E-n101-k14",
    ]
    suite = load_standard_cvrp_suite(target_names, rounded_dist=False)
    solver = ClarkeWrightSolver(sampler=DeterministicSampler(), iterations=1)

    rows: list[BenchmarkRow] = []
    comparison_table: list[dict[str, object]] = []
    featured = {"A-n32-k5", "A-n80-k10", "E-n51-k5"}

    for inst in suite:
        res = solver.solve(inst)
        timings = [res.elapsed_ms] + [solver.solve(inst).elapsed_ms for _ in range(4)]
        avg_ms = float(np.mean(timings))
        gap = res.gap_pct(inst.bks)
        rows.append(
            BenchmarkRow(
                instance=inst.name,
                algorithm=solver.name,
                objective=res.objective,
                bks=inst.bks,
                gap_pct=gap,
                elapsed_ms=avg_ms,
                notes=f"routes={res.solution.num_routes}",
            )
        )
        jors_val = JORS_CWS_REF.get(inst.name)
        comparison_table.append(
            {
                "instance": inst.name,
                "customers": inst.num_customers,
                "capacity": int(inst.capacity),
                "routes": res.solution.num_routes,
                "cws_cost": round(res.objective, 2),
                "jors_cws_ref": jors_val if jors_val is not None else "",
                "bks": int(inst.bks) if inst.bks is not None else "",
                "gap_vs_bks_pct": round(gap, 2) if gap is not None else "",
                "elapsed_ms": round(avg_ms, 3),
            }
        )
        if inst.name in featured:
            plot_cvrp_solution(
                inst,
                res.solution,
                EXERCISE_DIR / "figures" / f"routes_{inst.name}_cws.png",
            )

    save_rows_csv(EXERCISE_DIR / "results" / "jors_comparison.csv", comparison_table)
    plot_cws_vs_bks(rows, EXERCISE_DIR / "figures" / "cws_gap_summary.png")

    print(f"{'Instance':<12} {'Routes':>6} {'CWS Cost':>10} {'BKS':>7} {'Gap%':>7} {'Time(ms)':>9}")
    print("-" * 58)
    for item in comparison_table:
        print(
            f"{item['instance']:<12} {item['routes']:>6} {item['cws_cost']:>10.2f} "
            f"{str(item['bks']):>7} {str(item['gap_vs_bks_pct']):>6}% {item['elapsed_ms']:>9.3f}"
        )


if __name__ == "__main__":
    main()
