"""Unit tests for Erik Chao (B) shared domains of Block B2 (PFSP, discrete-event flow shop, simulation)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from scipy import stats

from shared.algorithms.pfsp.deh import DiscreteEventHeuristic, simulated_neh
from shared.algorithms.pfsp.des import DiscreteEventEvaluator, ShopLayout, simulate_makespan
from shared.algorithms.pfsp.ils import DemonAcceptance, ils_esp, iterated_greedy
from shared.algorithms.pfsp.kernels import (
    best_insertion,
    enhanced_swap,
    insertion_local_search,
    makespan,
)
from shared.algorithms.pfsp.models import PFSPInstance, PFSPSolution
from shared.algorithms.pfsp.neh import NEHSolver
from shared.algorithms.pfsp.parser import load_taillard_instance, taillard_id
from shared.algorithms.pfsp.simheuristic import LognormalTimes, SimILS, simulate_makespans
from shared.algorithms.simulation.fitting import DEFAULT_CANDIDATES, rank_candidates
from shared.algorithms.simulation.mcs import BOOKSTORE
from shared.algorithms.simulation.queues import mm1_mean_delay, simulate_mean_delay
from shared.algorithms.simulation.statistics import anderson_darling, kolmogorov_smirnov, mean_ci
from shared.core.randomization import TriangularSampler

PFSP_FIXTURE = Path(__file__).resolve().parent / "fixtures" / "pfsp" / "tai20_5_0.fsp"


@pytest.fixture(scope="module")
def ta001() -> PFSPInstance:
    return load_taillard_instance(PFSP_FIXTURE)


def test_taillard_parser_and_bks(ta001: PFSPInstance) -> None:
    assert ta001.name == "ta001" and ta001.size_label == "20x5"
    assert ta001.bks == 1278 and ta001.optimal and ta001.processing_times.shape == (5, 20)
    assert taillard_id(50, 20, 0) == "ta051" and taillard_id(500, 20, 9) == "ta120"


def test_best_insertion_matches_brute_force(ta001: PFSPInstance) -> None:
    rng = np.random.default_rng(3)
    p = ta001.processing_times
    for _ in range(50):
        k = int(rng.integers(0, 12))
        jobs = rng.permutation(20)[: k + 1].astype(np.int64)
        buf = np.zeros(k + 1, dtype=np.int64)
        buf[:k] = jobs[:k]
        pos, val = best_insertion(p, buf, k, int(jobs[k]))
        brute = [makespan(p, np.insert(jobs[:k], q, jobs[k]).astype(np.int64)) for q in range(k + 1)]
        assert val == min(brute) and brute[pos] == val


def test_neh_reproduces_literature_value(ta001: PFSPInstance) -> None:
    res = NEHSolver().solve(ta001)
    assert res.objective == 1286  # NEH makespan of ta001 reported in the PFSP literature
    assert NEHSolver(use_numba=False).solve(ta001).objective == 1286


def test_local_search_and_perturbation_keep_permutations(ta001: PFSPInstance) -> None:
    p = ta001.processing_times
    perm = np.arange(20, dtype=np.int64)
    seq, val = insertion_local_search(p, perm, np.random.default_rng(0).permutation(20).astype(np.int64))
    assert sorted(seq) == list(range(20)) and val == makespan(p, seq) and val <= makespan(p, perm)
    seq2, val2 = enhanced_swap(p, seq, 3, 11)
    assert sorted(seq2) == list(range(20)) and val2 == makespan(p, seq2)


def test_demon_acceptance_rules(ta001: PFSPInstance) -> None:
    state = DemonAcceptance().start(ta001)
    rng = np.random.default_rng(0)
    assert not state.accept(100, 101, rng)  # no credit yet
    assert state.accept(100, 90, rng)  # improvement of 10 -> credit 10
    assert not state.accept(90, 101, rng)  # deterioration larger than the credit
    assert state.accept(90, 99, rng)  # deterioration within the credit
    assert not state.accept(99, 100, rng)  # no two consecutive deteriorations


@pytest.mark.parametrize("factory", [ils_esp, iterated_greedy])
def test_ils_variants_return_valid_solutions(ta001: PFSPInstance, factory) -> None:
    res = factory(time_factor=0.002).solve(ta001, np.random.default_rng(1))
    res.solution.validate(ta001)
    assert res.objective <= 1286 and res.objective >= ta001.bks


def test_triangular_sampler_is_decreasing() -> None:
    rng = np.random.default_rng(0)
    counts = np.bincount([TriangularSampler().sample_index(5, rng) for _ in range(20_000)], minlength=5)
    assert all(counts[i] > counts[i + 1] for i in range(4))
    np.testing.assert_allclose(counts / counts.sum(), [9 / 25, 7 / 25, 5 / 25, 3 / 25, 1 / 25], atol=0.015)


def test_solution_validation_rejects_wrong_makespan(ta001: PFSPInstance) -> None:
    sol = PFSPSolution.from_permutation(ta001, np.arange(20))
    with pytest.raises(ValueError):
        PFSPSolution(sol.permutation, sol.makespan + 1).validate(ta001)


def test_des_series_equals_closed_form_and_loops_cost_more(ta001: PFSPInstance) -> None:
    p = ta001.processing_times
    rng = np.random.default_rng(5)
    series = ShopLayout.taillard_variant(5, multi_server=False, loop=False)
    assert ShopLayout.taillard_variant(5, False, True).route == (0, 1, 2, 3, 2, 3, 4)
    assert ShopLayout.taillard_variant(5, True, False).servers == (1, 1, 2, 1, 1)
    for _ in range(20):
        perm = rng.permutation(20)
        base = simulate_makespan(p, perm, series)
        assert base == makespan(p, perm.astype(np.int64))
        assert simulate_makespan(p, perm, ShopLayout.taillard_variant(5, False, True)) > base
        assert simulate_makespan(p, perm, ShopLayout.taillard_variant(5, True, False)) <= base + 1e-9


def test_discrete_event_heuristic_returns_permutation(ta001: PFSPInstance) -> None:
    layout = ShopLayout.taillard_variant(5, True, True)
    evaluator = DiscreteEventEvaluator(layout)
    seq, val = simulated_neh(ta001.processing_times, list(range(20)), evaluator)
    assert sorted(seq) == list(range(20)) and val == simulate_makespan(ta001.processing_times, seq, layout)
    res = DiscreteEventHeuristic(evaluator, TriangularSampler(), time_limit_s=0.2).solve(ta001, np.random.default_rng(0))
    assert sorted(res.solution) == list(range(20)) and res.objective <= res.metadata["neh_value"]


def test_stochastic_makespans_crn_and_zero_variance(ta001: PFSPInstance) -> None:
    perm = np.arange(20, dtype=np.int64)
    mu, sigma = LognormalTimes(k=0.5).parameters(ta001.processing_times)
    a = simulate_makespans(mu, sigma, perm, 50, 7)
    np.testing.assert_array_equal(a, simulate_makespans(mu, sigma, perm, 50, 7))  # same seed, same draws
    mu0, sigma0 = LognormalTimes(k=1e-12).parameters(ta001.processing_times)
    np.testing.assert_allclose(simulate_makespans(mu0, sigma0, perm, 5, 1), makespan(ta001.processing_times, perm), rtol=1e-6)
    res = SimILS(search=ils_esp(0.002), short_runs=20, long_runs=50).solve(ta001, np.random.default_rng(0))
    res.solution.validate(ta001)
    assert res.objective >= res.solution.makespan * 0.98


def test_confidence_interval_and_edf_statistics() -> None:
    x = np.array([6.72, 6.75, 6.79, 7.13, 6.95, 6.95, 6.78, 7.17, 6.62, 7.13])
    z, t = mean_ci(x, method="z"), mean_ci(x, method="t")
    assert z.mean == t.mean and t.half_width > z.half_width and t.contains(x.mean())
    rng = np.random.default_rng(0)
    y = rng.normal(size=200)
    assert kolmogorov_smirnov(y, stats.norm.cdf) == pytest.approx(stats.kstest(y, "norm").statistic)
    # Raychaudhuri (2008): AD of the 30 student weights against the normal with the sample mean and std.
    w = np.array([116.33, 128.17, 151.82, 161.36, 160.92, 101.52, 104.90, 196.93, 123.43, 180.91, 129.50, 136.68, 135.48,
                  132.56, 162.19, 114.36, 192.11, 172.94, 165.28, 136.09, 141.44, 152.64, 164.43, 156.87, 164.49, 147.95,
                  143.19, 176.94, 125.37, 197.85])
    assert anderson_darling(w, stats.norm(w.mean(), w.std(ddof=1)).cdf) == pytest.approx(0.1763, abs=5e-5)


def test_fitting_ranks_and_estimates_exponential() -> None:
    x = np.random.default_rng(1).exponential(4.0, size=2_000)
    fits = rank_candidates(x, DEFAULT_CANDIDATES)
    expo = next(f for f in fits if f.name == "exponential")
    assert expo.params[1] == pytest.approx(x.mean())
    assert fits[0].name in {"exponential", "gamma", "weibull"} and fits[-1].name in {"uniform", "normal"}


def test_bookstore_newsvendor_exact_values() -> None:
    assert [BOOKSTORE.expected_profit(q) for q in (100, 150, 200, 250, 300)] == pytest.approx([250, 262.5, 200, 25, -206.25])
    assert BOOKSTORE.critical_ratio() == pytest.approx(1 / 3) and BOOKSTORE.optimal_order() == 150
    np.testing.assert_array_equal(BOOKSTORE.demand.inverse_cdf(np.array([0.0, 0.2999, 0.3, 0.951, 0.999])), [100, 100, 150, 300, 300])


def test_queue_pitfall_values() -> None:
    assert mm1_mean_delay(1.0, 0.99) == pytest.approx(98.01)
    assert simulate_mean_delay(1.0, 0.99, 1_000, np.random.default_rng(0), exponential=False) == 0.0
    assert simulate_mean_delay(1.0, 0.5, 200_000, np.random.default_rng(0)) == pytest.approx(0.5, rel=0.05)
