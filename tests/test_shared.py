"""Unit tests verifying SOLID shared core, parsers, operators, and feasibility checks."""

from __future__ import annotations

import numpy as np
import pytest

from shared.algorithms.top.pjs import ParallelJuanSavingsSolver
from shared.algorithms.tsp.local_search import (
    DoubleBridgePerturbation,
    StochasticTwoOptSearch,
    TwoOptLocalSearch,
    two_opt_delta,
)
from shared.algorithms.vrp.savings import ClarkeWrightSolver
from shared.core.randomization import (
    DeterministicSampler,
    ExplicitGeometricSampler,
    GeometricSampler,
    UniformSampler,
)
from shared.top.parser import load_standard_top_suite
from shared.tsp.models import TSPSolution
from shared.tsp.parser import load_standard_tsp_suite
from shared.vrp.parser import load_standard_cvrp_suite


def test_samplers_respect_bounds_and_contracts() -> None:
    rng = np.random.default_rng(123)
    samplers = [
        DeterministicSampler(),
        GeometricSampler(beta=0.3),
        ExplicitGeometricSampler(beta=0.3),
        UniformSampler(),
    ]
    for sampler in samplers:
        for _ in range(50):
            idx = sampler.sample_index(10, rng)
            assert 0 <= idx < 10
        with pytest.raises(ValueError):
            sampler.sample_index(0, rng)


def test_tsp_parsers_and_local_search() -> None:
    suite = load_standard_tsp_suite(["burma14", "bayg29", "berlin52"])
    assert [inst.dimension for inst in suite] == [14, 29, 52]
    berlin = suite[2]
    assert berlin.bks == 7542.0

    rng = np.random.default_rng(7)
    init_tour = list(range(berlin.dimension))
    rng.shuffle(init_tour)
    sol = TSPSolution.from_tour(berlin, init_tour)
    berlin.validate_tour(sol.tour)

    # Verify two_opt_delta matches exact recomputation
    i, j = 5, 19
    delta = two_opt_delta(berlin.dist_matrix, init_tour, i, j)
    rev = list(init_tour)
    rev[i : j + 1] = reversed(rev[i : j + 1])
    assert pytest.approx(berlin.tour_cost(rev) - sol.cost, abs=1e-6) == delta

    # Verify local search improves random tour
    improved = TwoOptLocalSearch(first_improvement=True).improve(berlin, sol)
    berlin.validate_tour(improved.tour)
    assert improved.cost < sol.cost

    stoch = StochasticTwoOptSearch(max_no_improv=30).improve(berlin, sol, rng=rng)
    berlin.validate_tour(stoch.tour)
    assert stoch.cost <= sol.cost

    perturbed = DoubleBridgePerturbation().perturb(berlin, improved, rng)
    berlin.validate_tour(perturbed.tour)


def test_cvrp_parser_and_cws_feasibility() -> None:
    inst = load_standard_cvrp_suite(["A-n32-k5"])[0]
    assert inst.dimension == 32
    assert inst.capacity == 100.0
    assert inst.bks == 784.0

    det_res = ClarkeWrightSolver().solve(inst)
    det_res.solution.validate(inst)

    br_res = ClarkeWrightSolver(sampler=GeometricSampler(beta=0.3), iterations=30).solve(
        inst, rng=np.random.default_rng(1)
    )
    br_res.solution.validate(inst)
    assert br_res.objective <= det_res.objective + 1e-6


def test_top_parser_and_pjs_feasibility() -> None:
    suite = load_standard_top_suite()
    assert len(suite) >= 10
    inst = suite[0]
    res = ParallelJuanSavingsSolver(alpha=0.7).solve(inst)
    res.solution.validate(inst)
    assert res.objective >= 0.0

    br_res = ParallelJuanSavingsSolver(
        alpha=0.7, sampler=GeometricSampler(beta=0.3), iterations=20
    ).solve(inst, rng=np.random.default_rng(2))
    br_res.solution.validate(inst)
    assert br_res.objective >= res.objective - 1e-6
