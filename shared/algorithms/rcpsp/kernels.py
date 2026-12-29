"""Numba kernels for the RCPSP: biased-randomized discrete-event construction and forward-backward improvement.

Resources are tracked with a time-indexed usage profile (horizon = sum of durations), so the earliest (or latest)
resource-feasible start of a task is found by scanning the profile.
"""

from __future__ import annotations

import math

import numpy as np
from numba import njit


@njit(cache=True)
def _fits(usage: np.ndarray, cap: np.ndarray, dem: np.ndarray, start: int, dur: int) -> int:
    """-1 if the task fits in [start, start + dur), otherwise the first conflicting time unit."""
    for t in range(start, start + dur):
        for r in range(cap.shape[0]):
            if usage[t, r] + dem[r] > cap[r]:
                return t
    return -1


@njit(cache=True)
def earliest_feasible_start(usage: np.ndarray, cap: np.ndarray, dem: np.ndarray, t0: int, dur: int) -> int:
    t = t0
    while True:
        conflict = _fits(usage, cap, dem, t, dur)
        if conflict < 0:
            return t
        t = conflict + 1


@njit(cache=True)
def _book(usage: np.ndarray, dem: np.ndarray, start: int, dur: int) -> None:
    for t in range(start, start + dur):
        for r in range(dem.shape[0]):
            usage[t, r] += dem[r]


@njit(cache=True)
def deh_construct(
    d: np.ndarray, dem: np.ndarray, cap: np.ndarray, pred_ptr: np.ndarray, pred_idx: np.ndarray,
    succ_ptr: np.ndarray, succ_idx: np.ndarray, priority: np.ndarray, beta: float, seed: int,
) -> np.ndarray:
    """Discrete-event construction: eligible tasks are ranked by their possible start time (ties: priority, lower is
    better) and one is drawn with a geometric(beta) bias; the clock is the possible start of the scheduled task."""
    if seed >= 0:
        np.random.seed(seed)
    n = d.shape[0]
    horizon = int(d.sum()) + 1
    usage = np.zeros((horizon, cap.shape[0]), dtype=np.int64)
    starts = np.full(n, -1, dtype=np.int64)
    remaining = np.empty(n, dtype=np.int64)
    for j in range(n):
        remaining[j] = pred_ptr[j + 1] - pred_ptr[j]
    eligible = np.empty(n, dtype=np.int64)
    n_el = 0
    for j in range(n):
        if remaining[j] == 0:
            eligible[n_el] = j
            n_el += 1
    pst = np.empty(n, dtype=np.int64)
    keys = np.empty(n)
    for _ in range(n):
        for k in range(n_el):
            j = eligible[k]
            est = 0
            for q in range(pred_ptr[j], pred_ptr[j + 1]):
                p = pred_idx[q]
                est = max(est, starts[p] + d[p])
            pst[k] = earliest_feasible_start(usage, cap, dem[j], est, d[j])
            keys[k] = pst[k] * 1e6 + priority[j]
        order = np.argsort(keys[:n_el])
        if beta >= 1.0 or n_el == 1:
            pick = 0
        else:
            u = max(np.random.random(), 1e-15)
            pick = int(math.log(u) / math.log(1.0 - beta)) % n_el
        k = order[pick]
        j = eligible[k]
        starts[j] = pst[k]
        _book(usage, dem[j], starts[j], d[j])
        eligible[k] = eligible[n_el - 1]
        n_el -= 1
        for q in range(succ_ptr[j], succ_ptr[j + 1]):
            s = succ_idx[q]
            remaining[s] -= 1
            if remaining[s] == 0:
                eligible[n_el] = s
                n_el += 1
    return starts


@njit(cache=True)
def serial_forward(d: np.ndarray, dem: np.ndarray, cap: np.ndarray, pred_ptr: np.ndarray, pred_idx: np.ndarray,
                   order: np.ndarray) -> np.ndarray:
    """Serial schedule generation: tasks in a precedence-feasible order, each at its earliest feasible start."""
    n = d.shape[0]
    usage = np.zeros((int(d.sum()) + 1, cap.shape[0]), dtype=np.int64)
    starts = np.full(n, -1, dtype=np.int64)
    for h in range(n):
        j = order[h]
        est = 0
        for q in range(pred_ptr[j], pred_ptr[j + 1]):
            p = pred_idx[q]
            est = max(est, starts[p] + d[p])
        starts[j] = earliest_feasible_start(usage, cap, dem[j], est, d[j])
        _book(usage, dem[j], starts[j], d[j])
    return starts


@njit(cache=True)
def serial_backward(d: np.ndarray, dem: np.ndarray, cap: np.ndarray, succ_ptr: np.ndarray, succ_idx: np.ndarray,
                    order: np.ndarray, deadline: int) -> np.ndarray:
    """Right-justification: tasks in a reverse precedence-feasible order, each at its latest feasible start such
    that it finishes before its successors and before ``deadline``."""
    n = d.shape[0]
    usage = np.zeros((deadline + 1, cap.shape[0]), dtype=np.int64)
    starts = np.full(n, -1, dtype=np.int64)
    for h in range(n):
        j = order[h]
        lf = deadline
        for q in range(succ_ptr[j], succ_ptr[j + 1]):
            lf = min(lf, starts[succ_idx[q]])
        s = lf - d[j]
        while _fits(usage, cap, dem[j], s, d[j]) >= 0:
            s -= 1
        starts[j] = s
        _book(usage, dem[j], s, d[j])
    return starts


@njit(cache=True)
def forward_backward_improvement(d: np.ndarray, dem: np.ndarray, cap: np.ndarray, pred_ptr: np.ndarray,
                                 pred_idx: np.ndarray, succ_ptr: np.ndarray, succ_idx: np.ndarray,
                                 starts: np.ndarray, topo_rank: np.ndarray) -> np.ndarray:
    """One FBI (double justification) iteration: right-justify by decreasing finish time, then left-justify by
    increasing start time; returns the better of the input and the improved schedule."""
    n = d.shape[0]
    makespan = 0
    for j in range(n):
        makespan = max(makespan, starts[j] + d[j])
    keys = np.empty(n)
    for j in range(n):
        keys[j] = -(starts[j] + d[j]) * 1e4 - topo_rank[j]
    back = serial_backward(d, dem, cap, succ_ptr, succ_idx, np.argsort(keys), makespan)
    shift = back.min()
    for j in range(n):
        keys[j] = (back[j] - shift) * 1e4 + topo_rank[j]
    fwd = serial_forward(d, dem, cap, pred_ptr, pred_idx, np.argsort(keys))
    new_makespan = 0
    for j in range(n):
        new_makespan = max(new_makespan, fwd[j] + d[j])
    return fwd if new_makespan <= makespan else starts
