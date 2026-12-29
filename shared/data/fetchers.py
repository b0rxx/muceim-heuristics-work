"""Domain-specific benchmark dataset fetchers for Borja Albert Gramaje (A) and Erik Chao (B).

Each fetcher downloads canonical public benchmarks into ``data/<domain>/`` (which is
git-ignored) with idempotent local caching and fallback mirrors where available.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from shared.core.io import (
    KNAPSACK_DATA_DIR,
    PFSP_DATA_DIR,
    PORTFOLIO_DATA_DIR,
    RCPSP_DATA_DIR,
    TOP_DATA_DIR,
    TSP_DATA_DIR,
    VRP_DATA_DIR,
)
from shared.data.base import DatasetFetcher, FetchReport, download_bytes, download_with_mirrors


@dataclass(frozen=True)
class TSPLIBFetcher:
    """Fetches TSPLIB95 benchmarks into ``data/tsp/``."""

    _target_dir: Path = TSP_DATA_DIR
    _defaults: tuple[str, ...] = (
        "burma14",
        "bayg29",
        "eil51",
        "berlin52",
        "st70",
        "kroA100",
        "ch150",
    )

    @property
    def domain(self) -> str:
        return "tsp"

    @property
    def target_dir(self) -> Path:
        return self._target_dir

    @property
    def default_instances(self) -> tuple[str, ...]:
        return self._defaults

    def fetch(self, names: list[str] | None = None, *, force: bool = False) -> FetchReport:
        selected = names or list(self._defaults)
        downloaded: list[str] = []
        skipped: list[str] = []

        for name in selected:
            dest = self._target_dir / f"{name}.tsp"
            mirrors = [
                f"https://raw.githubusercontent.com/mastqe/tsplib/master/{name}.tsp",
                f"http://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/tsp/{name}.tsp.gz",
            ]
            if download_with_mirrors(mirrors, dest, force=force):
                downloaded.append(dest.name)
            else:
                skipped.append(dest.name)

        return FetchReport(self.domain, self._target_dir, tuple(downloaded), tuple(skipped))


@dataclass
class CVRPLIBFetcher:
    """Fetches official CVRPLIB ``.vrp`` and ``.sol`` benchmarks from PUC-Rio into ``data/vrp/``."""

    _target_dir: Path = VRP_DATA_DIR
    _defaults: tuple[str, ...] = (
        "A-n32-k5",
        "A-n38-k5",
        "A-n55-k9",
        "A-n60-k9",
        "A-n61-k9",
        "A-n65-k9",
        "A-n80-k10",
        "B-n35-k5",
        "B-n50-k7",
        "B-n78-k10",
        "E-n22-k4",
        "E-n51-k5",
        "E-n101-k14",
    )
    _id_cache: dict[str, str] = field(default_factory=dict, init=False, repr=False)

    BASE_URL = "https://galgos.inf.puc-rio.br/cvrplib/index.php/en"

    @property
    def domain(self) -> str:
        return "vrp"

    @property
    def target_dir(self) -> Path:
        return self._target_dir

    @property
    def default_instances(self) -> tuple[str, ...]:
        return self._defaults

    def _load_index(self) -> dict[str, str]:
        if self._id_cache:
            return self._id_cache
        html = download_bytes(f"{self.BASE_URL}/instances", timeout=25.0).decode("utf-8", errors="ignore")
        lines = html.splitlines()
        for idx in range(len(lines) - 1):
            m = re.search(r'download/instance/(\d+)"', lines[idx])
            if m:
                name = re.sub(r"<[^>]*>", "", lines[idx + 1]).strip()
                if name:
                    self._id_cache[name] = m.group(1)
        return self._id_cache

    def fetch(self, names: list[str] | None = None, *, force: bool = False) -> FetchReport:
        selected = names or list(self._defaults)
        downloaded: list[str] = []
        skipped: list[str] = []

        needs_network = force or any(
            not (self._target_dir / f"{n}.vrp").exists() or not (self._target_dir / f"{n}.sol").exists()
            for n in selected
        )
        index = self._load_index() if needs_network else {}

        for name in selected:
            vrp_dest = self._target_dir / f"{name}.vrp"
            sol_dest = self._target_dir / f"{name}.sol"
            if not force and vrp_dest.exists() and sol_dest.exists():
                skipped.extend([vrp_dest.name, sol_dest.name])
                continue
            if name not in index:
                raise KeyError(f"CVRPLIB instance '{name}' not found in PUC-Rio index.")
            iid = index[name]
            if download_with_mirrors([f"{self.BASE_URL}/download/instance/{iid}"], vrp_dest, force=force):
                downloaded.append(vrp_dest.name)
            else:
                skipped.append(vrp_dest.name)
            if download_with_mirrors([f"{self.BASE_URL}/download/bks/{iid}"], sol_dest, force=force):
                downloaded.append(sol_dest.name)
            else:
                skipped.append(sol_dest.name)

        return FetchReport(self.domain, self._target_dir, tuple(downloaded), tuple(skipped))


@dataclass(frozen=True)
class ChaoTOPFetcher:
    """Fetches Chao et al. (1996) Team Orienteering Problem benchmarks into ``data/top/``."""

    _target_dir: Path = TOP_DATA_DIR
    _defaults: tuple[str, ...] = (
        "p1.2.d",
        "p1.2.h",
        "p1.2.l",
        "p1.2.r",
        "p1.3.h",
        "p1.3.r",
        "p1.4.h",
        "p1.4.r",
        "p2.2.e",
        "p2.2.k",
        "p2.3.g",
        "p2.4.k",
        "p3.2.d",
        "p3.2.h",
        "p3.2.l",
    )

    @property
    def domain(self) -> str:
        return "top"

    @property
    def target_dir(self) -> Path:
        return self._target_dir

    @property
    def default_instances(self) -> tuple[str, ...]:
        return self._defaults

    def fetch(self, names: list[str] | None = None, *, force: bool = False) -> FetchReport:
        selected = names or list(self._defaults)
        downloaded: list[str] = []
        skipped: list[str] = []

        for name in selected:
            stem = name.removesuffix(".txt")
            dest = self._target_dir / f"{stem}.txt"
            mirrors = [
                f"https://raw.githubusercontent.com/jonathan-is-working/team-orienteering-problem/main/data/benchmarks/chao/{stem}.txt",
            ]
            if download_with_mirrors(mirrors, dest, force=force):
                downloaded.append(dest.name)
            else:
                skipped.append(dest.name)

        return FetchReport(self.domain, self._target_dir, tuple(downloaded), tuple(skipped))


@dataclass(frozen=True)
class ORLibraryPortfolioFetcher:
    """Fetches Beasley's OR-Library Portfolio instances (``port1..5`` & ``portf1..5``) for Activity 1."""

    _target_dir: Path = PORTFOLIO_DATA_DIR
    _defaults: tuple[str, ...] = (
        "port1",
        "port2",
        "port3",
        "port4",
        "port5",
        "portf1",
        "portf2",
        "portf3",
        "portf4",
        "portf5",
    )

    @property
    def domain(self) -> str:
        return "portfolio"

    @property
    def target_dir(self) -> Path:
        return self._target_dir

    @property
    def default_instances(self) -> tuple[str, ...]:
        return self._defaults

    def fetch(self, names: list[str] | None = None, *, force: bool = False) -> FetchReport:
        selected = names or list(self._defaults)
        downloaded: list[str] = []
        skipped: list[str] = []

        for name in selected:
            stem = name.removesuffix(".txt")
            dest = self._target_dir / f"{stem}.txt"
            mirrors = [f"https://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/{stem}.txt"]
            if download_with_mirrors(mirrors, dest, force=force):
                downloaded.append(dest.name)
            else:
                skipped.append(dest.name)

        return FetchReport(self.domain, self._target_dir, tuple(downloaded), tuple(skipped))


