"""Shared matplotlib styling for clean, publication-grade figures."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from shared.core.io import ensure_dir

PALETTE = [
    "#1f4e79",
    "#c0392b",
    "#2e7d32",
    "#d97706",
    "#6d28d9",
    "#0e7490",
    "#be185d",
    "#475569",
    "#65a30d",
    "#b45309",
]


def configure_plot_style() -> None:
    """Apply consistent typography, gridlines, and spine styling."""
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 300,
            "font.size": 10,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.alpha": 0.25,
            "grid.linestyle": "--",
            "legend.frameon": True,
            "legend.framealpha": 0.9,
        }
    )


def save_figure(fig: plt.Figure, path: Path) -> Path:
    """Save figure tightly at 300 DPI and release memory."""
    ensure_dir(path.parent)
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return path


def render_console(text: str, path: Path, title: str) -> Path:
    """Render captured stdout as a monospace terminal screenshot at 300 DPI."""
    lines = text.expandtabs(8).rstrip("\n").splitlines()
    fig = plt.figure(figsize=(8.6, max(2.0, 0.165 * len(lines) + 0.5)), facecolor="#1e1e1e")
    fig.text(0.01, 0.99, title, color="#9cdcfe", family="monospace", fontsize=7.5, va="top")
    fig.text(0.01, 0.955, "\n".join(lines), color="#d4d4d4", family="monospace", fontsize=7.2, va="top", linespacing=1.25)
    return save_figure(fig, path)
