"""Input modelling: maximum-likelihood fitting of candidate distributions and goodness-of-fit ranking."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
from scipy import stats

from shared.algorithms.simulation.statistics import anderson_darling, kolmogorov_smirnov


@dataclass(frozen=True)
class CandidateDistribution:
    """A scipy family fitted by maximum likelihood; positive families keep the location fixed at 0."""

    name: str
    scipy_name: str
    positive: bool = False

    @property
    def family(self) -> stats.rv_continuous:
        return getattr(stats, self.scipy_name)

    def supports(self, data: np.ndarray) -> bool:
        return not self.positive or bool(np.all(data > 0))

    def fit(self, data: np.ndarray) -> tuple[float, ...]:
        return tuple(float(v) for v in (self.family.fit(data, floc=0) if self.positive else self.family.fit(data)))

    def n_free_params(self, params: tuple[float, ...]) -> int:
        return len(params) - (1 if self.positive else 0)


DEFAULT_CANDIDATES: tuple[CandidateDistribution, ...] = (
    CandidateDistribution("normal", "norm"),
    CandidateDistribution("lognormal", "lognorm", positive=True),
    CandidateDistribution("exponential", "expon", positive=True),
    CandidateDistribution("gamma", "gamma", positive=True),
    CandidateDistribution("weibull", "weibull_min", positive=True),
    CandidateDistribution("uniform", "uniform"),
)


@dataclass(frozen=True)
class DistributionFit:
    """Fitted distribution with likelihood-based and EDF goodness-of-fit measures."""

    name: str
    scipy_name: str
    params: tuple[float, ...]
    n_params: int
    log_likelihood: float
    aic: float
    ks: float
    ad: float
    ks_pvalue: float | None = None
    ad_pvalue: float | None = None

    def frozen(self) -> stats.rv_continuous:
        return getattr(stats, self.scipy_name)(*self.params)

    def describe_params(self) -> str:
        """Human-readable parameters in the usual textbook parametrisation."""
        p = self.params
        if self.name == "normal":
            return f"mu={p[0]:.3f}, sigma={p[1]:.3f}"
        if self.name == "lognormal":
            return f"mu_log={np.log(p[2]):.3f}, sigma_log={p[0]:.3f}"
        if self.name == "exponential":
            return f"mean={p[1]:.3f} (rate={1 / p[1]:.4f})"
        if self.name == "gamma":
            return f"shape={p[0]:.3f}, scale={p[2]:.3f}"
        if self.name == "weibull":
            return f"shape={p[0]:.3f}, scale={p[2]:.3f}"
        if self.name == "uniform":
            return f"a={p[0]:.3f}, b={p[0] + p[1]:.3f}"
        return ", ".join(f"{v:.4g}" for v in p)


def fit_distribution(data: np.ndarray, candidate: CandidateDistribution) -> DistributionFit:
    """MLE fit plus log-likelihood, AIC, Kolmogorov-Smirnov and Anderson-Darling statistics."""
    params = candidate.fit(data)
    dist = candidate.family(*params)
    loglik = float(np.sum(dist.logpdf(data)))
    k = candidate.n_free_params(params)
    return DistributionFit(
        candidate.name, candidate.scipy_name, params, k, loglik, 2 * k - 2 * loglik,
        kolmogorov_smirnov(data, dist.cdf), anderson_darling(data, dist.cdf),
    )


def bootstrap_pvalues(
    data: np.ndarray, candidate: CandidateDistribution, fit: DistributionFit, n_boot: int, rng: np.random.Generator
) -> tuple[float, float]:
    """Parametric-bootstrap p-values of KS and AD when the parameters were estimated from the same data.

    The tabulated KS p-value assumes known parameters and is far too lenient otherwise (Law, 2011);
    re-fitting on samples drawn from the fitted model gives the right null distribution.
    """
    dist = fit.frozen()
    ks_null, ad_null = np.empty(n_boot), np.empty(n_boot)
    for b in range(n_boot):
        sample = dist.rvs(size=data.size, random_state=rng)
        refit = fit_distribution(sample, candidate)
        ks_null[b], ad_null[b] = refit.ks, refit.ad
    return float(np.mean(ks_null >= fit.ks)), float(np.mean(ad_null >= fit.ad))


def rank_candidates(
    data: Sequence[float] | np.ndarray,
    candidates: Sequence[CandidateDistribution] = DEFAULT_CANDIDATES,
    n_boot: int = 0,
    rng: np.random.Generator | None = None,
) -> list[DistributionFit]:
    """Fit every supported candidate and sort by AIC (lower is better); optionally add bootstrap p-values."""
    x = np.asarray(data, dtype=float)
    fits = []
    for cand in candidates:
        if not cand.supports(x):
            continue
        fit = fit_distribution(x, cand)
        if n_boot > 0:
            ks_p, ad_p = bootstrap_pvalues(x, cand, fit, n_boot, rng if rng is not None else np.random.default_rng(0))
            fit = DistributionFit(fit.name, fit.scipy_name, fit.params, fit.n_params, fit.log_likelihood, fit.aic,
                                  fit.ks, fit.ad, ks_p, ad_p)
        fits.append(fit)
    return sorted(fits, key=lambda f: f.aic)
