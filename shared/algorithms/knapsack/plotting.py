"""Knapsack visualisation helpers: per-instance gap bars and random-search convergence curves."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def plot_gap_bars(
    instances: Sequence[str],
    gaps: Mapping[str, Sequence[float]],
    output_path: Path,
    title: str = "Optimality gap per instance",
) -> Path:
    """Grouped bar chart: one group per instance, one bar per algorithm (gap in %)."""
    configure_plot_style()
    x = np.arange(len(instances))
    width = 0.8 / max(len(gaps), 1)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    for k, (label, values) in enumerate(gaps.items()):
        ax.bar(x + (k - (len(gaps) - 1) / 2) * width, values, width, color=PALETTE[k % len(PALETTE)], label=label)
    ax.set_xticks(x, instances)
    ax.set_ylabel("Gap to optimum (%)")
    ax.set_title(title)
    ax.legend(ncol=1, fontsize=7, loc="upper right")
    return save_figure(fig, output_path)


def plot_convergence(
    samples: np.ndarray,
    curves: Mapping[str, tuple[np.ndarray, np.ndarray, np.ndarray]],
    optimum: float | None,
    output_path: Path,
    title: str = "Random-search convergence",
    reference_lines: Mapping[str, float] | None = None,
) -> Path:
    """Mean best-so-far value (with min-max band) versus number of samples (log x-axis)."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    for k, (label, (mean, low, high)) in enumerate(curves.items()):
        ax.plot(samples, mean, color=PALETTE[k % len(PALETTE)], label=label)
        ax.fill_between(samples, low, high, color=PALETTE[k % len(PALETTE)], alpha=0.2)
    if optimum is not None:
        ax.axhline(optimum, color="black", linestyle="--", linewidth=1.0, label=f"Optimum ({optimum:g})")
    for j, (label, value) in enumerate((reference_lines or {}).items()):
        ax.axhline(value, color=PALETTE[(j + 3) % len(PALETTE)], linestyle=":", linewidth=1.2, label=label)
    ax.set_xscale("log")
    ax.set_xlabel("Samples evaluated")
    ax.set_ylabel("Best-so-far value")
    ax.set_title(title)
    ax.legend(fontsize=8, loc="lower right")
    return save_figure(fig, output_path)
