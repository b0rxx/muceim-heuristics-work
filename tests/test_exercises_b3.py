"""Smoke tests for Erik Chao (B) activity runners (Block B3)."""

from __future__ import annotations

import importlib.util
import sys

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


def test_block_b3_xheuristics_gap_recomputation() -> None:
    main = _load_main("01d/x-heuristics-review/main.py", "xheuristics_main")
    assert main.gap(110.0, 100.0, "min") == pytest.approx(10.0) and main.gap(90.0, 100.0, "max") == pytest.approx(10.0)
    gains = [main.gain(c, b, s) for _, s, _, b, c in main.TABLE1]
    assert np.mean(gains) == pytest.approx(6.86, abs=0.01)  # simheuristic gain over the simulated deterministic plan


def test_block_b3_bra_literature_filter_and_classifier() -> None:
    main = _load_main("03a/bra-literature/main.py", "bra_literature_main")
    assert main.EXACT.search("A Biased-Randomized Algorithm for the TOP") and main.EXACT.search("biased randomisation of heuristics")
    assert not main.EXACT.search("biased random-key genetic algorithms")
    assert main.classify("an industrial vehicle routing problem") == "Vehicle routing"  # 'trial' must not match 'industrial'
    assert main.abstract_text({"b": [1], "a": [0]}) == "a b"


def test_block_b3_learnheuristics_runner_matches_paper_table() -> None:
    main = _load_main("09/learnheuristics/main.py", "learnheuristics_main")
    assert len(main.PAPER) == 12 and set(main.APPROACHES) == {"MH", "SH", "SLH"}
    assert np.mean([v[2] for v in main.PAPER.values()]) == pytest.approx(325.08, abs=0.01)


def test_block_b3_deh_runner_protocol() -> None:
    main = _load_main("10/deh/main.py", "deh_main")
    assert main.CHECKPOINTS == (1_000, 5_000) and main.SETS == ("j30", "j60", "j120")
    assert main.PAPER_BEST["j120"][5000] == 32.55 and len(main.VARIANTS) == 3


def test_block_b3_agile_runner_table() -> None:
    main = _load_main("11/agile-optimization/main.py", "agile_main")
    assert len(main.PAPER) == 28
    assert np.mean([r[5] for r in main.PAPER]) == pytest.approx(1090.25, abs=0.01)  # IntMeta average of Table 1
    assert len(main.PAPER_THREE) == 28
    assert np.mean([r[-3] for r in main.PAPER_THREE]) == pytest.approx(1741.9, abs=0.05)  # IntMeta average of Table 2
