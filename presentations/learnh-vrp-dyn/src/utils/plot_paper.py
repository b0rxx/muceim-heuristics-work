"""Figuras del paper, en inglés.

    python -m src.utils.plot_paper   # → figures/plots/paper_routes.png y paper_gaps.png
"""

import csv

import numpy as np
from main import DATA_DIR, FIGURES_DIR, N_ITER, RESULTS_DIR, SEEDS, P
from matplotlib.figure import Figure

from ..dynamic import d_br_cws_numba
from ..dynamic.black_box import BlackBox
from ..dynamic.white_box import WhiteBox
from ..static import br_cws
from .cvrplib import read_instance

BLUE, RED, GREEN = "#1f4e79", "#c0392b", "#2e7d32"
ROUTE_COLORS = [BLUE, RED, GREEN, "#d97706", "#6d28d9", "#0e7490", "#be185d", "#475569"]


def read(name: str) -> dict[str, dict[str, str]]:
    with open(RESULTS_DIR / name) as f:
        return {row["instance"]: row for row in csv.DictReader(f)}


def plot_routes(name: str) -> None:
    """Rutas de la mejor solución estática y de la mejor de v2; el trazo es más grueso cuanto más cargado va el vehículo."""
    inst = read_instance(DATA_DIR / f"{name}.vrp")
    row = read("learnheuristic.csv")[name]
    static = min((br_cws.multi_start(inst, P, N_ITER, s) for s in SEEDS), key=lambda sol: sol.cost)
    dynamic = min(
        (
            d_br_cws_numba.multi_start(inst, P, N_ITER, s, BlackBox(inst, s), WhiteBox(inst.capacity))
            for s in SEEDS
        ),
        key=lambda sol: sol.cost,
    )
    assert round(static.cost, 2) == float(row["sfc"]) and round(dynamic.cost, 2) == float(row["drc"])
    fig = Figure(figsize=(9, 3.9))
    panels = [(static, f"Static: real cost {row['src']}"), (dynamic, f"Dynamic (v2): real cost {row['drc']}")]
    for ax, (solution, title) in zip(fig.subplots(1, 2, sharey=True), panels, strict=True):
        for color, route in zip(ROUTE_COLORS, solution.routes, strict=False):
            load = route.demand
            for u, v in zip([0, *route.nodes], [*route.nodes, 0], strict=True):
                width = 0.6 + 3.2 * load / inst.capacity
                ax.plot(*inst.coords[[u, v]].T, color=color, lw=width, solid_capstyle="round")
                load -= inst.demand[v]
        ax.scatter(*inst.coords[1:].T, s=14, color="white", edgecolor="black", lw=0.8, zorder=3)
        ax.plot(*inst.coords[0], "ks", ms=9, zorder=4)
        ax.set_title(f"{title}, {len(solution.routes)} routes", fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "plots" / "paper_routes.png", dpi=300)


def plot_gaps() -> None:
    main, ablation = read("learnheuristic.csv"), read("ablation.csv")
    bks = np.array([float(row["bks_real"]) for row in ablation.values()])
    series = [
        ("Static (SRC)", BLUE, [float(main[name]["src"]) for name in ablation]),
        ("v1, as published", RED, [float(row["v1"]) for row in ablation.values()]),
        ("v2, both directions and 2-opt", GREEN, [float(row["v2"]) for row in ablation.values()]),
    ]
    fig = Figure(figsize=(9.5, 3.1))
    ax = fig.subplots()
    x = np.arange(len(bks))
    for k, (label, color, costs) in enumerate(series):
        gap = 100 * (np.array(costs) - bks) / bks
        ax.bar(x + 0.28 * (k - 1), gap, 0.28, color=color, label=f"{label}: mean {gap.mean():+.2f}%")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_ylabel("Gap to the BKS routes (%)")
    ax.set_xticks(x, list(ablation), rotation=60, ha="right", rotation_mode="anchor", fontsize=8)
    ax.margins(x=0.01)
    ax.grid(axis="y", alpha=0.25, ls="--")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=8, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "plots" / "paper_gaps.png", dpi=300)


if __name__ == "__main__":
    plot_routes("A-n38-k5")
    plot_gaps()
