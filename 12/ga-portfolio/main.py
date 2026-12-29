"""Experiment runner for Activity 25 (12/ga-portfolio): POP_GA_DEAP.py reproduction and GA vs. exact QP on both rpop datasets."""

from __future__ import annotations

import contextlib
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR / "src") not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR / "src"))

import matplotlib.pyplot as plt
import numpy as np
from pop_ga_deap import PopGAConfig, PopRun, run_pop_ga

from shared.algorithms.portfolio.parser import RpopProblem, load_rpop_problem
from shared.algorithms.portfolio.qp import HiGHSBackend, MarkowitzFrontierSolver, OSQPBackend, QPResult
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

DATASETS = ("rpop_data_1", "rpop_data_2")
SEEDS = tuple(range(30))
REPRODUCTION_SEED = 0
WORKERS = min(8, os.cpu_count() or 1)
SLIDE_CONFIG = PopGAConfig(rebind_gene_rate=False)  # the slide code: the re-drawn gene mutation rate never reaches the operator
FIXED_CONFIG = PopGAConfig(rebind_gene_rate=True)  # same parameters, restart re-registers the mutation operator
VARIANTS = {"slide": SLIDE_CONFIG, "fixed": FIXED_CONFIG}
NEAR_OPTIMAL_PCT = 1.0  # a run counts as near-optimal when its risk is within 1 % of the exact optimum


def load_problems() -> dict[str, RpopProblem]:
    """Read both rpop files of the course (copied to data/)."""
    return {name: load_rpop_problem(EXERCISE_DIR / "data" / f"{name}.txt") for name in DATASETS}


def exact_optimum(problem: RpopProblem) -> tuple[QPResult, QPResult]:
    """Exact QP optimum (OSQP, as required) and a HiGHS cross-check of min x'Cx s.t. r'x >= R, sum x = 1, x >= 0."""
    osqp_res = MarkowitzFrontierSolver(OSQPBackend()).solve_target(problem.instance, problem.target_return)
    highs_res = MarkowitzFrontierSolver(HiGHSBackend()).solve_target(problem.instance, problem.target_return)
    return osqp_res, highs_res


def gap_pct(risk: float, optimum: float) -> float:
    """Percentage gap of a risk value over the exact optimum."""
    return 100.0 * (risk - optimum) / optimum


def run_seeds(problem: RpopProblem, config: PopGAConfig) -> list[PopRun]:
    """Run the GA on every seed (in worker processes; each run seeds its own global generators)."""
    with ProcessPoolExecutor(max_workers=WORKERS) as pool:
        return list(pool.map(run_pop_ga, repeat(problem), repeat(config), SEEDS))


def summarize(name: str, variant: str, problem: RpopProblem, qp: QPResult, runs: list[PopRun]) -> dict[str, object]:
    """One CSV row: GA risk statistics over the seeds against the exact optimum."""
    risks = np.array([r.fitness for r in runs])
    gaps = np.array([gap_pct(v, qp.objective) for v in risks])
    best = runs[int(np.argmin(risks))]
    qp_w = qp.portfolio.weights
    return {
        "dataset": name, "ga_variant": variant, "n_runs": len(runs), "n_assets": problem.instance.n_assets,
        "target_return": problem.target_return, "qp_risk": round(qp.objective, 8), "qp_ms": round(qp.elapsed_ms, 3),
        "ga_best_risk": round(float(risks.min()), 8), "ga_mean_risk": round(float(risks.mean()), 8),
        "ga_std_risk": round(float(risks.std()), 8), "ga_worst_risk": round(float(risks.max()), 8),
        "gap_best_pct": round(float(gaps.min()), 4), "gap_mean_pct": round(float(gaps.mean()), 4),
        "gap_worst_pct": round(float(gaps.max()), 4),
        "near_optimal_rate": round(float((gaps <= NEAR_OPTIMAL_PCT).mean()), 4),
        "feasible_rate": round(float(np.mean([r.feasible for r in runs])), 4),
        "mean_sum_weights": round(float(np.mean([sum(r.weights) for r in runs])), 5),
        "best_run_weight_l1": round(float(np.abs(np.array(best.weights) - qp_w).sum()), 5),
        "mean_ms": round(float(np.mean([r.elapsed_ms for r in runs])), 1),
        "mean_evaluations": round(float(np.mean([r.n_evaluations for r in runs])), 1),
    }


