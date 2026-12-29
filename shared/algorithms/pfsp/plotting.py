"""PFSP visualisation helpers: gap per Taillard set, best-of-n-agents curves and Gantt charts."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from shared.core.plotting import PALETTE, configure_plot_style, save_figure


def plot_gap_by_set(
    sets: Sequence[str],
    gaps: Mapping[str, Sequence[float]],
    output_path: Path,
    title: str = "Gap to BKS per Taillard set",
) -> Path:
    """Grouped bars: one group per instance set, one bar per algorithm (mean gap in %)."""
    configure_plot_style()
    x = np.arange(len(sets))
    width = 0.8 / max(len(gaps), 1)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    for k, (label, values) in enumerate(gaps.items()):
        ax.bar(x + (k - (len(gaps) - 1) / 2) * width, values, width, color=PALETTE[k % len(PALETTE)], label=label)
    ax.set_xticks(x, sets, rotation=30)
    ax.set_yscale("symlog", linthresh=0.1)
    ax.set_ylabel("Mean gap to BKS (%)")
    ax.set_title(title)
    ax.legend(fontsize=7, loc="upper left")
    return save_figure(fig, output_path)


def plot_agents_curve(
    agents: Iterable[int],
    curves: Mapping[str, Sequence[float]],
    output_path: Path,
    title: str = "Best of n parallel agents",
) -> Path:
    """Mean gap of the best solution among the first n independent runs (agents) versus n."""
    configure_plot_style()
    xs = list(agents)
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    for k, (label, values) in enumerate(curves.items()):
        ax.plot(xs, values, color=PALETTE[k % len(PALETTE)], marker="o", markersize=2.5, label=label)
    ax.set_xlabel("Parallel agents n (independent seeds)")
    ax.set_ylabel("Mean gap of BEST(n) to BKS (%)")
    ax.set_title(title)
    ax.legend(fontsize=8, loc="upper right")
    return save_figure(fig, output_path)


def plot_gantt(processing_times: np.ndarray, permutation: Sequence[int], output_path: Path, title: str = "Schedule") -> Path:
    """Gantt chart of a permutation schedule (one row per machine, one colour per job)."""
    configure_plot_style()
    m = processing_times.shape[0]
    completion = np.zeros(m)
    fig, ax = plt.subplots(figsize=(6.2, 0.35 * m + 1.2))
    for job in permutation:
        for i in range(m):
            start = max(completion[i], completion[i - 1] if i > 0 else 0.0)
            completion[i] = start + processing_times[i, job]
            ax.barh(i, processing_times[i, job], left=start, color=PALETTE[job % len(PALETTE)], edgecolor="white", linewidth=0.4)
    ax.set_yticks(range(m), [f"M{i + 1}" for i in range(m)])
    ax.invert_yaxis()
    ax.set_xlabel("Time")
    ax.set_title(f"{title} (Cmax = {completion[-1]:g})")
    return save_figure(fig, output_path)
