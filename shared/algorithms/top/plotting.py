"""Reusable TOP route visualization helper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from shared.algorithms.top.models import TOPInstance, TOPSolution
from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def plot_top_solution(
    instance: TOPInstance,
    solution: TOPSolution,
    output_path: Path,
    title: str | None = None,
) -> Path:
    """Plot visited TOP routes and unvisited nodes with start/end depots."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(7.5, 5.5))

    visited = {c for r in solution.routes for c in r.customers}
    unvisited = [c for c in range(1, instance.end_depot) if c not in visited]
    if unvisited:
        ax.scatter(
            instance.coords[unvisited, 0],
            instance.coords[unvisited, 1],
            color="#cbd5e1",
            s=22,
            zorder=1,
            label="Unvisited",
        )

    for idx, route in enumerate(solution.routes):
        color = PALETTE[idx % len(PALETTE)]
        seq = [instance.start_depot, *route.customers, instance.end_depot]
        ax.plot(
            instance.coords[seq, 0],
            instance.coords[seq, 1],
            color=color,
            linewidth=1.8,
            zorder=2,
            label=f"R{idx + 1} (rew={route.reward:.0f}, t={route.cost:.1f})",
        )
        ax.scatter(
            instance.coords[list(route.customers), 0],
            instance.coords[list(route.customers), 1],
            color=color,
            s=36,
            zorder=3,
            edgecolors="white",
            linewidths=0.5,
        )

    s, e = instance.start_depot, instance.end_depot
    ax.scatter([instance.coords[s, 0]], [instance.coords[s, 1]], color="#111111", marker="s", s=90, zorder=5, label="Start")
    ax.scatter([instance.coords[e, 0]], [instance.coords[e, 1]], color="#b91c1c", marker="^", s=95, zorder=5, label="End")

    bks_str = f" | BKS={instance.bks:.0f}" if instance.bks is not None else ""
    ax.set_title(title or f"{instance.name} — Reward={solution.total_reward:.0f}{bks_str} (Tmax={instance.tmax})")
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), fontsize=8)
    return save_figure(fig, output_path)