def plot_convergence(curves: dict[str, dict[str, np.ndarray]], optima: dict[str, float], path: Path) -> Path:
    """Fig. A: mean feasible best-so-far risk of the 30 seeds (min-max band) for both GA variants; dotted: exact optimum."""
    configure_plot_style()
    fig, axes = plt.subplots(1, len(curves), figsize=(8.6, 3.3))
    for ax, (name, variants) in zip(np.atleast_1d(axes), curves.items(), strict=True):
        for k, (variant, stack) in enumerate(variants.items()):
            gens = np.arange(1, stack.shape[1] + 1)
            ax.plot(gens, np.nanmean(stack, axis=0), color=PALETTE[k], linewidth=1.6, label=f"GA {variant}")
            ax.fill_between(gens, np.nanmin(stack, axis=0), np.nanmax(stack, axis=0), color=PALETTE[k], alpha=0.12)
        ax.axhline(optima[name], color="#222222", linestyle=":", linewidth=1.3, label="Exact QP optimum")
        ax.set_xscale("log")
        ax.set_ylim(optima[name] * 0.99, optima[name] * 1.25)
        ax.set_xlabel("Generation")
        ax.set_ylabel("Best feasible risk so far")
        ax.set_title(name)
        ax.legend(loc="upper right", fontsize=7.5)
    fig.tight_layout()
    return save_figure(fig, path)


def plot_weights(weights: dict[str, dict[str, np.ndarray]], path: Path) -> Path:
    """Fig. B: portfolio weights of the exact QP and of the best GA run (fixed variant) for each dataset."""
    configure_plot_style()
    fig, axes = plt.subplots(1, len(weights), figsize=(8.6, 3.0))
    for ax, (name, series) in zip(np.atleast_1d(axes), weights.items(), strict=True):
        n = len(next(iter(series.values())))
        width = 0.8 / len(series)
        for k, (label, w) in enumerate(series.items()):
            ax.bar(np.arange(n) + k * width, w, width, color=PALETTE[k], label=label)
        ax.set_xticks(np.arange(n) + 0.4 - width / 2, [f"Asset {i + 1}" for i in range(n)])
        ax.set_ylabel("Weight")
        ax.set_title(name)
        ax.legend(fontsize=7.5)
    fig.tight_layout()
    return save_figure(fig, path)


def render_console(text: str, path: Path, title: str) -> Path:
    """Render captured stdout as a monospace 'terminal screenshot'."""
    lines = text.expandtabs(8).rstrip("\n").splitlines()
    fig_height = max(2.0, 0.165 * len(lines) + 0.5)
    fig = plt.figure(figsize=(8.6, fig_height), facecolor="#1e1e1e")
    fig.text(0.01, 0.99, title, color="#9cdcfe", family="monospace", fontsize=7.5, va="top")
    fig.text(0.01, 0.955, "\n".join(lines), color="#d4d4d4", family="monospace", fontsize=7.2, va="top", linespacing=1.25)
    return save_figure(fig, path)


def print_best_solution(run: PopRun, problem: RpopProblem) -> None:
    """Slide lines 126-131: weights, sum of weights, return and risk of the best individual."""
    x = np.array(run.weights)
    print("BestSol Weights:", [f"{w:.3f}" for w in x])
    print("Sum of Weights:", f"{x.sum():.4f}")
    print("BestSol Return:", f"{np.dot(x, problem.instance.mu):.4f}")
    print("BestSol Risk:", f"{run.fitness:.6f}")


