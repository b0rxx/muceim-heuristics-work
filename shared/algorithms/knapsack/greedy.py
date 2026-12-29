"""Greedy knapsack heuristics with injectable item-ordering strategies."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

from shared.algorithms.knapsack.models import KnapsackInstance, KnapsackSolution
from shared.core.results import SolveResult


class ItemOrdering(Protocol):
    """Strategy that ranks item indices from most to least promising."""

    @property
    def name(self) -> str: ...

    def order(self, instance: KnapsackInstance) -> np.ndarray: ...


@dataclass(frozen=True)
class RatioOrdering:
    """Non-increasing value/weight efficiency (Dantzig ordering); zero-weight items come first."""

    @property
    def name(self) -> str:
        return "ratio"

    def order(self, instance: KnapsackInstance) -> np.ndarray:
        ratio = instance.values / np.maximum(instance.weights, 1e-12)
        return np.argsort(-ratio, kind="stable")


@dataclass(frozen=True)
class ValueOrdering:
    """Non-increasing item value."""

    @property
    def name(self) -> str:
        return "value"

    def order(self, instance: KnapsackInstance) -> np.ndarray:
        return np.argsort(-instance.values, kind="stable")


@dataclass(frozen=True)
class LightestOrdering:
    """Non-decreasing item weight."""

    @property
    def name(self) -> str:
        return "lightest"

    def order(self, instance: KnapsackInstance) -> np.ndarray:
        return np.argsort(instance.weights, kind="stable")


@dataclass(frozen=True)
class GreedySolver:
    """Scan items in the injected order and pack every item that still fits."""

    ordering: ItemOrdering = field(default_factory=RatioOrdering)

    @property
    def name(self) -> str:
        return f"greedy-{self.ordering.name}"

    def solve(self, instance: KnapsackInstance, rng: np.random.Generator | None = None) -> SolveResult[KnapsackSolution]:
        start = time.perf_counter()
        bits = np.zeros(instance.n_items, dtype=int)
        remaining = instance.capacity
        for i in self.ordering.order(instance):
            if instance.items[i].weight <= remaining:
                bits[i] = 1
                remaining -= instance.items[i].weight
        solution = KnapsackSolution.from_selection(instance, bits)
        solution.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=solution,
            objective=solution.value,
            elapsed_ms=(time.perf_counter() - start) * 1000.0,
        )


@dataclass(frozen=True)
class BestOfGreedyAndSingleItemSolver:
    """Best of the ratio greedy and the most valuable single item that fits.

    Guarantees at least half of the optimum: the greedy prefix plus the critical item is an upper
    bound (LP relaxation) on the optimum, so one of the two candidates is worth >= OPT / 2.
    """

    base: GreedySolver = field(default_factory=GreedySolver)

    @property
    def name(self) -> str:
        return f"{self.base.name}+best-item"

    def solve(self, instance: KnapsackInstance, rng: np.random.Generator | None = None) -> SolveResult[KnapsackSolution]:
        start = time.perf_counter()
        greedy = self.base.solve(instance, rng).solution
        fitting = [i for i, it in enumerate(instance.items) if it.weight <= instance.capacity]
        solution = greedy
        if fitting:
            best = max(fitting, key=lambda i: instance.items[i].value)
            single = np.zeros(instance.n_items, dtype=int)
            single[best] = 1
            candidate = KnapsackSolution.from_selection(instance, single)
            if candidate.value > greedy.value:
                solution = candidate
        solution.validate(instance)
        return SolveResult(
            algorithm=self.name,
            instance_name=instance.name,
            solution=solution,
            objective=solution.value,
            elapsed_ms=(time.perf_counter() - start) * 1000.0,
            metadata={"single_item_won": solution is not greedy},
        )
