"""Multi-source team orienteering problem (MS-TOP) built by merging Chao TOP instances (Neroni et al., 2025)."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.top.models import TOPInstance, TOPSolution


@dataclass(frozen=True)
class MSTOPInstance:
    """Customers, several source depots with their own fleets and one common sink depot (Euclidean times)."""

    name: str
    sources: np.ndarray = field(repr=False)  # (k, 2) coordinates of the source depots
    sink: np.ndarray = field(repr=False)  # (2,)
    customers: np.ndarray = field(repr=False)  # (n, 2)
    rewards: np.ndarray = field(repr=False)  # (n,)
    vehicles: tuple[int, ...] = ()
    tmax: float = 0.0
    parts: tuple[str, ...] = ()

    @property
    def n_sources(self) -> int:
        return int(self.sources.shape[0])

    @property
    def n_customers(self) -> int:
        return int(self.customers.shape[0])

    def source_customer_times(self) -> np.ndarray:
        """t[j, i]: travel time from source j to customer i."""
        diff = self.sources[:, None, :] - self.customers[None, :, :]
        return np.hypot(diff[..., 0], diff[..., 1])

    def subproblem(self, source: int, customers: list[int]) -> TOPInstance:
        """Single-source TOP of one depot with its assigned customers (start = source, end = common sink)."""
        coords = np.vstack([self.sources[source], self.customers[customers], self.sink])
        rewards = np.concatenate([[0.0], self.rewards[customers], [0.0]])
        diff = coords[:, None, :] - coords[None, :, :]
        dm = np.hypot(diff[..., 0], diff[..., 1])
        return TOPInstance(f"{self.name}/s{source}", coords, rewards, self.vehicles[source], self.tmax, dm)


@dataclass(frozen=True)
class MSTOPSolution:
    """One TOP solution per source depot, with the customer indices of the MS-TOP instance."""

    assignment: tuple[tuple[int, ...], ...]
    routes: tuple[tuple[tuple[int, ...], ...], ...]  # per source: routes as MS-TOP customer indices
    reward: float
    distance: float

    @classmethod
    def from_subsolutions(cls, assignment: list[list[int]], subs: list[TOPSolution]) -> MSTOPSolution:
        routes = tuple(tuple(tuple(assignment[s][c - 1] for c in r.customers) for r in sol.routes) for s, sol in enumerate(subs))
        return cls(tuple(tuple(a) for a in assignment), routes, float(sum(s.total_reward for s in subs)),
                   float(sum(s.total_cost for s in subs)))

    def validate(self, instance: MSTOPInstance) -> None:
        """Every customer at most once, fleet sizes respected, each route within tmax, reward consistent."""
        seen: set[int] = set()
        reward, dist = 0.0, 0.0
        for s, routes in enumerate(self.routes):
            if len(routes) > instance.vehicles[s]:
                raise ValueError(f"Source {s} uses {len(routes)} vehicles (max {instance.vehicles[s]})")
            for route in routes:
                pts = [instance.sources[s]] + [instance.customers[c] for c in route] + [instance.sink]
                length = float(sum(np.hypot(*(np.asarray(b) - np.asarray(a))) for a, b in zip(pts[:-1], pts[1:], strict=True)))
                if length > instance.tmax + 1e-6:
                    raise ValueError(f"Route of source {s} has length {length:.3f} > tmax {instance.tmax}")
                if seen & set(route):
                    raise ValueError("A customer is visited twice")
                seen |= set(route)
                reward += float(instance.rewards[list(route)].sum()) if route else 0.0
                dist += length
        if abs(reward - self.reward) > 1e-6:
            raise ValueError("Stored reward inconsistent with the routes")
