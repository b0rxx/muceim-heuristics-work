"""Parallel Juan Savings (PJS) heuristic for TOP with injectable BiasedSampler."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.top.models import TOPInstance, TOPRoute, TOPSolution
from shared.core.interfaces import BiasedSampler
from shared.core.randomization import DeterministicSampler
from shared.core.results import SolveResult


@dataclass(frozen=True)
class DirectedSaving:
    """Directed merge candidate linking tail of route(i) to head of route(j)."""

    i: int
    j: int
    saving: float


def build_pjs_savings(instance: TOPInstance, alpha: float) -> tuple[list[int], list[DirectedSaving]]:
    """Return reachable customer indices and sorted PJS savings list."""
    dm = instance.dist_matrix
    s, e = instance.start_depot, instance.end_depot
    reachable = [
        c
        for c in range(1, e)
        if dm[s, c] + dm[c, e] <= instance.tmax + 1e-9
    ]

    savings: list[DirectedSaving] = []
    for i in reachable:
        for j in reachable:
            if i == j:
                continue
            dist_saving = float(dm[i, e] + dm[s, j] - dm[i, j])
            reward_term = float(instance.rewards[i] + instance.rewards[j])
            val = alpha * dist_saving + (1.0 - alpha) * reward_term
            savings.append(DirectedSaving(i=i, j=j, saving=val))

    savings.sort(key=lambda edge: edge.saving, reverse=True)
    return reachable, savings


@dataclass(frozen=True)
class ParallelJuanSavingsSolver:
    """Parallel Juan Savings (PJS) solver supporting deterministic and BR-PJS modes."""

    alpha: float = 0.7
    sampler: BiasedSampler = field(default_factory=DeterministicSampler)
    iterations: int = 1

    def __post_init__(self) -> None:
        if not (0.0 <= self.alpha <= 1.0):
            raise ValueError(f"alpha must be in [0, 1], got {self.alpha}")

    @property
    def name(self) -> str:
        if self.iterations == 1:
            return f"PJS(alpha={self.alpha:.2f}, {self.sampler.name})"
        return f"BR-PJS(alpha={self.alpha:.2f}, {self.sampler.name}, n={self.iterations})"

    def _construct_once(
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
            idx = self.sampler.sample_index(len(remaining), rng)
            edge = remaining.pop(idx)
            ri = cust_to_route[edge.i]
            rj = cust_to_route[edge.j]
            if ri == rj:
                continue
            seq_i = routes[ri]
            seq_j = routes[rj]
            # Directed merge: i must be tail of seq_i and j must be head of seq_j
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
        selected = tuple(built[: instance.fleet_size])
        return TOPSolution(routes=selected)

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
            sol = self._construct_once(instance, reachable, base_savings, generator)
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
