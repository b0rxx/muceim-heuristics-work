"""Experiment runner for Activity 15 (06/grasp-ils-bra): Ablation CWS -> BR-CWS -> BR-ILS."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR) not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR))

import matplotlib.pyplot as plt
import numpy as np
from src.br_ils import BRILSCVRPSolver

from shared.algorithms.tsp.plotting import plot_convergence
from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.algorithms.vrp.plotting import plot_cvrp_solution
from shared.algorithms.vrp.savings import ClarkeWrightSolver
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.randomization import DeterministicSampler, GeometricSampler
from shared.core.results import BenchmarkRow


def plot_ablation_bars(rows: list[BenchmarkRow], output_path: Path) -> Path:
    configure_plot_style()
    instances = list(dict.fromkeys(r.instance for r in rows))
    algos = list(dict.fromkeys(r.algorithm for r in rows))
    x = np.arange(len(instances))
    width = 0.26

    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    for idx, algo in enumerate(algos):
        sub = {r.instance: r.gap_pct or 0.0 for r in rows if r.algorithm == algo}
        gaps = [sub[name] for name in instances]
        ax.bar(x + (idx - 1) * width, gaps, width, label=algo, color=PALETTE[idx])

    ax.set_title("Ablation Study on CVRP Benchmarks: CWS -> BR-CWS -> BR-ILS (% Gap vs. BKS)")
    ax.set_ylabel("Gap vs. BKS (%)")
    ax.set_xticks(x, instances, rotation=25, ha="right")
    ax.legend()
    return save_figure(fig, output_path)


def main() -> None:
    target_names = ["A-n32-k5", "A-n38-k5", "A-n55-k9", "A-n60-k9", "A-n80-k10", "B-n50-k7", "E-n51-k5"]
    suite = load_standard_cvrp_suite(target_names, rounded_dist=False)

    solvers = [
        ClarkeWrightSolver(sampler=DeterministicSampler(), iterations=1),
        ClarkeWrightSolver(sampler=GeometricSampler(beta=0.28), iterations=300),
        BRILSCVRPSolver(iterations=70, beta=0.28, destroy_fraction=0.40),
    ]

    rows: list[BenchmarkRow] = []
    for inst in suite:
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
            if inst.name in ("A-n32-k5", "A-n80-k10") and isinstance(solver, BRILSCVRPSolver):
                plot_cvrp_solution(
                    inst,
                    res.solution,
                    EXERCISE_DIR / "figures" / f"br_ils_{inst.name}.png",
                )
            if inst.name == "A-n80-k10" and isinstance(solver, BRILSCVRPSolver):
                plot_convergence(
                    {solver.name: res.history},
                    EXERCISE_DIR / "figures" / "br_ils_convergence_A-n80-k10.png",
                    title="BR-ILS Convergence on A-n80-k10",
                    bks=inst.bks,
                    ylabel="Total Route Cost",
                )

    save_rows_csv(EXERCISE_DIR / "results" / "ablation_cvrp.csv", [r.to_dict() for r in rows])
    plot_ablation_bars(rows, EXERCISE_DIR / "figures" / "ablation_gaps.png")
    for r in rows:
        print(f"{r.instance:<10} {r.algorithm:<40} cost={r.objective:>8.2f} gap={r.gap_pct:>6.2f}% ({r.elapsed_ms:.1f} ms)")


if __name__ == "__main__":
    main()
