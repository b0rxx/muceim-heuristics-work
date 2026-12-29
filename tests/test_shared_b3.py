"""Unit tests for Erik Chao (B) shared domains of Block B3 (RCPSP, MS-TOP, context-aware stochastic TOP)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from shared.algorithms.mstop.agile import (
    AgileMSTOP,
    marginal_distances,
    merge_top_instances,
    round_robin_assignment,
)
from shared.algorithms.rcpsp.deh import PreparedInstance, SelfLearningBRDEH
from shared.algorithms.rcpsp.models import RCPSPSchedule
from shared.algorithms.rcpsp.parser import load_psplib_instance
from shared.algorithms.stochastic_top.context import CONTEXTS, ContextLearner, multiplier
from shared.algorithms.stochastic_top.grasp import ContextGRASP, deterministic_reward, stochastic_reward
from shared.algorithms.top.parser import load_top_instance
from shared.core.randomization import DeterministicSampler

FIX = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture(scope="module")
def j301_1():
    return load_psplib_instance(FIX / "rcpsp" / "j301_1.sm", optimum=43)


def test_psplib_parser_and_cpm_bound(j301_1) -> None:
    assert j301_1.n_tasks == 32 and j301_1.capacities.shape == (4,)
    assert j301_1.critical_path_length == 38  # MPM time printed in the instance header
    assert j301_1.topological_order()[0] == 0 and j301_1.topological_order()[-1] == 31


def test_deh_schedules_are_feasible_and_fbi_never_worsens(j301_1) -> None:
    prep = PreparedInstance.build(j301_1)
    for policy in ("LFT", "SAD", "MTS"):
        raw = prep.schedule(prep.policies[policy], 0.3, 7, fbi=False)
        improved = prep.schedule(prep.policies[policy], 0.3, 7, fbi=True)
        for s in (raw, improved):
            RCPSPSchedule(tuple(int(x) for x in s), prep.makespan(s)).validate(j301_1)
        assert prep.makespan(improved) <= prep.makespan(raw)
        assert prep.makespan(raw) >= j301_1.critical_path_length


def test_self_learning_brdeh_reaches_the_j30_optimum(j301_1) -> None:
    res = SelfLearningBRDEH(iterations=1_000, checkpoints=(1_000,)).solve(j301_1, np.random.default_rng(0))
    res.solution.validate(j301_1)
    assert res.objective == 43 and 0.0 < res.metadata["beta"] < 1.0


def test_schedule_validation_rejects_precedence_violation(j301_1) -> None:
    prep = PreparedInstance.build(j301_1)
    s = prep.schedule(prep.policies["LFT"], 0.5, 1)
    bad = list(int(x) for x in s)
    succ = j301_1.successors[1][0]
    bad[succ] = bad[1]  # successor starts together with its predecessor (duration > 0)
    with pytest.raises(ValueError):
        RCPSPSchedule(tuple(bad), max(b + int(d) for b, d in zip(bad, j301_1.durations, strict=True))).validate(j301_1)


def test_mstop_merge_assignment_and_agile_solution() -> None:
    parts = [load_top_instance(FIX / "mstop" / f"{n}.txt") for n in ("p1.2.k", "p2.2.k")]
    inst = merge_top_instances(parts, "g12_2_k")
    assert inst.n_sources == 2 and inst.n_customers == sum(p.dimension - 2 for p in parts)
    assert inst.tmax == max(p.tmax for p in parts)
    np.testing.assert_allclose(inst.sink, parts[0].coords[parts[0].end_depot])
    d = marginal_distances(inst)
    assert d.shape == (2, inst.n_customers) and (d > 0).all()
    assignment = round_robin_assignment(inst, DeterministicSampler(), np.random.default_rng(0))
    assert sorted(i for a in assignment for i in a) == list(range(inst.n_customers))
    heur = AgileMSTOP(mode="Heur").solve(inst)
    rt = AgileMSTOP(mode="RTMeta", time_limit_s=0.3).solve(inst, np.random.default_rng(1))
    heur.solution.validate(inst)
    rt.solution.validate(inst)
    assert rt.objective >= heur.objective


def test_context_model_and_learner() -> None:
    assert multiplier(CONTEXTS["C1"]) == pytest.approx(1.0)
    assert multiplier(CONTEXTS["C5"]) == pytest.approx(1.3 * 1.1 * 1.2 * 1.4)
    learner = ContextLearner(n_history=2_000, arcs_per_matrix=10, seed=3)
    assert learner.predict(CONTEXTS["C3"]) == pytest.approx(multiplier(CONTEXTS["C3"]), rel=0.03)
    assert 1.2 < learner.historical_mean < 1.45


def test_stochastic_reward_truncation_and_grasp() -> None:
    inst = load_top_instance(FIX / "top" / "p1.2.d.txt")
    routes, meta = ContextGRASP("MH", simulate=False, iterations=5).solve(inst, inst.dist_matrix, np.random.default_rng(0))
    assert meta["planned_value"] == deterministic_reward(inst, inst.dist_matrix, routes)
    visited = [c for r in routes for c in r]
    assert len(visited) == len(set(visited))
    calm = stochastic_reward(inst, inst.dist_matrix * 1e-6, routes, 50, 1)  # tiny times: nothing is truncated
    np.testing.assert_allclose(calm, meta["planned_value"])
    slow = stochastic_reward(inst, inst.dist_matrix * 3.0, routes, 50, 1)  # 3x slower: routes are truncated
    assert (slow <= calm).all() and slow.mean() < calm.mean() + 1e-9
