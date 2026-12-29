"""Context-aware stochastic travel times for the TOP (Tobar-Fernandez et al., 2026).

Seven covariables (time of day, day of week, weather, accidents, special events, season, roadworks) multiply the
deterministic travel time: mean = t * prod(1 + increase / 100). Travel times are log-normal with that mean and a
squared coefficient of variation of 0.1. A historical data set is sampled with the real-world frequencies of
Table 1 of the paper, and a gradient-boosting regressor learns the context multiplier from it.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

# Table 1 of the paper: value -> (percentage increase of the mean travel time, probability in %).
COVARIABLES: dict[str, dict[str, tuple[float, float]]] = {
    "time_of_day": {"peak": (30.0, 30.0), "valley": (10.0, 40.0), "night": (0.0, 30.0)},
    "day_of_week": {"workday": (10.0, 70.0), "weekend": (0.0, 30.0)},
    "weather": {"dry": (0.0, 82.0), "rain": (20.0, 16.0), "snow_fog": (30.0, 2.0)},
    "accidents": {"yes": (50.0, 0.3), "no": (0.0, 99.7)},
    "special_events": {"yes": (30.0, 1.0), "no": (0.0, 99.0)},
    "season": {"holiday": (20.0, 3.8), "normal": (0.0, 96.2)},
    "roadworks": {"yes": (40.0, 10.0), "no": (0.0, 90.0)},
}
# Table 2 of the paper: the five operating contexts, from the most favorable (C1) to the most adverse (C5).
CONTEXTS: dict[str, dict[str, str]] = {
    "C1": {"time_of_day": "night", "day_of_week": "weekend", "weather": "dry"},
    "C2": {"time_of_day": "night", "day_of_week": "workday", "weather": "rain"},
    "C3": {"time_of_day": "peak", "day_of_week": "workday", "weather": "dry"},
    "C4": {"time_of_day": "peak", "day_of_week": "workday", "weather": "rain"},
    "C5": {"time_of_day": "peak", "day_of_week": "workday", "weather": "rain", "roadworks": "yes"},
}
DEFAULTS = {"accidents": "no", "special_events": "no", "season": "normal", "roadworks": "no"}
CV2 = 0.1  # squared coefficient of variation of every travel time (global parameter of the paper)


def full_context(partial: dict[str, str]) -> dict[str, str]:
    return DEFAULTS | partial


def multiplier(context: dict[str, str]) -> float:
    """Product of (1 + increase / 100) over the covariables of a complete context."""
    return float(np.prod([1.0 + COVARIABLES[k][v][0] / 100.0 for k, v in full_context(context).items()]))


def encode(context: dict[str, str]) -> np.ndarray:
    """One-hot encoding of a complete context (feature vector of the learning module)."""
    ctx = full_context(context)
    return np.array([1.0 if ctx[k] == v else 0.0 for k, values in COVARIABLES.items() for v in values])


def sample_contexts(n: int, rng: np.random.Generator) -> list[dict[str, str]]:
    """Independent covariable draws with the real-world frequencies of Table 1."""
    out: list[dict[str, str]] = [{} for _ in range(n)]
    for k, values in COVARIABLES.items():
        names = list(values)
        probs = np.array([values[v][1] for v in names]) / 100.0
        for ctx, idx in zip(out, rng.choice(len(names), size=n, p=probs / probs.sum()), strict=True):
            ctx[k] = names[idx]
    return out


def lognormal_params(mean: np.ndarray, cv2: float = CV2) -> tuple[np.ndarray, np.ndarray]:
    sigma2 = np.log1p(cv2)
    return np.log(np.maximum(mean, 1e-12)) - sigma2 / 2.0, np.full_like(mean, np.sqrt(sigma2), dtype=float)


@dataclass
class ContextLearner:
    """Learning module: predicts the travel-time multiplier of a context from historical (context, ratio) records."""

    n_history: int = 10_000  # historical travel-time matrices, as in the paper
    arcs_per_matrix: int = 20  # observed arcs per historical matrix (a full matrix is not needed for the ratio)
    seed: int = 0

    def __post_init__(self) -> None:
        rng = np.random.default_rng(self.seed)
        contexts = sample_contexts(self.n_history, rng)
        x = np.repeat(np.vstack([encode(c) for c in contexts]), self.arcs_per_matrix, axis=0)
        mult = np.repeat([multiplier(c) for c in contexts], self.arcs_per_matrix)
        mu, sigma = lognormal_params(mult)
        y = np.exp(mu + sigma * rng.standard_normal(mult.size))  # observed time / base time
        self.model = HistGradientBoostingRegressor(max_depth=7, learning_rate=0.168, max_iter=264, l2_regularization=0.9441,
                                                   random_state=self.seed).fit(x, y)
        self.historical_mean = float(y.mean())

    def predict(self, context: dict[str, str]) -> float:
        return float(self.model.predict(encode(context)[None, :])[0])
