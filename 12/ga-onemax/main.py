"""Experiment runner for Activity 23 (12/ga-onemax): One-Max GA reproduction, one-factor fine tuning and tuned vs. baseline."""

from __future__ import annotations

import contextlib
import io
import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR / "src") not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR / "src"))

import matplotlib.pyplot as plt
import numpy as np
from onemax_deap import OneMaxConfig, run_deap_ga
from onemax_ga import SimpleGAConfig, run_simple_ga
from onemax_tuning import SWEEPS, CellSummary, combine_best, refine, summarize_runs, sweep_parameter

from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

STRING_LENGTH = 100  # tuning slides 30-34 use 100-bit strings (max fitness 100)
NUM_GENERATIONS = 100
TUNING_SEEDS = tuple(range(30))
FINAL_SEEDS = tuple(range(100, 130))  # fresh seeds: the tuned values were not selected on them
BASELINE_CONFIG = OneMaxConfig(string_length=STRING_LENGTH, num_generations=NUM_GENERATIONS)
REPRODUCTION_SEED = 0
# Tuned values found by the refinement pass below (main() checks that a fresh tuning run reproduces them).
TUNED_CONFIG = BASELINE_CONFIG.with_(crossover_rate=0.6, mutation_rate=0.3, indpb=0.02, tourn_size=50)


def cell_row(parameter: str, value: object, cell: CellSummary) -> dict[str, object]:
    """Flatten one sweep cell into a CSV row."""
    return {
        "parameter": parameter,
        "value": value,
        "success_rate": round(cell.success_rate, 4),
        "mean_best": round(cell.mean_best, 4),
        "mean_gens_to_opt": "" if cell.mean_gens is None else round(cell.mean_gens, 3),
        "mean_evals_to_opt": "" if cell.mean_evals is None else round(cell.mean_evals, 1),
        "mean_ms": round(cell.mean_ms, 3),
    }


def plot_reproduction(simple, deap_run, path: Path) -> Path:
    """Fig. A: convergence of the slide GA (left) and of the DEAP version (right), 20 bits."""
    configure_plot_style()
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 3.4), sharey=True)
    gens = np.arange(1, len(simple.best_values) + 1)
    axes[0].plot(gens, simple.average_values, color=PALETTE[0], label="Average")
    axes[0].plot(gens, simple.best_values, color=PALETTE[1], label="Best so far")
    axes[0].set_title("One-Max_GA.py (roulette, 1-point)")
    axes[1].plot(deap_run.avg, color=PALETTE[0], label="Average")
    axes[1].plot(deap_run.max, color=PALETTE[1], label="Best")
    axes[1].set_title("DEAP eaSimple (tournament, 2-point)")
    for ax in axes:
        ax.set_xlabel("Generation")
        ax.set_ylim(bottom=0)
    axes[0].set_ylabel("Fitness (20 bits)")
    axes[0].legend(loc="lower right", fontsize=8)
    return save_figure(fig, path)


def plot_sweeps(sweeps: dict[str, list[tuple[object, CellSummary]]], path: Path) -> Path:
    """Fig. B: success rate (bars) and mean best fitness (line) for every value of every swept parameter."""
    configure_plot_style()
    fig, axes = plt.subplots(2, 3, figsize=(10.0, 5.6))
    for ax, (name, cells) in zip(axes.ravel(), sweeps.items(), strict=True):
        x = np.arange(len(cells))
        ax.bar(x, [c.success_rate for _, c in cells], color=PALETTE[0], alpha=0.8)
        ax.set_xticks(x, [str(v) for v, _ in cells], fontsize=8)
        ax.set_ylim(0, 1.05)
        ax.set_title(name)
        ax.set_ylabel("Success rate", color=PALETTE[0])
        ax2 = ax.twinx()
        ax2.plot(x, [c.mean_best for _, c in cells], "-o", color=PALETTE[1], linewidth=1.6, markersize=4)
        ax2.set_ylabel(f"Mean best fitness (of {STRING_LENGTH})", color=PALETTE[1])
        ax2.spines["right"].set_visible(True)
        ax2.grid(False)
    fig.tight_layout()
    return save_figure(fig, path)


