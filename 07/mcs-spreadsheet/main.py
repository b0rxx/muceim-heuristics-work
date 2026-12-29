"""Experiment runner for Activity 18 (07/mcs-spreadsheet): check the Excel bookstore model against Python and study
the order quantity (exact expected profit, CI coverage, common random numbers)."""

from __future__ import annotations

import sys
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib.pyplot as plt
import numpy as np
from openpyxl import load_workbook

from shared.algorithms.simulation.mcs import BOOKSTORE
from shared.algorithms.simulation.statistics import mean_ci
from shared.core.io import save_rows_csv
from shared.core.plotting import PALETTE, configure_plot_style, save_figure

WORKBOOK = EXERCISE_DIR / "results" / "bookstore_mcs.xlsx"  # built by src/build_bookstore_model.ps1 (Excel)
REPLICAS = 1_000
ORDER_QUANTITIES = (100, 150, 200, 250, 300)
SLIDE_Q = 200
MACRO_RUNS = 2_000  # independent copies of the 1,000-replica spreadsheet, for coverage and variance checks
SEED = 18


def read_excel_run(path: Path = WORKBOOK) -> dict[str, object]:
    """Values stored by Excel (the workbook is saved in manual calculation mode, so they match the screenshots)."""
    wb = load_workbook(path, data_only=True)
    m, c = wb["Model"], wb["Compare"]
    col = lambda ws, letter, first, last: np.array([float(ws[f"{letter}{r}"].value) for r in range(first, last + 1)])  # noqa: E731
    return {
        "uniforms": col(m, "B", 19, 1018), "demand": col(m, "C", 19, 1018), "profit": col(m, "G", 19, 1018),
        "mean": float(m["B12"].value), "std": float(m["B13"].value), "min": float(m["B14"].value), "max": float(m["B15"].value),
        "ci": (float(m["E13"].value), float(m["E14"].value)),
        "compare": {int(c[f"{q}3"].value): {"mean": float(c[f"{q}4"].value), "std": float(c[f"{q}5"].value),
                                             "lower": float(c[f"{q}6"].value), "upper": float(c[f"{q}7"].value),
                                             "exact": float(c[f"{q}8"].value)} for q in "CDEFG"},
    }


