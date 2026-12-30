"""Experiment runner for Activity 11 (04/pjs-top): PJS & BR-PJS for TOP."""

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
from src.grasp_pjs import BiasedSavingsSelector, GRASPPJSSolver, ValueRCLSelector

from shared.algorithms.top.parser import TOP_BKS, load_standard_top_suite
from shared.algorithms.top.pjs import ParallelJuanSavingsSolver
from shared.algorithms.top.plotting import plot_top_solution
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.randomization import DeterministicSampler, GeometricSampler


def plot_alpha_profile(alpha_means: dict[float, float], output_path: Path) -> Path:
    configure_plot_style()
    alphas = sorted(alpha_means)
    vals = [alpha_means[a] for a in alphas]
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    ax.plot(alphas, vals, "-o", color=PALETTE[0], linewidth=2.0)
    ax.set_title("PJS Sensitivity to Weight Parameter alpha (Mean % of BKS across 15 TOP Instances)")
    ax.set_xlabel("alpha (weight on distance saving vs. reward)")
    ax.set_ylabel("Mean Reward / BKS (%)")
    return save_figure(fig, output_path)


def plot_pjs_vs_brpjs(summary_rows: list[dict[str, object]], output_path: Path) -> Path:
    configure_plot_style()
    names = [str(r["instance"]) for r in summary_rows]
    pjs_r = [float(r["pjs_best_alpha_reward"]) for r in summary_rows]
    br_r = [float(r["br_pjs_reward"]) for r in summary_rows]
    grasp_r = [float(r["grasp_pjs_reward"]) for r in summary_rows]
    br_grasp_r = [float(r["br_grasp_pjs_reward"]) for r in summary_rows]
    bks_r = [float(r["bks"]) for r in summary_rows]

    x = np.arange(len(names))
    w = 0.17
    fig, ax = plt.subplots(figsize=(12.0, 4.6))
    ax.bar(x - 2 * w, pjs_r, w, label="Deterministic PJS (best alpha)", color=PALETTE[0])
    ax.bar(x - w, br_r, w, label="BR-PJS (beta=0.30)", color=PALETTE[1])
    ax.bar(x, grasp_r, w, label="GRASP-PJS (Optional)", color=PALETTE[4])
    ax.bar(x + w, br_grasp_r, w, label="BR-GRASP-PJS (Optional)", color=PALETTE[2])
    ax.bar(x + 2 * w, bks_r, w, label="Published BKS", color=PALETTE[7], alpha=0.65)
    ax.set_title("Team Orienteering Problem — PJS, BR-PJS, GRASP-PJS & BR-GRASP-PJS vs. BKS")
    ax.set_ylabel("Collected Reward")
    ax.set_xticks(x, names, rotation=30, ha="right")
    ax.legend(ncol=3, fontsize=8)
    return save_figure(fig, output_path)


