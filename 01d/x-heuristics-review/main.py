"""Activity 3 (01d/x-heuristics-review): recompute the cross-problem gaps of Tables 1 and 2 of Juan et al. (2023)
from their published values, as the numerical illustration of the X-heuristics tutorial."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np

from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

# Table 1: problem, sense, OBD (best deterministic), OBD-S (OBD simulated), OBS (simheuristic, best stochastic).
TABLE1 = (
    ("SPOP", "max", 3377.73, 3250.20, 3314.62), ("STOP", "max", 528.28, 359.11, 468.80),
    ("2L-VRPST", "min", 1549.28, 1874.68, 1825.65), ("ARPSD", "min", 5412.75, 6223.00, 5669.25),
    ("CLRPSD", "min", 98587.08, 111545.99, 111246.35), ("DPFSP", "min", 4822.96, 4964.81, 4944.81),
    ("EVRPST", "min", 16490.13, 19995.73, 19339.89),
)
# Table 2: problem, sense, BKS, constructive heuristic, BR algorithm, metaheuristic.
TABLE2 = (
    ("PFSPDP", "max", 167.83, 163.71, 166.25, 166.93), ("VRP", "min", 966.31, 1012.44, 985.33, 977.20),
    ("PFSP", "min", 7715.80, 7883.63, 7867.30, 7757.87), ("UFLP", "min", 1200420.00, 1248726.78, 1234087.33, 1203558.81),
    ("ARP", "min", 3653.64, 3924.34, 3705.57, 3692.39),
)


def gap(value: float, ref: float, sense: str) -> float:
    """Relative loss (%) of ``value`` with respect to ``ref`` (positive = worse) for min or max problems."""
    return 100.0 * ((value - ref) if sense == "min" else (ref - value)) / abs(ref)


def gain(value: float, ref: float, sense: str) -> float:
    """Relative improvement (%) of ``value`` over ``ref`` (positive = better)."""
    return -gap(value, ref, sense)


def main() -> None:
    t1 = [{"problem": p, "sense": s, "obd": a, "obd_s": b, "obs": c, "gap_obd_s_vs_obd": round(gap(b, a, s), 2),
           "gap_obs_vs_obd": round(gap(c, a, s), 2), "obs_gain_vs_obd_s": round(gain(c, b, s), 2)} for p, s, a, b, c in TABLE1]
    t2 = [{"problem": p, "sense": s, "bks": b, "heuristic_gap": round(gap(h, b, s), 2), "bra_gap": round(gap(r, b, s), 2),
           "metaheuristic_gap": round(gap(m, b, s), 2)} for p, s, b, h, r, m in TABLE2]
    save_rows_csv(EXERCISE_DIR / "results" / "table1_gaps.csv", t1)
    save_rows_csv(EXERCISE_DIR / "results" / "table2_gaps.csv", t2)
    configure_plot_style()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.3))
    x = np.arange(len(t1))
    axes[0].bar(x - 0.2, [r["gap_obd_s_vs_obd"] for r in t1], 0.4, color=PALETTE[1], label="Deterministic solution, simulated")
    axes[0].bar(x + 0.2, [r["gap_obs_vs_obd"] for r in t1], 0.4, color=PALETTE[0], label="Simheuristic solution")
    axes[0].set_xticks(x, [r["problem"] for r in t1], rotation=30)
    axes[0].set_ylabel("Loss w.r.t. deterministic value (%)")
    axes[0].set_title("Stochastic problems (Table 1)")
    axes[0].legend(fontsize=7)
    x = np.arange(len(t2))
    for k, (key, label) in enumerate((("heuristic_gap", "Heuristic"), ("bra_gap", "BR algorithm"), ("metaheuristic_gap", "Metaheuristic"))):
        axes[1].bar(x + (k - 1) * 0.27, [r[key] for r in t2], 0.27, color=PALETTE[k + 2], label=label)
    axes[1].set_xticks(x, [r["problem"] for r in t2])
    axes[1].set_ylabel("Gap to BKS (%)")
    axes[1].set_title("Deterministic problems (Table 2)")
    axes[1].legend(fontsize=7)
    save_figure(fig, EXERCISE_DIR / "figures" / "cross_problem_gaps.png")
    for r in t1 + t2:
        print(r)
    print("mean OBS gain vs OBD-S:", round(float(np.mean([r["obs_gain_vs_obd_s"] for r in t1])), 2),
          "| mean gaps heuristic/BRA/meta:", [round(float(np.mean([r[k] for r in t2])), 2) for k in ("heuristic_gap", "bra_gap", "metaheuristic_gap")])


if __name__ == "__main__":
    main()
