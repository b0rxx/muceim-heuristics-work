"""Numba-compiled PFSP kernels: makespan, Taillard-accelerated insertion, NEH, local search and perturbations.

Every kernel works on a processing-time matrix ``p`` of shape (machines, jobs) and int64 job arrays.
The pure-Python bodies stay available through ``<kernel>.py_func`` for the speed comparison.
"""

from __future__ import annotations

import numpy as np
from numba import njit


@njit(cache=True)
def makespan(p: np.ndarray, perm: np.ndarray) -> int:
    """Completion time of the last job on the last machine (classic O(nm) recursion)."""
    m = p.shape[0]
    c = np.zeros(m, dtype=np.int64)
    for h in range(perm.shape[0]):
        job = perm[h]
        c[0] += p[0, job]
        for i in range(1, m):
            c[i] = max(c[i], c[i - 1]) + p[i, job]
    return c[m - 1]


@njit(cache=True)
def best_insertion(p: np.ndarray, seq: np.ndarray, k: int, job: int) -> tuple[int, int]:
    """Best position (0..k) to insert ``job`` into the partial sequence seq[:k] (Taillard, 1990).

    Uses heads e (earliest completion), tails q (time to the end) and the relative completion f of
    the inserted job, so all k+1 positions are evaluated in O(km) instead of O(k^2 m).
    """
    m = p.shape[0]
    e = np.zeros((m, k + 1), dtype=np.int64)
    q = np.zeros((m, k + 1), dtype=np.int64)
    for h in range(k):
        jb = seq[h]
        for i in range(m):
            left = e[i, h - 1] if h > 0 else 0
            up = e[i - 1, h] if i > 0 else 0
            e[i, h] = max(left, up) + p[i, jb]
    for h in range(k - 1, -1, -1):
        jb = seq[h]
        for i in range(m - 1, -1, -1):
            right = q[i, h + 1] if h < k - 1 else 0
            down = q[i + 1, h] if i < m - 1 else 0
            q[i, h] = max(right, down) + p[i, jb]
    best_pos = 0
    best_val = np.int64(1) << 62
    for pos in range(k + 1):
        f_prev = 0
        value = 0
        for i in range(m):
            head = e[i, pos - 1] if pos > 0 else 0
            f = max(f_prev, head) + p[i, job]
            f_prev = f
            tail = q[i, pos] if pos < k else 0
            if f + tail > value:
                value = f + tail
        if value < best_val:
            best_val = value
            best_pos = pos
    return best_pos, best_val


@njit(cache=True)
def insert_at(seq: np.ndarray, k: int, pos: int, job: int) -> None:
    """In place: shift seq[pos:k] one place right and write ``job`` at ``pos`` (seq must have room)."""
    for h in range(k, pos, -1):
        seq[h] = seq[h - 1]
    seq[pos] = job


@njit(cache=True)
def remove_at(seq: np.ndarray, k: int, pos: int) -> int:
    """In place: remove and return seq[pos] from the first k entries (shift left)."""
    job = seq[pos]
    for h in range(pos, k - 1):
        seq[h] = seq[h + 1]
    return job


@njit(cache=True)
def neh_from_order(p: np.ndarray, order: np.ndarray) -> tuple[np.ndarray, int]:
    """NEH insertion phase: insert the jobs of ``order`` one by one at their best position."""
    n = order.shape[0]
    seq = np.zeros(n, dtype=np.int64)
    seq[0] = order[0]
    value = 0
    for k in range(1, n):
        pos, value = best_insertion(p, seq, k, order[k])
        insert_at(seq, k, pos, order[k])
    if n == 1:
        value = makespan(p, seq)
    return seq, value


@njit(cache=True)
def insertion_local_search(p: np.ndarray, perm: np.ndarray, order: np.ndarray) -> tuple[np.ndarray, int]:
    """Iterative insertion local search (Ruiz and Stuetzle, 2007): extract each job and reinsert it at its
    best position, in the given job order, while some pass improves the makespan."""
    n = perm.shape[0]
    seq = perm.copy()
    current = makespan(p, seq)
    improved = True
    while improved:
        improved = False
        for t in range(n):
            job = order[t]
            pos = 0
            for h in range(n):
                if seq[h] == job:
                    pos = h
                    break
            remove_at(seq, n, pos)
            new_pos, value = best_insertion(p, seq, n - 1, job)
            insert_at(seq, n - 1, new_pos, job)
            if value < current:
                current = value
                improved = True
    return seq, current


@njit(cache=True)
def shift_to_left(p: np.ndarray, seq: np.ndarray, pos: int) -> None:
    """In place: move seq[pos] to its best position within the prefix seq[:pos+1] (NEH-style move)."""
    job = remove_at(seq, pos + 1, pos)
    new_pos, _ = best_insertion(p, seq, pos, job)
    insert_at(seq, pos, new_pos, job)


@njit(cache=True)
def enhanced_swap(p: np.ndarray, perm: np.ndarray, a: int, b: int) -> tuple[np.ndarray, int]:
    """ILS-ESP perturbation (Juan et al., 2014): swap positions a < b, then shift-to-left each swapped job,
    left to right."""
    seq = perm.copy()
    tmp = seq[a]
    seq[a] = seq[b]
    seq[b] = tmp
    shift_to_left(p, seq, a)
    shift_to_left(p, seq, b)
    return seq, makespan(p, seq)


@njit(cache=True)
def destruction_construction(p: np.ndarray, perm: np.ndarray, removed: np.ndarray) -> tuple[np.ndarray, int]:
    """Iterated-greedy perturbation (Ruiz and Stuetzle, 2007): remove the jobs in ``removed`` and reinsert
    them, in that order, at their best positions."""
    n = perm.shape[0]
    d = removed.shape[0]
    seq = np.zeros(n, dtype=np.int64)
    k = 0
    for h in range(n):
        keep = True
        for r in range(d):
            if perm[h] == removed[r]:
                keep = False
                break
        if keep:
            seq[k] = perm[h]
            k += 1
    value = 0
    for r in range(d):
        pos, value = best_insertion(p, seq, k, removed[r])
        insert_at(seq, k, pos, removed[r])
        k += 1
    return seq, value


def neh_from_order_python(p: np.ndarray, order: np.ndarray) -> tuple[np.ndarray, int]:
    """Interpreted twin of ``neh_from_order`` (only for the Python-versus-Numba timing experiment)."""
    n = order.shape[0]
    seq = np.zeros(n, dtype=np.int64)
    seq[0] = order[0]
    value = int(makespan.py_func(p, seq[:1]))
    for k in range(1, n):
        pos, value = best_insertion.py_func(p, seq, k, order[k])
        insert_at.py_func(seq, k, pos, order[k])
    return seq, int(value)
