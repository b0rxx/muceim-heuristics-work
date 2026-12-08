"""Reusable TSP visualization helpers (tours and convergence curves)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from shared.algorithms.tsp.models import TSPInstance, TSPSolution
from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def plot_tsp_tour(
    instance: TSPInstance,
    solution: TSPSolution,
    output_path: Path,
    title: str | None = None,
) -> Path:
    """Plot a 2D TSP tour highlighting the starting city and cost/gap."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(7.5, 5.5))

    order = list(solution.tour) + [solution.tour[0]]
    xs = instance.coords[order, 0]
    ys = instance.coords[order, 1]

    ax.plot(xs, ys, color=PALETTE[0], linewidth=1.4, alpha=0.85, zorder=1)
    ax.scatter(
        instance.coords[:, 0],
        instance.coords[:, 1],
        color=PALETTE[0],
        s=26,
        zorder=2,
        edgecolors="white",
        linewidths=0.5,
    )
    start = solution.tour[0]
    ax.scatter(
        [instance.coords[start, 0]],
        [instance.coords[start, 1]],
        color=PALETTE[1],
        s=75,
        marker="s",
        zorder=3,
        label=f"Start (city {start})",
    )

    gap_str = ""
    if instance.bks is not None:
        gap = 100.0 * (solution.cost - instance.bks) / instance.bks
        gap_str = f" | BKS={instance.bks:.0f} (gap={gap:.2f}%)"

    ax.set_title(title or f"{instance.name} — Cost={solution.cost:.1f}{gap_str}")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.legend(loc="best")
    return save_figure(fig, output_path)


def plot_convergence(
    curves: dict[str, tuple[tuple[int, float], ...]],
    output_path: Path,
    title: str,
    bks: float | None = None,
    xlabel: str = "Iteration",
    ylabel: str = "Best Tour Cost",
    log_x: bool = False,
) -> Path:
    """Plot one or more algorithm convergence curves with optional BKS reference."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(8.0, 4.8))

    for idx, (label, history) in enumerate(curves.items()):
        if not history:
            continue
        xs = [pt[0] for pt in history]
        ys = [pt[1] for pt in history]
        ax.plot(xs, ys, label=label, color=PALETTE[idx % len(PALETTE)], linewidth=1.8)

    if bks is not None:
        ax.axhline(bks, color="#333333", linestyle=":", linewidth=1.3, label=f"BKS ({bks:.0f})")

    if log_x:
        ax.set_xscale("log")
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(loc="best")
    return save_figure(fig, output_path)
