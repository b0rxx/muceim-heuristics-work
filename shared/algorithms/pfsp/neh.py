"""NEH constructive heuristic (Nawaz, Enscore and Ham, 1983) and its biased-randomized version RandNEH."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.pfsp.kernels import neh_from_order, neh_from_order_python
from shared.algorithms.pfsp.models import PFSPInstance, PFSPSolution
from shared.core.interfaces import BiasedSampler
from shared.core.randomization import DeterministicSampler
from shared.core.results import SolveResult


def neh_priority_order(instance: PFSPInstance) -> np.ndarray:
    """Jobs by non-increasing total processing time (ties by job index, i.e. a stable sort)."""
    return np.argsort(-instance.total_times, kind="stable").astype(np.int64)


def biased_order(priority: np.ndarray, sampler: BiasedSampler, rng: np.random.Generator) -> np.ndarray:
    """Draw the whole insertion order from the priority list with a biased sampler (no restricted list)."""
    remaining = list(priority)
    order = np.empty(len(remaining), dtype=np.int64)
    for t in range(len(order)):
        order[t] = remaining.pop(sampler.sample_index(len(remaining), rng))
    return order


@dataclass(frozen=True)
class NEHSolver:
    """NEH with an injectable job-selection sampler: deterministic gives NEH, triangular gives RandNEH."""

    sampler: BiasedSampler = field(default_factory=DeterministicSampler)
    use_numba: bool = True

    @property
    def name(self) -> str:
        base = "NEH" if isinstance(self.sampler, DeterministicSampler) else f"RandNEH({self.sampler.name})"
        return base if self.use_numba else f"{base}[python]"

    def build(self, instance: PFSPInstance, rng: np.random.Generator | None = None) -> np.ndarray:
        """Return the constructed permutation (int64 array)."""
        priority = neh_priority_order(instance)
        if not isinstance(self.sampler, DeterministicSampler):
            priority = biased_order(priority, self.sampler, rng if rng is not None else np.random.default_rng(0))
        kernel = neh_from_order if self.use_numba else neh_from_order_python
        perm, _ = kernel(instance.processing_times, priority)
        return perm

    def solve(self, instance: PFSPInstance, rng: np.random.Generator | None = None) -> SolveResult[PFSPSolution]:
        start = time.perf_counter()
        perm = self.build(instance, rng)
        elapsed = (time.perf_counter() - start) * 1000.0
        solution = PFSPSolution.from_permutation(instance, perm)
        solution.validate(instance)
        return SolveResult(self.name, instance.name, solution, float(solution.makespan), elapsed)
