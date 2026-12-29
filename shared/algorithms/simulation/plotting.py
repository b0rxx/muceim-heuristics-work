"""Input-modeling plots: histograms with fitted densities and Q-Q plots, one panel per data set."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from shared.algorithms.simulation.fitting import DistributionFit
from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def plot_fit_panels(
    datasets: Mapping[str, np.ndarray],
    fits: Mapping[str, Sequence[DistributionFit]],
    output_path: Path,
    top: int = 3,
) -> Path:
    """For each data set: density histogram and the densities of its ``top`` best fits (by AIC)."""
    configure_plot_style()
    fig, axes = plt.subplots(1, len(datasets), figsize=(10.5, 2.9))
    for ax, (name, data) in zip(np.atleast_1d(axes), datasets.items(), strict=True):
        ax.hist(data, bins="auto", density=True, color=PALETTE[7], alpha=0.35, edgecolor="white", label="50 obs.")
        grid = np.linspace(max(data.min() - 0.2 * np.ptp(data), 0 if data.min() >= 0 else -np.inf), data.max() + 0.2 * np.ptp(data), 300)
        for k, fit in enumerate(fits[name][:top]):
            ax.plot(grid, fit.frozen().pdf(grid), color=PALETTE[k], linestyle=("-", "--", ":")[k % 3], label=f"{fit.name}")
        ax.set_title(f"{name} sample")
        ax.set_xlabel("Value")
        ax.legend(fontsize=7)
    np.atleast_1d(axes)[0].set_ylabel("Density")
    return save_figure(fig, output_path)


def plot_qq_panels(datasets: Mapping[str, np.ndarray], fits: Mapping[str, DistributionFit], output_path: Path) -> Path:
    """Q-Q plot of each data set against one fitted distribution (Hazen plotting positions)."""
    configure_plot_style()
    fig, axes = plt.subplots(1, len(datasets), figsize=(10.5, 2.9))
    for ax, (name, data) in zip(np.atleast_1d(axes), datasets.items(), strict=True):
        x = np.sort(data)
        probs = (np.arange(1, x.size + 1) - 0.5) / x.size
        q = fits[name].frozen().ppf(probs)
        ax.scatter(q, x, s=10, color=PALETTE[0])
        lims = [min(q.min(), x.min()), max(q.max(), x.max())]
        ax.plot(lims, lims, color="black", linestyle="--", linewidth=1.0)
        ax.set_title(f"{name}: Q-Q vs {fits[name].name}")
        ax.set_xlabel("Fitted quantile")
    np.atleast_1d(axes)[0].set_ylabel("Observed quantile")
    return save_figure(fig, output_path)