def main() -> None:
    results_dir, figures_dir = EXERCISE_DIR / "results", EXERCISE_DIR / "figures"
    console = io.StringIO()
    captured: dict[str, str] = {}

    class Tee:
        """Write to stdout and to a buffer at the same time."""

        def write(self, s: str) -> int:
            console.write(s)
            return sys.__stdout__.write(s)

        def flush(self) -> None:
            sys.__stdout__.flush()

    @contextlib.contextmanager
    def section(name: str):
        """Store everything printed inside the block under 'name'."""
        start = console.tell()
        yield
        captured[name] = console.getvalue()[start:]

    problems = load_problems()
    rows: list[dict[str, object]] = []
    run_rows: list[dict[str, object]] = []
    curves: dict[str, dict[str, np.ndarray]] = {}
    optima: dict[str, float] = {}
    weights: dict[str, dict[str, np.ndarray]] = {}
    with contextlib.redirect_stdout(Tee()):  # type: ignore[type-var]
        for name, problem in problems.items():
            osqp_res, highs_res = exact_optimum(problem)
            qp = osqp_res
            optima[name] = qp.objective
            n = problem.instance.n_assets
            with section(f"qp_{name}"):
                print(f"== {name}: {n} assets, target return {problem.target_return} ==")
                print(f"Exact QP (OSQP):  risk {qp.objective:.8f}  weights {np.round(qp.portfolio.weights, 4).tolist()}  {qp.elapsed_ms:.2f} ms")
                print(f"HiGHS check:      risk {highs_res.objective:.8f}  |diff| {abs(highs_res.objective - qp.objective):.1e}")
                print(f"Reference (file): risk {problem.reference_risk}  weights {problem.reference_weights}")
            with section(f"repro_{name}"):
                print(f"\n-- POP_GA_DEAP.py (slide parameters, seed {REPRODUCTION_SEED}) on {name} --")
                repro = run_pop_ga(problem, SLIDE_CONFIG, REPRODUCTION_SEED)
                print_best_solution(repro, problem)
                print(f"Gap to the exact optimum: {gap_pct(repro.fitness, qp.objective):.3f} %   ({repro.elapsed_ms / 1000:.1f} s, {repro.n_evaluations} evaluations)")
            runs_by_variant: dict[str, list[PopRun]] = {}
            curves[name] = {}
            with section(f"seeds_{name}"):
                print(f"\n-- {name}: {len(SEEDS)} seeds, {SLIDE_CONFIG.n_generations} generations, population {SLIDE_CONFIG.pop_size} --")
                print(f"{'GA variant':<8} {'best risk':>11} {'mean risk':>11} {'worst risk':>11} {'gap best %':>11} {'gap mean %':>11} {'<=1 %':>6} {'ms/run':>8}")
                for variant, config in VARIANTS.items():
                    runs = run_seeds(problem, config)
                    runs_by_variant[variant] = runs
                    row = summarize(name, variant, problem, qp, runs)
                    rows.append(row)
                    curves[name][variant] = np.vstack([r.best_so_far for r in runs])
                    run_rows += [
                        {"dataset": name, "ga_variant": variant, "seed": s, "risk": round(r.fitness, 8),
                         "gap_pct": round(gap_pct(r.fitness, qp.objective), 4), "feasible": int(r.feasible),
                         "sum_weights": round(sum(r.weights), 6), "ms": round(r.elapsed_ms, 1),
                         **{f"w{i + 1}": round(w, 5) for i, w in enumerate(r.weights)}}
                        for s, r in zip(SEEDS, runs, strict=True)
                    ]
                    print(f"{variant:<8} {row['ga_best_risk']:>11.6f} {row['ga_mean_risk']:>11.6f} {row['ga_worst_risk']:>11.6f} "
                          f"{row['gap_best_pct']:>11.3f} {row['gap_mean_pct']:>11.3f} {row['near_optimal_rate']:>6.2f} {row['mean_ms']:>8.0f}")
                best_fixed = min(runs_by_variant["fixed"], key=lambda r: r.fitness)
                print(f"Best of {len(SEEDS)} seeds (fixed GA): weights {np.round(best_fixed.weights, 4).tolist()}  sum {sum(best_fixed.weights):.4f}")
            weights[name] = {"Exact QP": qp.portfolio.weights, "GA best of 30": np.array(best_fixed.weights)}
        print(f"\n(GA times measured with {WORKERS} runs in parallel; the QP time is a single solve.)")
    save_rows_csv(results_dir / "ga_vs_qp.csv", rows)
    save_rows_csv(results_dir / "ga_runs.csv", run_rows)
    plot_convergence(curves, optima, figures_dir / "convergence.png")
    plot_weights(weights, figures_dir / "weights_ga_vs_qp.png")
    (results_dir / "console_run.txt").write_text(console.getvalue(), encoding="utf-8")
    # "Screenshot": the real captured stdout (exact optimum, slide-style output of the reproduction and the 30-seed summary).
    shown = "".join(captured[f"{part}_{name}"] for name in DATASETS for part in ("qp", "repro", "seeds"))
    render_console(shown, figures_dir / "console_pop.png", "Console output: portfolio GA")


if __name__ == "__main__":
    main()
