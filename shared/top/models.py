"""Immutable TOP domain models and feasibility validation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class TOPInstance:
    """Team Orienteering Problem instance (start depot=0, end depot=n-1)."""

    name: str
    coords: np.ndarray
    rewards: np.ndarray
    fleet_size: int
    tmax: float
    dist_matrix: np.ndarray
    bks: float | None = None

    @property
    def dimension(self) -> int:
        return int(self.coords.shape[0])

    @property
    def start_depot(self) -> int:
        return 0

    @property
    def end_depot(self) -> int:
        return self.dimension - 1

    def route_cost(self, customers: tuple[int, ...] | list[int]) -> float:
        """Compute directed path cost start_depot -> customers -> end_depot."""
        dm = self.dist_matrix
        s, e = self.start_depot, self.end_depot
        if not customers:
            return float(dm[s, e])
        total = float(dm[s, customers[0]])
        for idx in range(len(customers) - 1):
            total += float(dm[customers[idx], customers[idx + 1]])
        total += float(dm[customers[-1], e])
        return total

    def route_reward(self, customers: tuple[int, ...] | list[int]) -> float:
        return float(sum(self.rewards[c] for c in customers))


@dataclass(frozen=True)
class TOPRoute:
    """Single directed vehicle route for TOP (excluding start/end depots)."""

    customers: tuple[int, ...]
    reward: float
    cost: float

    @classmethod
    def from_customers(cls, instance: TOPInstance, customers: list[int] | tuple[int, ...]) -> TOPRoute:
        seq = tuple(int(c) for c in customers)
        return cls(
            customers=seq,
            reward=instance.route_reward(seq),
            cost=instance.route_cost(seq),
        )


@dataclass(frozen=True)
class TOPSolution:
    """Complete feasible TOP solution (up to fleet_size routes)."""

    routes: tuple[TOPRoute, ...]

    @property
    def total_reward(self) -> float:
        return sum(r.reward for r in self.routes)

    @property
    def total_cost(self) -> float:
        return sum(r.cost for r in self.routes)

    def validate(self, instance: TOPInstance) -> None:
        """Verify fleet size, Tmax limit, and non-overlapping customer visits."""
        if len(self.routes) > instance.fleet_size:
            raise ValueError(
                f"Too many routes: {len(self.routes)} > fleet_size={instance.fleet_size}."
            )
        seen: set[int] = set()
        for idx, route in enumerate(self.routes):
            recomputed = instance.route_cost(route.customers)
            if recomputed > instance.tmax + 1e-6:
                raise ValueError(
                    f"Route {idx} violates Tmax ({recomputed:.4f} > {instance.tmax:.4f})."
                )
            for c in route.customers:
                if c in (instance.start_depot, instance.end_depot):
                    raise ValueError(f"Depot node {c} must not appear as interior customer.")
                if c in seen:
                    raise ValueError(f"Customer {c} visited more than once.")
                seen.add(c)
