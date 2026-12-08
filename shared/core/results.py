"""Immutable result and benchmark value objects."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Generic, TypeVar

TSolution = TypeVar("TSolution")


@dataclass(frozen=True)
class SolveResult(Generic[TSolution]):
    """Outcome of a single solver execution."""

    algorithm: str
    instance_name: str
    solution: TSolution
    objective: float
    elapsed_ms: float
    history: tuple[tuple[int, float], ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)

    def gap_pct(self, bks: float | None, maximize: bool = False) -> float | None:
        """Compute percentage gap relative to a best-known solution (BKS)."""
        if bks is None or bks == 0:
            return None
        if maximize:
            return 100.0 * (bks - self.objective) / abs(bks)
        return 100.0 * (self.objective - bks) / abs(bks)


@dataclass(frozen=True)
class BenchmarkRow:
    """Flat, serializable benchmark summary row."""

    instance: str
    algorithm: str
    objective: float
    bks: float | None
    gap_pct: float | None
    elapsed_ms: float
    seed: int | None = None
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "instance": self.instance,
            "algorithm": self.algorithm,
            "objective": round(self.objective, 4),
            "bks": round(self.bks, 4) if self.bks is not None else "",
            "gap_pct": round(self.gap_pct, 3) if self.gap_pct is not None else "",
            "elapsed_ms": round(self.elapsed_ms, 3),
            "seed": "" if self.seed is None else self.seed,
            "notes": self.notes,
        }
