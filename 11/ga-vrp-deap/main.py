"""Experiment runner for Activity 27 (11/ga-vrp-deap): DEAP m-VRP reproduction & fine-tuning."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(EXERCISE_DIR) not in sys.path:
    sys.path.insert(0, str(EXERCISE_DIR))

import matplotlib.pyplot as plt
import numpy as np
from src.cvrp_deap import DEAPCVRPConfig, DEAPCVRPSolver
from src.vrp_deap import DEAPVRPConfig, DEAPVRPSolver, MultiVehicleVRPSolution, UncapacitatedVRPProblem

from shared.algorithms.tsp.parser import load_standard_tsp_suite
from shared.algorithms.vrp.parser import load_standard_cvrp_suite
from shared.algorithms.vrp.plotting import plot_cvrp_solution
from shared.algorithms.vrp.savings import ClarkeWrightSolver
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure
from shared.core.randomization import DeterministicSampler


def plot_mvrp_routes(
    problem: UncapacitatedVRPProblem,
    sol: MultiVehicleVRPSolution,
    output_path: Path,
    title: str,
) -> Path:
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(7.6, 5.6))
    coords = problem.tsp.coords
    d = problem.depot_index

    for idx, route in enumerate(sol.routes):
        if not route:
            continue
        color = PALETTE[idx % len(PALETTE)]
        seq = [d, *route, d]
        dist = problem.route_distance(list(route))
        ax.plot(coords[seq, 0], coords[seq, 1], color=color, linewidth=1.7, label=f"Vehicle {idx + 1} (d={dist:.0f})")
        ax.scatter(coords[list(route), 0], coords[list(route), 1], color=color, s=34, zorder=3, edgecolors="white", linewidths=0.4)

    ax.scatter([coords[d, 0]], [coords[d, 1]], color="#111111", marker="s", s=95, zorder=5, label=f"Depot ({d})")
    ax.set_title(title)
    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.legend(loc="best", fontsize=8)
    return save_figure(fig, output_path)


def plot_vrp_convergence(
    base_res,
    tuned_res,
    output_path: Path,
) -> Path:
    configure_plot_style()
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    for idx, (label, res) in enumerate([("Base DEAP VRP", base_res), ("Fine-Tuned DEAP VRP", tuned_res)]):
        c = PALETTE[idx]
        ax.plot([p[0] for p in res.history], [p[1] for p in res.history], color=c, linewidth=2.0, label=f"{label} (min)")
        avg_h = res.metadata["avg_history"]
        ax.plot([p[0] for p in avg_h], [p[1] for p in avg_h], color=c, linestyle="--", alpha=0.6, linewidth=1.1, label=f"{label} (avg)")
    ax.set_title("DEAP m-VRP Convergence on bayg29 (3 vehicles, depot=12)")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Fitness (Max Route Distance + 0.01 * Total)")
    ax.legend(fontsize=8)
    return save_figure(fig, output_path)


def main() -> None:
    bayg29 = load_standard_tsp_suite(["bayg29"])[0]
    problem = UncapacitatedVRPProblem(tsp=bayg29, num_vehicles=3, depot_index=12)

    configs = [
        ("base_slides", DEAPVRPConfig(population_size=200, max_generations=200, p_crossover=0.9, p_mutation=0.2, indpb=0.05, tournament_size=2, hall_of_fame_size=20)),
        ("tuned_pop350_gen300", DEAPVRPConfig(population_size=350, max_generations=300, p_crossover=0.9, p_mutation=0.2, indpb=0.04, tournament_size=2, hall_of_fame_size=35)),
        ("tuned_pop350_tourn3", DEAPVRPConfig(population_size=350, max_generations=300, p_crossover=0.9, p_mutation=0.25, indpb=0.04, tournament_size=3, hall_of_fame_size=35)),
        ("tuned_pop400_mut30", DEAPVRPConfig(population_size=400, max_generations=300, p_crossover=0.85, p_mutation=0.30, indpb=0.03, tournament_size=3, hall_of_fame_size=40)),
    ]

    rows: list[dict[str, object]] = []
    base_res = None
    best_res = None

    for label, cfg in configs:
        max_ds, tot_ds, times = [], [], []
        best_local = None
        for seed in [10, 20, 30]:
            r = DEAPVRPSolver(cfg).solve(problem, rng=np.random.default_rng(seed))
            max_ds.append(r.solution.max_distance)
            tot_ds.append(r.solution.total_distance)
            times.append(r.elapsed_ms)
            if best_local is None or r.objective < best_local.objective:
                best_local = r
        assert best_local is not None
        if label == "base_slides":
            base_res = best_local
        if best_res is None or best_local.objective < best_res.objective:
            best_res = best_local

        rows.append(
            {
                "config": label,
                "pop": cfg.population_size,
                "gens": cfg.max_generations,
                "cxpb": cfg.p_crossover,
                "mutpb": cfg.p_mutation,
                "tourn": cfg.tournament_size,
                "best_max_dist": round(float(np.min(max_ds)), 1),
                "mean_max_dist": round(float(np.mean(max_ds)), 1),
                "best_total_dist": round(float(np.min(tot_ds)), 1),
                "mean_ms": round(float(np.mean(times)), 1),
            }
        )

    save_rows_csv(EXERCISE_DIR / "results" / "tuning.csv", rows)
    assert base_res is not None and best_res is not None
    plot_vrp_convergence(base_res, best_res, EXERCISE_DIR / "figures" / "ga_vrp_convergence.png")
    plot_mvrp_routes(
        problem,
        best_res.solution,
        EXERCISE_DIR / "figures" / "routes_bayg29_mvrp.png",
        title=(
            f"bayg29 m-VRP (3 vehicles, depot=12) — "
            f"Max={best_res.solution.max_distance:.0f}, Total={best_res.solution.total_distance:.0f}"
        ),
    )

    for r in rows:
        print(
            f"{r['config']:<22} best_max={r['best_max_dist']:>6.1f} "
            f"mean_max={r['mean_max_dist']:>6.1f} total={r['best_total_dist']:>6.1f} ({r['mean_ms']} ms)"
        )

    # Optional Extension: Capacitated VRP (CVRP) with DEAP + Prins Split on CVRPLIB instances
    cvrp_suite = load_standard_cvrp_suite(["E-n22-k4", "A-n32-k5", "B-n35-k5", "A-n38-k5"])
    cvrp_cfg = DEAPCVRPConfig(
        population_size=260,
        max_generations=280,
        p_crossover=0.90,
        p_mutation=0.25,
        indpb=0.04,
        tournament_size=3,
        hall_of_fame_size=26,
        polish_two_opt=True,
    )
    cvrp_rows: list[dict[str, object]] = []
    print("\nOptional Extension — DEAP CVRP (Prins Split + Elitism) on CVRPLIB:")
    for inst in cvrp_suite:
        cws_res = ClarkeWrightSolver(sampler=DeterministicSampler()).solve(inst)
        deap_res = DEAPCVRPSolver(cvrp_cfg).solve(inst, rng=np.random.default_rng(42))
        cws_gap = cws_res.gap_pct(inst.bks)
        deap_gap = deap_res.gap_pct(inst.bks)
        cvrp_rows.append(
            {
                "instance": inst.name,
                "customers": inst.num_customers,
                "capacity": inst.capacity,
                "bks": int(inst.bks) if inst.bks is not None else "",
                "cws_cost": round(cws_res.objective, 2),
                "cws_gap_pct": round(cws_gap, 2) if cws_gap is not None else "",
                "deap_cvrp_cost": round(deap_res.objective, 2),
                "deap_cvrp_routes": len(deap_res.solution.routes),
                "deap_cvrp_gap_pct": round(deap_gap, 2) if deap_gap is not None else "",
                "deap_cvrp_ms": round(deap_res.elapsed_ms, 1),
            }
        )
        print(
            f"{inst.name:<10} BKS={inst.bks:<5} CWS={cws_res.objective:>7.2f} ({cws_gap:>5.2f}%) "
            f"DEAP-CVRP={deap_res.objective:>7.2f} ({deap_gap:>5.2f}%, k={len(deap_res.solution.routes)}, {deap_res.elapsed_ms:.0f} ms)"
        )
        if inst.name == "A-n32-k5":
            plot_cvrp_solution(inst, deap_res.solution, EXERCISE_DIR / "figures" / "cvrp_deap_A-n32-k5.png")
    save_rows_csv(EXERCISE_DIR / "results" / "cvrp_deap_optional.csv", cvrp_rows)


if __name__ == "__main__":
    main()
