"""Smoke tests for Erik Chao (B) activity runners (Block B1)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

from shared.core.io import PROJECT_ROOT


def _load_main(rel_path: str, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, PROJECT_ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_block_b1_portfolio_qp_runner_defaults() -> None:
    main = _load_main("01a/portfolio-qp/main.py", "portfolio_qp_main")
    assert set(main.BACKENDS) == {"OSQP", "HiGHS"}
    assert main.N_POINTS >= 3 and main.REPETITIONS >= 3
    assert Path(main.EXERCISE_DIR).name == "portfolio-qp"


def test_block_b1_knapsack_rs_greedy_runner_defaults() -> None:
    main = _load_main("02a/knapsack-rs-greedy/main.py", "knapsack_rs_greedy_main")
    assert main.BUDGETS == (100, 1_000, 10_000) and len(main.SEEDS) == 30
    assert {s.name for s in main.GREEDY_SOLVERS} >= {"greedy-ratio", "greedy-ratio+best-item"}
    assert Path(main.EXERCISE_DIR).name == "knapsack-rs-greedy"


def test_block_b1_onemax_fitness_and_runner_defaults() -> None:
    main = _load_main("12/ga-onemax/main.py", "onemax_main")
    from onemax_deap import eval_one_max
    from onemax_ga import fitness_function

    assert fitness_function([1, 0, 1, 1, 0]) == 3 and fitness_function([0] * 7) == 0
    assert eval_one_max([1, 1, 1, 0]) == (3,)
    assert len(main.TUNING_SEEDS) == 30 and len(main.FINAL_SEEDS) == 30
    assert not set(main.TUNING_SEEDS) & set(main.FINAL_SEEDS)
    assert Path(main.EXERCISE_DIR).name == "ga-onemax"


def test_block_b1_onemax_short_runs_are_valid_and_seeded() -> None:
    from onemax_deap import OneMaxConfig, run_deap_ga
    from onemax_ga import SimpleGAConfig, run_simple_ga

    _load_main("12/ga-onemax/main.py", "onemax_main")
    simple_cfg = SimpleGAConfig(pop_size=20, num_generations=10, string_length=12)
    simple = run_simple_ga(simple_cfg, seed=3)
    simple.validate(simple_cfg)
    assert simple == run_simple_ga(simple_cfg, seed=3)

    cfg = OneMaxConfig(pop_size=20, num_generations=8, string_length=15, hof_size=2)
    run = run_deap_ga(cfg, seed=3)
    run.validate(cfg)
    assert len(run.best) == 15 and run.max[-1] >= run.max[0]
    assert run.max == run_deap_ga(cfg, seed=3).max


def test_block_b1_onemax_tuned_config_not_worse_than_baseline() -> None:
    from onemax_deap import OneMaxConfig
    from onemax_tuning import evaluate_config

    main = _load_main("12/ga-onemax/main.py", "onemax_main")
    baseline = OneMaxConfig(string_length=40, num_generations=40)
    tuned = main.TUNED_CONFIG.with_(string_length=40, num_generations=40)
    seeds = range(6)
    assert evaluate_config(tuned, seeds).mean_best >= evaluate_config(baseline, seeds).mean_best


def test_block_b1_knapsack_ga_tourist_data_and_dp_optimum() -> None:
    main = _load_main("12/ga-knapsack/main.py", "knapsack_ga_main")
    from knapsack_ga import load_items

    from shared.algorithms.knapsack.exact import DynamicProgrammingSolver

    items = load_items(main.EXERCISE_DIR / "data" / "tourist.txt")
    assert len(items) == 22 and items[0] == {"weight": 9, "value": 150}
    res = DynamicProgrammingSolver().solve(main.tourist_instance(items))
    assert (res.objective, res.solution.weight) == (1030.0, 396.0)
    assert len(main.SEEDS) == 30 and len(main.TOGGLES) == 4


def test_block_b1_knapsack_ga_short_runs_are_valid_and_seeded() -> None:
    from knapsack_ga import KnapsackGAConfig, load_items, run_knapsack_ga

    main = _load_main("12/ga-knapsack/main.py", "knapsack_ga_main")
    items = load_items(main.EXERCISE_DIR / "data" / "tourist.txt")
    for is_roulette in (False, True):
        for is_one_point in (False, True):
            cfg = KnapsackGAConfig(population_size=21, num_generations=15, is_roulette=is_roulette, is_one_point=is_one_point)
            run = run_knapsack_ga(items, cfg, seed=4)  # odd number of non-elite parents exercises the pairing fix
            assert run == run_knapsack_ga(items, cfg, seed=4)
            assert list(run.best_values) == sorted(run.best_values) and run.best_weight <= cfg.max_capacity


def test_block_b1_knapsack_ga_roulette_survives_all_infeasible_population() -> None:
    import random

    from knapsack_ga import KnapsackGAConfig, RouletteSelection, run_knapsack_ga

    items = [{"weight": 50, "value": 10}] * 6
    cfg = KnapsackGAConfig(max_capacity=10, population_size=10, num_generations=3, is_roulette=True)
    run = run_knapsack_ga(items, cfg, seed=1)
    assert run.best_value == 0 and run.best_sol == (0,) * 6
    assert len(RouletteSelection()([[1] * 6, [0] * 6], [0, 0], 4, random.Random(0))) == 4


def test_block_b1_knapsack_ga_solver_on_shared_instance() -> None:
    from knapsack_ga import OnePointCrossover, RouletteSelection
    from knapsack_ga_solver import KnapsackGASolver

    from shared.algorithms.knapsack.parser import load_pisinger_instance

    fixtures = PROJECT_ROOT / "tests" / "fixtures" / "knapsack"
    inst = load_pisinger_instance(fixtures / "f1_l-d_kp_10_269", fixtures / "f1_l-d_kp_10_269.opt")
    solver = KnapsackGASolver(population_size=30, num_generations=40, selection=RouletteSelection(), crossover=OnePointCrossover())
    a = solver.solve(inst, np.random.default_rng(2))
    b = solver.solve(inst, np.random.default_rng(2))
    a.solution.validate(inst)
    assert a.solution == b.solution and a.history == b.history
    assert solver.name == "ga-roulette-one-point" and 0 < a.objective <= inst.optimum


def test_block_b1_portfolio_ga_runner_defaults_and_exact_optima() -> None:
    main = _load_main("12/ga-portfolio/main.py", "portfolio_ga_main")
    assert main.DATASETS == ("rpop_data_1", "rpop_data_2") and len(main.SEEDS) == 30
    assert main.SLIDE_CONFIG.rebind_gene_rate is False and main.FIXED_CONFIG.rebind_gene_rate is True
    for name, problem in main.load_problems().items():
        osqp_res, highs_res = main.exact_optimum(problem)
        np.testing.assert_allclose(osqp_res.objective, highs_res.objective, rtol=1e-6)
        assert abs(osqp_res.objective - problem.reference_risk) / problem.reference_risk < 1e-4, name


def test_block_b1_portfolio_ga_evaluation_penalises_each_violated_constraint() -> None:
    from pop_ga_deap import evaluate_portfolio

    from shared.algorithms.portfolio.parser import load_rpop_problem

    problem = load_rpop_problem(PROJECT_ROOT / "tests" / "fixtures" / "portfolio" / "rpop_tiny.txt")  # target 1.10
    assert abs(evaluate_portfolio([0.5, 0.5], problem, 100.0)[0] - 0.005) < 1e-12  # feasible: plain risk
    assert evaluate_portfolio([0.6, 0.6], problem, 100.0)[0] > 100.0  # sum of weights > 1
    assert evaluate_portfolio([0.9, 0.0], problem, 100.0)[0] > 100.0  # return below the target
    assert evaluate_portfolio([-0.1, 0.9], problem, 100.0)[0] > 100.0  # negative weight (and low return)
    assert evaluate_portfolio([1.2, 0.0], problem, 100.0)[0] >= 200.0  # sum > 1 and a weight above 1


def test_block_b1_portfolio_ga_short_runs_are_valid_seeded_and_restart_fix_matters() -> None:
    from pop_ga_deap import PopGAConfig, PopGASolver, run_pop_ga

    main = _load_main("12/ga-portfolio/main.py", "portfolio_ga_main")
    problem = main.load_problems()["rpop_data_2"]
    cfg = PopGAConfig(n_generations=40, pop_size=40, restart_interval=10)
    run = run_pop_ga(problem, cfg, seed=3)
    run.validate(problem, cfg)
    again = run_pop_ga(problem, cfg, seed=3)
    assert (run.weights, run.gen_best, run.best_so_far) == (again.weights, again.gen_best, again.best_so_far)
    assert len(run.gen_best) == len(run.best_so_far) == 40 and run.feasible
    slide = run_pop_ga(problem, cfg.with_(rebind_gene_rate=False), seed=3)
    assert slide.gen_best[:10] == run.gen_best[:10] and slide.gen_best != run.gen_best  # same until the first restart
    solved = PopGASolver(cfg).solve(problem, np.random.default_rng(5))
    solved.solution.validate(problem, cfg)
    assert solved.objective == solved.solution.fitness >= main.exact_optimum(problem)[0].objective - 1e-9
