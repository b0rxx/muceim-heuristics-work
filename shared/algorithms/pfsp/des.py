"""Discrete-event evaluation of flow shops with multi-server machines and re-entry loops (Juan et al., 2020).

Jobs enter machine 1 in the order of the permutation and follow a route of machine visits. A machine can have
several identical servers; a job that re-enters a machine must use the server that processed it the first time.
Every machine has one FIFO queue (by arrival time); a freed server takes the first queued job it is allowed to
process. With single servers and no loop the result equals the classical permutation-flow-shop makespan.
"""

from __future__ import annotations

import heapq
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ShopLayout:
    """Number of servers per machine and the route of machine visits shared by all jobs (0-based machines)."""

    servers: tuple[int, ...]
    route: tuple[int, ...]
    label: str = "series"

    def __post_init__(self) -> None:
        if any(s < 1 for s in self.servers) or any(not 0 <= j < len(self.servers) for j in self.route):
            raise ValueError("Invalid layout: servers must be >= 1 and the route must visit existing machines")

    @classmethod
    def taillard_variant(cls, n_machines: int, multi_server: bool, loop: bool) -> ShopLayout:
        """Juan et al. (2020): machine m-2 gets 2 servers; after machine m-1 jobs go back once to machine m-2."""
        m = n_machines
        servers = [1] * m
        if multi_server:
            servers[m - 3] = 2  # machine m-2 in 1-based numbering
        route = list(range(m))
        if loop:
            route = list(range(m - 1)) + [m - 3, m - 2, m - 1]  # ... m-2, m-1, back to m-2, m-1 again, then m
        label = f"{'multi' if multi_server else 'single'}-server, {'with' if loop else 'without'} loop"
        return cls(tuple(servers), tuple(route), label)


TraceHook = Callable[[float, str, int, int, int], None]  # (time, "start"/"end", job, machine, server)


def simulate_makespan(
    processing_times: np.ndarray, permutation: Sequence[int], layout: ShopLayout, trace: TraceHook | None = None
) -> float:
    """Run the deterministic discrete-event simulation and return the completion time of the last operation.

    The event list holds operation-end events (time, sequence number, job, route step, server); a start happens
    immediately when a job is assigned to a free server, so only end events need to be scheduled.
    """
    p = processing_times
    n_machines = len(layout.servers)
    route = layout.route
    last_step = len(route) - 1
    free: list[list[int]] = [list(range(s)) for s in layout.servers]  # free servers, in order of release
    queues: list[list[tuple[float, int, int, int]]] = [[] for _ in range(n_machines)]  # (arrival, seq, job, step)
    assigned: dict[tuple[int, int], int] = {}  # (job, machine) -> server used on the first visit
    events: list[tuple[float, int, int, int, int]] = []
    seq = 0
    makespan = 0.0

    def start(t: float, job: int, step: int, server: int) -> None:
        nonlocal seq
        machine = route[step]
        assigned.setdefault((job, machine), server)
        if trace is not None:
            trace(t, "start", job, machine, server)
        seq += 1
        heapq.heappush(events, (t + float(p[machine, job]), seq, job, step, server))

    def arrive(t: float, job: int, step: int) -> None:
        nonlocal seq
        machine = route[step]
        required = assigned.get((job, machine))
        pool = free[machine]
        server = (required if required in pool else None) if required is not None else (pool[0] if pool else None)
        # A free server is never usable by a queued job (it scanned the queue when it was released),
        # so an arriving job may take it even if other jobs are waiting for busy servers.
        if server is not None:
            pool.remove(server)
            start(t, job, step, server)
        else:
            seq += 1
            queues[machine].append((t, seq, job, step))

    for job in permutation:  # all jobs are released at time 0 in the permutation order
        arrive(0.0, int(job), 0)
    while events:
        t, _, job, step, server = heapq.heappop(events)
        machine = route[step]
        if trace is not None:
            trace(t, "end", job, machine, server)
        makespan = max(makespan, t)
        free[machine].append(server)
        queue = queues[machine]
        for k, (_, _, qjob, qstep) in enumerate(queue):  # FIFO: first queued job this server may process
            required = assigned.get((qjob, machine))
            if required is None or required == server:
                queue.pop(k)
                free[machine].remove(server)
                start(t, qjob, qstep, server)
                break
        if step < last_step:
            arrive(t, job, step + 1)
    return makespan


@dataclass(frozen=True)
class DiscreteEventEvaluator:
    """Callable makespan evaluator bound to one layout (injected into the discrete-event heuristic)."""

    layout: ShopLayout

    def __call__(self, processing_times: np.ndarray, permutation: Sequence[int]) -> float:
        return simulate_makespan(processing_times, permutation, self.layout)
