"""Simheuristic for the PFSP with stochastic processing times (Juan et al., 2014b; Castaneda et al., 2022).

The deterministic ILS-ESP explores the search space; every new solution whose deterministic makespan is within a
small tolerance of the best one is 'promising' and is evaluated by a short Monte Carlo simulation; the best
promising solutions form an elite pool, which is re-evaluated with a long simulation at the end. Processing times
are log-normal with mean equal to the deterministic time and variance k * p (Castaneda et al., 2022).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
from numba import njit

from shared.algorithms.pfsp.ils import IteratedLocalSearchSolver, ils_esp
from shared.algorithms.pfsp.models import PFSPInstance, PFSPSolution
from shared.core.results import SolveResult


@dataclass(frozen=True)
class LognormalTimes:
    """Log-normal processing times with E[P] = p and Var[P] = k p (p > 0; zero times stay deterministic)."""

    k: float = 0.5

    def parameters(self, p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        mean = np.maximum(p.astype(float), 1e-12)
        sigma2 = np.log1p(self.k * mean / mean**2)
        sigma2 = np.where(p > 0, sigma2, 0.0)
        return np.log(mean) - sigma2 / 2.0, np.sqrt(sigma2)


@njit(cache=True)
def simulate_makespans(mu: np.ndarray, sigma: np.ndarray, perm: np.ndarray, n_runs: int, seed: int) -> np.ndarray:
    """Monte Carlo makespans of a permutation; the same seed gives common random numbers across permutations.

    Random times are drawn per (run, machine, job) in a fixed order, so that two permutations evaluated with the
    same seed see the same realization of every operation.
    """
    np.random.seed(seed)
    m, n = mu.shape
    out = np.empty(n_runs)
    times = np.empty((m, n))
    c = np.empty(m)
    for r in range(n_runs):
        for i in range(m):
            for j in range(n):
                times[i, j] = np.exp(mu[i, j] + sigma[i, j] * np.random.standard_normal())
        for i in range(m):
            c[i] = 0.0
        for h in range(n):
            job = perm[h]
            c[0] += times[0, job]
            for i in range(1, m):
                c[i] = max(c[i], c[i - 1]) + times[i, job]
        out[r] = c[m - 1]
    return out


@dataclass(frozen=True)
class StochasticEvaluation:
    """Summary of the simulated makespans of one permutation."""

    mean: float
    std: float
    samples: np.ndarray = field(repr=False)


def evaluate(instance: PFSPInstance, perm: np.ndarray, times: LognormalTimes, n_runs: int, seed: int) -> StochasticEvaluation:
    mu, sigma = times.parameters(instance.processing_times)
    s = simulate_makespans(mu, sigma, np.asarray(perm, dtype=np.int64), n_runs, seed)
    return StochasticEvaluation(float(s.mean()), float(s.std(ddof=1)), s)


@dataclass(frozen=True)
class SimILS:
    """ILS-ESP search guided by short simulations of promising solutions, with an elite pool and a final long run."""

    times: LognormalTimes = field(default_factory=LognormalTimes)
    search: IteratedLocalSearchSolver = field(default_factory=ils_esp)
    short_runs: int = 100
    long_runs: int = 1_000
    elite_size: int = 3
    tolerance: float = 0.01  # promising if the deterministic makespan is within 1% of the best one found
    label: str = "Sim-ILS"

    @property
    def name(self) -> str:
        return self.label

    def solve(self, instance: PFSPInstance, rng: np.random.Generator | None = None) -> SolveResult[PFSPSolution]:
        rng = rng if rng is not None else np.random.default_rng(0)
        mu, sigma = self.times.parameters(instance.processing_times)
        short_seed = int(rng.integers(1, 2**31 - 1))
        long_seed = int(rng.integers(1, 2**31 - 1))
        s = self.search
        start = time.perf_counter()
        t_max = s.time_limit_s(instance)
        perm = s.constructor.build(instance, rng)
        base = s.local_search.improve(instance, (perm, int(PFSPSolution.from_permutation(instance, perm).makespan)), rng)
        best_det = base
        elite: dict[tuple[int, ...], float] = {}
        simulated = 0

        def consider(cand: tuple[np.ndarray, int]) -> None:
            nonlocal simulated
            key = tuple(int(j) for j in cand[0])
            if key in elite or cand[1] > (1.0 + self.tolerance) * best_det[1]:
                return
            mean = float(simulate_makespans(mu, sigma, cand[0], self.short_runs, short_seed).mean())  # CRN
            simulated += 1
            elite[key] = mean
            if len(elite) > self.elite_size:
                del elite[max(elite, key=elite.get)]

        consider(base)
        state = s.acceptance.start(instance)
        iterations = 0
        while time.perf_counter() - start < t_max:
            cand = s.local_search.improve(instance, s.perturbation.perturb(instance, base, rng), rng)
            iterations += 1
            if state.accept(base[1], cand[1], rng):
                base = cand
                if cand[1] < best_det[1]:
                    best_det = cand
                consider(cand)
        finals = {key: float(simulate_makespans(mu, sigma, np.array(key, dtype=np.int64), self.long_runs, long_seed).mean())
                  for key in elite}
        best_key = min(finals, key=finals.get)
        solution = PFSPSolution.from_permutation(instance, np.array(best_key, dtype=np.int64))
        solution.validate(instance)
        return SolveResult(self.name, instance.name, solution, finals[best_key], (time.perf_counter() - start) * 1000.0,
                           metadata={"iterations": iterations, "simulated": simulated, "best_deterministic": int(best_det[1]),
                                     "long_seed": long_seed})
