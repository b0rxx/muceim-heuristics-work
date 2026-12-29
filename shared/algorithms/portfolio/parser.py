"""OR-Library (Beasley) portfolio instance and benchmark-frontier parsers."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from shared.algorithms.portfolio.models import FrontierPoint, PortfolioInstance
from shared.core.io import PORTFOLIO_DATA_DIR


def load_portfolio_instance(path: Path) -> PortfolioInstance:
    """Parse portK.txt: N, then N lines 'mean std', then 'i j correlation' (1-based, i <= j)."""
    tokens = path.read_text(encoding="utf-8").split()
    n = int(tokens[0])
    body = np.array(tokens[1:], dtype=float)
    mu = body[0 : 2 * n : 2].copy()
    std = body[1 : 2 * n : 2].copy()
    corr_block = body[2 * n :].reshape(-1, 3)
    corr = np.eye(n)
    i = corr_block[:, 0].astype(int) - 1
    j = corr_block[:, 1].astype(int) - 1
    corr[i, j] = corr_block[:, 2]
    corr[j, i] = corr_block[:, 2]
    cov = corr * np.outer(std, std)
    return PortfolioInstance(name=path.stem, mu=mu, cov=cov)


def load_benchmark_frontier(path: Path) -> tuple[FrontierPoint, ...]:
    """Parse portfK.txt: one 'mean_return variance' frontier point per line."""
    data = np.loadtxt(path, dtype=float, ndmin=2)
    return tuple(FrontierPoint(float(r), float(v)) for r, v in data)


def load_standard_portfolio_suite(
    names: list[str] | None = None,
    data_dir: Path = PORTFOLIO_DATA_DIR,
) -> list[PortfolioInstance]:
    """Load OR-Library instances (default port1..port5) from data_dir."""
    targets = names or [f"port{k}" for k in range(1, 6)]
    missing = [n for n in targets if not (data_dir / f"{n}.txt").exists()]
    if missing:
        raise FileNotFoundError(f"Missing portfolio files {missing} in {data_dir}")
    return [load_portfolio_instance(data_dir / f"{n}.txt") for n in targets]


@dataclass(frozen=True)
class RpopProblem:
    """Target-return portfolio problem of the course 'rpop' files (instance, target and reference optimum)."""

    instance: PortfolioInstance
    target_return: float
    reference_risk: float | None = None
    reference_weights: tuple[float, ...] | None = None


def load_rpop_problem(path: Path) -> RpopProblem:
    """Parse rpop_data_k.txt: '#' comments, target return, comma-separated returns, covariance rows.

    Comment lines 'optimal risk: v' and 'optimal sol: w1, w2, ...' (if present) become the reference optimum.
    """
    data: list[str] = []
    reference_risk: float | None = None
    reference_weights: tuple[float, ...] | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#"):
            key, _, value = line.lstrip("# ").partition(":")
            if key.strip() == "optimal risk":
                reference_risk = float(value)
            elif key.strip() == "optimal sol":
                reference_weights = tuple(float(v) for v in value.split(","))
            continue
        data.append(line)
    target = float(data[0])
    mu = np.array(data[1].split(","), dtype=float)
    cov = np.array([row.split(",") for row in data[2:]], dtype=float)
    if cov.shape != (mu.shape[0], mu.shape[0]):
        raise ValueError(f"{path.name}: covariance {cov.shape} does not match {mu.shape[0]} assets")
    return RpopProblem(PortfolioInstance(path.stem, mu, cov), target, reference_risk, reference_weights)
