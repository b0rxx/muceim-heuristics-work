"""CVRPLIB (.vrp + optional .sol) parser for Augerat / Christofides benchmarks."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from shared.algorithms.vrp.models import CVRPInstance
from shared.core.io import LEGACY_VRP_DATA_DIR, VRP_DATA_DIR


def _read_sol_bks(vrp_path: Path) -> float | None:
    sol_path = vrp_path.with_suffix(".sol")
    if not sol_path.exists():
        return None
    for line in sol_path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*Cost\s+([0-9]+(?:\.[0-9]+)?)", line, re.IGNORECASE)
        if m:
            return float(m.group(1))
    return None


def load_cvrp_instance(path: Path, rounded_dist: bool = False) -> CVRPInstance:
    """Parse a CVRPLIB .vrp file into an immutable CVRPInstance.

    Note: The JORS/CWS course slides compute exact continuous Euclidean distances,
    whereas CVRPLIB .sol optimal values are typically rounded integer distances.
    Set rounded_dist=True when matching CVRPLIB integer .sol costs directly.
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    header: dict[str, str] = {}
    section: str | None = None
    coords_by_id: dict[int, tuple[float, float]] = {}
    demands_by_id: dict[int, float] = {}
    depot_id = 1

    for raw in lines:
        line = raw.strip()
        if not line or line == "EOF":
            break
        if line in ("NODE_COORD_SECTION", "DEMAND_SECTION", "DEPOT_SECTION"):
            section = line
            continue
        if section is None:
            if ":" in line:
                key, val = line.split(":", 1)
                header[key.strip().upper()] = val.strip()
            continue

        parts = line.split()
        if section == "NODE_COORD_SECTION" and len(parts) >= 3:
            coords_by_id[int(parts[0])] = (float(parts[1]), float(parts[2]))
        elif section == "DEMAND_SECTION" and len(parts) >= 2:
            demands_by_id[int(parts[0])] = float(parts[1])
        elif section == "DEPOT_SECTION" and parts:
            val = int(parts[0])
            if val > 0:
                depot_id = val

    dim = int(header["DIMENSION"])
    capacity = float(header["CAPACITY"])

    # Reorder so depot is always index 0
    ordered_ids = [depot_id] + [i for i in sorted(coords_by_id) if i != depot_id]
    coords = np.array([coords_by_id[i] for i in ordered_ids[:dim]], dtype=float)
    demands = np.array([demands_by_id.get(i, 0.0) for i in ordered_ids[:dim]], dtype=float)
    demands[0] = 0.0

    diff = coords[:, np.newaxis, :] - coords[np.newaxis, :, :]
    dist_matrix = np.hypot(diff[:, :, 0], diff[:, :, 1])
    if rounded_dist:
        dist_matrix = np.floor(dist_matrix + 0.5)
    np.fill_diagonal(dist_matrix, 0.0)

    bks = _read_sol_bks(path)
    if bks is None:
        comment = header.get("COMMENT", "")
        m = re.search(r"Optimal value:\s*([0-9]+(?:\.[0-9]+)?)", comment, re.IGNORECASE)
        if m:
            bks = float(m.group(1))

    return CVRPInstance(
        name=path.stem,
        coords=coords,
        demands=demands,
        capacity=capacity,
        dist_matrix=dist_matrix,
        bks=bks,
    )


def load_standard_cvrp_suite(
    names: list[str] | None = None,
    rounded_dist: bool = False,
    *,
    data_dir: Path | None = None,
    auto_fetch: bool = True,
) -> list[CVRPInstance]:
    """Load Augerat/Christofides CVRP instances, auto-fetching from CVRPLIB if missing."""
    target = data_dir or VRP_DATA_DIR
    if names is None:
        if target.exists() and any(target.glob("*.vrp")):
            vrp_files = sorted(target.glob("*.vrp"))
            return [load_cvrp_instance(p, rounded_dist=rounded_dist) for p in vrp_files]
        if data_dir is None and LEGACY_VRP_DATA_DIR.exists() and any(LEGACY_VRP_DATA_DIR.glob("*.vrp")):
            vrp_files = sorted(LEGACY_VRP_DATA_DIR.glob("*.vrp"))
            return [load_cvrp_instance(p, rounded_dist=rounded_dist) for p in vrp_files]
        if auto_fetch:
            from shared.data.fetchers import CVRPLIBFetcher

            fetcher = CVRPLIBFetcher(_target_dir=target)
            fetcher.fetch()
            names = list(fetcher.default_instances)
        else:
            return []

    resolved: list[Path] = []
    missing: list[str] = []
    for name in names:
        primary = target / f"{name}.vrp"
        fallback = LEGACY_VRP_DATA_DIR / f"{name}.vrp"
        if primary.exists():
            resolved.append(primary)
        elif data_dir is None and fallback.exists():
            resolved.append(fallback)
        else:
            missing.append(name)
            resolved.append(primary)

    if missing and auto_fetch:
        from shared.data.fetchers import CVRPLIBFetcher

        CVRPLIBFetcher(_target_dir=target).fetch(missing)

    return [load_cvrp_instance(p, rounded_dist=rounded_dist) for p in resolved]
