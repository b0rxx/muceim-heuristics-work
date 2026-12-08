"""Core domain protocols following ISP and DIP principles."""

from __future__ import annotations

from typing import Protocol, TypeVar

import numpy as np

from shared.core.results import SolveResult

TInstance = TypeVar("TInstance", contravariant=True)
TSolution = TypeVar("TSolution")


class ProblemInstance(Protocol):
    """Minimal contract satisfied by every optimization benchmark instance."""

    @property
    def name(self) -> str: ...

    @property
    def dimension(self) -> int: ...


class BiasedSampler(Protocol):
    """Strategy for selecting an index from a ranked candidate list of length n."""

    @property
    def name(self) -> str: ...

    def sample_index(self, n: int, rng: np.random.Generator) -> int: ...


class LocalSearchOperator(Protocol[TInstance, TSolution]):
    """Strategy that improves a feasible solution within a neighborhood."""

    @property
    def name(self) -> str: ...

    def improve(
        self,
        instance: TInstance,
        solution: TSolution,
        rng: np.random.Generator | None = None,
    ) -> TSolution: ...


class PerturbationOperator(Protocol[TInstance, TSolution]):
    """Strategy that escapes a local optimum by perturbing a solution."""

    @property
    def name(self) -> str: ...

    def perturb(
        self,
        instance: TInstance,
        solution: TSolution,
        rng: np.random.Generator,
    ) -> TSolution: ...


class Solver(Protocol[TInstance, TSolution]):
    """Common contract for every constructive heuristic or metaheuristic solver."""

    @property
    def name(self) -> str: ...

    def solve(
        self,
        instance: TInstance,
        rng: np.random.Generator | None = None,
    ) -> SolveResult[TSolution]: ...
