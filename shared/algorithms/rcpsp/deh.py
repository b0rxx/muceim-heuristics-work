"""Self-learning biased-randomized discrete-event heuristic (BR-DEH) for the RCPSP (Martin et al., 2024).

Each iteration draws a new biased-randomization parameter beta' from a triangular(0, 1, mode = beta) distribution and
a sorting policy (the best one so far, or a random one), builds a schedule with the discrete-event construction and
improves it with one forward-backward improvement (FBI) pass. When a new best schedule is found, beta and the best
policy are updated to the values that produced it.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from shared.algorithms.rcpsp.kernels import deh_construct, forward_backward_improvement
from shared.algorithms.rcpsp.models import RCPSPInstance, RCPSPSchedule
from shared.core.results import SolveResult


def _csr(lists: tuple[tuple[int, ...], ...]) -> tuple[np.ndarray, np.ndarray]:
    ptr = np.zeros(len(lists) + 1, dtype=np.int64)
    for i, items in enumerate(lists):
        ptr[i + 1] = ptr[i] + len(items)
    idx = np.array([j for items in lists for j in items], dtype=np.int64)
    return ptr, idx


def _all_successors(instance: RCPSPInstance) -> list[set[int]]:
    closure: list[set[int]] = [set() for _ in range(instance.n_tasks)]
    for i in reversed(instance.topological_order()):
        for j in instance.successors[i]:
            closure[i] |= {j} | closure[j]
    return closure


def sorting_policies(instance: RCPSPInstance) -> dict[str, np.ndarray]:
    """Static priority rules of Table 1 of the paper (value to minimize; 'max' rules are negated)."""
    d = instance.durations.astype(float)
    est = instance.earliest_starts().astype(float)
    lst = instance.latest_starts().astype(float)
    closure = _all_successors(instance)
    imm = instance.successors
    return {
        "SAD": d,
        "MIS": -np.array([len(s) for s in imm], dtype=float),
        "MTS": -np.array([len(s) for s in closure], dtype=float),
        "HRPW": -np.array([d[i] + sum(d[j] for j in imm[i]) for i in range(instance.n_tasks)]),
        "HRPW*": -np.array([d[i] + sum(d[j] for j in closure[i]) for i in range(instance.n_tasks)]),
        "EFT": est + d,
        "LST": lst,
        "LFT": lst + d,
        "STFS": lst - est,
        "HRD": -(d * instance.demands.sum(axis=1)),
    }


@dataclass(frozen=True)
class PreparedInstance:
    """Arrays passed to the Numba kernels, computed once per instance."""

    d: np.ndarray
    dem: np.ndarray
    cap: np.ndarray
    pred_ptr: np.ndarray
    pred_idx: np.ndarray
    succ_ptr: np.ndarray
    succ_idx: np.ndarray
    topo_rank: np.ndarray
    policies: dict[str, np.ndarray]

    @classmethod
    def build(cls, instance: RCPSPInstance) -> PreparedInstance:
        pred_ptr, pred_idx = _csr(instance.predecessors)
        succ_ptr, succ_idx = _csr(instance.successors)
        rank = np.empty(instance.n_tasks, dtype=np.int64)
        rank[np.array(instance.topological_order())] = np.arange(instance.n_tasks)
        return cls(instance.durations, instance.demands, instance.capacities, pred_ptr, pred_idx, succ_ptr, succ_idx,
                   rank.astype(float).astype(np.int64), sorting_policies(instance))

    def schedule(self, priority: np.ndarray, beta: float, seed: int, fbi: bool = True) -> np.ndarray:
        s = deh_construct(self.d, self.dem, self.cap, self.pred_ptr, self.pred_idx, self.succ_ptr, self.succ_idx,
                          priority, beta, seed)
        if fbi:
            s = forward_backward_improvement(self.d, self.dem, self.cap, self.pred_ptr, self.pred_idx, self.succ_ptr,
                                             self.succ_idx, s, self.topo_rank)
        return s

    def makespan(self, starts: np.ndarray) -> int:
        return int((starts + self.d).max())


@dataclass(frozen=True)
class SelfLearningBRDEH:
    """Multi-start BR-DEH with self-adaptive beta and sorting policy; checkpoints record the best makespan."""

    iterations: int = 5_000
    checkpoints: tuple[int, ...] = (1_000, 5_000)
    exploit_probability: float = 0.2  # Martin et al.: best policy with 20 % probability, else a random one
    fbi: bool = True
    adaptive: bool = True
    fixed_beta: float = 0.3
    label: str = "SL-BR-DEH"

    @property
    def name(self) -> str:
        return self.label

    def solve(self, instance: RCPSPInstance, rng: np.random.Generator | None = None) -> SolveResult[RCPSPSchedule]:
        rng = rng if rng is not None else np.random.default_rng(0)
        prep = PreparedInstance.build(instance)
        names = list(prep.policies)
        start = time.perf_counter()
        beta = 0.5 if self.adaptive else self.fixed_beta
        best_policy = names[int(rng.integers(len(names)))]
        best = prep.schedule(prep.policies[best_policy], beta, int(rng.integers(2**31 - 1)), self.fbi)
        best_val = prep.makespan(best)
        bound = instance.optimum if instance.optimum is not None else instance.critical_path_length
        reached = {}
        history = [(0, float(best_val))]
        time_to_best = time.perf_counter() - start
        for it in range(1, self.iterations + 1):
            b = float(rng.triangular(0.0, beta, 1.0)) if self.adaptive else self.fixed_beta
            b = min(max(b, 1e-3), 0.999)
            policy = best_policy if rng.random() < self.exploit_probability else names[int(rng.integers(len(names)))]
            s = prep.schedule(prep.policies[policy], b, int(rng.integers(2**31 - 1)), self.fbi)
            val = prep.makespan(s)
            if val < best_val:
                best, best_val, best_policy = s, val, policy
                if self.adaptive:
                    beta = b
                time_to_best = time.perf_counter() - start
                history.append((it, float(val)))
            if it in self.checkpoints:
                reached[it] = best_val
            if best_val == bound:  # optimum or critical-path bound reached: cannot improve further
                for c in self.checkpoints:
                    reached.setdefault(c, best_val)
                break
        schedule = RCPSPSchedule(tuple(int(x) for x in best), best_val)
        schedule.validate(instance)
        return SolveResult(self.name, instance.name, schedule, float(best_val), (time.perf_counter() - start) * 1000.0,
                           history=tuple(history),
                           metadata={"checkpoints": reached, "beta": beta, "policy": best_policy, "time_to_best_s": time_to_best})
