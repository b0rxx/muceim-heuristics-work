"""TSPLIB95 parser supporting EUC_2D, GEO, and EXPLICIT (UPPER_ROW) instances."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from shared.algorithms.tsp.models import TSPInstance
from shared.core.io import TSP_DATA_DIR

# Official TSPLIB95 optimal tour lengths (integer metric as specified by TSPLIB95)
TSPLIB_BKS: dict[str, float] = {
    "burma14": 3323.0,
    "bayg29": 1610.0,
    "eil51": 426.0,
    "berlin52": 7542.0,
    "st70": 675.0,
    "kroA100": 21282.0,
    "ch150": 6528.0,
}


def _to_radians_tsplib(deg_min: float) -> float:
    """Convert TSPLIB DDD.MM geographical coordinate to radians."""
    deg = int(deg_min)
    minutes = deg_min - deg
    return math.pi * (deg + 5.0 * minutes / 3.0) / 180.0


def _build_euc2d_matrix(coords: np.ndarray, rounded: bool = True) -> np.ndarray:
    diff = coords[:, np.newaxis, :] - coords[np.newaxis, :, :]
    dist = np.hypot(diff[:, :, 0], diff[:, :, 1])
    if rounded:
        dist = np.floor(dist + 0.5)
    np.fill_diagonal(dist, 0.0)
    return dist


def _build_geo_matrix(coords: np.ndarray) -> np.ndarray:
    n = coords.shape[0]
    lat = np.array([_to_radians_tsplib(c[0]) for c in coords])
    lon = np.array([_to_radians_tsplib(c[1]) for c in coords])
    rrr = 6378.388
    dist = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(i + 1, n):
            q1 = math.cos(lon[i] - lon[j])
            q2 = math.cos(lat[i] - lat[j])
            q3 = math.cos(lat[i] + lat[j])
            val = int(rrr * math.acos(max(-1.0, min(1.0, 0.5 * ((1.0 + q1) * q2 - (1.0 - q1) * q3)))) + 1.0)
            dist[i, j] = dist[j, i] = float(val)
    return dist


def _parse_upper_row_matrix(tokens: list[float], n: int) -> np.ndarray:
    dist = np.zeros((n, n), dtype=float)
    idx = 0
    for i in range(n - 1):
        for j in range(i + 1, n):
            dist[i, j] = dist[j, i] = tokens[idx]
            idx += 1
    return dist


def load_tsplib_instance(path: Path, rounded_euc2d: bool = True) -> TSPInstance:
    """Parse a TSPLIB95 .tsp file into an immutable TSPInstance."""
    lines = path.read_text(encoding="utf-8").splitlines()
    header: dict[str, str] = {}
    section: str | None = None
    coord_rows: list[tuple[float, float]] = []
    display_rows: list[tuple[float, float]] = []
    weight_tokens: list[float] = []

    for raw in lines:
        line = raw.strip()
        if not line or line == "EOF":
            break
        if line in ("NODE_COORD_SECTION", "EDGE_WEIGHT_SECTION", "DISPLAY_DATA_SECTION"):
            section = line
            continue
        if section is None:
            if ":" in line:
                key, val = line.split(":", 1)
                header[key.strip().upper()] = val.strip()
            continue

        parts = line.split()
        if section == "NODE_COORD_SECTION" and len(parts) >= 3:
            coord_rows.append((float(parts[1]), float(parts[2])))
        elif section == "DISPLAY_DATA_SECTION" and len(parts) >= 3:
            display_rows.append((float(parts[1]), float(parts[2])))
        elif section == "EDGE_WEIGHT_SECTION":
            weight_tokens.extend(float(tok) for tok in parts)

    name = path.stem
    ew_type = header.get("EDGE_WEIGHT_TYPE", "EUC_2D").upper()
    ew_format = header.get("EDGE_WEIGHT_FORMAT", "").upper()
    dimension = int(header.get("DIMENSION", len(coord_rows) or len(display_rows)))

    if coord_rows:
        coords = np.array(coord_rows[:dimension], dtype=float)
    elif display_rows:
        coords = np.array(display_rows[:dimension], dtype=float)
    else:
        coords = np.zeros((dimension, 2), dtype=float)

    if ew_type == "EUC_2D":
        dist_matrix = _build_euc2d_matrix(coords, rounded=rounded_euc2d)
    elif ew_type == "GEO":
        dist_matrix = _build_geo_matrix(coords)
    elif ew_type == "EXPLICIT" and ew_format == "UPPER_ROW":
        dist_matrix = _parse_upper_row_matrix(weight_tokens, dimension)
    else:
        raise ValueError(f"Unsupported TSPLIB weight format: {ew_type} / {ew_format}")

    return TSPInstance(
        name=name,
        coords=coords,
        dist_matrix=dist_matrix,
        bks=TSPLIB_BKS.get(name),
        edge_weight_type=ew_type,
    )


def load_standard_tsp_suite(
    names: list[str] | None = None,
    *,
    data_dir: Path | None = None,
    auto_fetch: bool = True,
) -> list[TSPInstance]:
    """Load the standard TSPLIB95 benchmark suite, auto-fetching missing files if needed."""
    target = data_dir or TSP_DATA_DIR
    selected = names or ["burma14", "bayg29", "eil51", "berlin52", "st70", "kroA100", "ch150"]
    missing = [n for n in selected if not (target / f"{n}.tsp").exists()]
    if missing and auto_fetch:
        from shared.data.fetchers import TSPLIBFetcher

        TSPLIBFetcher(_target_dir=target).fetch(missing)
    return [load_tsplib_instance(target / f"{name}.tsp") for name in selected]
