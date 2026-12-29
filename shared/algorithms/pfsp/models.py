"""Immutable permutation flow-shop (PFSP) domain models and feasibility validation."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from shared.algorithms.pfsp.kernels import makespan


@dataclass(frozen=True)
class PFSPInstance:
    """Fm|prmu|Cmax instance: processing times p[i, j] of job j on machine i (machines x jobs)."""

    name: str
    processing_times: np.ndarray = field(repr=False)
    bks: int | None = None
    lower_bound: int | None = None
    optimal: bool = False

    def __post_init__(self) -> None:
        p = np.ascontiguousarray(self.processing_times, dtype=np.int64)
        if p.ndim != 2 or p.size == 0 or (p < 0).any():
            raise ValueError(f"{self.name}: processing times must be a non-negative (m x n) matrix")
        p.setflags(write=False)
        object.__setattr__(self, "processing_times", p)

    @property
    def n_jobs(self) -> int:
        return int(self.processing_times.shape[1])

    @property
    def n_machines(self) -> int:
        return int(self.processing_times.shape[0])

    @property
    def dimension(self) -> int:
        return self.n_jobs

    @property
    def size_label(self) -> str:
        return f"{self.n_jobs}x{self.n_machines}"

    @property
    def total_times(self) -> np.ndarray:
        """Total processing time of every job over all machines (the NEH priority)."""
        return self.processing_times.sum(axis=0)

    def gap_pct(self, value: float) -> float | None:
        """Percentage gap 100 (value - BKS) / BKS (None if the BKS is unknown)."""
        if self.bks is None or self.bks == 0:
            return None
        return 100.0 * (value - self.bks) / self.bks


@dataclass(frozen=True)
class PFSPSolution:
    """Job permutation (0-based job indices) with its makespan."""

    permutation: tuple[int, ...]
    makespan: int

    @classmethod
    def from_permutation(cls, instance: PFSPInstance, permutation: np.ndarray | tuple[int, ...]) -> PFSPSolution:
        perm = np.asarray(permutation, dtype=np.int64)
        return cls(permutation=tuple(int(j) for j in perm), makespan=int(makespan(instance.processing_times, perm)))

    def validate(self, instance: PFSPInstance) -> None:
        """Raise ValueError unless the permutation contains every job once and the makespan is consistent."""
        if sorted(self.permutation) != list(range(instance.n_jobs)):
            raise ValueError(f"Permutation is not a permutation of the {instance.n_jobs} jobs")
        actual = int(makespan(instance.processing_times, np.asarray(self.permutation, dtype=np.int64)))
        if actual != self.makespan:
            raise ValueError(f"Stored makespan {self.makespan} differs from the evaluated {actual}")
        if instance.lower_bound is not None and self.makespan < instance.lower_bound:
            raise ValueError(f"Makespan {self.makespan} is below the lower bound {instance.lower_bound}")