def main() -> None:
    excel = read_excel_run()
    model = BOOKSTORE
    py_profit = model.simulate(SLIDE_Q, excel["uniforms"])
    ci_py = mean_ci(py_profit, method="z")
    checks = [
        {"check": "max |profit_python - profit_excel| (same RAND numbers)", "value": float(np.max(np.abs(py_profit - excel["profit"])))},
        {"check": "max |demand_python - demand_excel|", "value": float(np.max(np.abs(model.demand.inverse_cdf(excel["uniforms"]) - excel["demand"])))},
        {"check": "Excel mean profit (Q=200)", "value": round(excel["mean"], 4)},
        {"check": "Python mean profit (Q=200, same numbers)", "value": round(float(py_profit.mean()), 4)},
        {"check": "Excel std. dev. of profit", "value": round(excel["std"], 4)},
        {"check": "Excel 95% CI lower", "value": round(excel["ci"][0], 4)},
        {"check": "Excel 95% CI upper", "value": round(excel["ci"][1], 4)},
        {"check": "Python 95% CI lower (z)", "value": round(ci_py.lower, 4)},
        {"check": "Python 95% CI upper (z)", "value": round(ci_py.upper, 4)},
        {"check": "Exact expected profit (Q=200)", "value": model.expected_profit(SLIDE_Q)},
        {"check": "Mean demand", "value": model.demand.mean()},
        {"check": "Critical ratio c_u/(c_u+c_o)", "value": round(model.critical_ratio(), 4)},
        {"check": "Optimal order quantity (newsvendor)", "value": model.optimal_order()},
    ]

    # Independent copies of the spreadsheet: coverage of the z-interval and the effect of common random numbers.
    rng = np.random.default_rng(SEED)
    exact = {q: model.expected_profit(q) for q in ORDER_QUANTITIES}
    covered = {q: 0 for q in ORDER_QUANTITIES}
    means = {q: [] for q in ORDER_QUANTITIES}
    diff_crn, diff_ind = [], []
    for _ in range(MACRO_RUNS):
        u = rng.random(REPLICAS)
        u_other = rng.random(REPLICAS)
        for q in ORDER_QUANTITIES:
            ci = mean_ci(model.simulate(q, u), method="z")
            means[q].append(ci.mean)
            covered[q] += ci.contains(exact[q]) if ci.half_width > 0 else (abs(ci.mean - exact[q]) < 1e-9)
        diff_crn.append(model.simulate(150, u).mean() - model.simulate(200, u).mean())
        diff_ind.append(model.simulate(150, u).mean() - model.simulate(200, u_other).mean())
    wins_150 = float(np.mean(np.argmax(np.vstack([means[q] for q in ORDER_QUANTITIES]), axis=0) == ORDER_QUANTITIES.index(150)))
    checks += [
        {"check": f"Std. dev. of [mean(150) - mean(200)] with common random numbers ({MACRO_RUNS} runs)", "value": round(float(np.std(diff_crn, ddof=1)), 4)},
        {"check": f"Std. dev. of [mean(150) - mean(200)] with independent numbers ({MACRO_RUNS} runs)", "value": round(float(np.std(diff_ind, ddof=1)), 4)},
        {"check": "Fraction of spreadsheet runs in which Q=150 has the best simulated mean", "value": round(wins_150, 4)},
    ]
    q_rows = []
    for q in ORDER_QUANTITIES:
        e = excel["compare"][q]
        q_rows.append({"order_quantity": q, "exact_expected_profit": round(exact[q], 4), "excel_mean": round(e["mean"], 3),
                       "excel_std": round(e["std"], 3), "excel_ci_lower": round(e["lower"], 3), "excel_ci_upper": round(e["upper"], 3),
                       "excel_exact_formula": round(e["exact"], 3),
                       "python_mean_of_run_means": round(float(np.mean(means[q])), 3),
                       "ci_coverage_pct": round(100.0 * covered[q] / MACRO_RUNS, 2)})
    save_rows_csv(EXERCISE_DIR / "results" / "checks.csv", checks)
    save_rows_csv(EXERCISE_DIR / "results" / "order_quantities.csv", q_rows)

    configure_plot_style()
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    values, counts = np.unique(excel["profit"], return_counts=True)
    exact_p = {v: sum(p for d, p in zip(model.demand.values, model.demand.probabilities, strict=True)
                      if float(model.profit(SLIDE_Q, np.array([d]))[0]) == v) for v in values}
    x = np.arange(len(values))
    ax.bar(x - 0.2, counts / REPLICAS, 0.4, color=PALETTE[0], label="Excel, 1,000 replicas")
    ax.bar(x + 0.2, [exact_p[v] for v in values], 0.4, color=PALETTE[3], label="Exact probability")
    ax.set_xticks(x, [f"{v:g}" for v in values])
    ax.set_xlabel("Profit (Eur), order quantity 200")
    ax.set_ylabel("Relative frequency")
    ax.set_title("Profit distribution of the slide model")
    ax.legend(fontsize=8)
    save_figure(fig, EXERCISE_DIR / "figures" / "profit_distribution.png")

    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    qs = np.array(ORDER_QUANTITIES)
    ax.plot(qs, [exact[q] for q in qs], color="black", marker="o", label="Exact expected profit")
    em = np.array([excel["compare"][q]["mean"] for q in qs])
    err = np.array([[m - excel["compare"][q]["lower"] for q, m in zip(qs, em, strict=True)],
                    [excel["compare"][q]["upper"] - m for q, m in zip(qs, em, strict=True)]])
    ax.errorbar(qs + 3, em, yerr=err, fmt="s", color=PALETTE[1], capsize=4, label="Excel simulation, 95% CI (CRN)")
    ax.axvline(model.optimal_order(), color=PALETTE[2], linestyle=":", label=f"Newsvendor optimum Q={model.optimal_order():g}")
    ax.set_xlabel("Order quantity")
    ax.set_ylabel("Expected profit (Eur)")
    ax.set_title("Which order quantity is best?")
    ax.legend(fontsize=8, loc="lower left")
    save_figure(fig, EXERCISE_DIR / "figures" / "order_quantity.png")

    for r in checks:
        print(f"{r['check']:<92} {r['value']}")
    print()
    for r in q_rows:
        print(r)


if __name__ == "__main__":
    main()
