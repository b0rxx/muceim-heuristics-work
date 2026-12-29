"""Efficient-frontier visualisation helpers (standard deviation on x, expected return on y)."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from shared.algorithms.portfolio.models import FrontierPoint
from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def _std_return(points: Sequence[FrontierPoint]) -> tuple[np.ndarray, np.ndarray]:
    """Return (std dev in %, expected return in %) arrays for plotting."""
    return np.array([100.0 * p.std_dev for p in points]), np.array([100.0 * p.expected_return for p in points])


def draw_frontier(
    ax: plt.Axes,
    ours: Sequence[FrontierPoint],
    benchmark: Sequence[FrontierPoint] | None = None,
    title: str = "",
    ours_label: str = "Computed frontier (QP)",
) -> None:
    """Draw the computed frontier as a line and the benchmark portf points as markers on an axis."""
    if benchmark is not None:
        bx, by = _std_return(benchmark)
        step = max(len(bx) // 60, 1)
        ax.scatter(bx[::step], by[::step], s=14, color=PALETTE[1], alpha=0.8, zorder=2, label="OR-Library portf points")
    ox, oy = _std_return(ours)
    ax.plot(ox, oy, color=PALETTE[0], linewidth=1.6, zorder=3, label=ours_label)
    ax.set_title(title)
    ax.set_xlabel("Standard deviation of return (%)")
    ax.set_ylabel("Expected return (%)")


def plot_frontier_grid(
    entries: Sequence[tuple[str, Sequence[FrontierPoint], Sequence[FrontierPoint] | None]],
    output_path: Path,
    ncols: int = 3,
) -> Path:
    """Plot one frontier panel per (title, ours, benchmark) entry in a grid figure."""
    configure_plot_style()
    nrows = -(-len(entries) // ncols)
    fig, axes = plt.subplots(nrows, ncols, figsize=(4.2 * ncols, 3.4 * nrows), squeeze=False)
    for ax, (title, ours, bench) in zip(axes.ravel(), entries, strict=False):
        draw_frontier(ax, ours, bench, title)
    for ax in axes.ravel()[len(entries) :]:
        ax.axis("off")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return save_figure(fig, output_path)
