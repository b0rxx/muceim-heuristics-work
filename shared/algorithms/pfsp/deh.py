"""Biased-randomized multi-start discrete-event heuristic (Juan et al., 2020): NEH insertion where every partial
sequence is evaluated by a discrete-event simulation instead of the closed-form makespan."""

from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

from shared.algorithms.pfsp.models import PFSPInstance
from shared.algorithms.pfsp.neh import biased_order, neh_priority_order
from shared.core.interfaces import BiasedSampler
from shared.core.results import SolveResult

Evaluator = Callable[[np.ndarray, Sequence[int]], float]


def simulated_neh(p: np.ndarray, order: Sequence[int], evaluate: Evaluator) -> tuple[list[int], float]:
    """Insert the jobs of ``order`` one by one at the position whose simulated partial makespan is smallest."""
    seq = [int(order[0])]
    value = evaluate(p, seq)
    for job in order[1:]:
        best_pos, best_val = 0, float("inf")
        for pos in range(len(seq) + 1):
            val = evaluate(p, seq[:pos] + [int(job)] + seq[pos:])
            if val < best_val:
                best_pos, best_val = pos, val
        seq.insert(best_pos, int(job))
        value = best_val
    return seq, value


@dataclass(frozen=True)
class DiscreteEventHeuristic:
    """Multi-start BR-NEH: the first start is the deterministic NEH order, the next ones are biased-randomized."""

    evaluator: Evaluator
    sampler: BiasedSampler
    time_limit_s: float = 30.0
    label: str = "BR-DEH"

    @property
    def name(self) -> str:
        return self.label

    def solve(self, instance: PFSPInstance, rng: np.random.Generator | None = None) -> SolveResult[list[int]]:
        rng = rng if rng is not None else np.random.default_rng(0)
        p = instance.processing_times
        priority = neh_priority_order(instance)
        start = time.perf_counter()
        best_seq, best_val = simulated_neh(p, priority, self.evaluator)
        history = [(0, best_val)]
        time_to_best = time.perf_counter() - start
        starts = 1
        while time.perf_counter() - start < self.time_limit_s:
            seq, val = simulated_neh(p, biased_order(priority, self.sampler, rng), self.evaluator)
            starts += 1
            if val < best_val:
                best_seq, best_val = seq, val
                time_to_best = time.perf_counter() - start
                history.append((int(1000 * time_to_best), best_val))
        if sorted(best_seq) != list(range(instance.n_jobs)):
            raise ValueError("The discrete-event heuristic returned an invalid permutation")
        elapsed = (time.perf_counter() - start) * 1000.0
        return SolveResult(self.name, instance.name, best_seq, float(best_val), elapsed, history=tuple(history),
                           metadata={"starts": starts, "time_to_best_s": time_to_best, "neh_value": history[0][1]})
