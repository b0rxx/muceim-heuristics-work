"""Markowitz long-only mean-variance QP with injectable OSQP / HiGHS backends and frontier sweep."""

from __future__ import annotations

import time
import warnings
from dataclasses import dataclass
from typing import Protocol

import highspy
import numpy as np
import osqp
import scipy.sparse as sp

from shared.algorithms.portfolio.models import EfficientFrontier, Portfolio, PortfolioInstance
from shared.core.results import SolveResult

_INF = float("inf")


@dataclass(frozen=True)
class QPResult:
    """Optimal portfolio of one QP together with its wall-clock solve time."""

    portfolio: Portfolio
    objective: float
    elapsed_ms: float


class QPBackend(Protocol):
    """Solves long-only, fully invested mean-variance QPs for a PortfolioInstance.

    ``solve`` minimises x'Cov x s.t. 1'x = 1, x >= 0 and (optionally) mu'x >= R (or = R);
    ``solve_tradeoff`` minimises x'Cov x - w * mu'x s.t. 1'x = 1, x >= 0 (w = 0 is min variance).
    """

    @property
    def name(self) -> str: ...

    def solve(
        self, instance: PortfolioInstance, target_return: float | None = None, equality: bool = False
    ) -> QPResult: ...

    def solve_tradeoff(self, instance: PortfolioInstance, return_weight: float) -> QPResult: ...


def _return_bounds(target_return: float | None, equality: bool) -> tuple[float, float]:
    """Bounds (lower, upper) of the row mu'x for the requested return constraint."""
    if target_return is None:
        return -_INF, _INF
    return (target_return, target_return) if equality else (target_return, _INF)


def _to_result(instance: PortfolioInstance, raw_weights: np.ndarray, start: float) -> QPResult:
    """Clean solver output (clip, renormalise), validate it and package it with the elapsed time."""
    weights = np.clip(np.asarray(raw_weights, dtype=float), 0.0, None)
    portfolio = Portfolio(weights / weights.sum())
    portfolio.validate(instance)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return QPResult(portfolio, portfolio.variance(instance), elapsed_ms)


class OSQPBackend:
    """OSQP (ADMM) backend: one setup per instance, then data updates with warm start."""

    def __init__(self, eps: float = 1e-9, max_iter: int = 100_000, polish: bool = True) -> None:
        self._eps = eps
        self._max_iter = max_iter
        self._polish = polish
        self._cached_instance: PortfolioInstance | None = None
        self._problem: osqp.OSQP | None = None
        self._obj_scale = 1.0
        self._mu_center = 0.0
        self._mu_scale = 1.0

    @property
    def name(self) -> str:
        return "OSQP"

    def _setup(self, instance: PortfolioInstance) -> osqp.OSQP:
        n = instance.n_assets
        # Normalised data: raw covariances (~1e-3) and a return row almost parallel to 1'x = 1 slow ADMM down.
        self._obj_scale = 1.0 / float(np.mean(np.diag(instance.cov)))
        self._mu_center, self._mu_scale = float(instance.mu.mean()), float(instance.mu.std()) or 1.0
        p_mat = sp.triu(sp.csc_matrix(2.0 * self._obj_scale * instance.cov), format="csc")
        mu_row = (instance.mu - self._mu_center) / self._mu_scale
        a_mat = sp.vstack([sp.csc_matrix(np.ones((1, n))), sp.csc_matrix(mu_row[None, :]), sp.eye(n)], format="csc")
        lower = np.concatenate([[1.0, -_INF], np.zeros(n)])
        upper = np.concatenate([[1.0, _INF], np.full(n, _INF)])
        problem = osqp.OSQP()
        problem.setup(
            p_mat,
            np.zeros(n),
            a_mat,
            lower,
            upper,
            eps_abs=self._eps,
            eps_rel=self._eps,
            max_iter=self._max_iter,
            polishing=self._polish,
            verbose=False,
        )
        self._problem, self._cached_instance = problem, instance
        return problem

    def _run(self, instance: PortfolioInstance, q: np.ndarray, low: float, up: float, start: float) -> QPResult:
        problem = self._problem if self._cached_instance is instance and self._problem else self._setup(instance)
        n = instance.n_assets
        low, up = (low - self._mu_center) / self._mu_scale, (up - self._mu_center) / self._mu_scale
        problem.update(
            q=self._obj_scale * q,
            l=np.concatenate([[1.0, low], np.zeros(n)]),
            u=np.concatenate([[1.0, up], np.full(n, _INF)]),
        )
        res = problem.solve(raise_error=False)
        if res.info.status_val not in (1, 2):  # 1 = solved, 2 = solved inaccurate
            raise RuntimeError(f"OSQP failed on {instance.name}: {res.info.status}")
        if res.info.status_val == 2:  # reduced-accuracy solution: accept but never silently
            warnings.warn(f"OSQP returned a 'solved inaccurate' solution on {instance.name}", stacklevel=2)
        return _to_result(instance, res.x, start)

    def solve(
        self, instance: PortfolioInstance, target_return: float | None = None, equality: bool = False
    ) -> QPResult:
        start = time.perf_counter()
        low, up = _return_bounds(target_return, equality)
        return self._run(instance, np.zeros(instance.n_assets), low, up, start)

    def solve_tradeoff(self, instance: PortfolioInstance, return_weight: float) -> QPResult:
        start = time.perf_counter()
        return self._run(instance, -return_weight * instance.mu, -_INF, _INF, start)


