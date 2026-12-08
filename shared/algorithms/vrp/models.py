"""Immutable CVRP domain models and feasibility validation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class CVRPInstance:
    """Capacitated Vehicle Routing Problem instance (depot is always index 0)."""

    name: str
    coords: np.ndarray
    demands: np.ndarray
    capacity: float
    dist_matrix: np.ndarray
    bks: float | None = None

    @property
    def dimension(self) -> int:
        return int(self.coords.shape[0])

    @property
    def num_customers(self) -> int:
        return self.dimension - 1

    def route_cost(self, customers: tuple[int, ...] | list[int]) -> float:
        """Compute round-trip cost 0 -> c_1 -> ... -> c_k -> 0."""
        if not customers:
            return 0.0
        dm = self.dist_matrix
        total = float(dm[0, customers[0]])
        for i in range(len(customers) - 1):
            total += float(dm[customers[i], customers[i + 1]])
        total += float(dm[customers[-1], 0])
        return total

    def route_demand(self, customers: tuple[int, ...] | list[int]) -> float:
        return float(sum(self.demands[c] for c in customers))


@dataclass(frozen=True)
class Route:
    """Single vehicle route (sequence of customer indices excluding depot 0)."""

    customers: tuple[int, ...]
    cost: float
    demand: float

    @classmethod
    def from_customers(cls, instance: CVRPInstance, customers: list[int] | tuple[int, ...]) -> Route:
        seq = tuple(int(c) for c in customers)
        return cls(
            customers=seq,
            cost=instance.route_cost(seq),
            demand=instance.route_demand(seq),
        )


@dataclass(frozen=True)
class CVRPSolution:
    """Complete CVRP solution consisting of disjoint feasible vehicle routes."""

    routes: tuple[Route, ...]

    @property
    def total_cost(self) -> float:
        return sum(r.cost for r in self.routes)

    @property
    def num_routes(self) -> int:
        return len(self.routes)

    def validate(self, instance: CVRPInstance) -> None:
        """Verify customer coverage, uniqueness, and vehicle capacity constraints."""
        visited: list[int] = []
        for idx, route in enumerate(self.routes):
            if not route.customers:
                raise ValueError(f"Route {idx} is empty.")
            if route.demand > instance.capacity + 1e-6:
                raise ValueError(
                    f"Route {idx} exceeds capacity ({route.demand:.2f} > {instance.capacity:.2f})."
                )
            visited.extend(route.customers)

        expected = set(range(1, instance.dimension))
        if len(visited) != len(expected) or set(visited) != expected:
            raise ValueError(
                f"Invalid customer coverage: visited {len(visited)} (unique {len(set(visited))}), "
                f"expected {len(expected)}."
            )
