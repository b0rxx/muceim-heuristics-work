"""Taillard (1993) PFSP instance parser and best-known-solution (BKS) lookup."""

from __future__ import annotations

import csv
from functools import cache
from pathlib import Path

import numpy as np

from shared.algorithms.pfsp.models import PFSPInstance
from shared.core.io import PFSP_DATA_DIR

BKS_TABLE = Path(__file__).with_name("taillard_bks.csv")
TAILLARD_SETS: tuple[tuple[int, int], ...] = (
    (20, 5), (20, 10), (20, 20), (50, 5), (50, 10), (50, 20),
    (100, 5), (100, 10), (100, 20), (200, 10), (200, 20), (500, 20),
)


def taillard_id(n_jobs: int, n_machines: int, index: int) -> str:
    """Map a file name triple (e.g. 50, 20, 0) to the literature identifier (e.g. 'ta051')."""
    position = TAILLARD_SETS.index((n_jobs, n_machines))
    return f"ta{10 * position + index + 1:03d}"


@cache
def load_bks_table(path: Path = BKS_TABLE) -> dict[str, tuple[int, int, bool]]:
    """Read {'ta001': (lower_bound, upper_bound, optimal), ...} (Brunner, Zenodo v9, February 2026)."""
    with path.open(encoding="utf-8") as fh:
        return {r["instance"]: (int(r["lb"]), int(r["ub"]), r["optimal"] == "1") for r in csv.DictReader(fh)}


def load_taillard_instance(path: Path, bks_table: dict[str, tuple[int, int, bool]] | None = None) -> PFSPInstance:
    """Parse a Taillard file ('n m seed ub lb' header, then an m x n block of processing times)."""
    lines = path.read_text(encoding="utf-8").splitlines()
    header = next(i for i, line in enumerate(lines) if line.strip() and line.split()[0].isdigit())
    n, m = (int(t) for t in lines[header].split()[:2])
    body = [int(t) for line in lines[header + 1 :] for t in line.split() if t.isdigit()]
    if len(body) != n * m:
        raise ValueError(f"{path.name}: expected {n * m} processing times, got {len(body)}")
    p = np.array(body, dtype=np.int64).reshape(m, n)
    stem = path.stem  # e.g. tai50_20_3
    parts = stem.removeprefix("tai").split("_")
    name, lb, ub, optimal = stem, None, None, False
    if len(parts) == 3 and (int(parts[0]), int(parts[1])) in TAILLARD_SETS:
        name = taillard_id(int(parts[0]), int(parts[1]), int(parts[2]))
        table = load_bks_table() if bks_table is None else bks_table
        if name in table:
            lb, ub, optimal = table[name]
    return PFSPInstance(name=name, processing_times=p, bks=ub, lower_bound=lb, optimal=optimal)


def load_taillard_set(
    n_jobs: int,
    n_machines: int,
    indices: range | tuple[int, ...] = range(10),
    data_dir: Path = PFSP_DATA_DIR,
) -> list[PFSPInstance]:
    """Load instances tai{n}_{m}_{k} of one Taillard set, downloading the missing files first."""
    stems = [f"tai{n_jobs}_{n_machines}_{k}" for k in indices]
    missing = [s for s in stems if not (data_dir / f"{s}.fsp").exists()]
    if missing and data_dir == PFSP_DATA_DIR:
        from shared.data.fetchers import fetch_domain

        fetch_domain("pfsp", missing)
    return [load_taillard_instance(data_dir / f"{s}.fsp") for s in stems]