def main() -> None:
    suite = load_standard_top_suite(list(TOP_BKS))
    alphas = [round(a, 1) for a in np.linspace(0.0, 1.0, 11)]

    alpha_scores: dict[float, list[float]] = {a: [] for a in alphas}
    summary_rows: list[dict[str, object]] = []

    for inst in suite:
        # 1. Default alpha=0.7 from slide 33
        res_07 = ParallelJuanSavingsSolver(alpha=0.7, sampler=DeterministicSampler()).solve(inst)

        # 2. Sweep alpha in [0, 1]
        best_det = res_07
        best_alpha = 0.7
        for a in alphas:
            r = ParallelJuanSavingsSolver(alpha=a, sampler=DeterministicSampler()).solve(inst)
            if inst.bks and inst.bks > 0:
                alpha_scores[a].append(100.0 * r.objective / inst.bks)
            if r.objective > best_det.objective:
                best_det = r
                best_alpha = a

        # 3. Biased-Randomized PJS
        br_res = ParallelJuanSavingsSolver(
            alpha=best_alpha,
            sampler=GeometricSampler(beta=0.30),
            iterations=300,
        ).solve(inst, rng=np.random.default_rng(42))

        # 4. Optional #1: Classical GRASP-PJS (Value RCL + TOP Local Search)
        grasp_res = GRASPPJSSolver(
            selector=ValueRCLSelector(rcl_alpha=0.20),
            alpha=best_alpha,
            iterations=80,
        ).solve(inst, rng=np.random.default_rng(42))

        # 5. Optional #2: Biased-Randomized GRASP-PJS (Geometric BR + TOP Local Search)
        br_grasp_res = GRASPPJSSolver(
            selector=BiasedSavingsSelector(GeometricSampler(beta=0.20)),
            alpha=best_alpha,
            iterations=80,
        ).solve(inst, rng=np.random.default_rng(42))

        gap_07 = res_07.gap_pct(inst.bks, maximize=True)
        gap_det = best_det.gap_pct(inst.bks, maximize=True)
        gap_br = br_res.gap_pct(inst.bks, maximize=True)
        gap_grasp = grasp_res.gap_pct(inst.bks, maximize=True)
        gap_br_grasp = br_grasp_res.gap_pct(inst.bks, maximize=True)

        summary_rows.append(
            {
                "instance": inst.name,
                "nodes": inst.dimension,
                "fleet": inst.fleet_size,
                "tmax": inst.tmax,
                "bks": int(inst.bks) if inst.bks is not None else "",
                "pjs_a07_reward": int(res_07.objective),
                "pjs_a07_gap_pct": round(gap_07, 2) if gap_07 is not None else "",
                "best_alpha": best_alpha,
                "pjs_best_alpha_reward": int(best_det.objective),
                "pjs_best_alpha_gap_pct": round(gap_det, 2) if gap_det is not None else "",
                "br_pjs_reward": int(br_res.objective),
                "br_pjs_gap_pct": round(gap_br, 2) if gap_br is not None else "",
                "br_pjs_ms": round(br_res.elapsed_ms, 2),
                "grasp_pjs_reward": int(grasp_res.objective),
                "grasp_pjs_gap_pct": round(gap_grasp, 2) if gap_grasp is not None else "",
                "grasp_pjs_ms": round(grasp_res.elapsed_ms, 2),
                "br_grasp_pjs_reward": int(br_grasp_res.objective),
                "br_grasp_pjs_gap_pct": round(gap_br_grasp, 2) if gap_br_grasp is not None else "",
                "br_grasp_pjs_ms": round(br_grasp_res.elapsed_ms, 2),
            }
        )

        if inst.name in ("p1.2.r", "p2.2.k", "p3.2.l"):
            plot_top_solution(
                inst,
                br_grasp_res.solution,
                EXERCISE_DIR / "figures" / f"top_routes_{inst.name}.png",
            )

    save_rows_csv(EXERCISE_DIR / "results" / "pjs_top_results.csv", summary_rows)
    alpha_means = {a: float(np.mean(vals)) for a, vals in alpha_scores.items() if vals}
    plot_alpha_profile(alpha_means, EXERCISE_DIR / "figures" / "pjs_alpha_sensitivity.png")
    plot_pjs_vs_brpjs(summary_rows, EXERCISE_DIR / "figures" / "pjs_vs_brpjs.png")

    print(
        f"{'Instance':<9} {'BKS':>5} {'PJS(a*)':>8} {'BR-PJS':>7} "
        f"{'GRASP':>7} {'GapG%':>6} {'BR-GRASP':>9} {'GapBG%':>7} {'ms':>7}"
    )
    print("-" * 74)
    for r in summary_rows:
        print(
            f"{r['instance']:<9} {r['bks']:>5} {r['pjs_best_alpha_reward']:>8} "
            f"{r['br_pjs_reward']:>7} {r['grasp_pjs_reward']:>7} {r['grasp_pjs_gap_pct']:>6} "
            f"{r['br_grasp_pjs_reward']:>9} {r['br_grasp_pjs_gap_pct']:>7} {r['br_grasp_pjs_ms']:>7}"
        )
    print("-" * 74)
    print(
        f"Mean Gaps: PJS(0.7)={np.mean([float(r['pjs_a07_gap_pct']) for r in summary_rows]):.2f}% | "
        f"PJS(a*)={np.mean([float(r['pjs_best_alpha_gap_pct']) for r in summary_rows]):.2f}% | "
        f"BR-PJS={np.mean([float(r['br_pjs_gap_pct']) for r in summary_rows]):.2f}% | "
        f"GRASP-PJS={np.mean([float(r['grasp_pjs_gap_pct']) for r in summary_rows]):.2f}% | "
        f"BR-GRASP-PJS={np.mean([float(r['br_grasp_pjs_gap_pct']) for r in summary_rows]):.2f}%"
    )


if __name__ == "__main__":
    main()
