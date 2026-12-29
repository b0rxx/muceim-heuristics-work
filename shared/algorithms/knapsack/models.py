"""Immutable 0-1 knapsack domain models and feasibility validation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

OPTIMUM_TOL = 1e-3  # Pisinger optimum files round real-valued optima to 4 decimals.


@dataclass(frozen=True)
class KnapsackItem:
    """One item with a profit (value) and a weight."""

    value: float
    weight: float


@dataclass(frozen=True)
class KnapsackInstance:
    """0-1 knapsack instance: maximize total value subject to total weight <= capacity."""

    name: str
    capacity: float
    items: tuple[KnapsackItem, ...]
    optimum: float | None = None

    @property
    def n_items(self) -> int:
        return len(self.items)

    @property
    def dimension(self) -> int:
        return self.n_items

    @property
    def values(self) -> np.ndarray:
        return np.array([it.value for it in self.items], dtype=float)

    @property
    def weights(self) -> np.ndarray:
        return np.array([it.weight for it in self.items], dtype=float)

    def gap_pct(self, value: float) -> float | None:
        """Percentage gap of a value to the known optimum (0 when it matches, None if unknown)."""
        if self.optimum is None or self.optimum == 0:
            return None
        return 100.0 * max(self.optimum - value, 0.0) / self.optimum

    def reaches_optimum(self, value: float) -> bool:
        """True when value equals the known optimum (up to the file rounding tolerance)."""
        return self.optimum is not None and value >= self.optimum - OPTIMUM_TOL


@dataclass(frozen=True)
class KnapsackSolution:
    """Binary selection vector with its total value and weight."""

    selection: tuple[int, ...]
    value: float
    weight: float

    @classmethod
    def from_selection(cls, instance: KnapsackInstance, selection: np.ndarray | tuple[int, ...]) -> KnapsackSolution:
        bits = np.asarray(selection, dtype=int)
        return cls(
            selection=tuple(int(b) for b in bits),
            value=float(instance.values @ bits),
            weight=float(instance.weights @ bits),
        )

    @property
    def selected_indices(self) -> tuple[int, ...]:
        return tuple(i for i, b in enumerate(self.selection) if b)

    def validate(self, instance: KnapsackInstance, tol: float = 1e-9) -> None:
        """Raise ValueError unless the selection is binary, consistent, and within capacity."""
        if len(self.selection) != instance.n_items:
            raise ValueError(f"Expected {instance.n_items} bits, got {len(self.selection)}")
        if any(b not in (0, 1) for b in self.selection):
            raise ValueError("Selection must be a 0/1 vector")
        bits = np.array(self.selection)
        if abs(float(instance.values @ bits) - self.value) > 1e-6 or abs(float(instance.weights @ bits) - self.weight) > 1e-6:
            raise ValueError("Stored value/weight inconsistent with the selection")
        if self.weight > instance.capacity + tol:
            raise ValueError(f"Weight {self.weight} exceeds capacity {instance.capacity}")
