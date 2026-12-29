"""Smoke tests for Erik Chao (B) activity runners (Block B2)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

from shared.core.io import PROJECT_ROOT


def _load_main(rel_path: str, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, PROJECT_ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_block_b2_pfsp_runner_follows_the_paper_protocol() -> None:
    main = _load_main("05/pfsp-neh/main.py", "pfsp_neh_main")
    assert main.TIME_FACTOR == 0.01 and main.REPLICAS == 10 and len(main.SETS) == 9
    assert all(len(v) == len(main.SETS) for v in (*main.PAPER_BEST10.values(), *main.PAPER_AVG10.values()))
    assert set(main.FULL_BENCHMARK) <= set(main.SOLVERS) and Path(main.EXERCISE_DIR).name == "pfsp-neh"


def test_block_b2_sim_intro_reproduces_published_values() -> None:
    main = _load_main("07/sim-intro-summary/main.py", "sim_intro_main")
    rows = {r["quantity"]: r for r in main.weights_rows()}
    assert rows["ad_normal"]["ours"] == pytest.approx(0.1763, abs=1e-4)
    assert rows["ad_lognormal"]["ours"] == pytest.approx(0.1871, abs=1e-4)
    dice, _ = main.dice_rows(np.random.default_rng(0))
    by = {r["quantity"]: r["ours"] for r in dice}
    assert by["table8_ci_lower_z"] == pytest.approx(6.8847, abs=1e-4) and by["table8_ci_upper_z"] == pytest.approx(7.0493, abs=1e-4)


def test_block_b2_input_modeling_reads_excel_workbook() -> None:
    main = _load_main("07/input-modeling/main.py", "input_modeling_main")
    data, excel_stats = main.load_observations()
    assert set(data) == {"Normal", "Exponential", "Lognormal"} and all(v.size == 50 for v in data.values())
    for name, x in data.items():
        assert x.mean() == pytest.approx(excel_stats[name]["Mean"], abs=1e-6)
    contract = {r["model"]: r for r in main.reliability_rows(np.random.default_rng(0))}
    assert contract["uniform(0, 4)"]["exact"] == -250.0 and contract["exponential(mean 2)"]["exact"] == pytest.approx(-967.35, abs=0.01)


def test_block_b2_bookstore_python_matches_excel() -> None:
    main = _load_main("07/mcs-spreadsheet/main.py", "mcs_spreadsheet_main")
    excel = main.read_excel_run()
    assert excel["uniforms"].size == main.REPLICAS
    np.testing.assert_allclose(main.BOOKSTORE.simulate(200, excel["uniforms"]), excel["profit"])
    assert excel["compare"][150]["exact"] == pytest.approx(262.5)


def test_block_b2_des_toy_example_and_paper_table() -> None:
    main = _load_main("07/des-simulation/main.py", "des_simulation_main")
    from simpy_flowshop import simpy_makespan

    from shared.algorithms.pfsp.des import simulate_makespan

    assert simpy_makespan(main.TOY_TIMES, main.TOY_PERMUTATION, main.TOY_LAYOUT) == 31.0
    assert simulate_makespan(main.TOY_TIMES, main.TOY_PERMUTATION, main.TOY_LAYOUT) == 31.0
    assert len(main.INSTANCES) == 12 and all(len(v) == 12 for v in main.PAPER.values())
    assert np.mean(main.PAPER["multi_loop"]) == pytest.approx(2265.5)


def test_block_b2_simheuristics_instances_and_lookup() -> None:
    main = _load_main("08/simheuristics/main.py", "simheuristics_main")
    assert len(main.PAPER) == 30 and main.locate("ta112") == (500, 20, 1) and main.locate("ta002") == (20, 5, 1)
    assert np.mean([r[4] for r in main.PAPER]) == pytest.approx(6371.12, abs=0.01)
