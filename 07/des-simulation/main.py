"""Experiment runner for Activity 19 (07/des-simulation): a documented SimPy DES example and the reproduction of
Juan et al. (2020), a discrete-event heuristic for multi-server flow shops with machine re-entering."""

from __future__ import annotations

import argparse
import csv
import io
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
for path in (PROJECT_ROOT, EXERCISE_DIR / "src"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import matplotlib.pyplot as plt
import numpy as np
from simpy_flowshop import FlowShopModel, simpy_makespan

from shared.algorithms.pfsp.deh import DiscreteEventHeuristic
from shared.algorithms.pfsp.des import DiscreteEventEvaluator, ShopLayout, simulate_makespan
from shared.algorithms.pfsp.kernels import makespan
from shared.algorithms.pfsp.parser import load_taillard_set
from shared.algorithms.simulation.screenshots import render_console
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.randomization import TriangularSampler

# Instances of Table 1 of Juan et al. (2020): ta004-ta010 (20 x 5) and ta011-ta015 (20 x 10).
INSTANCES = tuple((20, 5, k) for k in range(3, 10)) + tuple((20, 10, k) for k in range(5))
SCENARIOS = ((False, False), (True, False), (False, True), (True, True))  # (multi-server, loop)
SCENARIO_KEYS = ("single_no_loop", "multi_no_loop", "single_loop", "multi_loop")
# Published OBS columns [2]-[5] of Table 1 (Python 3.7, Intel Xeon E5-2650 v4).
PAPER = {
    "single_no_loop": (1358, 1305, 1227, 1251, 1226, 1267, 1131, 1676, 1747, 1561, 1461, 1502),
    "multi_no_loop": (1352, 1250, 1209, 1234, 1214, 1254, 1104, 1663, 1730, 1539, 1422, 1493),
    "single_loop": (2428, 2108, 2403, 2381, 2367, 2394, 2103, 2673, 2714, 2374, 2264, 2559),
    "multi_loop": (2186, 2042, 2308, 2381, 2159, 2232, 2103, 2673, 2443, 2301, 2264, 2094),
}
TIME_LIMIT_S = 30.0
SEED = 2020
WORKERS = 8
VALIDATION_PERMUTATIONS = 50
RUNS_CSV = EXERCISE_DIR / "results" / "deh_runs.csv"

# Toy example of the DES (as in Figure 1 of the paper): 4 jobs, M2 has two servers, loop M3 -> M2 -> M3.
TOY_TIMES = np.array([[3, 2, 4, 1], [6, 5, 3, 7], [2, 4, 3, 2]], dtype=np.int64)
TOY_LAYOUT = ShopLayout(servers=(1, 2, 1), route=(0, 1, 2, 1, 2), label="toy: M2 with 2 servers, loop M3->M2->M3")
TOY_PERMUTATION = (0, 1, 2, 3)


def _run_task(task: tuple[int, int, int, int]) -> dict[str, object]:
    n, m, index, scenario = task
    inst = load_taillard_set(n, m, (index,))[0]
    multi, loop = SCENARIOS[scenario]
    layout = ShopLayout.taillard_variant(m, multi, loop)
    solver = DiscreteEventHeuristic(DiscreteEventEvaluator(layout), TriangularSampler(), TIME_LIMIT_S)
    res = solver.solve(inst, np.random.default_rng(SEED + 100 * scenario + index))
    return {"instance": inst.name, "scenario": SCENARIO_KEYS[scenario], "bks": inst.bks, "neh": res.metadata["neh_value"],
            "obs": res.objective, "paper_obs": PAPER[SCENARIO_KEYS[scenario]][INSTANCES.index((n, m, index))],
            "starts": res.metadata["starts"], "time_to_best_s": round(res.metadata["time_to_best_s"], 2),
            "permutation": " ".join(str(j) for j in res.solution)}


def toy_example() -> str:
    """Run the SimPy model on the toy shop and return its event trace as text (the 'screenshot' of the example)."""
    model = FlowShopModel(TOY_TIMES, TOY_LAYOUT)
    cmax = model.run(TOY_PERMUTATION)
    names = ["M1", "M2", "M3"]
    out = io.StringIO()
    with redirect_stdout(out):
        print(f"SimPy flow shop: {TOY_LAYOUT.label}; permutation {list(TOY_PERMUTATION)}")
        print(f"{'time':>5}  {'event':<5}  {'job':>3}  machine/server")
        for r in sorted(model.trace, key=lambda r: (r.time, r.kind != "end")):
            print(f"{r.time:>5g}  {r.kind:<5}  {r.job + 1:>3}  {names[r.machine]}-{r.server + 1}")
        print(f"Makespan = {cmax:g} (event-list simulator: {simulate_makespan(TOY_TIMES, TOY_PERMUTATION, TOY_LAYOUT):g})")
        print("Utilization: " + ", ".join(f"{names[j]} {model.busy_time[j] / (cmax * TOY_LAYOUT.servers[j]):.2f}" for j in range(3)))
    plot_toy_gantt(model, cmax)
    return out.getvalue()


def plot_toy_gantt(model: FlowShopModel, cmax: float) -> None:
    configure_plot_style()
    rows = [(0, 0), (1, 0), (1, 1), (2, 0)]
    labels = ["M1", "M2-1", "M2-2", "M3"]
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    starts = {}
    for r in model.trace:
        key = (r.job, r.machine, r.server)
        if r.kind == "start":
            starts.setdefault(key, []).append(r.time)
        else:
            t0 = starts[key].pop(0)
            y = rows.index((r.machine, r.server))
            ax.barh(y, r.time - t0, left=t0, color=PALETTE[r.job], edgecolor="white")
            ax.text((t0 + r.time) / 2, y, f"J{r.job + 1}", ha="center", va="center", color="white", fontsize=8)
    ax.set_yticks(range(len(rows)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("Time")
    ax.set_title(f"SimPy toy example: re-entry M3 -> M2 -> M3 (Cmax = {cmax:g})")
    save_figure(fig, EXERCISE_DIR / "figures" / "toy_gantt.png")


def validation_rows(rng: np.random.Generator) -> list[dict[str, object]]:
    """SimPy vs event-list simulator on random permutations, and both vs the closed form in the series case."""
    rows = []
    for k, (multi, loop) in enumerate(SCENARIOS):
        diff, closed, mismatches = 0.0, 0.0, 0
        for n, m, index in INSTANCES:
            p = load_taillard_set(n, m, (index,))[0].processing_times
            layout = ShopLayout.taillard_variant(m, multi, loop)
            for _ in range(VALIDATION_PERMUTATIONS):
                perm = rng.permutation(n)
                a, b = simulate_makespan(p, perm, layout), simpy_makespan(p, perm, layout)
                diff = max(diff, abs(a - b))
                mismatches += a != b
                if not multi and not loop:
                    closed = max(closed, abs(a - float(makespan(p, perm.astype(np.int64)))))
        rows.append({"scenario": SCENARIO_KEYS[k], "permutations": VALIDATION_PERMUTATIONS * len(INSTANCES),
                     "mismatches_simpy": mismatches, "max_abs_diff_simpy": diff, "max_abs_diff_closed_form": closed if not multi and not loop else ""})
    return rows


def timing_rows(rng: np.random.Generator, repetitions: int = 7, permutations: int = 100) -> list[dict[str, object]]:
    """Median time per schedule of the event-list engine and the SimPy model (20 jobs, 7 operations, 2 servers, loop)."""
    n, m, index = INSTANCES[0]
    p = load_taillard_set(n, m, (index,))[0].processing_times
    layout = ShopLayout.taillard_variant(m, True, True)
    perms = [rng.permutation(n) for _ in range(permutations)]
    medians = {}
    for name, fn in (("event_list", simulate_makespan), ("simpy", simpy_makespan)):
        times = []
        for _ in range(repetitions):
            start = time.perf_counter()
            for perm in perms:
                fn(p, perm, layout)
            times.append((time.perf_counter() - start) / permutations * 1e3)
        medians[name] = statistics.median(times)
    return [{"engine": k, "ms_per_schedule": round(v, 4), "ratio_vs_event_list": round(v / medians["event_list"], 2),
             "repetitions": repetitions, "permutations": permutations} for k, v in medians.items()]


def summarize() -> list[dict[str, object]]:
    with RUNS_CSV.open(encoding="utf-8") as fh:
        runs = list(csv.DictReader(fh))
    by = {(r["instance"], r["scenario"]): r for r in runs}
    names = sorted({r["instance"] for r in runs})
    table = []
    for inst in names:
        row: dict[str, object] = {"instance": inst, "bks": int(by[(inst, "single_no_loop")]["bks"])}
        for key in SCENARIO_KEYS:
            row[f"{key}_obs"] = float(by[(inst, key)]["obs"])
            row[f"{key}_paper"] = float(by[(inst, key)]["paper_obs"])
        table.append(row)
    avg = {"instance": "Averages", "bks": round(float(np.mean([r["bks"] for r in table])), 2)}
    for key in table[0]:
        if key not in avg:
            avg[key] = round(float(np.mean([float(r[key]) for r in table])), 2)
    save_rows_csv(EXERCISE_DIR / "results" / "table1_reproduction.csv", table + [avg])
    plot_scenarios(table)
    return table + [avg]


def plot_scenarios(table: list[dict[str, object]]) -> None:
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    x = np.arange(len(SCENARIO_KEYS))
    ours = [np.mean([r[f"{k}_obs"] for r in table]) for k in SCENARIO_KEYS]
    paper = [np.mean([r[f"{k}_paper"] for r in table]) for k in SCENARIO_KEYS]
    ax.bar(x - 0.2, paper, 0.4, color=PALETTE[7], label="Juan et al. (2020)")
    ax.bar(x + 0.2, ours, 0.4, color=PALETTE[0], label=f"Ours ({TIME_LIMIT_S:g} s per run)")
    for xi, (a, b) in enumerate(zip(paper, ours, strict=True)):
        ax.text(xi - 0.2, a + 20, f"{a:.0f}", ha="center", fontsize=7)
        ax.text(xi + 0.2, b + 20, f"{b:.0f}", ha="center", fontsize=7)
    ax.set_xticks(x, ["single,\nno loop", "multi,\nno loop", "single,\nloop", "multi,\nloop"])
    ax.set_ylabel("Average makespan (12 instances)")
    ax.set_title("Discrete-event heuristic across shop scenarios")
    ax.legend(fontsize=8, loc="upper left")
    save_figure(fig, EXERCISE_DIR / "figures" / "scenarios.png")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summarize-only", action="store_true")
    args = parser.parse_args()
    trace = toy_example()
    print(trace)
    lines = trace.rstrip("\n").splitlines()
    shot = "\n".join(lines[:20] + [f"  ...   ({len(lines) - 24} more events)"] + lines[-4:])
    render_console(shot, EXERCISE_DIR / "figures" / "console_toy_trace.png", "Console output: toy SimPy example")
    save_rows_csv(EXERCISE_DIR / "results" / "validation.csv", validation_rows(np.random.default_rng(SEED)))
    save_rows_csv(EXERCISE_DIR / "results" / "timing.csv", timing_rows(np.random.default_rng(SEED)))
    if not args.summarize_only:
        tasks = [(n, m, k, s) for (n, m, k) in INSTANCES for s in range(len(SCENARIOS))]
        with ProcessPoolExecutor(max_workers=WORKERS) as pool:
            rows = list(pool.map(_run_task, tasks))
        save_rows_csv(RUNS_CSV, rows)
    for r in summarize():
        print(" ".join(f"{v}" for v in r.values()))


if __name__ == "__main__":
    main()
