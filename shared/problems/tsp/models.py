"""Immutable TSP domain models and tour validation utilities."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class TSPInstance:
    """Symmetric TSP benchmark instance with precomputed distance matrix."""

    name: str
    coords: np.ndarray
    dist_matrix: np.ndarray
    bks: float | None = None
    edge_weight_type: str = "EUC_2D"

    @property
    def dimension(self) -> int:
        return int(self.dist_matrix.shape[0])

    def tour_cost(self, tour: tuple[int, ...] | list[int]) -> float:
        """Evaluate closed Hamiltonian cycle cost in O(n)."""
        n = len(tour)
        if n == 0:
            return 0.0
        dm = self.dist_matrix
        total = 0.0
        for i in range(n):
            total += float(dm[tour[i], tour[(i + 1) % n]])
        return total

    def validate_tour(self, tour: tuple[int, ...] | list[int]) -> None:
        """Raise ValueError if tour is not a valid permutation of 0..n-1."""
        n = self.dimension
        if len(tour) != n:
            raise ValueError(f"Expected tour of length {n}, got {len(tour)}.")
        if len(set(tour)) != n or min(tour) != 0 or max(tour) != n - 1:
            raise ValueError("Tour must visit every city 0..n-1 exactly once.")


@dataclass(frozen=True)
class TSPSolution:
    """Immutable TSP tour paired with its evaluated cost."""

    tour: tuple[int, ...]
    cost: float

    @classmethod
    def from_tour(cls, instance: TSPInstance, tour: list[int] | tuple[int, ...]) -> TSPSolution:
        tour_tuple = tuple(int(c) for c in tour)
        return cls(tour=tour_tuple, cost=instance.tour_cost(tour_tuple))
