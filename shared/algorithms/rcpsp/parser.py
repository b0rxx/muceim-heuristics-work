"""PSPLIB single-mode (.sm) parser and set loader with the j30 optimal makespans."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from shared.algorithms.rcpsp.models import RCPSPInstance
from shared.core.io import RCPSP_DATA_DIR


def load_psplib_instance(path: Path, optimum: int | None = None) -> RCPSPInstance:
    """Parse the PRECEDENCE RELATIONS, REQUESTS/DURATIONS and RESOURCEAVAILABILITIES blocks of a .sm file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = {key: next(i for i, line in enumerate(lines) if line.startswith(key))
           for key in ("PRECEDENCE RELATIONS", "REQUESTS/DURATIONS", "RESOURCEAVAILABILITIES")}
    successors: list[tuple[int, ...]] = []
    for line in lines[idx["PRECEDENCE RELATIONS"] + 2 :]:
        if line.startswith("*"):
            break
        tok = [int(t) for t in line.split()]
        successors.append(tuple(s - 1 for s in tok[3 : 3 + tok[2]]))
    durations, demands = [], []
    for line in lines[idx["REQUESTS/DURATIONS"] + 3 :]:
        if line.startswith("*"):
            break
        tok = [int(t) for t in line.split()]
        durations.append(tok[2])
        demands.append(tok[3:])
    capacities = [int(t) for t in lines[idx["RESOURCEAVAILABILITIES"] + 2].split()]
    return RCPSPInstance(path.stem, np.array(durations), np.array(demands), np.array(capacities), tuple(successors), optimum)


def load_psplib_set(set_name: str, data_dir: Path = RCPSP_DATA_DIR) -> list[RCPSPInstance]:
    """Load every instance of a PSPLIB set in the canonical order (parameter, instance), fetching if missing."""
    from shared.data.fetchers import PSPLIBRCPSPFetcher

    names = PSPLIBRCPSPFetcher.set_instances(set_name)
    folder = data_dir / set_name
    missing = [n for n in names if not (folder / f"{n.split('/')[1]}.sm").exists()]
    if missing and data_dir == RCPSP_DATA_DIR:
        PSPLIBRCPSPFetcher().fetch(missing + ([f"{set_name}/optimum"] if set_name == "j30" else []))
    optima: dict[str, int] = {}
    opt_file = folder / "optimum.csv"
    if opt_file.exists():
        with opt_file.open(encoding="utf-8") as fh:
            optima = {r["problem"].removesuffix(".sm"): int(r["optimum"]) for r in csv.DictReader(fh)}
    return [load_psplib_instance(folder / f"{n.split('/')[1]}.sm", optima.get(n.split("/")[1])) for n in names]