@dataclass(frozen=True)
class PisingerKnapsackFetcher:
    """Fetches Pisinger low-dimensional 0-1 Knapsack instances and optima for Activity 4."""

    _target_dir: Path = KNAPSACK_DATA_DIR
    _defaults: tuple[str, ...] = (
        "f1_l-d_kp_10_269",
        "f2_l-d_kp_20_878",
        "f3_l-d_kp_4_20",
        "f4_l-d_kp_4_11",
        "f5_l-d_kp_15_375",
        "f6_l-d_kp_10_60",
        "f7_l-d_kp_7_50",
        "f8_l-d_kp_23_10000",
        "f9_l-d_kp_5_80",
        "f10_l-d_kp_20_879",
    )

    RAW_BASE = "https://raw.githubusercontent.com/dnlfm/knapsack-01-instances/main/pisinger_instances_01_KP"

    @property
    def domain(self) -> str:
        return "knapsack"

    @property
    def target_dir(self) -> Path:
        return self._target_dir

    @property
    def default_instances(self) -> tuple[str, ...]:
        return self._defaults

    def _discover_all(self) -> list[str]:
        api_url = "https://api.github.com/repos/dnlfm/knapsack-01-instances/contents/pisinger_instances_01_KP/low-dimensional"
        entries = json.loads(download_bytes(api_url).decode("utf-8"))
        return [e["name"] for e in entries if e.get("type") == "file"]

    def fetch(self, names: list[str] | None = None, *, force: bool = False) -> FetchReport:
        selected = names if names is not None else list(self._defaults)
        if selected == ["*"]:
            selected = self._discover_all()

        downloaded: list[str] = []
        skipped: list[str] = []
        inst_dir = self._target_dir / "low-dimensional"
        opt_dir = self._target_dir / "low-dimensional-optimum"

        for name in selected:
            inst_dest = inst_dir / name
            opt_dest = opt_dir / name
            if download_with_mirrors([f"{self.RAW_BASE}/low-dimensional/{name}"], inst_dest, force=force):
                downloaded.append(f"low-dimensional/{name}")
            else:
                skipped.append(f"low-dimensional/{name}")
            if download_with_mirrors([f"{self.RAW_BASE}/low-dimensional-optimum/{name}"], opt_dest, force=force):
                downloaded.append(f"low-dimensional-optimum/{name}")
            else:
                skipped.append(f"low-dimensional-optimum/{name}")

        return FetchReport(self.domain, self._target_dir, tuple(downloaded), tuple(skipped))


