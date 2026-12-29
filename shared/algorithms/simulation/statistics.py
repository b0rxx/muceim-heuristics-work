"""Output-analysis and goodness-of-fit statistics for simulation studies (confidence intervals, EDF tests)."""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np
from scipy import stats


@dataclass(frozen=True)
class ConfidenceInterval:
    """Two-sided confidence interval for a mean estimated from independent replications."""

    mean: float
    std: float
    n: int
    level: float
    half_width: float

    @property
    def lower(self) -> float:
        return self.mean - self.half_width

    @property
    def upper(self) -> float:
        return self.mean + self.half_width

    def contains(self, value: float) -> bool:
        return self.lower <= value <= self.upper


def mean_ci(values: Sequence[float] | np.ndarray, level: float = 0.95, method: str = "t") -> ConfidenceInterval:
    """CI for the mean: Student-t quantile ('t', exact for normal output) or the normal quantile ('z')."""
    x = np.asarray(values, dtype=float)
    n = x.size
    if n < 2:
        raise ValueError("At least two replications are needed for a confidence interval")
    s = float(x.std(ddof=1))
    if method == "t":
        q = float(stats.t.ppf(0.5 + level / 2, n - 1))
    elif method == "z":
        q = float(stats.norm.ppf(0.5 + level / 2))
    else:
        raise ValueError(f"Unknown CI method '{method}'")
    return ConfidenceInterval(float(x.mean()), s, n, level, q * s / math.sqrt(n))


def anderson_darling(sample: Sequence[float] | np.ndarray, cdf: Callable[[np.ndarray], np.ndarray]) -> float:
    """Anderson-Darling statistic A^2 of a sample against a fully specified (fitted) CDF."""
    x = np.sort(np.asarray(sample, dtype=float))
    n = x.size
    u = np.clip(cdf(x), 1e-12, 1 - 1e-12)
    i = np.arange(1, n + 1)
    return float(-n - np.mean((2 * i - 1) * (np.log(u) + np.log(1 - u[::-1]))))


def kolmogorov_smirnov(sample: Sequence[float] | np.ndarray, cdf: Callable[[np.ndarray], np.ndarray]) -> float:
    """Kolmogorov-Smirnov statistic D = sup |F_n(x) - F(x)| against a fitted CDF."""
    x = np.sort(np.asarray(sample, dtype=float))
    n = x.size
    u = cdf(x)
    i = np.arange(1, n + 1)
    return float(max(np.max(i / n - u), np.max(u - (i - 1) / n)))


def describe(values: Sequence[float] | np.ndarray) -> dict[str, float]:
    """Basic sample statistics used in MCS output reports (Raychaudhuri, 2008, Section 6.1)."""
    x = np.asarray(values, dtype=float)
    return {
        "n": float(x.size),
        "mean": float(x.mean()),
        "median": float(np.median(x)),
        "std": float(x.std(ddof=1)),
        "skewness": float(stats.skew(x, bias=False)),
        "min": float(x.min()),
        "max": float(x.max()),
        "std_error": float(x.std(ddof=1) / math.sqrt(x.size)),
    }
