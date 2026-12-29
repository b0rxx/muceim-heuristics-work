"""SimPy model of a flow shop with multi-server machines and a re-entry loop (the DES example of Activity 19).

Each machine is a ``simpy.FilterStore`` holding one token per server. A job is a SimPy process that, for every
visit of its route, requests a token (any token on a first visit, the token of its previous server on a re-visit),
holds it during the processing time and puts it back. FilterStore serves pending requests in FIFO order and gives
a returned token to the first request whose filter accepts it, which is exactly the FIFO dispatching rule of
``shared.algorithms.pfsp.des.simulate_makespan``.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np
import simpy

from shared.algorithms.pfsp.des import ShopLayout


@dataclass
class TraceRecord:
    """One start or end event observed during the run."""

    time: float
    kind: str
    job: int
    machine: int
    server: int


@dataclass
class FlowShopModel:
    """SimPy environment, machines (server stores), statistics collectors and event trace."""

    processing_times: np.ndarray
    layout: ShopLayout
    env: simpy.Environment = field(default_factory=simpy.Environment)
    trace: list[TraceRecord] = field(default_factory=list)
    busy_time: np.ndarray | None = None
    completion: dict[int, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.machines = []
        for servers in self.layout.servers:
            store = simpy.FilterStore(self.env, capacity=servers)
            store.items = list(range(servers))
            self.machines.append(store)
        self.busy_time = np.zeros(len(self.layout.servers))

    def job(self, job: int):
        """SimPy process of one job: visit every machine of the route, re-using the same server on re-entry."""
        first_server: dict[int, int] = {}
        for machine in self.layout.route:
            store = self.machines[machine]
            if machine in first_server:
                required = first_server[machine]
                server = yield store.get(lambda s, r=required: s == r)
            else:
                server = yield store.get()
                first_server[machine] = server
            self.trace.append(TraceRecord(self.env.now, "start", job, machine, server))
            duration = float(self.processing_times[machine, job])
            yield self.env.timeout(duration)
            self.busy_time[machine] += duration
            self.trace.append(TraceRecord(self.env.now, "end", job, machine, server))
            yield store.put(server)
        self.completion[job] = self.env.now

    def run(self, permutation: Sequence[int]) -> float:
        for job in permutation:  # processes created in permutation order request machine 1 in that order
            self.env.process(self.job(int(job)))
        self.env.run()
        return max(self.completion.values())


def simpy_makespan(processing_times: np.ndarray, permutation: Sequence[int], layout: ShopLayout) -> float:
    """Makespan of one deterministic run of the SimPy model."""
    return FlowShopModel(processing_times, layout).run(permutation)