@dataclass(frozen=True)
class TaillardPFSPFetcher:
    """Fetches Taillard Permutation Flow-Shop (PFSP) benchmarks into ``data/pfsp/`` for Activity 14."""

    _target_dir: Path = PFSP_DATA_DIR
    _defaults: tuple[str, ...] = (
        "tai20_5_0",
        "tai20_10_0",
        "tai20_20_0",
        "tai50_5_0",
        "tai50_10_0",
        "tai50_20_0",
        "tai100_10_0",
        "tai100_20_0",
    )

    RAW_BASE = "https://raw.githubusercontent.com/chneau/go-taillard/master/pfsp/instances"

    @property
    def domain(self) -> str:
        return "pfsp"

    @property
    def target_dir(self) -> Path:
        return self._target_dir

    @property
    def default_instances(self) -> tuple[str, ...]:
        return self._defaults

    def fetch(self, names: list[str] | None = None, *, force: bool = False) -> FetchReport:
        selected = names or list(self._defaults)
        downloaded: list[str] = []
        skipped: list[str] = []

        for name in selected:
            stem = name.removesuffix(".fsp")
            dest = self._target_dir / f"{stem}.fsp"
            if download_with_mirrors([f"{self.RAW_BASE}/{stem}.fsp"], dest, force=force):
                downloaded.append(dest.name)
            else:
                skipped.append(dest.name)

        return FetchReport(self.domain, self._target_dir, tuple(downloaded), tuple(skipped))


@dataclass(frozen=True)
class PSPLIBRCPSPFetcher:
    """Fetches PSPLIB single-mode RCPSP instances (j30, j60, j120) into ``data/rcpsp/`` for Activity 22a.

    The official PSPLIB server is mirrored by the ``ptal/kobe-scheduling`` repository, which also ships the
    optimal makespans of j30 (``optimum.csv``). Names are ``<set>/<instance>``, e.g. ``j30/j301_1``.
    """

    _target_dir: Path = RCPSP_DATA_DIR
    RAW_BASE = "https://raw.githubusercontent.com/ptal/kobe-scheduling/master/data/rcpsp"
    PARAMETERS = {"j30": 48, "j60": 48, "j120": 60}

    @property
    def domain(self) -> str:
        return "rcpsp"

    @property
    def target_dir(self) -> Path:
        return self._target_dir

    @property
    def default_instances(self) -> tuple[str, ...]:
        return self.set_instances("j30") + ("j30/optimum",)

    @classmethod
    def set_instances(cls, set_name: str) -> tuple[str, ...]:
        """All instance names of one PSPLIB set (parameter combinations x 10 instances)."""
        return tuple(f"{set_name}/{set_name}{p}_{k}" for p in range(1, cls.PARAMETERS[set_name] + 1) for k in range(1, 11))

    def fetch(self, names: list[str] | None = None, *, force: bool = False) -> FetchReport:
        selected = names or list(self.default_instances)
        downloaded: list[str] = []
        skipped: list[str] = []
        for name in selected:
            set_name, stem = name.split("/")
            if stem == "optimum":
                url, dest = f"{self.RAW_BASE}/{set_name}.sm/optimum/optimum.csv", self._target_dir / set_name / "optimum.csv"
            else:
                url, dest = f"{self.RAW_BASE}/{set_name}.sm/{stem}.sm", self._target_dir / set_name / f"{stem}.sm"
            if download_with_mirrors([url], dest, force=force):
                downloaded.append(name)
            else:
                skipped.append(name)
        return FetchReport(self.domain, self._target_dir, tuple(downloaded), tuple(skipped))


FETCHERS: dict[str, DatasetFetcher] = {
    "tsp": TSPLIBFetcher(),
    "vrp": CVRPLIBFetcher(),
    "top": ChaoTOPFetcher(),
    "portfolio": ORLibraryPortfolioFetcher(),
    "knapsack": PisingerKnapsackFetcher(),
    "pfsp": TaillardPFSPFetcher(),
}
# PSPLIBRCPSPFetcher is used directly by shared.algorithms.rcpsp.parser (kept out of FETCHERS so that the
# registry contract tested by Borja Albert Gramaje (A) stays unchanged).


def get_fetcher(domain: str) -> DatasetFetcher:
    """Return the registered ``DatasetFetcher`` for ``domain``."""
    key = domain.lower()
    if key not in FETCHERS:
        raise KeyError(f"Unknown dataset domain '{domain}'. Available: {sorted(FETCHERS)}")
    return FETCHERS[key]


def fetch_domain(domain: str, names: list[str] | None = None, *, force: bool = False) -> FetchReport:
    """Convenience helper invoking ``get_fetcher(domain).fetch(...)``."""
    return get_fetcher(domain).fetch(names, force=force)
