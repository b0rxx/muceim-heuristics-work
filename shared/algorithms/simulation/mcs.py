"""Static Monte Carlo simulation of a single-period order (newsvendor) model, as in the course bookstore spreadsheet."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DiscreteDistribution:
    """Discrete random variable sampled by inverse transform, exactly like Excel's VLOOKUP on cumulative probabilities."""

    values: tuple[float, ...]
    probabilities: tuple[float, ...]

    def __post_init__(self) -> None:
        if len(self.values) != len(self.probabilities) or abs(sum(self.probabilities) - 1.0) > 1e-9:
            raise ValueError("Values and probabilities must have the same length and the probabilities must sum to 1")

    @property
    def lower_cumulative(self) -> np.ndarray:
        """Cumulative probability before each value (column 'Cum. Prob.' of the spreadsheet)."""
        return np.concatenate(([0.0], np.cumsum(self.probabilities)[:-1]))

    def inverse_cdf(self, u: np.ndarray) -> np.ndarray:
        """Largest value whose lower cumulative probability is <= u (VLOOKUP approximate match)."""
        idx = np.searchsorted(self.lower_cumulative, np.asarray(u, dtype=float), side="right") - 1
        return np.asarray(self.values, dtype=float)[idx]

    def mean(self) -> float:
        return float(np.dot(self.values, self.probabilities))


@dataclass(frozen=True)
class NewsvendorModel:
    """Order Q units at a unit cost, sell min(D, Q) at a unit price and return the unsold units for a refund."""

    unit_cost: float
    unit_price: float
    unit_refund: float
    demand: DiscreteDistribution

    def profit(self, order_quantity: float, demand: np.ndarray) -> np.ndarray:
        """Profit = revenue + refund - cost (columns D, F and E of the spreadsheet)."""
        d = np.asarray(demand, dtype=float)
        revenue = self.unit_price * np.minimum(d, order_quantity)
        refund = self.unit_refund * np.maximum(order_quantity - d, 0.0)
        return revenue + refund - self.unit_cost * order_quantity

    def expected_profit(self, order_quantity: float) -> float:
        """Exact expected profit: the profit of every demand value weighted by its probability."""
        return float(np.dot(self.demand.probabilities, self.profit(order_quantity, np.array(self.demand.values))))

    def critical_ratio(self) -> float:
        """Newsvendor critical ratio c_u / (c_u + c_o), underage c_u = price - cost, overage c_o = cost - refund."""
        under, over = self.unit_price - self.unit_cost, self.unit_cost - self.unit_refund
        return under / (under + over)

    def optimal_order(self) -> float:
        """Smallest demand value whose cumulative probability reaches the critical ratio."""
        cdf = np.cumsum(self.demand.probabilities)
        return float(self.demand.values[int(np.argmax(cdf >= self.critical_ratio() - 1e-12))])

    def simulate(self, order_quantity: float, uniforms: np.ndarray) -> np.ndarray:
        """Profits of the replications driven by the given U(0,1) numbers (one per replication)."""
        return self.profit(order_quantity, self.demand.inverse_cdf(uniforms))


BOOKSTORE = NewsvendorModel(
    unit_cost=7.5, unit_price=10.0, unit_refund=2.5,
    demand=DiscreteDistribution((100, 150, 200, 250, 300), (0.30, 0.20, 0.30, 0.15, 0.05)),
)