def plot_baseline_vs_tuned(curves: dict[str, tuple[np.ndarray, np.ndarray]], path: Path) -> Path:
    """Fig. C: mean max/avg fitness per generation (30 seeds) of baseline and tuned GA, with min-max band of the max."""
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(5.0, 3.6))
    for idx, (label, (max_curves, avg_curves)) in enumerate(curves.items()):
        color = PALETTE[idx]
        gens = np.arange(max_curves.shape[1])
        ax.plot(gens, max_curves.mean(axis=0), color=color, linewidth=2.0, label=f"{label} (max)")
        ax.fill_between(gens, max_curves.min(axis=0), max_curves.max(axis=0), color=color, alpha=0.15)
        ax.plot(gens, avg_curves.mean(axis=0), color=color, linewidth=1.2, linestyle="--", label=f"{label} (avg)")
    ax.axhline(STRING_LENGTH, color="#222222", linestyle=":", linewidth=1.2)
    ax.set_xlabel("Generation")
    ax.set_ylabel(f"Fitness ({STRING_LENGTH} bits)")
    ax.set_xlim(0, NUM_GENERATIONS)
    ax.legend(fontsize=7.5, loc="lower right")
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
    results_dir = EXERCISE_DIR / "results"
    figures_dir = EXERCISE_DIR / "figures"
    console = io.StringIO()
    captured: dict[str, str] = {}

    class Tee:
        """Write to stdout and to a buffer at the same time."""

        def write(self, s: str) -> int:
            console.write(s)
            return sys.__stdout__.write(s)

        def flush(self) -> None:
            sys.__stdout__.flush()

    def section(name: str):
        """Context manager that stores everything printed inside under 'name'."""

        @contextlib.contextmanager
        def ctx():
            start = console.tell()
            yield
            captured[name] = console.getvalue()[start:]

        return ctx()

    with contextlib.redirect_stdout(Tee()):  # type: ignore[type-var]
        # 1. Reproduction of the slides (20 bits): custom GA and DEAP GA
        with section("simple"):
            print("== One-Max_GA.py (slide GA, 20 bits, seed 0) ==")
            simple_cfg = SimpleGAConfig()
            simple = run_simple_ga(simple_cfg, REPRODUCTION_SEED, verbose=True)
            first_opt = simple.best_values.index(simple_cfg.string_length) + 1
            print(f"Best sol: {list(simple.best_sol)}")
            print(f"First optimum at generation {first_opt}; average fitness at generation {simple_cfg.num_generations}: {simple.average_values[-1]:.2f}")
        with section("deap"):
            print("\n== DEAP eaSimple + HallOfFame (slide GA, 20 bits, seed 0) ==")
            deap_cfg = OneMaxConfig()
            deap_run = run_deap_ga(deap_cfg, REPRODUCTION_SEED, verbose=True)
            print(f"Best individual: {list(deap_run.best)}  fitness={deap_run.best_fitness}")
        plot_reproduction(simple, deap_run, figures_dir / "reproduction_convergence.png")

        # 2. One-factor-at-a-time fine tuning on 100-bit strings
        print(f"\n== Fine tuning ({STRING_LENGTH} bits, {len(TUNING_SEEDS)} seeds per value) ==")
        sweeps: dict[str, list[tuple[object, CellSummary]]] = {}
        for name in SWEEPS:
            sweeps[name] = sweep_parameter(BASELINE_CONFIG, name, TUNING_SEEDS)
            save_rows_csv(results_dir / f"tuning_{name}.csv", [cell_row(name, v, c) for v, c in sweeps[name]])
            for v, c in sweeps[name]:
                evals = "  n/a" if c.mean_evals is None else f"{c.mean_evals:7.0f}"
                print(f"{name:<15} {v!s:>10}  success={c.success_rate:4.2f}  best={c.mean_best:6.2f}  evals_to_opt={evals}  ms={c.mean_ms:6.1f}")
        plot_sweeps(sweeps, figures_dir / "tuning_sweeps.png")
        combined = combine_best(BASELINE_CONFIG, sweeps)
        print(f"\nCombined one-factor optima: {combined}")
        print("\n== Refinement pass (coordinate descent from the combined configuration) ==")
        tuned, refinement = refine(combined, TUNING_SEEDS)
        save_rows_csv(
            results_dir / "tuning_refinement.csv",
            [cell_row(name, v, c) for name, cells in refinement.items() for v, c in cells],
        )
        for name, cells in refinement.items():
            for v, c in cells:
                evals = "  n/a" if c.mean_evals is None else f"{c.mean_evals:7.0f}"
                print(f"{name:<15} {v!s:>10}  success={c.success_rate:4.2f}  best={c.mean_best:6.2f}  evals_to_opt={evals}  ms={c.mean_ms:6.1f}")

        # 3. Baseline vs tuned on fresh seeds
        with section("final"):
            print(f"\n== Baseline vs tuned ({STRING_LENGTH} bits, {len(FINAL_SEEDS)} fresh seeds) ==")
            rows: list[dict[str, object]] = []
            curves: dict[str, tuple[np.ndarray, np.ndarray]] = {}
            print(f"{'Config':<10} {'Best':>7} {'Success':>8} {'Gens':>7} {'Evals':>9} {'FinalAvg':>9} {'ms/run':>8}")
            for label, cfg in (("baseline", BASELINE_CONFIG), ("tuned", tuned)):
                runs = [run_deap_ga(cfg, s) for s in FINAL_SEEDS]
                cell = summarize_runs(runs)
                gens = [r.generations_to_optimum for r in runs if r.generations_to_optimum is not None]
                evals = [r.evaluations_to_optimum for r in runs if r.evaluations_to_optimum is not None]
                final_avg = float(np.mean([r.avg[-1] for r in runs]))
                curves[label] = (np.vstack([r.max for r in runs]), np.vstack([r.avg for r in runs]))
                rows.append({
                    "config": label, "pop_size": cfg.pop_size, "crossover_rate": cfg.crossover_rate,
                    "mutation_rate": cfg.mutation_rate, "indpb": cfg.indpb, "tourn_size": cfg.tourn_size,
                    "selection": cfg.selection, "num_generations": cfg.num_generations,
                    "mean_best": round(cell.mean_best, 4), "success_rate": round(cell.success_rate, 4),
                    "mean_gens_to_opt": "" if cell.mean_gens is None else round(cell.mean_gens, 3),
                    "std_gens_to_opt": "" if not gens else round(float(np.std(gens)), 3),
                    "mean_evals_to_opt": "" if cell.mean_evals is None else round(cell.mean_evals, 1),
                    "std_evals_to_opt": "" if not evals else round(float(np.std(evals)), 1),
                    "final_avg": round(final_avg, 4),
                    "mean_ms": round(cell.mean_ms, 3),
                })
                gens_txt = "n/a" if cell.mean_gens is None else f"{cell.mean_gens:.1f}"
                evals_txt = "n/a" if cell.mean_evals is None else f"{cell.mean_evals:.0f}"
                print(f"{label:<10} {cell.mean_best:7.2f} {cell.success_rate:8.2f} {gens_txt:>7} {evals_txt:>9} {final_avg:9.2f} {cell.mean_ms:8.1f}")
            print(f"Tuned parameters: {tuned}")
            print(f"Matches TUNED_CONFIG: {tuned == TUNED_CONFIG}")
        save_rows_csv(results_dir / "baseline_vs_tuned.csv", rows)
        plot_baseline_vs_tuned(curves, figures_dir / "convergence_baseline_vs_tuned.png")

    (results_dir / "console_run.txt").write_text(console.getvalue(), encoding="utf-8")
    # "Screenshot": the first lines of the DEAP logbook (as in slide 29) and the final comparison, from the real captured stdout.
    deap_head = "\n".join(captured["deap"].splitlines()[:17])
    render_console(deap_head + "\n...\n" + captured["final"].strip("\n"), figures_dir / "console_onemax.png", "Console output: One-Max GA")


if __name__ == "__main__":
    main()
