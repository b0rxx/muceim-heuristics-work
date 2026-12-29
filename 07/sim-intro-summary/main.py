"""Experiment runner for Activity 16 (07/sim-intro-summary): reproduction of the worked examples of the two readings."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from shared.algorithms.simulation.statistics import anderson_darling, describe, mean_ci
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

# Raychaudhuri (2008), Table 1: weights (pounds) of 30 students.
WEIGHTS = (116.33, 128.17, 151.82, 161.36, 160.92, 101.52, 104.90, 196.93, 123.43, 180.91,
           129.50, 136.68, 135.48, 132.56, 162.19, 114.36, 192.11, 172.94, 165.28, 136.09,
           141.44, 152.64, 164.43, 156.87, 164.49, 147.95, 143.19, 176.94, 125.37, 197.85)
PAPER_WEIGHTS = {"normal_mean": 149.16, "normal_sd": 25.97, "lognormal_mu": 4.99, "lognormal_sigma": 0.18,
                 "ad_normal": 0.1763, "ad_lognormal": 0.1871}
# Raychaudhuri (2008), Table 2: 20 samples of a bimodal distribution, and Table 3 (bootstrap column).
BIMODAL = (7.58, -13.08, -13.70, -1.27, -17.03, 2.44, -15.56, -13.00, 3.79, 0.28,
           -2.16, -2.56, -3.84, -7.28, -8.18, -12.30, -18.32, 0.62, -4.45, -14.60)
PAPER_BOOTSTRAP = {"mean": -6.79, "median": -4.45, "std": 7.51, "min": -18.32, "max": 7.58, "std_error": 0.24}
BOOTSTRAP_SAMPLES = 1_000
# White and Ingalls (2015), Table 8: averages of 30 iterations of 100 rolls of two dice.
DICE_AVERAGES = (6.72, 6.75, 6.79, 7.13, 6.95, 6.95, 6.78, 7.17, 6.62, 7.13, 7.17, 7.26, 7.19, 6.96, 6.78,
                 7.14, 6.62, 6.81, 7.30, 6.92, 7.04, 7.12, 6.82, 7.29, 6.52, 6.80, 7.30, 7.17, 7.13, 6.68)
PAPER_DICE = {"mean": 6.967, "std": 0.22992, "lower": 6.8847, "upper": 7.0493}
DICE_ROLLS, DICE_REPLICATIONS, MAX_REPLICATIONS = 100, 30, 200
SEED = 2026


def weights_rows() -> list[dict[str, object]]:
    x = np.array(WEIGHTS)
    logs = np.log(x)
    mu, sd = x.mean(), x.std(ddof=1)
    mu_l, sd_l = logs.mean(), logs.std(ddof=1)
    ad_norm = anderson_darling(x, stats.norm(mu, sd).cdf)
    ad_logn = anderson_darling(x, stats.lognorm(sd_l, scale=np.exp(mu_l)).cdf)
    sd_mle = x.std(ddof=0)
    sd_l_mle = logs.std(ddof=0)
    ours = {"normal_mean": mu, "normal_sd": sd, "lognormal_mu": mu_l, "lognormal_sigma": sd_l,
            "ad_normal": ad_norm, "ad_lognormal": ad_logn}
    rows = [{"example": "weights", "quantity": k, "paper": v, "ours": round(float(ours[k]), 4)} for k, v in PAPER_WEIGHTS.items()]
    rows += [
        {"example": "weights", "quantity": "ad_normal_mle_sigma", "paper": "", "ours": round(anderson_darling(x, stats.norm(mu, sd_mle).cdf), 4)},
        {"example": "weights", "quantity": "ad_lognormal_mle_sigma", "paper": "",
         "ours": round(anderson_darling(x, stats.lognorm(sd_l_mle, scale=np.exp(mu_l)).cdf), 4)},
        {"example": "weights", "quantity": "shapiro_wilk_p", "paper": "", "ours": round(float(stats.shapiro(x).pvalue), 4)},
    ]
    return rows


def bootstrap_rows(rng: np.random.Generator) -> list[dict[str, object]]:
    sample = rng.choice(np.array(BIMODAL), size=BOOTSTRAP_SAMPLES, replace=True)
    ours, original = describe(sample), describe(BIMODAL)
    return [{"example": "bootstrap", "quantity": k, "paper": v, "ours": round(ours[k], 4)} for k, v in PAPER_BOOTSTRAP.items()] + [
        {"example": "bootstrap", "quantity": f"original_{k}", "paper": "", "ours": round(original[k], 4)} for k in ("mean", "median", "std")
    ]


def dice_rows(rng: np.random.Generator) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    paper_z, paper_t = mean_ci(DICE_AVERAGES, method="z"), mean_ci(DICE_AVERAGES, method="t")
    rolls = rng.integers(1, 7, size=(MAX_REPLICATIONS, DICE_ROLLS)) + rng.integers(1, 7, size=(MAX_REPLICATIONS, DICE_ROLLS))
    averages = rolls.mean(axis=1)
    ours = mean_ci(averages[:DICE_REPLICATIONS], method="t")
    rows = [
        {"example": "dice", "quantity": "table8_mean", "paper": PAPER_DICE["mean"], "ours": round(paper_z.mean, 4)},
        {"example": "dice", "quantity": "table8_std", "paper": PAPER_DICE["std"], "ours": round(paper_z.std, 5)},
        {"example": "dice", "quantity": "table8_ci_lower_z", "paper": PAPER_DICE["lower"], "ours": round(paper_z.lower, 4)},
        {"example": "dice", "quantity": "table8_ci_upper_z", "paper": PAPER_DICE["upper"], "ours": round(paper_z.upper, 4)},
        {"example": "dice", "quantity": "table8_ci_lower_t", "paper": "", "ours": round(paper_t.lower, 4)},
        {"example": "dice", "quantity": "table8_ci_upper_t", "paper": "", "ours": round(paper_t.upper, 4)},
        {"example": "dice", "quantity": "theoretical_std_of_average", "paper": "", "ours": round(float(np.sqrt(35 / 6 / DICE_ROLLS)), 5)},
        {"example": "dice", "quantity": "own30_mean", "paper": "", "ours": round(ours.mean, 4)},
        {"example": "dice", "quantity": "own30_ci_lower_t", "paper": "", "ours": round(ours.lower, 4)},
        {"example": "dice", "quantity": "own30_ci_upper_t", "paper": "", "ours": round(ours.upper, 4)},
    ]
    conv = []
    for r in range(2, MAX_REPLICATIONS + 1):
        ci = mean_ci(averages[:r], method="t")
        conv.append({"replications": r, "mean": round(ci.mean, 5), "half_width": round(ci.half_width, 5),
                     "lower": round(ci.lower, 5), "upper": round(ci.upper, 5)})
    return rows, conv


def plot_figures(conv: list[dict[str, object]]) -> None:
    configure_plot_style()
    x = np.array(WEIGHTS)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    ax.hist(x, bins=8, density=True, color=PALETTE[7], alpha=0.35, edgecolor="white", label="30 student weights")
    grid = np.linspace(80, 230, 300)
    logs = np.log(x)
    ax.plot(grid, stats.norm(x.mean(), x.std(ddof=1)).pdf(grid), color=PALETTE[0], label="Normal fit")
    ax.plot(grid, stats.lognorm(logs.std(ddof=1), scale=np.exp(logs.mean())).pdf(grid), color=PALETTE[1], linestyle="--",
            label="Lognormal fit")
    ax.set_xlabel("Weight (pounds)")
    ax.set_ylabel("Density")
    ax.set_title("Raychaudhuri (2008): distribution fitting")
    ax.legend(fontsize=8)
    save_figure(fig, EXERCISE_DIR / "figures" / "weights_fit.png")

    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    reps = np.array([c["replications"] for c in conv])
    ax.fill_between(reps, [c["lower"] for c in conv], [c["upper"] for c in conv], color=PALETTE[0], alpha=0.2, label="95% CI (t)")
    ax.plot(reps, [c["mean"] for c in conv], color=PALETTE[0], label="Mean of replication averages")
    ax.axhline(7.0, color="black", linestyle="--", linewidth=1.0, label="True mean (7)")
    ax.axvline(DICE_REPLICATIONS, color=PALETTE[3], linestyle=":", label="30 replications")
    ax.set_xscale("log")
    ax.set_xlabel("Replications of 100 rolls")
    ax.set_ylabel("Average of two dice")
    ax.set_title("White and Ingalls (2015): replications and CI")
    ax.legend(fontsize=8, loc="upper right")
    save_figure(fig, EXERCISE_DIR / "figures" / "dice_ci.png")


def main() -> None:
    rng = np.random.default_rng(SEED)
    rows = weights_rows() + bootstrap_rows(rng)
    dice, conv = dice_rows(rng)
    rows += dice
    save_rows_csv(EXERCISE_DIR / "results" / "worked_examples.csv", rows)
    save_rows_csv(EXERCISE_DIR / "results" / "dice_ci_convergence.csv", conv)
    plot_figures(conv)
    print(f"{'Example':<10} {'Quantity':<28} {'Paper':>10} {'Ours':>10}")
    print("-" * 62)
    for r in rows:
        print(f"{r['example']:<10} {r['quantity']:<28} {r['paper']!s:>10} {r['ours']!s:>10}")


if __name__ == "__main__":
    main()
