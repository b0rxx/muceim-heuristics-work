"""Comparison of a computed efficient frontier against an OR-Library benchmark frontier."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from shared.algorithms.portfolio.models import FrontierPoint


@dataclass(frozen=True)
class FrontierDeviation:
    """Variance deviations of a frontier from the benchmark one over their common return range."""

    n_compared: int
    mean_abs: float
    max_abs: float
    mean_rel_pct: float
    max_rel_pct: float


def frontier_deviation(
    points: tuple[FrontierPoint, ...], benchmark: tuple[FrontierPoint, ...]
) -> FrontierDeviation:
    """Interpolate benchmark variance at our returns (overlapping range only) and measure |difference|."""
    bench_r = np.array([p.expected_return for p in benchmark])
    bench_v = np.array([p.variance for p in benchmark])
    order = np.argsort(bench_r)
    bench_r, bench_v = bench_r[order], bench_v[order]
    ours_r = np.array([p.expected_return for p in points])
    ours_v = np.array([p.variance for p in points])
    mask = (ours_r >= bench_r[0]) & (ours_r <= bench_r[-1])
    if not mask.any():
        raise ValueError("Frontiers have no overlapping return range")
    reference = np.interp(ours_r[mask], bench_r, bench_v)
    diff = np.abs(ours_v[mask] - reference)
    rel = 100.0 * diff / reference
    return FrontierDeviation(int(mask.sum()), float(diff.mean()), float(diff.max()), float(rel.mean()), float(rel.max()))
