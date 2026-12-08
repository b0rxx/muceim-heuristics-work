"""Experiment runner for Activity 6 (03a/bra-analysis): How BR enhances constructive CWS."""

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
from shared.algorithms.vrp.savings import ClarkeWrightSolver, build_savings_list
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.randomization import DeterministicSampler, GeometricSampler, UniformSampler


def sample_cost_distribution(inst, sampler, n_runs: int, seed: int) -> list[float]:
    rng = np.random.default_rng(seed)
    solver = ClarkeWrightSolver(sampler=sampler, iterations=1)
    base_savings = build_savings_list(inst)
    return [solver._construct_once(inst, base_savings, rng).total_cost for _ in range(n_runs)]


def plot_br_distribution(
    inst_name: str,
    det_cost: float,
    bks: float | None,
    distributions: dict[str, list[float]],
    output_path: Path,
) -> Path:
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(9.0, 4.8))
    labels = list(distributions.keys())
    data = [distributions[k] for k in labels]
    bp = ax.boxplot(data, tick_labels=labels, patch_artist=True, showmeans=True)
    for idx, patch in enumerate(bp["boxes"]):
        patch.set_facecolor(PALETTE[idx % len(PALETTE)])
        patch.set_alpha(0.55)

    ax.axhline(det_cost, color=PALETTE[1], linestyle="--", linewidth=1.6, label=f"Deterministic CWS ({det_cost:.1f})")
    if bks is not None:
        ax.axhline(bks, color="#222222", linestyle=":", linewidth=1.4, label=f"BKS ({bks:.0f})")
    ax.set_title(f"Biased Randomization vs. Deterministic & Uniform Savings ({inst_name}, 250 runs)")
    ax.set_ylabel("Total CVRP Route Cost")
    ax.legend(loc="upper left")
    return save_figure(fig, output_path)


def main() -> None:
    suite = load_standard_cvrp_suite(["A-n32-k5", "A-n60-k9", "A-n80-k10", "E-n51-k5"], rounded_dist=False)
    samplers = [
        ("BR (beta=0.15)", GeometricSampler(beta=0.15)),
        ("BR (beta=0.30)", GeometricSampler(beta=0.30)),
        ("BR (beta=0.50)", GeometricSampler(beta=0.50)),
        ("Uniform", UniformSampler()),
    ]

    summary_rows: list[dict[str, object]] = []
    for inst in suite:
        det_res = ClarkeWrightSolver(sampler=DeterministicSampler(), iterations=1).solve(inst)
        distributions: dict[str, list[float]] = {}

        for label, sampler in samplers:
            costs = sample_cost_distribution(inst, sampler, n_runs=250, seed=42)
            distributions[label] = costs
            best_c = float(np.min(costs))
            improv = 100.0 * (det_res.objective - best_c) / det_res.objective
            summary_rows.append(
                {
                    "instance": inst.name,
                    "method": label,
                    "det_cws_cost": round(det_res.objective, 2),
                    "best_cost": round(best_c, 2),
                    "mean_cost": round(float(np.mean(costs)), 2),
                    "std_cost": round(float(np.std(costs)), 2),
                    "bks": int(inst.bks) if inst.bks is not None else "",
                    "improv_over_det_pct": round(improv, 2),
                    "pct_runs_beating_det": round(100.0 * sum(c < det_res.objective for c in costs) / len(costs), 1),
                }
            )

        if inst.name in ("A-n32-k5", "A-n80-k10"):
            plot_br_distribution(
                inst.name,
                det_res.objective,
                inst.bks,
                distributions,
                EXERCISE_DIR / "figures" / f"br_distribution_{inst.name}.png",
            )

    save_rows_csv(EXERCISE_DIR / "results" / "br_enhancement_summary.csv", summary_rows)
    for row in summary_rows:
        print(
            f"{row['instance']:<10} {row['method']:<16} det={row['det_cws_cost']:>7.1f} "
            f"best={row['best_cost']:>7.1f} improv={row['improv_over_det_pct']:>+5.2f}%"
        )


if __name__ == "__main__":
    main()
