"""Experiment runner for Activity 24 (12/ga-knapsack): Knapsack_GA.py reproduction, operator toggles and GA vs. baselines."""

from __future__ import annotations

import contextlib
import io
import sys
import time
from dataclasses import replace
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR / "src") not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR / "src"))

import matplotlib.pyplot as plt
import numpy as np
from knapsack_ga import (
    KnapsackGAConfig,
    OnePointCrossover,
    RouletteSelection,
    TournamentSelection,
    TwoPointCrossover,
    load_items,
    run_knapsack_ga,
)
from knapsack_ga_solver import KnapsackGASolver

from shared.algorithms.knapsack.exact import DynamicProgrammingSolver
from shared.algorithms.knapsack.greedy import GreedySolver, RatioOrdering, ValueOrdering
from shared.algorithms.knapsack.models import KnapsackInstance, KnapsackItem
from shared.algorithms.knapsack.parser import load_standard_knapsack_suite
from shared.algorithms.knapsack.plotting import plot_gap_bars
from shared.algorithms.knapsack.random_search import DropWorstRatioRepair, RandomSearchSolver
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

SEEDS = tuple(range(30))  # same seeds as Activity 4 (02a)
RS_BUDGET = 10_000  # equals the GA budget: 50 individuals x 200 generations
SLIDE_CONFIG = KnapsackGAConfig()
REPRODUCTION_SEED = 0
TOGGLES = {  # (is_roulette, is_one_point) -> label
    (False, False): "tournament + two-point (slides)",
    (False, True): "tournament + one-point",
    (True, False): "roulette + two-point",
    (True, True): "roulette + one-point",
}
TOGGLE_OPERATORS = {
    (False, False): (TournamentSelection(SLIDE_CONFIG.tournament_size), TwoPointCrossover()),
    (False, True): (TournamentSelection(SLIDE_CONFIG.tournament_size), OnePointCrossover()),
    (True, False): (RouletteSelection(), TwoPointCrossover()),
    (True, True): (RouletteSelection(), OnePointCrossover()),
}


def tourist_instance(items: list[dict[str, int]], optimum: float | None = None) -> KnapsackInstance:
    """Tourist backpack as a shared KnapsackInstance (capacity 400 dag)."""
    return KnapsackInstance("tourist", float(SLIDE_CONFIG.max_capacity), tuple(KnapsackItem(float(i["value"]), float(i["weight"])) for i in items), optimum)


def summarize(inst: KnapsackInstance, label: str, values: list[float], times: list[float]) -> dict[str, object]:
    """One CSV row of aggregated results of an algorithm on an instance."""
    best, mean = max(values), float(np.mean(values))
    return {
        "instance": inst.name.split("_")[0], "n": inst.n_items, "optimum": f"{inst.optimum:g}", "algorithm": label,
        "best": round(best, 4), "mean": round(mean, 4), "gap_pct": round(inst.gap_pct(best), 4),
        "mean_gap_pct": round(inst.gap_pct(mean), 4),
        "hit_rate": round(sum(inst.reaches_optimum(v) for v in values) / len(values), 4), "time_ms": round(float(np.mean(times)), 4),
    }


def plot_reproduction(result, optimum: float, path: Path) -> Path:
    """Fig. A: average and best value per generation of the slide run (cf. slide 43)."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(4.6, 3.3))
    gens = np.arange(1, len(result.best_values) + 1)
    ax.plot(gens, result.average_values, color=PALETTE[0], linewidth=1.0, label="Average value")
    ax.plot(gens, result.best_values, color=PALETTE[1], linewidth=1.8, label="Best value")
    ax.axhline(optimum, color="#222222", linestyle=":", linewidth=1.2, label=f"DP optimum ({optimum:g})")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Value")
    ax.set_title("Evolution of average and best values")
    ax.set_ylim(bottom=0)
    ax.legend(loc="lower right", fontsize=8)
    return save_figure(fig, path)


def plot_toggle_convergence(curves: dict[str, np.ndarray], optimum: float, path: Path) -> Path:
    """Fig. B: mean best-so-far value over 30 seeds for the four selection/crossover combinations."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(4.6, 3.3))
    for k, (label, stack) in enumerate(curves.items()):
        gens = np.arange(1, stack.shape[1] + 1)
        ax.plot(gens, stack.mean(axis=0), color=PALETTE[k], linewidth=1.6, label=label)
        ax.fill_between(gens, stack.min(axis=0), stack.max(axis=0), color=PALETTE[k], alpha=0.10)
    ax.axhline(optimum, color="#222222", linestyle=":", linewidth=1.2)
    ax.set_xlabel("Generation")
    ax.set_ylabel("Best-so-far value (mean, min-max band)")
    ax.set_ylim(900, optimum + 10)
    ax.set_title("Operator toggles on the tourist instance")
    ax.legend(loc="lower right", fontsize=7)
    return save_figure(fig, path)


