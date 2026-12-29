"""Pisinger low-dimensional knapsack instance and optimum-file parsers."""

from __future__ import annotations

import re
from pathlib import Path

from shared.algorithms.knapsack.models import KnapsackInstance, KnapsackItem
from shared.core.io import KNAPSACK_DATA_DIR

_NAME_RE = re.compile(r"^f(\d+)_")


def load_pisinger_instance(path: Path, optimum_path: Path | None = None) -> KnapsackInstance:
    """Parse 'n capacity' followed by n lines 'value weight'; optionally read the optimum value."""
    tokens = path.read_text(encoding="utf-8").split()
    n, capacity = int(tokens[0]), float(tokens[1])
    body = [float(t) for t in tokens[2:]]
    if len(body) != 2 * n:
        raise ValueError(f"{path.name}: expected {2 * n} numbers after the header, got {len(body)}")
    items = tuple(KnapsackItem(value=body[2 * i], weight=body[2 * i + 1]) for i in range(n))
    optimum = float(optimum_path.read_text(encoding="utf-8").split()[0]) if optimum_path is not None else None
    return KnapsackInstance(name=path.name, capacity=capacity, items=items, optimum=optimum)


def _instance_rank(path: Path) -> int:
    match = _NAME_RE.match(path.name)
    return int(match.group(1)) if match else 10**9


def load_standard_knapsack_suite(
    names: list[str] | None = None,
    data_dir: Path = KNAPSACK_DATA_DIR,
) -> list[KnapsackInstance]:
    """Load Pisinger low-dimensional instances (default f1..f10, numeric order) with their optima.

    Names may be full file names or short prefixes such as 'f8'.
    """
    inst_dir, opt_dir = data_dir / "low-dimensional", data_dir / "low-dimensional-optimum"
    files = sorted((p for p in inst_dir.iterdir() if _NAME_RE.match(p.name)), key=_instance_rank) if inst_dir.is_dir() else []
    if names is not None:
        selected = []
        for name in names:
            match = [p for p in files if p.name == name or p.name.startswith(f"{name}_")]
            if not match:
                raise FileNotFoundError(f"Missing knapsack instance '{name}' in {inst_dir}")
            selected.append(match[0])
        files = selected
    if not files:
        raise FileNotFoundError(f"No Pisinger instances found in {inst_dir}")
    return [load_pisinger_instance(p, opt_dir / p.name if (opt_dir / p.name).exists() else None) for p in files]
