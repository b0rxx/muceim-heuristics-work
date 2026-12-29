"""Biased-randomization sampling strategies (Open/Closed & Liskov-substitutable)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DeterministicSampler:
    """Always selects the top-ranked candidate (index 0)."""

    @property
    def name(self) -> str:
        return "deterministic"

    def sample_index(self, n: int, rng: np.random.Generator) -> int:
        if n <= 0:
            raise ValueError("Candidate list length n must be positive.")
        return 0


@dataclass(frozen=True)
class GeometricSampler:
    """Analytical O(1) skewed geometric sampler with parameter beta in (0, 1].

    Higher beta concentrates probability mass more strongly on index 0
    (beta = 1.0 reduces to deterministic selection).
    """

    beta: float = 0.3

    def __post_init__(self) -> None:
        if not (0.0 < self.beta <= 1.0):
            raise ValueError(f"beta must be in (0, 1], got {self.beta}")

    @property
    def name(self) -> str:
        return f"geometric(beta={self.beta:.2f})"

    def sample_index(self, n: int, rng: np.random.Generator) -> int:
        if n <= 0:
            raise ValueError("Candidate list length n must be positive.")
        if n == 1 or self.beta >= 1.0:
            return 0
        u = float(rng.random())
        # Guard against log(0)
        u = max(u, 1e-15)
        idx = int(math.log(u) / math.log(1.0 - self.beta))
        return idx % n


@dataclass(frozen=True)
class ExplicitGeometricSampler:
    """O(n) explicit weight-vector geometric sampler (for slide benchmark comparison).

    Uses weights p_i proportional to (1 - beta)^i, matching the slide formulation
    where alpha = 1 - beta.
    """

    beta: float = 0.3

    def __post_init__(self) -> None:
        if not (0.0 < self.beta <= 1.0):
            raise ValueError(f"beta must be in (0, 1], got {self.beta}")

    @property
    def name(self) -> str:
        return f"explicit-geometric(beta={self.beta:.2f})"

    def sample_index(self, n: int, rng: np.random.Generator) -> int:
        if n <= 0:
            raise ValueError("Candidate list length n must be positive.")
        if n == 1 or self.beta >= 1.0:
            return 0
        alpha = 1.0 - self.beta
        weights = np.array([(1.0 - alpha) * (alpha**i) for i in range(n)], dtype=float)
        probs = weights / weights.sum()
        return int(rng.choice(n, p=probs))


@dataclass(frozen=True)
class UniformSampler:
    """Pure uniform random selection over all n candidates (unbiased baseline)."""

    @property
    def name(self) -> str:
        return "uniform"

    def sample_index(self, n: int, rng: np.random.Generator) -> int:
        if n <= 0:
            raise ValueError("Candidate list length n must be positive.")
        return int(rng.integers(0, n))


@dataclass(frozen=True)
class TriangularSampler:
    """Parameter-free decreasing triangular sampler (Juan et al., 2014, RandNEH).

    Index x = floor(n (1 - sqrt(u))) has density proportional to (n - x): the top candidate is the
    most likely and the probability decreases linearly to the last one.
    """

    @property
    def name(self) -> str:
        return "triangular"

    def sample_index(self, n: int, rng: np.random.Generator) -> int:
        if n <= 0:
            raise ValueError("Candidate list length n must be positive.")
        if n == 1:
            return 0
        idx = int(n * (1.0 - math.sqrt(float(rng.random()))))
        return min(idx, n - 1)
