"""Immutable portfolio domain models and feasibility validation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PortfolioInstance:
    """Mean-variance instance: expected returns mu and covariance matrix cov."""

    name: str
    mu: np.ndarray
    cov: np.ndarray

    @property
    def n_assets(self) -> int:
        return int(self.mu.shape[0])

    @property
    def dimension(self) -> int:
        return self.n_assets


@dataclass(frozen=True)
class FrontierPoint:
    """One (expected return, variance) point of an efficient frontier."""

    expected_return: float
    variance: float

    @property
    def std_dev(self) -> float:
        return float(np.sqrt(max(self.variance, 0.0)))


@dataclass(frozen=True)
class Portfolio:
    """Long-only, fully invested asset weights."""

    weights: np.ndarray

    def expected_return(self, instance: PortfolioInstance) -> float:
        return float(instance.mu @ self.weights)

    def variance(self, instance: PortfolioInstance) -> float:
        return float(self.weights @ instance.cov @ self.weights)

    def validate(self, instance: PortfolioInstance, tol: float = 1e-6) -> None:
        """Raise ValueError unless weights sum to one and are non-negative (within tol)."""
        if self.weights.shape != (instance.n_assets,):
            raise ValueError(f"Expected {instance.n_assets} weights, got shape {self.weights.shape}")
        if abs(float(self.weights.sum()) - 1.0) > tol:
            raise ValueError(f"Weights sum to {self.weights.sum():.9f}, expected 1")
        if float(self.weights.min()) < -tol:
            raise ValueError(f"Negative weight {self.weights.min():.3e} violates x >= 0")


@dataclass(frozen=True)
class EfficientFrontier:
    """Ordered set of efficient portfolios (increasing expected return)."""

    portfolios: tuple[Portfolio, ...]

    def points(self, instance: PortfolioInstance) -> tuple[FrontierPoint, ...]:
        return tuple(FrontierPoint(p.expected_return(instance), p.variance(instance)) for p in self.portfolios)

    def validate(self, instance: PortfolioInstance, tol: float = 1e-6) -> None:
        for portfolio in self.portfolios:
            portfolio.validate(instance, tol)
        returns = [p.expected_return(instance) for p in self.portfolios]
        if any(b < a - tol for a, b in zip(returns, returns[1:], strict=False)):
            raise ValueError("Frontier returns must be non-decreasing")
