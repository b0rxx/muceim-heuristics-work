"""Immutable resource-constrained project scheduling (RCPSP) models, critical-path bounds and validation."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class RCPSPInstance:
    """Single-mode RCPSP: tasks 0..n+1 (dummy source and sink), renewable resources with constant capacity."""

    name: str
    durations: np.ndarray = field(repr=False)  # (T,)
    demands: np.ndarray = field(repr=False)  # (T, R)
    capacities: np.ndarray = field(repr=False)  # (R,)
    successors: tuple[tuple[int, ...], ...] = field(repr=False)
    optimum: int | None = None

    def __post_init__(self) -> None:
        for attr in ("durations", "demands", "capacities"):
            arr = np.ascontiguousarray(getattr(self, attr), dtype=np.int64)
            arr.setflags(write=False)
            object.__setattr__(self, attr, arr)
        if (self.demands > self.capacities[None, :]).any():
            raise ValueError(f"{self.name}: a task demands more than the capacity of a resource")

    @property
    def n_tasks(self) -> int:
        return int(self.durations.shape[0])

    @property
    def dimension(self) -> int:
        return self.n_tasks - 2

    @property
    def predecessors(self) -> tuple[tuple[int, ...], ...]:
        preds: list[list[int]] = [[] for _ in range(self.n_tasks)]
        for i, succ in enumerate(self.successors):
            for j in succ:
                preds[j].append(i)
        return tuple(tuple(p) for p in preds)

    def topological_order(self) -> list[int]:
        indeg = [len(p) for p in self.predecessors]
        ready = [i for i in range(self.n_tasks) if indeg[i] == 0]
        order = []
        while ready:
            i = ready.pop(0)
            order.append(i)
            for j in self.successors[i]:
                indeg[j] -= 1
                if indeg[j] == 0:
                    ready.append(j)
        if len(order) != self.n_tasks:
            raise ValueError(f"{self.name}: the precedence graph has a cycle")
        return order

    def earliest_starts(self) -> np.ndarray:
        """CPM earliest start times (resources ignored)."""
        est = np.zeros(self.n_tasks, dtype=np.int64)
        for i in self.topological_order():
            for j in self.successors[i]:
                est[j] = max(est[j], est[i] + self.durations[i])
        return est

    @property
    def critical_path_length(self) -> int:
        """CPM lower bound on the makespan (the reference of the PSPLIB 'deviation from the lower bound')."""
        return int(self.earliest_starts()[-1])

    def latest_starts(self) -> np.ndarray:
        """CPM latest start times for a project duration equal to the critical path length."""
        horizon = self.critical_path_length
        lst = np.full(self.n_tasks, horizon, dtype=np.int64) - self.durations
        for i in reversed(self.topological_order()):
            for j in self.successors[i]:
                lst[i] = min(lst[i], lst[j] - self.durations[i])
        return lst

    def gap_pct(self, makespan: float, reference: float | None = None) -> float:
        ref = reference if reference is not None else (self.optimum if self.optimum is not None else self.critical_path_length)
        return 100.0 * (makespan - ref) / ref


@dataclass(frozen=True)
class RCPSPSchedule:
    """Start time of every task and the resulting makespan (finish time of the sink)."""

    starts: tuple[int, ...]
    makespan: int

    def validate(self, instance: RCPSPInstance) -> None:
        """Raise ValueError unless precedences and resource capacities are respected at every time unit."""
        s = np.asarray(self.starts, dtype=np.int64)
        d = instance.durations
        if s.shape[0] != instance.n_tasks or (s < 0).any():
            raise ValueError("Invalid start vector")
        for i, succ in enumerate(instance.successors):
            for j in succ:
                if s[j] < s[i] + d[i]:
                    raise ValueError(f"Precedence {i}->{j} violated")
        horizon = int((s + d).max())
        usage = np.zeros((horizon + 1, instance.capacities.shape[0]), dtype=np.int64)
        for i in range(instance.n_tasks):
            usage[s[i] : s[i] + d[i]] += instance.demands[i]
        if (usage > instance.capacities[None, :]).any():
            raise ValueError("Resource capacity exceeded")
        if int((s + d).max()) != self.makespan:
            raise ValueError("Stored makespan inconsistent with the start times")
