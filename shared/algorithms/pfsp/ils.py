"""Iterated local search framework for the PFSP with injectable components: ILS-ESP and IG as special cases.

ILS-ESP (Juan et al., 2014) = RandNEH start + insertion local search + enhanced swap + Demon acceptance.
IG (Ruiz and Stuetzle, 2007) = NEH start + insertion local search + destruction-construction + SA-like
acceptance with constant temperature. RandIG puts the RandNEH start into IG.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

from shared.algorithms.pfsp.kernels import (
    destruction_construction,
    enhanced_swap,
    insertion_local_search,
)
from shared.algorithms.pfsp.models import PFSPInstance, PFSPSolution
from shared.algorithms.pfsp.neh import NEHSolver
from shared.core.randomization import TriangularSampler
from shared.core.results import SolveResult

Candidate = tuple[np.ndarray, int]  # (permutation, makespan)


@dataclass(frozen=True)
class InsertionLocalSearch:
    """Insertion neighbourhood explored job by job in a random order until no pass improves."""

    @property
    def name(self) -> str:
        return "insertion-LS"

    def improve(self, instance: PFSPInstance, solution: Candidate, rng: np.random.Generator | None = None) -> Candidate:
        order = (rng if rng is not None else np.random.default_rng(0)).permutation(instance.n_jobs).astype(np.int64)
        return insertion_local_search(instance.processing_times, solution[0], order)


@dataclass(frozen=True)
class EnhancedSwapPerturbation:
    """Swap two uniformly chosen jobs and shift each one to the left (parameter-free)."""

    @property
    def name(self) -> str:
        return "enhanced-swap"

    def perturb(self, instance: PFSPInstance, solution: Candidate, rng: np.random.Generator) -> Candidate:
        a, b = sorted(int(x) for x in rng.choice(instance.n_jobs, size=2, replace=False))
        return enhanced_swap(instance.processing_times, solution[0], a, b)


@dataclass(frozen=True)
class DestructionConstructionPerturbation:
    """Remove d random jobs and greedily reinsert them (iterated greedy, d = 4 after its DOE tuning)."""

    d: int = 4

    @property
    def name(self) -> str:
        return f"destruction-construction(d={self.d})"

    def perturb(self, instance: PFSPInstance, solution: Candidate, rng: np.random.Generator) -> Candidate:
        removed = rng.choice(solution[0], size=min(self.d, instance.n_jobs - 1), replace=False).astype(np.int64)
        return destruction_construction(instance.processing_times, solution[0], removed)


class AcceptanceState(Protocol):
    """Run-specific acceptance memory (created fresh for every run, so solvers stay immutable)."""

    def accept(self, base: int, candidate: int, rng: np.random.Generator) -> bool: ...


class AcceptanceCriterion(Protocol):
    """Factory of acceptance states for one instance."""

    @property
    def name(self) -> str: ...

    def start(self, instance: PFSPInstance) -> AcceptanceState: ...


@dataclass
class _DemonState:
    credit: int = 0

    def accept(self, base: int, candidate: int, rng: np.random.Generator) -> bool:
        if candidate < base:
            self.credit = base - candidate  # remember the last improvement
            return True
        if candidate == base:
            return True  # neutral move on a plateau
        if 0 < candidate - base <= self.credit:
            self.credit = 0  # no two consecutive deteriorations
            return True
        return False


@dataclass(frozen=True)
class DemonAcceptance:
    """Demon-like criterion: accept a deterioration only if it is not larger than the last improvement."""

    @property
    def name(self) -> str:
        return "demon"

    def start(self, instance: PFSPInstance) -> AcceptanceState:
        return _DemonState()


@dataclass(frozen=True)
class _ConstantTemperatureState:
    temperature: float

    def accept(self, base: int, candidate: int, rng: np.random.Generator) -> bool:
        if candidate <= base:
            return True
        return bool(rng.random() < math.exp(-(candidate - base) / self.temperature))


@dataclass(frozen=True)
class SimulatedAnnealingAcceptance:
    """SA-like criterion with the constant temperature T * sum(p) / (10 n m) of Stuetzle (1998) and IG."""

    t: float = 0.4

    @property
    def name(self) -> str:
        return f"SA(T={self.t})"

    def start(self, instance: PFSPInstance) -> AcceptanceState:
        p = instance.processing_times
        return _ConstantTemperatureState(self.t * float(p.sum()) / (10.0 * instance.n_jobs * instance.n_machines))


@dataclass(frozen=True)
class IteratedLocalSearchSolver:
    """Time-bounded ILS: construct, improve, then perturb / improve / accept until t_max = factor * n * m s."""

    label: str
    constructor: NEHSolver
    perturbation: EnhancedSwapPerturbation | DestructionConstructionPerturbation
    acceptance: DemonAcceptance | SimulatedAnnealingAcceptance
    local_search: InsertionLocalSearch = field(default_factory=InsertionLocalSearch)
    time_factor: float = 0.01

    @property
    def name(self) -> str:
        return self.label

    def time_limit_s(self, instance: PFSPInstance) -> float:
        return self.time_factor * instance.n_jobs * instance.n_machines

    def solve(self, instance: PFSPInstance, rng: np.random.Generator | None = None) -> SolveResult[PFSPSolution]:
        rng = rng if rng is not None else np.random.default_rng(0)
        start = time.perf_counter()
        t_max = self.time_limit_s(instance)
        initial = self.constructor.build(instance, rng)
        initial_value = int(PFSPSolution.from_permutation(instance, initial).makespan)
        base = self.local_search.improve(instance, (initial, initial_value), rng)
        best = base
        state = self.acceptance.start(instance)
        history = [(int((time.perf_counter() - start) * 1000.0), float(best[1]))]
        iterations = 0
        while time.perf_counter() - start < t_max:
            candidate = self.local_search.improve(instance, self.perturbation.perturb(instance, base, rng), rng)
            iterations += 1
            if state.accept(base[1], candidate[1], rng):
                base = candidate
                if candidate[1] < best[1]:
                    best = candidate
                    history.append((int((time.perf_counter() - start) * 1000.0), float(best[1])))
        elapsed = (time.perf_counter() - start) * 1000.0
        solution = PFSPSolution.from_permutation(instance, best[0])
        solution.validate(instance)
        return SolveResult(
            self.name,
            instance.name,
            solution,
            float(solution.makespan),
            elapsed,
            history=tuple(history),
            metadata={"initial": initial_value, "iterations": iterations, "time_limit_s": t_max},
        )


def best_at(history: tuple[tuple[int, float], ...], time_ms: float) -> float:
    """Best-so-far makespan recorded up to ``time_ms`` (the first entry if nothing earlier)."""
    value = history[0][1]
    for t, v in history:
        if t > time_ms:
            break
        value = v
    return value


def ils_esp(time_factor: float = 0.01) -> IteratedLocalSearchSolver:
    """ILS-ESP of Juan et al. (2014): no parameter needs tuning."""
    return IteratedLocalSearchSolver(
        "ILS-ESP", NEHSolver(TriangularSampler()), EnhancedSwapPerturbation(), DemonAcceptance(), time_factor=time_factor
    )


def ils_esp_neh(time_factor: float = 0.01) -> IteratedLocalSearchSolver:
    """Ablation: ILS-ESP started from the deterministic NEH solution (no biased randomization)."""
    return IteratedLocalSearchSolver(
        "ILS-ESP(NEH)", NEHSolver(), EnhancedSwapPerturbation(), DemonAcceptance(), time_factor=time_factor
    )


def iterated_greedy(d: int = 4, t: float = 0.4, randomized: bool = False, time_factor: float = 0.01) -> IteratedLocalSearchSolver:
    """IG-D4T04 (Ruiz and Stuetzle, 2007); ``randomized`` gives the RandIG of Juan et al. (2014)."""
    constructor = NEHSolver(TriangularSampler()) if randomized else NEHSolver()
    label = f"{'RandIG' if randomized else 'IG'}-D{d}T{str(t).replace('.', '')}"
    return IteratedLocalSearchSolver(
        label, constructor, DestructionConstructionPerturbation(d), SimulatedAnnealingAcceptance(t), time_factor=time_factor
    )