def render_console(text: str, path: Path, title: str) -> Path:
    """Render captured stdout as a monospace 'terminal screenshot'."""
    lines = text.expandtabs(8).rstrip("\n").splitlines()
    fig_height = max(2.0, 0.165 * len(lines) + 0.5)
    fig = plt.figure(figsize=(8.6, fig_height), facecolor="#1e1e1e")
    fig.text(0.01, 0.99, title, color="#9cdcfe", family="monospace", fontsize=7.5, va="top")
    fig.text(0.01, 0.955, "\n".join(lines), color="#d4d4d4", family="monospace", fontsize=7.2, va="top", linespacing=1.25)
    return save_figure(fig, path)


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

    with contextlib.redirect_stdout(Tee()):  # type: ignore[type-var]
        items = load_items(EXERCISE_DIR / "data" / "tourist.txt")
        tourist = tourist_instance(items)
        dp = DynamicProgrammingSolver().solve(tourist)
        tourist = tourist_instance(items, optimum=dp.objective)
        opt = dp.objective
        print(f"Exact DP on the tourist instance ({len(items)} items, capacity {SLIDE_CONFIG.max_capacity}): "
              f"optimum {opt:g} at weight {dp.solution.weight:g}, {dp.elapsed_ms:.2f} ms")

        # 1. Reproduction of the slide run (seed 0)
        with section("repro"):
            print(f"\n== Knapsack_GA.py (tourist, seed {REPRODUCTION_SEED}) ==")
            repro = run_knapsack_ga(items, SLIDE_CONFIG, REPRODUCTION_SEED, verbose=True)
        plot_reproduction(repro, opt, figures_dir / "reproduction_convergence.png")

        # 2. 30 seeds on the tourist instance for every operator combination (faithful GA)
        toggle_rows: list[dict[str, object]] = []
        curves: dict[str, np.ndarray] = {}
        seed_rows: list[dict[str, object]] = []
        with section("toggles"):
            print(f"\n== Tourist instance: {len(SEEDS)} seeds per operator combination (pop {SLIDE_CONFIG.population_size}, "
                  f"{SLIDE_CONFIG.num_generations} generations, mutation {SLIDE_CONFIG.mutation_rate}) ==")
            print(f"{'Operators':<34} {'Best':>6} {'Mean':>8} {'Hit':>5} {'GensToOpt':>10} {'ms/run':>8}")
            for (is_roulette, is_one_point), label in TOGGLES.items():
                cfg = replace(SLIDE_CONFIG, is_roulette=is_roulette, is_one_point=is_one_point)
                runs, times = [], []
                for seed in SEEDS:
                    t0 = time.perf_counter()
                    runs.append(run_knapsack_ga(items, cfg, seed))
                    times.append((time.perf_counter() - t0) * 1000.0)
                values = [float(r.best_value) for r in runs]
                gens = [g for r in runs if (g := r.first_generation_reaching(opt)) is not None]
                row = summarize(tourist, label, values, times)
                row["mean_gens_to_opt"] = "" if not gens else round(float(np.mean(gens)), 2)
                toggle_rows.append(row)
                curves[label] = np.vstack([r.best_values for r in runs]).astype(float)
                if (is_roulette, is_one_point) == (False, False):
                    seed_rows = [
                        {"seed": s, "best_value": r.best_value, "best_weight": r.best_weight,
                         "generation_of_best": r.first_generation_reaching(r.best_value), "hits_optimum": int(r.best_value >= opt)}
                        for s, r in zip(SEEDS, runs, strict=True)
                    ]
                g_txt = "n/a" if not gens else f"{np.mean(gens):.1f}"
                print(f"{label:<34} {row['best']:>6.0f} {row['mean']:>8.2f} {row['hit_rate']:>5.2f} {g_txt:>10} {row['time_ms']:>8.1f}")
        save_rows_csv(results_dir / "tourist_seeds.csv", seed_rows)
        plot_toggle_convergence(curves, opt, figures_dir / "toggle_convergence.png")

        # 3. Operator toggles and baselines on the Pisinger suite (same seeds / budget as Activity 4)
        suite = load_standard_knapsack_suite()
        baselines = (GreedySolver(RatioOrdering()), GreedySolver(ValueOrdering()))
        random_solvers = (RandomSearchSolver(RS_BUDGET), RandomSearchSolver(RS_BUDGET, DropWorstRatioRepair()))
        rs_labels = {random_solvers[0].name: f"random-search-{RS_BUDGET}", random_solvers[1].name: f"random-search-{RS_BUDGET}-worst-ratio"}
        ga_solvers = {label: KnapsackGASolver.from_config(SLIDE_CONFIG, *TOGGLE_OPERATORS[key]) for key, label in TOGGLES.items()}
        rows: list[dict[str, object]] = []
        pisinger_toggle_rows: list[dict[str, object]] = []
        with section("suite"):
            print("\n== Pisinger f1-f10: GA vs. greedy and random search (30 seeds, 10,000 evaluations) ==")
            for inst in suite:
                exact = DynamicProgrammingSolver().solve(inst)
                assert inst.reaches_optimum(exact.objective) and exact.objective <= inst.optimum + 1e-3, inst.name
                for solver in baselines:
                    runs = [solver.solve(inst) for _ in range(5)]
                    rows.append(summarize(inst, solver.name, [runs[0].objective], [r.elapsed_ms for r in runs]))
                for solver in random_solvers:
                    runs = [solver.solve(inst, np.random.default_rng(s)) for s in SEEDS]
                    rows.append(summarize(inst, rs_labels[solver.name], [r.objective for r in runs], [r.elapsed_ms for r in runs]))
                for label, solver in ga_solvers.items():
                    runs = [solver.solve(inst, np.random.default_rng(s)) for s in SEEDS]
                    row = summarize(inst, f"ga: {label}", [r.objective for r in runs], [r.elapsed_ms for r in runs])
                    gens = [r.metadata["generation_of_best"] for r in runs if inst.reaches_optimum(r.objective)]
                    row["mean_gens_to_opt"] = "" if not gens else round(float(np.mean(gens)), 2)
                    pisinger_toggle_rows.append(row)
                    if label == TOGGLES[(False, False)]:
                        rows.append({k: v for k, v in row.items() if k != "mean_gens_to_opt"} | {"algorithm": "ga"})
            print(f"{'Inst':<5} {'n':>3} {'Optimum':>8} {'Algorithm':<34} {'Best':>8} {'Mean':>9} {'Gap%':>7} {'MeanGap%':>8} {'Hit':>5} {'ms':>8}")
            for r in rows:
                print(f"{r['instance']:<5} {r['n']:>3} {r['optimum']:>8} {r['algorithm']:<34} {r['best']:>8.2f} {r['mean']:>9.2f} "
                      f"{r['gap_pct']:>7.3f} {r['mean_gap_pct']:>8.3f} {r['hit_rate']:>5.2f} {r['time_ms']:>8.2f}")
        save_rows_csv(results_dir / "ga_vs_baselines.csv", rows)
        save_rows_csv(results_dir / "operator_toggles.csv", [dict(r, instance="tourist") for r in toggle_rows] + pisinger_toggle_rows)
        names = [i.name.split("_")[0] for i in suite]
        algos = ("greedy-ratio", f"random-search-{RS_BUDGET}", "ga")
        plot_gap_bars(
            names,
            {a: [float(r["mean_gap_pct"]) for r in rows if r["algorithm"] == a] for a in algos},
            figures_dir / "gap_per_instance.png",
            title="Mean gap to optimum (30 seeds)",
        )
        print("\nAverages over f1-f10 (mean gap %, hit rate):")
        for a in dict.fromkeys(str(r["algorithm"]) for r in rows):
            sel = [r for r in rows if r["algorithm"] == a]
            print(f"  {a:<34} {np.mean([float(r['mean_gap_pct']) for r in sel]):7.3f}  {np.mean([float(r['hit_rate']) for r in sel]):5.2f}")
        print("\nAverages over f1-f10 for the GA operator combinations (mean gap %, hit rate):")
        for label in TOGGLES.values():
            sel = [r for r in pisinger_toggle_rows if r["algorithm"] == f"ga: {label}"]
            print(f"  {label:<34} {np.mean([float(r['mean_gap_pct']) for r in sel]):7.3f}  {np.mean([float(r['hit_rate']) for r in sel]):5.2f}")

    (results_dir / "console_run.txt").write_text(console.getvalue(), encoding="utf-8")
    # "Screenshot": the end of the reproduction run (as in slide 43) and the 30-seed summary, from the real captured stdout.
    repro_tail = "\n".join(captured["repro"].strip("\n").splitlines()[-9:])
    shot = console.getvalue().splitlines()[0] + "\n...\n" + repro_tail + "\n" + captured["toggles"].strip("\n")
    render_console(shot, figures_dir / "console_knapsack.png", "Console output: knapsack GA")


if __name__ == "__main__":
    main()
