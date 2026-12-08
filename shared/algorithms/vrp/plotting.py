"""Reusable CVRP route visualization helper."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from shared.algorithms.vrp.models import CVRPInstance, CVRPSolution
from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def plot_cvrp_solution(
    instance: CVRPInstance,
    solution: CVRPSolution,
    output_path: Path,
    title: str | None = None,
) -> Path:
    """Plot colored vehicle routes radiating from depot 0."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(7.5, 5.8))

    depot = instance.coords[0]
    for r_idx, route in enumerate(solution.routes):
        color = PALETTE[r_idx % len(PALETTE)]
        seq = [0, *route.customers, 0]
        xs = instance.coords[seq, 0]
        ys = instance.coords[seq, 1]
        ax.plot(xs, ys, color=color, linewidth=1.4, alpha=0.85, label=f"R{r_idx + 1} (d={route.demand:.0f})")
        ax.scatter(
            instance.coords[list(route.customers), 0],
            instance.coords[list(route.customers), 1],
            color=color,
            s=28,
            zorder=3,
            edgecolors="white",
            linewidths=0.4,
        )

    ax.scatter(
        [depot[0]],
        [depot[1]],
        color="#111111",
        marker="s",
        s=90,
        zorder=5,
        label="Depot",
    )

    gap_str = ""
    if instance.bks is not None:
        gap = 100.0 * (solution.total_cost - instance.bks) / instance.bks
        gap_str = f" | BKS={instance.bks:.0f} (gap={gap:.2f}%)"

    ax.set_title(
        title or f"{instance.name} — Cost={solution.total_cost:.2f} | Routes={solution.num_routes}{gap_str}"
    )
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    if solution.num_routes <= 10:
        ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1.0), fontsize=8)
    return save_figure(fig, output_path)
