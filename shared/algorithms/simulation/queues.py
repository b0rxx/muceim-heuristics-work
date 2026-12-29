"""Single-server FIFO queue simulated with Lindley's recursion (numba), to illustrate input-modeling pitfalls."""

from __future__ import annotations

import numpy as np
from numba import njit


@njit(cache=True)
def lindley_mean_delay(interarrivals: np.ndarray, services: np.ndarray) -> float:
    """Mean delay in queue of customers 1..n: D_1 = 0, D_{k+1} = max(0, D_k + S_k - A_{k+1})."""
    n = services.shape[0]
    delay = 0.0
    total = 0.0
    for k in range(1, n):
        delay = max(0.0, delay + services[k - 1] - interarrivals[k])
        total += delay
    return total / n


def mm1_mean_delay(arrival_mean: float, service_mean: float) -> float:
    """Analytical long-run mean delay in queue of the M/M/1 queue: Wq = rho * E[S] / (1 - rho)."""
    rho = service_mean / arrival_mean
    if rho >= 1:
        raise ValueError("The queue is unstable (rho >= 1)")
    return rho * service_mean / (1 - rho)


def simulate_mean_delay(
    arrival_mean: float, service_mean: float, n_customers: int, rng: np.random.Generator, exponential: bool = True
) -> float:
    """One replication: exponential times (M/M/1) or constant times equal to the means (D/D/1)."""
    if exponential:
        a = rng.exponential(arrival_mean, n_customers)
        s = rng.exponential(service_mean, n_customers)
    else:
        a = np.full(n_customers, arrival_mean)
        s = np.full(n_customers, service_mean)
    return float(lindley_mean_delay(a, s))