class HiGHSBackend:
    """HiGHS backend (active-set convex QP): model built once per instance, costs/bounds edited per solve."""

    def __init__(self) -> None:
        self._cached_instance: PortfolioInstance | None = None
        self._highs: highspy.Highs | None = None
        self._obj_scale = 1.0

    @property
    def name(self) -> str:
        return "HiGHS"

    def _setup(self, instance: PortfolioInstance) -> highspy.Highs:
        n = instance.n_assets
        highs = highspy.Highs()
        highs.setOptionValue("output_flag", False)
        inf = highspy.kHighsInf
        highs.addCols(n, np.zeros(n), np.zeros(n), np.full(n, inf), 0, np.array([]), np.array([]), np.array([]))
        idx = np.arange(n, dtype=np.int32)
        highs.addRow(1.0, 1.0, n, idx, np.ones(n))
        highs.addRow(-inf, inf, n, idx, instance.mu.astype(float))
        # HiGHS minimises 0.5 x'Qx + c'x: use Q = 2 Cov / mean(diag Cov) (its active-set solver stalls on raw ~1e-3 data).
        self._obj_scale = 1.0 / float(np.mean(np.diag(instance.cov)))
        q_lower = sp.tril(sp.csc_matrix(2.0 * self._obj_scale * instance.cov), format="csc")
        hessian = highspy.HighsHessian()
        hessian.dim_ = n
        hessian.format_ = highspy.HessianFormat.kTriangular
        hessian.start_ = q_lower.indptr.astype(np.int32)
        hessian.index_ = q_lower.indices.astype(np.int32)
        hessian.value_ = q_lower.data.astype(float)
        highs.passHessian(hessian)
        self._highs, self._cached_instance = highs, instance
        return highs

    def _run(self, instance: PortfolioInstance, cost: np.ndarray, low: float, up: float, start: float) -> QPResult:
        highs = self._highs if self._cached_instance is instance and self._highs else self._setup(instance)
        inf = highspy.kHighsInf
        highs.changeColsCost(instance.n_assets, np.arange(instance.n_assets, dtype=np.int32), self._obj_scale * cost)
        highs.changeRowBounds(1, max(low, -inf), min(up, inf))
        highs.run()
        status = highs.getModelStatus()
        if status != highspy.HighsModelStatus.kOptimal:
            raise RuntimeError(f"HiGHS failed on {instance.name}: {status}")
        return _to_result(instance, highs.getSolution().col_value, start)

    def solve(
        self, instance: PortfolioInstance, target_return: float | None = None, equality: bool = False
    ) -> QPResult:
        start = time.perf_counter()
        low, up = _return_bounds(target_return, equality)
        return self._run(instance, np.zeros(instance.n_assets), low, up, start)

    def solve_tradeoff(self, instance: PortfolioInstance, return_weight: float) -> QPResult:
        start = time.perf_counter()
        return self._run(instance, -return_weight * instance.mu, -_INF, _INF, start)


def max_return_vertex_weight(instance: PortfolioInstance) -> tuple[Portfolio, float]:
    """Return the single-asset max-return portfolio and the smallest return weight that makes it optimal.

    Asset i* is optimal for min x'Cov x - w mu'x iff w >= max_j 2 (Cov_ii - Cov_ij) / (mu_i - mu_j)
    over all assets j with mu_j < mu_i (KKT conditions at the vertex x = e_i*).
    """
    best = int(np.argmax(instance.mu))
    others = np.flatnonzero(instance.mu < instance.mu[best])
    ratios = 2.0 * (instance.cov[best, best] - instance.cov[best, others]) / (instance.mu[best] - instance.mu[others])
    weights = np.zeros(instance.n_assets)
    weights[best] = 1.0
    return Portfolio(weights), float(max(ratios.max(initial=0.0), 0.0))


class MarkowitzFrontierSolver:
    """Computes the unconstrained long-only efficient frontier with an injected QP backend."""

    def __init__(self, backend: QPBackend, n_points: int = 100, min_weight_ratio: float = 1e-3) -> None:
        if n_points < 3:
            raise ValueError("n_points must be at least 3")
        self._backend = backend
        self._n_points = n_points
        self._min_weight_ratio = min_weight_ratio

    @property
    def name(self) -> str:
        return f"markowitz-frontier({self._backend.name})"

    def solve_target(self, instance: PortfolioInstance, target_return: float) -> QPResult:
        """Min-variance portfolio with expected return >= target_return (single QP)."""
        return self._backend.solve(instance, target_return, equality=False)

    def solve(
        self, instance: PortfolioInstance, rng: np.random.Generator | None = None
    ) -> SolveResult[EfficientFrontier]:
        """Sweep the return weight w from 0 (min variance) to the max-return vertex; rng is unused.

        The weight grid is geometric (w_k = w_vertex * r^(1 - k/(m-1))), which spreads points over the
        whole frontier; the max-return vertex is appended analytically because its QP is degenerate.
        """
        vertex, w_vertex = max_return_vertex_weight(instance)
        weights = np.concatenate([[0.0], w_vertex * np.geomspace(self._min_weight_ratio, 0.95, self._n_points - 2)])
        results = [self._backend.solve_tradeoff(instance, float(w)) for w in weights]
        portfolios = [r.portfolio for r in results] + [vertex]
        times = [r.elapsed_ms for r in results] + [0.0]
        frontier = EfficientFrontier(tuple(portfolios))
        frontier.validate(instance)
        variances = tuple(p.variance(instance) for p in frontier.portfolios)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=frontier,
            objective=variances[0],
            elapsed_ms=float(sum(times)),
            metadata={"qp_times_ms": tuple(times), "variances": variances, "n_points": self._n_points, "n_qps": len(results)},
        )
