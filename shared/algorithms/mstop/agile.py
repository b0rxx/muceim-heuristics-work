"""Agile optimization for the MS-TOP (Neroni et al., 2025): round-robin node-to-source assignment by marginal distance,
one savings-based TOP per source, biased-randomized multi-start (RTMeta) and an intensive search (IntMeta)."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.mstop.models import MSTOPInstance, MSTOPSolution
from shared.algorithms.top.models import TOPInstance, TOPSolution
from shared.algorithms.top.pjs import ParallelJuanSavingsSolver
from shared.core.interfaces import BiasedSampler
from shared.core.randomization import DeterministicSampler, GeometricSampler
from shared.core.results import SolveResult


def merge_top_instances(parts: list[TOPInstance], name: str) -> MSTOPInstance:
    """Translate every part so that its sink coincides with the sink of the first part (relative distances kept);
    the start depots become the sources, tmax is the largest one and each source keeps its own fleet."""
    sink = parts[0].coords[parts[0].end_depot]
    sources, customers, rewards = [], [], []
    for p in parts:
        shift = sink - p.coords[p.end_depot]
        sources.append(p.coords[p.start_depot] + shift)
        customers.append(p.coords[1 : p.end_depot] + shift)
        rewards.append(p.rewards[1 : p.end_depot])
    return MSTOPInstance(name, np.array(sources), np.asarray(sink, dtype=float), np.vstack(customers), np.concatenate(rewards),
                         tuple(p.fleet_size for p in parts), float(max(p.tmax for p in parts)), tuple(p.name for p in parts))


def marginal_distances(instance: MSTOPInstance) -> np.ndarray:
    """d[j, i] = t[j, i] / min_{j' != j} t[j', i]: how much closer customer i is to source j than to the best
    alternative source (lower is better); with a single source the plain distance is used."""
    t = instance.source_customer_times()
    if instance.n_sources == 1:
        return t
    d = np.empty_like(t)
    for j in range(instance.n_sources):
        others = np.delete(t, j, axis=0).min(axis=0)
        d[j] = t[j] / np.maximum(others, 1e-12)
    return d


def round_robin_assignment(instance: MSTOPInstance, sampler: BiasedSampler, rng: np.random.Generator) -> list[list[int]]:
    """Algorithm 1 of the paper: sources take turns and each picks as many nodes as it has vehicles, from its
    preference list (ascending marginal distance), deterministically or with a biased-randomized choice."""
    prefs = [list(np.argsort(row, kind="stable")) for row in marginal_distances(instance)]
    unassigned = set(range(instance.n_customers))
    assignment: list[list[int]] = [[] for _ in range(instance.n_sources)]
    source = 0
    while unassigned:
        for _ in range(instance.vehicles[source]):
            if not unassigned:
                break
            candidates = [i for i in prefs[source] if i in unassigned]
            node = int(candidates[sampler.sample_index(len(candidates), rng)])
            assignment[source].append(node)
            unassigned.remove(node)
        source = (source + 1) % instance.n_sources
    return assignment


def solve_assignment(instance: MSTOPInstance, assignment: list[list[int]], top_solver: ParallelJuanSavingsSolver,
                     rng: np.random.Generator) -> MSTOPSolution:
    subs: list[TOPSolution] = []
    for s, nodes in enumerate(assignment):
        sub = instance.subproblem(s, nodes)
        subs.append(top_solver.solve(sub, rng).solution)
    return MSTOPSolution.from_subsolutions(assignment, subs)


def _better(a: MSTOPSolution, b: MSTOPSolution | None) -> bool:
    return b is None or a.reward > b.reward + 1e-9 or (abs(a.reward - b.reward) <= 1e-9 and a.distance < b.distance)


@dataclass(frozen=True)
class AgileMSTOP:
    """Heur (one deterministic pass), RTMeta (BR assignment multi-start within a time budget) and IntMeta (keep the
    N best assignments, then a BR savings multi-start on each of them)."""

    mode: str = "RTMeta"
    time_limit_s: float = 5.0
    alpha: float = 0.7
    assignment_sampler: BiasedSampler = field(default_factory=lambda: GeometricSampler(0.3))
    savings_sampler: BiasedSampler = field(default_factory=lambda: GeometricSampler(0.3))
    elite_size: int = 5
    savings_starts: int = 50

    @property
    def name(self) -> str:
        return self.mode

    def solve(self, instance: MSTOPInstance, rng: np.random.Generator | None = None) -> SolveResult[MSTOPSolution]:
        rng = rng if rng is not None else np.random.default_rng(0)
        greedy_top = ParallelJuanSavingsSolver(alpha=self.alpha)
        start = time.perf_counter()
        first = round_robin_assignment(instance, DeterministicSampler(), rng)
        best = solve_assignment(instance, first, greedy_top, rng)
        elite: list[tuple[float, float, list[list[int]]]] = [(best.reward, -best.distance, first)]
        starts = 1
        if self.mode in ("RTMeta", "IntMeta"):
            while time.perf_counter() - start < self.time_limit_s:
                assignment = round_robin_assignment(instance, self.assignment_sampler, rng)
                sol = solve_assignment(instance, assignment, greedy_top, rng)
                starts += 1
                if _better(sol, best):
                    best = sol
                elite.append((sol.reward, -sol.distance, assignment))
                elite = sorted(elite, key=lambda e: (e[0], e[1]), reverse=True)[: self.elite_size]
        if self.mode == "IntMeta":
            br_top = ParallelJuanSavingsSolver(alpha=self.alpha, sampler=self.savings_sampler, iterations=self.savings_starts)
            for _, _, assignment in elite:
                sol = solve_assignment(instance, assignment, br_top, rng)
                if _better(sol, best):
                    best = sol
        best.validate(instance)
        return SolveResult(self.name, instance.name, best, best.reward, (time.perf_counter() - start) * 1000.0,
                           metadata={"starts": starts, "distance": best.distance})


def solve_separately(parts: list[TOPInstance], iterations: int, rng: np.random.Generator, alpha: float = 0.7) -> tuple[float, float]:
    """SepHeur (iterations = 1) / SepMeta: solve each single-source TOP on its own and add the rewards."""
    sampler = DeterministicSampler() if iterations == 1 else GeometricSampler(0.3)
    solver = ParallelJuanSavingsSolver(alpha=alpha, sampler=sampler, iterations=iterations)
    sols = [solver.solve(p, rng).solution for p in parts]
    return float(sum(s.total_reward for s in sols)), float(sum(s.total_cost for s in sols))
