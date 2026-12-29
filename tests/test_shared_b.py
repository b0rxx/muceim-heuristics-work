"""Unit tests for Erik Chao (B) shared domains (knapsack and portfolio QP)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from shared.algorithms.knapsack.exact import DynamicProgrammingSolver
from shared.algorithms.knapsack.greedy import (
    BestOfGreedyAndSingleItemSolver,
    GreedySolver,
    LightestOrdering,
    ValueOrdering,
)
from shared.algorithms.knapsack.models import KnapsackInstance, KnapsackItem, KnapsackSolution
from shared.algorithms.knapsack.parser import load_pisinger_instance, load_standard_knapsack_suite
from shared.algorithms.knapsack.random_search import (
    DropRandomRepair,
    DropWorstRatioRepair,
    RandomSearchSolver,
    history_value_at,
)
from shared.algorithms.portfolio.benchmark import frontier_deviation
from shared.algorithms.portfolio.models import FrontierPoint, Portfolio
from shared.algorithms.portfolio.parser import (
    load_benchmark_frontier,
    load_portfolio_instance,
    load_standard_portfolio_suite,
)
from shared.algorithms.portfolio.qp import HiGHSBackend, MarkowitzFrontierSolver, OSQPBackend

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "portfolio"
KP_FIXTURES = Path(__file__).resolve().parent / "fixtures" / "knapsack"
# Uncorrelated tiny instance: min-variance weights are proportional to 1 / sigma_i^2.
MIN_VAR_WEIGHTS = np.array([100.0, 25.0, 1.0 / 0.09])
MIN_VAR_WEIGHTS = MIN_VAR_WEIGHTS / MIN_VAR_WEIGHTS.sum()
MIN_VAR = 1.0 / (100.0 + 25.0 + 1.0 / 0.09)


def test_portfolio_parser_builds_covariance() -> None:
    inst = load_portfolio_instance(FIXTURES / "port_tiny.txt")
    assert inst.n_assets == 3
    np.testing.assert_allclose(inst.mu, [0.01, 0.02, 0.03])
    np.testing.assert_allclose(np.diag(inst.cov), [0.01, 0.04, 0.09])
    assert inst.cov[0, 1] == 0.0
    bench = load_benchmark_frontier(FIXTURES / "portf_tiny.txt")
    assert len(bench) == 3 and bench[0].expected_return == pytest.approx(0.01)
    assert load_standard_portfolio_suite(["port_tiny"], data_dir=FIXTURES)[0].name == "port_tiny"
    with pytest.raises(FileNotFoundError):
        load_standard_portfolio_suite(["nope"], data_dir=FIXTURES)


def test_portfolio_validate_rejects_infeasible_weights() -> None:
    inst = load_portfolio_instance(FIXTURES / "port_tiny.txt")
    Portfolio(np.array([0.5, 0.5, 0.0])).validate(inst)
    with pytest.raises(ValueError):
        Portfolio(np.array([0.5, 0.6, 0.0])).validate(inst)
    with pytest.raises(ValueError):
        Portfolio(np.array([1.2, -0.2, 0.0])).validate(inst)


@pytest.mark.parametrize("backend", [OSQPBackend(), HiGHSBackend()], ids=lambda b: b.name)
def test_qp_min_variance_matches_closed_form(backend) -> None:
    inst = load_portfolio_instance(FIXTURES / "port_tiny.txt")
    res = backend.solve(inst)
    res.portfolio.validate(inst)
    np.testing.assert_allclose(res.portfolio.weights, MIN_VAR_WEIGHTS, atol=1e-6)
    assert res.objective == pytest.approx(MIN_VAR, abs=1e-8)


@pytest.mark.parametrize("backend", [OSQPBackend(), HiGHSBackend()], ids=lambda b: b.name)
def test_qp_target_return_is_feasible_and_tight(backend) -> None:
    inst = load_portfolio_instance(FIXTURES / "port_tiny.txt")
    res = MarkowitzFrontierSolver(backend, n_points=3).solve_target(inst, 0.025)
    res.portfolio.validate(inst)
    assert res.portfolio.expected_return(inst) >= 0.025 - 1e-7


def test_osqp_and_highs_agree_on_frontier() -> None:
    inst = load_portfolio_instance(FIXTURES / "port_tiny.txt")
    runs = [MarkowitzFrontierSolver(b, n_points=20).solve(inst) for b in (OSQPBackend(), HiGHSBackend())]
    for run in runs:
        run.solution.validate(inst)
    diff = np.max(np.abs(np.array(runs[0].metadata["variances"]) - np.array(runs[1].metadata["variances"])))
    assert diff < 1e-6
    returns = [p.expected_return(inst) for p in runs[0].solution.portfolios]
    assert returns[-1] == pytest.approx(0.03) and returns == sorted(returns)
    assert runs[0].objective == pytest.approx(MIN_VAR, abs=1e-8)


def test_frontier_deviation_against_exact_curve() -> None:
    inst = load_portfolio_instance(FIXTURES / "port_tiny.txt")
    ours = MarkowitzFrontierSolver(HiGHSBackend(), n_points=10).solve(inst).solution.points(inst)
    dev = frontier_deviation(ours, ours)
    assert dev.max_abs == pytest.approx(0.0, abs=1e-15) and dev.n_compared == 10
    shifted = tuple(FrontierPoint(p.expected_return, p.variance * 1.01) for p in ours)
    assert frontier_deviation(shifted, ours).mean_rel_pct == pytest.approx(1.0, rel=1e-6)


def _f1():
    return load_pisinger_instance(KP_FIXTURES / "f1_l-d_kp_10_269", KP_FIXTURES / "f1_l-d_kp_10_269.opt")


def test_knapsack_parser_reads_instance_and_optimum() -> None:
    inst = _f1()
    assert (inst.n_items, inst.capacity, inst.optimum) == (10, 269.0, 295.0)
    assert inst.items[0] == KnapsackItem(55.0, 95.0) and inst.items[-1] == KnapsackItem(87.0, 46.0)
    assert inst.gap_pct(295.0) == 0.0 and inst.gap_pct(236.0) == pytest.approx(20.0)


def test_knapsack_suite_loader_orders_numerically(tmp_path: Path) -> None:
    (tmp_path / "low-dimensional").mkdir()
    (tmp_path / "low-dimensional-optimum").mkdir()
    for name in ("f10_l-d_kp_10_269", "f2_l-d_kp_10_269", "f1_l-d_kp_10_269"):
        (tmp_path / "low-dimensional" / name).write_text((KP_FIXTURES / "f1_l-d_kp_10_269").read_text())
        (tmp_path / "low-dimensional-optimum" / name).write_text("295")
    suite = load_standard_knapsack_suite(data_dir=tmp_path)
    assert [i.name.split("_")[0] for i in suite] == ["f1", "f2", "f10"] and suite[0].optimum == 295.0
    assert [i.name.split("_")[0] for i in load_standard_knapsack_suite(["f2"], data_dir=tmp_path)] == ["f2"]
    with pytest.raises(FileNotFoundError):
        load_standard_knapsack_suite(["f9"], data_dir=tmp_path)


def test_knapsack_solution_validation_rejects_infeasible() -> None:
    inst = _f1()
    with pytest.raises(ValueError):
        KnapsackSolution.from_selection(inst, np.ones(10, dtype=int)).validate(inst)
    with pytest.raises(ValueError):
        KnapsackSolution((0, 1), 0.0, 0.0).validate(inst)


def test_greedy_ratio_on_f1_is_feasible_and_near_optimal() -> None:
    inst = _f1()
    res = GreedySolver().solve(inst)
    res.solution.validate(inst)
    assert res.objective == 294.0 and res.solution.weight <= 269.0
    assert res.algorithm == "greedy-ratio"
    assert inst.gap_pct(res.objective) == pytest.approx(100.0 / 295.0)


@pytest.mark.parametrize("ordering", [ValueOrdering(), LightestOrdering()], ids=lambda o: o.name)
def test_greedy_orderings_are_feasible(ordering) -> None:
    inst = _f1()
    res = GreedySolver(ordering).solve(inst)
    res.solution.validate(inst)
    assert res.objective <= inst.optimum


def test_best_of_greedy_and_single_item_beats_ratio_trap() -> None:
    # Ratio greedy takes the tiny efficient item and then cannot fit the big one.
    inst = KnapsackInstance("trap", 10.0, (KnapsackItem(2.0, 1.0), KnapsackItem(10.0, 10.0)), optimum=10.0)
    assert GreedySolver().solve(inst).objective == 2.0
    res = BestOfGreedyAndSingleItemSolver().solve(inst)
    res.solution.validate(inst)
    assert res.objective == 10.0 >= 0.5 * inst.optimum


@pytest.mark.parametrize("repair", [DropRandomRepair(), DropWorstRatioRepair()], ids=lambda r: r.name)
def test_random_search_is_deterministic_and_feasible(repair) -> None:
    inst = _f1()
    a = RandomSearchSolver(300, repair).solve(inst, np.random.default_rng(7))
    b = RandomSearchSolver(300, repair).solve(inst, np.random.default_rng(7))
    a.solution.validate(inst)
    assert a.solution == b.solution and a.history == b.history
    assert 0.0 < a.objective <= inst.optimum
    assert all(y2 > y1 for (_, y1), (_, y2) in zip(a.history, a.history[1:], strict=False))


def test_repair_strategies_return_feasible_vectors() -> None:
    inst = _f1()
    rng = np.random.default_rng(0)
    full = np.ones(inst.n_items, dtype=int)
    for repair in (DropRandomRepair(), DropWorstRatioRepair()):
        fixed = repair.repair(inst, full, rng)
        assert inst.weights @ fixed <= inst.capacity and fixed.sum() > 0


def test_random_search_history_lookup() -> None:
    hist = ((1, 0.0), (3, 5.0), (10, 8.0))
    np.testing.assert_allclose(history_value_at(hist, np.array([1, 2, 3, 9, 10, 50])), [0, 0, 5, 5, 8, 8])


def test_dp_matches_pisinger_optimum_and_is_feasible() -> None:
    inst = _f1()
    res = DynamicProgrammingSolver().solve(inst)
    res.solution.validate(inst)
    assert res.objective == inst.optimum == 295.0


def test_dp_matches_brute_force_with_real_valued_weights() -> None:
    rng = np.random.default_rng(5)
    items = tuple(KnapsackItem(float(rng.uniform(1, 50)), float(rng.uniform(0.5, 20))) for _ in range(12))
    inst = KnapsackInstance("real", 40.0, items)
    bits = (np.arange(2**12)[:, None] >> np.arange(12)) & 1
    feasible = bits @ inst.weights <= inst.capacity + 1e-9
    brute = float((bits @ inst.values)[feasible].max())
    res = DynamicProgrammingSolver().solve(inst)
    res.solution.validate(inst)
    assert res.objective == pytest.approx(brute)


def test_dp_edge_cases_zero_capacity_and_oversized_items() -> None:
    items = (KnapsackItem(5.0, 3.0), KnapsackItem(9.0, 0.0), KnapsackItem(7.0, 100.0))
    assert DynamicProgrammingSolver().solve(KnapsackInstance("zero", 0.0, items)).objective == 9.0
    assert DynamicProgrammingSolver().solve(KnapsackInstance("tiny", 2.0, (KnapsackItem(1.0, 5.0),))).objective == 0.0


def test_rpop_parser_reads_target_returns_covariance_and_reference() -> None:
    from shared.algorithms.portfolio.parser import load_rpop_problem

    problem = load_rpop_problem(FIXTURES / "rpop_tiny.txt")
    assert problem.target_return == 1.10 and problem.instance.n_assets == 2
    np.testing.assert_allclose(problem.instance.mu, [1.05, 1.15])
    np.testing.assert_allclose(problem.instance.cov, [[0.01, 0.0], [0.0, 0.01]])
    assert problem.reference_risk == 0.005 and problem.reference_weights == (0.5, 0.5)
    # The exact QP of the shared backend reproduces the reference optimum (return constraint binds at 0.5/0.5).
    res = OSQPBackend().solve(problem.instance, problem.target_return)
    np.testing.assert_allclose(res.portfolio.weights, [0.5, 0.5], atol=1e-5)
    assert res.objective == pytest.approx(0.005, rel=1e-4)
