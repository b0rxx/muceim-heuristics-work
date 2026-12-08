"""Optional Activity 11 extensions: GRASP-PJS and Biased-Randomized GRASP-PJS for TOP.

Follows SOLID Open/Closed and Dependency Inversion: the constructive PJS savings
selector is injectable via ``SavingsEdgeSelector`` (``ValueRCLSelector`` for classical
GRASP-PJS vs. ``BiasedSavingsSelector`` for BR-GRASP-PJS), paired with ``TOPLocalSearch``.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

from shared.algorithms.top.local_search import TOPLocalSearch
from shared.algorithms.top.models import TOPInstance, TOPRoute, TOPSolution
from shared.algorithms.top.pjs import DirectedSaving, build_pjs_savings
from shared.core.interfaces import BiasedSampler
from shared.core.results import SolveResult


class SavingsEdgeSelector(Protocol):
    """Strategy selecting the next directed saving index from a sorted list."""

    @property
    def name(self) -> str: ...

    def select_index(
        self,
        remaining: list[DirectedSaving],
        rng: np.random.Generator,
    ) -> int: ...


@dataclass(frozen=True)
class ValueRCLSelector:
    """Classical GRASP value-based Restricted Candidate List over PJS savings."""

    rcl_alpha: float = 0.25

    def __post_init__(self) -> None:
        if not (0.0 <= self.rcl_alpha <= 1.0):
            raise ValueError(f"rcl_alpha must be in [0, 1], got {self.rcl_alpha}")

    @property
    def name(self) -> str:
        return f"RCL(alpha={self.rcl_alpha:.2f})"

    def select_index(
        self,
        remaining: list[DirectedSaving],
        rng: np.random.Generator,
    ) -> int:
        if len(remaining) <= 1 or self.rcl_alpha == 0.0:
            return 0
        s_max = remaining[0].saving
        s_min = remaining[-1].saving
        threshold = s_max - self.rcl_alpha * (s_max - s_min)
        # Remaining is sorted descending; find prefix size satisfying saving >= threshold
        rcl_len = 1
        while rcl_len < len(remaining) and remaining[rcl_len].saving >= threshold - 1e-12:
            rcl_len += 1
        return int(rng.integers(0, rcl_len))


@dataclass(frozen=True)
class BiasedSavingsSelector:
    """Adapter wrapping any ``BiasedSampler`` (e.g., Geometric) as a savings selector."""

    sampler: BiasedSampler

    @property
    def name(self) -> str:
        return f"BR({self.sampler.name})"

    def select_index(
        self,
        remaining: list[DirectedSaving],
        rng: np.random.Generator,
    ) -> int:
        return self.sampler.sample_index(len(remaining), rng)


@dataclass(frozen=True)
class GRASPPJSSolver:
    """Unified GRASP-PJS / BR-GRASP-PJS solver for the Team Orienteering Problem."""

    selector: SavingsEdgeSelector
    alpha: float = 0.7
    iterations: int = 80
    local_search: TOPLocalSearch = field(default_factory=TOPLocalSearch)

    @property
    def name(self) -> str:
        return f"GRASP-PJS({self.selector.name}, a={self.alpha:.2f}, n={self.iterations})"

    def _construct(
        self,
        instance: TOPInstance,
        reachable: list[int],
        base_savings: list[DirectedSaving],
        rng: np.random.Generator,
    ) -> TOPSolution:
        dm = instance.dist_matrix
        s, e = instance.start_depot, instance.end_depot

        routes: dict[int, list[int]] = {c: [c] for c in reachable}
        costs: dict[int, float] = {c: float(dm[s, c] + dm[c, e]) for c in reachable}
        cust_to_route: dict[int, int] = {c: c for c in reachable}

        remaining = list(base_savings)
        while remaining:
            idx = self.selector.select_index(remaining, rng)
            edge = remaining.pop(idx)
            ri = cust_to_route[edge.i]
            rj = cust_to_route[edge.j]
            if ri == rj:
                continue
            seq_i = routes[ri]
            seq_j = routes[rj]
            if seq_i[-1] != edge.i or seq_j[0] != edge.j:
                continue
            new_cost = costs[ri] + costs[rj] - float(dm[edge.i, e] + dm[s, edge.j] - dm[edge.i, edge.j])
            if new_cost > instance.tmax + 1e-9:
                continue
            merged = seq_i + seq_j
            routes[ri] = merged
            costs[ri] = new_cost
            del routes[rj]
            del costs[rj]
            for c in merged:
                cust_to_route[c] = ri

        built = [TOPRoute.from_customers(instance, seq) for seq in routes.values()]
        built.sort(key=lambda r: (r.reward, -r.cost), reverse=True)
        return TOPSolution(routes=tuple(built[: instance.fleet_size]))

    def solve(
        self,
        instance: TOPInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TOPSolution]:
        generator = rng if rng is not None else np.random.default_rng(42)
        t0 = time.perf_counter()
        reachable, base_savings = build_pjs_savings(instance, self.alpha)

        best_sol: TOPSolution | None = None
        best_reward = -1.0
        history: list[tuple[int, float]] = []

        for it in range(1, self.iterations + 1):
            raw_sol = self._construct(instance, reachable, base_savings, generator)
            sol = self.local_search.improve(instance, raw_sol)
            reward = sol.total_reward
            if reward > best_reward + 1e-9 or (
                abs(reward - best_reward) <= 1e-9
                and best_sol is not None
                and sol.total_cost < best_sol.total_cost
            ):
                best_reward = reward
                best_sol = sol
                history.append((it, best_reward))

        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        assert best_sol is not None
        best_sol.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=best_sol,
            objective=best_sol.total_reward,
            elapsed_ms=elapsed_ms,
            history=tuple(history),
            metadata={"total_cost": best_sol.total_cost, "num_routes": len(best_sol.routes)},
        )
