"""Chao et al. (1996) TOP benchmark instance parser."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from shared.algorithms.top.models import TOPInstance
from shared.core.io import TOP_DATA_DIR

# Published BKS values for standard Chao et al. (1996) / Dang et al. (2013) TOP benchmarks
TOP_BKS: dict[str, float] = {
    "p1.2.d": 30.0,
    "p1.2.h": 110.0,
    "p1.2.l": 195.0,
    "p1.2.r": 285.0,
    "p1.3.h": 70.0,
    "p1.3.r": 260.0,
    "p1.4.h": 45.0,
    "p1.4.r": 215.0,
    "p2.2.e": 190.0,
    "p2.2.k": 275.0,
    "p2.3.g": 145.0,
    "p2.4.k": 205.0,
    "p3.2.d": 220.0,
    "p3.2.h": 410.0,
    "p3.2.l": 590.0,
}


def load_top_instance(path: Path) -> TOPInstance:
    """Parse semicolon-delimited Chao et al. TOP file (n; m; tmax; x;y;reward)."""
    lines = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    n = int(lines[0].split(";")[1])
    fleet_size = int(lines[1].split(";")[1])
    tmax = float(lines[2].split(";")[1])

    coords_list: list[tuple[float, float]] = []
    rewards_list: list[float] = []
    for ln in lines[3 : 3 + n]:
        parts = ln.split(";")
        coords_list.append((float(parts[0]), float(parts[1])))
        rewards_list.append(float(parts[2]))

    coords = np.array(coords_list, dtype=float)
    rewards = np.array(rewards_list, dtype=float)
    diff = coords[:, np.newaxis, :] - coords[np.newaxis, :, :]
    dist_matrix = np.hypot(diff[:, :, 0], diff[:, :, 1])
    np.fill_diagonal(dist_matrix, 0.0)

    return TOPInstance(
        name=path.stem,
        coords=coords,
        rewards=rewards,
        fleet_size=fleet_size,
        tmax=tmax,
        dist_matrix=dist_matrix,
        bks=TOP_BKS.get(path.stem),
    )


def load_standard_top_suite(
    names: list[str] | None = None,
    *,
    data_dir: Path | None = None,
    auto_fetch: bool = True,
) -> list[TOPInstance]:
    """Load Chao et al. TOP benchmark instances, auto-fetching missing files if needed."""
    target = data_dir or TOP_DATA_DIR
    if names is None:
        if target.exists() and any(target.glob("*.txt")):
            return [load_top_instance(p) for p in sorted(target.glob("*.txt"))]
        if auto_fetch:
            from shared.data.fetchers import ChaoTOPFetcher

            fetcher = ChaoTOPFetcher(_target_dir=target)
            fetcher.fetch()
            return [load_top_instance(target / f"{n}.txt") for n in fetcher.default_instances]
        return []

    missing = [n for n in names if not (target / f"{n.removesuffix('.txt')}.txt").exists()]
    if missing and auto_fetch:
        from shared.data.fetchers import ChaoTOPFetcher

        ChaoTOPFetcher(_target_dir=target).fetch(missing)
    return [load_top_instance(target / f"{n.removesuffix('.txt')}.txt") for n in names]
