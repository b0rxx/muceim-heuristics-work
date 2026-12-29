"""Experiment runner for Activity 17 (07/input-modeling): fit the 3 x 50 observations generated in Excel, plus two
numerical checks of the readings (Biller and Nelson's reliability contract and Law's queue pitfall)."""

from __future__ import annotations

import io
import sys
from contextlib import redirect_stdout
from pathlib import Path

EXERCISE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = EXERCISE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
from openpyxl import load_workbook
from scipy import stats

from shared.algorithms.simulation.fitting import DEFAULT_CANDIDATES, rank_candidates
from shared.algorithms.simulation.plotting import plot_fit_panels, plot_qq_panels
from shared.algorithms.simulation.queues import mm1_mean_delay, simulate_mean_delay
from shared.algorithms.simulation.screenshots import render_console
from shared.algorithms.simulation.statistics import mean_ci
from shared.core.io import save_rows_csv

WORKBOOK = EXERCISE_DIR / "results" / "observations.xlsx"  # produced by src/generate_observations.ps1 (Excel)
TRUE_MODELS = {"Normal": "normal(50, 10)", "Exponential": "exponential(mean 4)", "Lognormal": "lognormal(2, 0.5)"}
N_BOOT = 1_000  # parametric-bootstrap replications for the KS / AD p-values
SEED = 17
# Biller and Nelson (2002), Questions 1-2: component sold for $1000, $5000 penalty if it fails within 1 year.
PRICE, PENALTY, MC_SAMPLES = 1_000.0, 5_000.0, 1_000_000
# Law (2011), Pitfall 1: queue with mean interarrival 1 min and mean service 0.99 min.
ARRIVAL_MEAN, SERVICE_MEAN, CUSTOMERS, QUEUE_REPLICATIONS = 1.0, 0.99, 2_000_000, 10


def load_observations(path: Path = WORKBOOK) -> tuple[dict[str, np.ndarray], dict[str, dict[str, float]]]:
    """Read the frozen 'Data' sheet: 50 values per column (rows 10-59) and the statistics Excel computed."""
    ws = load_workbook(path, data_only=True)["Data"]
    data, excel_stats = {}, {}
    for col, name in zip("BCD", TRUE_MODELS, strict=True):
        data[name] = np.array([float(ws[f"{col}{r}"].value) for r in range(10, 60)])
        excel_stats[name] = {str(ws[f"A{r}"].value): float(ws[f"{col}{r}"].value) for r in range(3, 8)}
    return data, excel_stats


def reliability_rows(rng: np.random.Generator) -> list[dict[str, object]]:
    rows = []
    models = {"exponential(mean 2)": stats.expon(scale=2.0), "uniform(0, 4)": stats.uniform(0.0, 4.0),
              "constant 2 (mean only)": None}
    paper = {"exponential(mean 2)": -967.0, "uniform(0, 4)": -3500.0, "constant 2 (mean only)": 1000.0}
    for label, dist in models.items():
        p_fail = 0.0 if dist is None else float(dist.cdf(1.0))
        exact = PRICE - PENALTY * p_fail
        mc = PRICE - PENALTY * float(np.mean(dist.rvs(size=MC_SAMPLES, random_state=rng) < 1.0)) if dist is not None else exact
        rows.append({"check": "biller_nelson_contract", "model": label, "paper": paper[label],
                     "p_fail_within_1y": round(p_fail, 4), "exact": round(exact, 2), "monte_carlo": round(mc, 2)})
    return rows


