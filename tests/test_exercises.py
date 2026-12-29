"""End-to-end unit tests verifying every Borja Albert Gramaje (A) solver (Blocks A1, A2, A3)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

from shared.algorithms.top.parser import load_standard_top_suite
from shared.algorithms.tsp.local_search import TwoOptLocalSearch
from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.core.io import PROJECT_ROOT
from shared.core.randomization import DeterministicSampler, GeometricSampler

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def _load_module(rel_path: str, module_name: str, exercise_root: Path):
    if str(exercise_root) not in sys.path:
        sys.path.insert(0, str(exercise_root))
    spec = importlib.util.spec_from_file_location(module_name, PROJECT_ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_block_a1_tsp_solvers() -> None:
    bayg29 = load_standard_tsp_suite(["bayg29"], data_dir=FIXTURES / "tsp", auto_fetch=False)[0]
    rng = np.random.default_rng(7)

    # 01b/greedy-tsp
    m_greedy = _load_module("01b/greedy-tsp/src/greedy_tsp.py", "greedy_tsp_mod", PROJECT_ROOT / "01b/greedy-tsp")
    g_res = m_greedy.MultiStartNearestNeighborSolver().solve(bayg29)
    bayg29.validate_tour(g_res.solution.tour)

    # 03a/bra-tsp
    m_bra = _load_module("03a/bra-tsp/src/bra_tsp.py", "bra_tsp_mod", PROJECT_ROOT / "03a/bra-tsp")
    b_res = m_bra.BiasedRandomizedTSPSolver(sampler=GeometricSampler(0.5), iterations=20).solve(bayg29, rng=rng)
    bayg29.validate_tour(b_res.solution.tour)

    # 04/grasp-tsp
    m_grasp = _load_module("04/grasp-tsp/src/grasp_tsp.py", "grasp_tsp_mod", PROJECT_ROOT / "04/grasp-tsp")
    gr_res = m_grasp.GRASPTSPSolver(alpha=0.2, iterations=5, local_search=TwoOptLocalSearch()).solve(bayg29, rng=rng)
    bayg29.validate_tour(gr_res.solution.tour)
    assert gr_res.objective <= g_res.objective

    # 05/ils-tsp
    m_ils = _load_module("05/ils-tsp/src/ils_tsp.py", "ils_tsp_mod", PROJECT_ROOT / "05/ils-tsp")
    ils_res = m_ils.ILSTSPSolver(iterations=10, local_search=TwoOptLocalSearch()).solve(bayg29, rng=rng)
    bayg29.validate_tour(ils_res.solution.tour)

    # 05/ts-tsp (Baseline STM + Enhanced Adaptive LTM + Path Relinking)
    m_ts = _load_module("05/ts-tsp/src/tabu_tsp.py", "tabu_tsp_mod", PROJECT_ROOT / "05/ts-tsp")
    ts_res = m_ts.TabuSearchTSPSolver(iterations=30, tabu_tenure=7).solve(bayg29)
    bayg29.validate_tour(ts_res.solution.tour)
    ats_res = m_ts.AdaptiveTabuSearchTSPSolver(iterations=30, tenure_min=5, tenure_max=10, stagnation_limit=12).solve(
        bayg29, rng=rng
    )
    bayg29.validate_tour(ats_res.solution.tour)


def test_block_a2_vrp_bra_solvers() -> None:
    inst = load_standard_cvrp_suite(
        ["A-n32-k5"], rounded_dist=False, data_dir=FIXTURES / "vrp", auto_fetch=False
    )[0]
    rng = np.random.default_rng(9)

    # 03c/bra-selected-app (Cache-only + Full SR-GCWS-CS with Geometric Splitting)
    m_cache = _load_module("03c/bra-selected-app/src/br_cws_cache.py", "br_cws_cache_mod", PROJECT_ROOT / "03c/bra-selected-app")
    c_res = m_cache.CachedBRCWSSolver(iterations=15, use_splitting=False).solve(inst, rng=rng)
    c_res.solution.validate(inst)
    cs_res = m_cache.CachedBRCWSSolver(iterations=16, use_splitting=True).solve(inst, rng=rng)
    cs_res.solution.validate(inst)

    # 06/grasp-ils-bra (SA baseline + Demon/Credit with RouteCache)
    # Ensure src points to 06/grasp-ils-bra cleanly
    sys.modules.pop("src", None)
    sys.modules.pop("src.local_search", None)
    ex6 = PROJECT_ROOT / "06/grasp-ils-bra"
    sys.path.insert(0, str(ex6))
    m_brils = _load_module("06/grasp-ils-bra/src/br_ils.py", "br_ils_mod", ex6)
    ils_res = m_brils.BRILSCVRPSolver(iterations=5).solve(inst, rng=rng)
    ils_res.solution.validate(inst)
    demon_res = m_brils.BRILSCVRPSolver(
        iterations=5, acceptance=m_brils.DemonCreditAcceptance(), use_route_cache=True
    ).solve(inst, rng=rng)
    demon_res.solution.validate(inst)
    sys.path.remove(str(ex6))


def test_block_a3_ga_solvers() -> None:
    bayg29 = load_standard_tsp_suite(["bayg29"], data_dir=FIXTURES / "tsp", auto_fetch=False)[0]
    cvrp = load_standard_cvrp_suite(
        ["A-n32-k5"], rounded_dist=False, data_dir=FIXTURES / "vrp", auto_fetch=False
    )[0]
    rng = np.random.default_rng(11)

    # 11/ga-tsp
    m_gatsp = _load_module("11/ga-tsp/src/tsp_ga.py", "ga_tsp_mod", PROJECT_ROOT / "11/ga-tsp")
    cfg_tsp = m_gatsp.GATSPConfig(population_size=30, max_generations=10, hall_of_fame_size=3)
    res_tsp = m_gatsp.DEAPTSPSolver(cfg_tsp).solve(bayg29, rng=rng)
    bayg29.validate_tour(res_tsp.solution.tour)

    # 11/ga-vrp-deap
    m_gavrp = _load_module("11/ga-vrp-deap/src/vrp_deap.py", "ga_vrp_mod", PROJECT_ROOT / "11/ga-vrp-deap")
    prob = m_gavrp.UncapacitatedVRPProblem(tsp=bayg29, num_vehicles=3, depot_index=12)
    cfg_vrp = m_gavrp.DEAPVRPConfig(population_size=30, max_generations=10, hall_of_fame_size=3)
    res_vrp = m_gavrp.DEAPVRPSolver(cfg_vrp).solve(prob, rng=rng)
    visited = [c for r in res_vrp.solution.routes for c in r]
    assert len(visited) == bayg29.dimension - 1
    assert len(set(visited)) == bayg29.dimension - 1

    # 11/ga-cvrp-custom
    sys.modules.pop("src", None)
    sys.modules.pop("src.crossovers", None)
    ex_custom = PROJECT_ROOT / "11/ga-cvrp-custom"
    sys.path.insert(0, str(ex_custom))
    m_cx = _load_module("11/ga-cvrp-custom/src/crossovers.py", "src.crossovers", ex_custom)
    m_cga = _load_module("11/ga-cvrp-custom/src/cvrp_ga.py", "cvrp_ga_mod", ex_custom)
    cfg_cga = m_cga.CustomCVRPGAConfig(population_size=20, generations=8, crossover_rate=0.85)
    for op in [m_cx.TwoPointRepairCrossover(), m_cx.OrderSplitCrossover(), m_cx.RouteExchangeCrossover()]:
        res_cga = m_cga.CustomCVRPGASolver(config=cfg_cga, crossover_op=op).solve(cvrp, rng=rng)
        res_cga.solution.validate(cvrp)
    sys.path.remove(str(ex_custom))


def test_optional_programming_extensions() -> None:
    rng = np.random.default_rng(13)

    # Optional Act. 7: BRA on 0-1 Knapsack
    m_kp = _load_module("03a/bra-tsp/src/bra_knapsack.py", "bra_knapsack_mod", PROJECT_ROOT / "03a/bra-tsp")
    kp_inst = m_kp.build_knapsack_benchmark_suite()[0]
    kp_det = m_kp.BRAKnapsackSolver(sampler=DeterministicSampler(), iterations=1).solve(kp_inst, rng=rng)
    kp_br = m_kp.BRAKnapsackSolver(sampler=GeometricSampler(0.35), iterations=40).solve(kp_inst, rng=rng)
    kp_det.solution.validate(kp_inst)
    kp_br.solution.validate(kp_inst)
    assert kp_br.objective >= kp_det.objective

    # Optional Act. 11: GRASP-PJS and BR-GRASP-PJS with TOP Local Search
    top_inst = load_standard_top_suite(data_dir=FIXTURES / "top", auto_fetch=False)[1]  # p1.2.h
    m_grasp_pjs = _load_module("04/pjs-top/src/grasp_pjs.py", "grasp_pjs_mod", PROJECT_ROOT / "04/pjs-top")
    res_g = m_grasp_pjs.GRASPPJSSolver(
        selector=m_grasp_pjs.ValueRCLSelector(0.2), alpha=0.7, iterations=8
    ).solve(top_inst, rng=rng)
    res_brg = m_grasp_pjs.GRASPPJSSolver(
        selector=m_grasp_pjs.BiasedSavingsSelector(GeometricSampler(0.25)), alpha=0.7, iterations=8
    ).solve(top_inst, rng=rng)
    res_g.solution.validate(top_inst)
    res_brg.solution.validate(top_inst)

    # Optional Act. 27: DEAP CVRP with Lagrange Multiplier Penalty (Slide 55) + BR-CWS Seeding
    cvrp = load_standard_cvrp_suite(
        ["E-n22-k4"], rounded_dist=False, data_dir=FIXTURES / "vrp", auto_fetch=False
    )[0]
    m_cvrp_deap = _load_module("11/ga-vrp-deap/src/cvrp_deap.py", "cvrp_deap_mod", PROJECT_ROOT / "11/ga-vrp-deap")
    cfg_cvrp = m_cvrp_deap.DEAPCVRPConfig(
        population_size=30, max_generations=10, hall_of_fame_size=3, br_cws_seed_fraction=0.15
    )
    res_cvrp = m_cvrp_deap.DEAPCVRPSolver(cfg_cvrp).solve(cvrp, rng=rng)
    res_cvrp.solution.validate(cvrp)

    # Optional / Slide 51 Act. 28: DEAP GA for TOP (pure + BR-PJS seeded)
    m_top_deap = _load_module("11/ga-top-deap/src/top_deap.py", "top_deap_mod", PROJECT_ROOT / "11/ga-top-deap")
    cfg_top = m_top_deap.DEAPTOPConfig(
        population_size=30, max_generations=10, hall_of_fame_size=3, br_pjs_seed_fraction=0.15
    )
    res_top = m_top_deap.DEAPTOPSolver(cfg_top).solve(top_inst, rng=rng)
    res_top.solution.validate(top_inst)