def queue_rows(rng: np.random.Generator) -> list[dict[str, object]]:
    delays = [simulate_mean_delay(ARRIVAL_MEAN, SERVICE_MEAN, CUSTOMERS, rng) for _ in range(QUEUE_REPLICATIONS)]
    ci = mean_ci(delays)
    det = simulate_mean_delay(ARRIVAL_MEAN, SERVICE_MEAN, CUSTOMERS, rng, exponential=False)
    return [
        {"check": "law_queue", "model": "M/M/1 analytical", "paper": 98.0, "p_fail_within_1y": "",
         "exact": round(mm1_mean_delay(ARRIVAL_MEAN, SERVICE_MEAN), 3), "monte_carlo": ""},
        {"check": "law_queue", "model": f"M/M/1 simulated ({QUEUE_REPLICATIONS} x {CUSTOMERS:,} customers)", "paper": 98.0,
         "p_fail_within_1y": "", "exact": f"[{ci.lower:.2f}, {ci.upper:.2f}]", "monte_carlo": round(ci.mean, 3)},
        {"check": "law_queue", "model": "D/D/1 (means only)", "paper": 0.0, "p_fail_within_1y": "", "exact": 0.0,
         "monte_carlo": round(det, 3)},
    ]


def main() -> None:
    rng = np.random.default_rng(SEED)
    data, excel_stats = load_observations()
    fit_rows, fits = [], {}
    console = io.StringIO()
    with redirect_stdout(console):
        print(f"Loaded {WORKBOOK.name}: {', '.join(f'{k} n={v.size}' for k, v in data.items())}")
        for name, x in data.items():
            ranked = rank_candidates(x, DEFAULT_CANDIDATES, n_boot=N_BOOT, rng=rng)
            fits[name] = ranked
            print(f"\n{name} sample (true model {TRUE_MODELS[name]}); Excel mean {excel_stats[name]['Mean']:.4f}, "
                  f"Python mean {x.mean():.4f}")
            print(f"  {'rank':<4} {'candidate':<12} {'parameters':<34} {'AIC':>8} {'KS':>6} {'p_KS':>5} {'AD':>6} {'p_AD':>5}")
            for k, f in enumerate(ranked, start=1):
                print(f"  {k:<4} {f.name:<12} {f.describe_params():<34} {f.aic:>8.2f} {f.ks:>6.3f} {f.ks_pvalue:>5.2f} "
                      f"{f.ad:>6.3f} {f.ad_pvalue:>5.2f}")
                fit_rows.append({"dataset": name, "true_model": TRUE_MODELS[name], "rank_aic": k, "candidate": f.name,
                                 "parameters": f.describe_params(), "log_likelihood": round(f.log_likelihood, 3),
                                 "aic": round(f.aic, 3), "delta_aic": round(f.aic - ranked[0].aic, 3), "ks": round(f.ks, 4),
                                 "ks_pvalue": round(f.ks_pvalue, 3),
                                 "ks_pvalue_naive": round(float(stats.kstest(x, f.frozen().cdf).pvalue), 3), "ad": round(f.ad, 4), "ad_pvalue": round(f.ad_pvalue, 3)})
    text = console.getvalue()
    print(text)
    save_rows_csv(EXERCISE_DIR / "results" / "fits.csv", fit_rows)
    save_rows_csv(EXERCISE_DIR / "results" / "excel_vs_python_stats.csv", [
        {"dataset": n, "statistic": s, "excel": round(v, 4),
         "python": round({"Mean": data[n].mean(), "Std. dev.": data[n].std(ddof=1), "Minimum": data[n].min(),
                          "Maximum": data[n].max(), "Skewness": stats.skew(data[n], bias=False)}[s], 4)}
        for n, d in excel_stats.items() for s, v in d.items()])
    checks = reliability_rows(rng) + queue_rows(rng)
    save_rows_csv(EXERCISE_DIR / "results" / "reading_checks.csv", checks)
    for r in checks:
        print(f"{r['check']:<24} {r['model']:<44} paper {r['paper']!s:>8}  exact {r['exact']!s:>16}  MC {r['monte_carlo']!s:>10}")
    (EXERCISE_DIR / "results" / "console_run.txt").write_text(text, encoding="utf-8")

    figures = EXERCISE_DIR / "figures"
    plot_fit_panels(data, fits, figures / "fits.png")
    plot_qq_panels(data, {n: f[0] for n, f in fits.items()}, figures / "qq_best.png")
    render_console(text, figures / "console_fitting.png", "Console output: distribution fitting")


if __name__ == "__main__":
    main()
