<div align="center">
  <h1>muceim-heuristics-work</h1>
  <h3>Metaheuristic Optimization — Heuristic Algorithms in Transport and Finance (MUCEIM · UPV)</h3>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11" />
    <img src="https://img.shields.io/badge/Papers-31_PDFs_(3_pp.)-111111?style=flat-square" alt="31 Papers" />
    <img src="https://img.shields.io/badge/Joint_Report-100_pages-333333?style=flat-square" alt="Joint Report 100 pages" />
    <img src="https://img.shields.io/badge/pytest-78%2F78_passing-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest 78/78 passing" />
    <img src="https://img.shields.io/badge/Ruff-0_errors-242424?style=flat-square&logo=ruff&logoColor=white" alt="Ruff 0 errors" />
    <img src="https://img.shields.io/badge/LaTeX-Tectonic-008080?style=flat-square&logo=latex&logoColor=white" alt="LaTeX Tectonic" />
  </p>

  <p>
    Complete codebase, reproducible computational benchmarks, and 3-page technical papers (ICSO-UPV / MDPI format) by <strong>Borja Albert Gramaje</strong> and <strong>Erik Chao</strong>.<br />
    Academic Year 2026–27 · Prof. Dr. Angel A. Juan · Master's Degree in MUCEIM, Universitat Politècnica de València (UPV).
  </p>
</div>

---

## Quick Entry Points

| What to inspect | Path | Description |
|-----------------|------|-------------|
| **Unified Joint Report (PDF)** | [`informe_borja_erik.pdf`](informe_borja_erik.pdf) | **100 pages**: cover, table of contents by topic, all **31 papers** (29 course activities + INFORMS TS summary + DEAP TOP extension), Act. 8 slides, and the joint class presentation. |
| **Joint Report LaTeX Source** | [`informe_borja_erik.tex`](informe_borja_erik.tex) | Compiles directly from each activity's `report/paper.tex` via [`shared/paper/icso_report.sty`](shared/paper/icso_report.sty) with zero duplicated prose. |
| **Joint Class Presentation** | [`presentations/learnh-vrp-dyn/`](presentations/learnh-vrp-dyn/) | Replication of Arnau, Juan & Serra (2018) on 30 CVRPLIB instances ([`report/paper.pdf`](presentations/learnh-vrp-dyn/report/paper.pdf), [`presentation.pdf`](presentations/learnh-vrp-dyn/presentation.pdf), Python + Numba code). |
| **Shared SOLID Core** | [`shared/`](shared/) | Reusable interfaces, biased randomization ($O(1)$ geometric & triangular), benchmark fetchers, 11 problem/algorithm packages, and LaTeX templates. |
| **Internal Team Tracking** | [`TODO.md`](TODO.md) · [`exercises.md`](exercises.md) | Activity checklist and detailed sub-task breakdown across the 29 course activities (2026–27 syllabus). |

---

## Course Activities Index (by Topic)

All activities are listed in exact course syllabus order (`01a` through `13`). Every individual paper is **exactly 3 pages**, jointly authored by **Borja Albert Gramaje and Erik Chao**, and contains the mathematical formulation, pseudocode, an implementation section with real Python snippets, result tables, and 300-DPI figures.

| Topic | Activity | Title / Content | Directory (code & results) | Paper PDF |
|-------|----------|-----------------|----------------------------|-----------|
| **01a** | Act. 1 | Markowitz Portfolio Optimization (QP with OSQP & HiGHS on `port1`–`port5`) | [`01a/portfolio-qp/`](01a/portfolio-qp/) | [`paper.pdf`](01a/portfolio-qp/report/paper.pdf) |
| **01b** | Act. 2 | Greedy Nearest-Neighbor Heuristics for the Symmetric TSP (TSPLIB95) | [`01b/greedy-tsp/`](01b/greedy-tsp/) | [`paper.pdf`](01b/greedy-tsp/report/paper.pdf) |
| **01d** | Act. 3 | Modern X-Heuristics Tutorial (Juan et al. 2023; Martín Solano 2025) | [`01d/x-heuristics-review/`](01d/x-heuristics-review/) | [`paper.pdf`](01d/x-heuristics-review/report/paper.pdf) |
| **02a** | Act. 4 | Random Search & Greedy Heuristics for 0-1 Knapsack (Pisinger `f1`–`f10`) | [`02a/knapsack-rs-greedy/`](02a/knapsack-rs-greedy/) | [`paper.pdf`](02a/knapsack-rs-greedy/report/paper.pdf) |
| **02b** | Act. 5 | Parallel Clarke & Wright Savings (CWS) for CVRP (13 CVRPLIB benchmarks) | [`02b/cws-vrp/`](02b/cws-vrp/) | [`paper.pdf`](02b/cws-vrp/report/paper.pdf) |
| **03a** | Act. 6 | Biased Randomization Analysis (Grasas et al. 2017) & CWS vs. BR-CWS Study | [`03a/bra-analysis/`](03a/bra-analysis/) | [`paper.pdf`](03a/bra-analysis/report/paper.pdf) |
| **03a** | Act. 7 | Improved BRA for TSP ($O(1)$ sampling, rotating starts) & Optional 0-1 Knapsack | [`03a/bra-tsp/`](03a/bra-tsp/) | [`paper.pdf`](03a/bra-tsp/report/paper.pdf) |
| **03a** | Act. 8 | Reproducible Bibliographic Review of BRA (OpenAlex) + Two One-Slide Summaries | [`03a/bra-literature/`](03a/bra-literature/) | [`paper.pdf`](03a/bra-literature/report/paper.pdf) · [slides](03a/bra-literature/report/) |
| **03c** | Act. 9 | Paper Implementation: SR-GCWS-CS (Juan et al. 2010/2011) with Cache & Geometric Splitting | [`03c/bra-selected-app/`](03c/bra-selected-app/) | [`paper.pdf`](03c/bra-selected-app/report/paper.pdf) |
| **04** | Act. 10 | GRASP & Biased-Randomized GRASP with 2-Opt for TSP (incl. `stochasticTwoOpt`) | [`04/grasp-tsp/`](04/grasp-tsp/) | [`paper.pdf`](04/grasp-tsp/report/paper.pdf) |
| **04** | Act. 11 | Parallel Juan Savings (PJS), GRASP-PJS & BR-GRASP-PJS for TOP (15 Chao instances) | [`04/pjs-top/`](04/pjs-top/) | [`paper.pdf`](04/pjs-top/report/paper.pdf) |
| **05** | Act. 12 | Double-Bridge ILS + SA for TSP & Analysis of `stochasticTwoOpt` (Lourenço et al.) | [`05/ils-tsp/`](05/ils-tsp/) | [`paper.pdf`](05/ils-tsp/report/paper.pdf) |
| **05** | Act. 13 | Tabu Search for TSP (STM Baseline & Adaptive-TS with LTM and Path Relinking) | [`05/ts-tsp/`](05/ts-tsp/) | [`paper.pdf`](05/ts-tsp/report/paper.pdf) |
| **05** | Act. 13 (Opt.) | Critical Summary of the INFORMS Tutorial on Tabu Search (Manuel Laguna) | [`05/ts-tsp/`](05/ts-tsp/) | [`informs_ts_summary.pdf`](05/ts-tsp/report/informs_ts_summary.pdf) |
| **05** | Act. 14 | ILS-ESP, IG & RandIG for PFSP (90 Taillard instances) + Parallel Agents & Numba | [`05/pfsp-neh/`](05/pfsp-neh/) | [`paper.pdf`](05/pfsp-neh/report/paper.pdf) |
| **06** | Act. 15 | Hybrid BR-ILS for CVRP (SA vs. Parameter-Free Demon/Credit Acceptance & Route Cache) | [`06/grasp-ils-bra/`](06/grasp-ils-bra/) | [`paper.pdf`](06/grasp-ils-bra/report/paper.pdf) |
| **07** | Act. 16 | Monte Carlo & DES in Practice: Raychaudhuri (2008) and White & Ingalls (2015) | [`07/sim-intro-summary/`](07/sim-intro-summary/) | [`paper.pdf`](07/sim-intro-summary/report/paper.pdf) |
| **07** | Act. 17 | Input Modeling (Biller & Nelson 2002; Law 2011) & Distribution Fitting (Excel + Python) | [`07/input-modeling/`](07/input-modeling/) | [`paper.pdf`](07/input-modeling/report/paper.pdf) |
| **07** | Act. 18 | Monte Carlo Simulation in Spreadsheets (Bookstore Model, Excel + Python + CRN) | [`07/mcs-spreadsheet/`](07/mcs-spreadsheet/) | [`paper.pdf`](07/mcs-spreadsheet/report/paper.pdf) |
| **07** | Act. 19 | DES in SimPy (Parallel Servers & Re-Entry) + Discrete-Event Heuristic (Juan et al. 2020) | [`07/des-simulation/`](07/des-simulation/) | [`paper.pdf`](07/des-simulation/report/paper.pdf) |
| **08** | Act. 20 | Simheuristic Sim-ILS for Stochastic PFSP (Juan et al. 2022; Castaneda et al. 2022) | [`08/simheuristics/`](08/simheuristics/) | [`paper.pdf`](08/simheuristics/report/paper.pdf) |
| **09** | Act. 21 | Sim-Learnheuristic for Contextual Stochastic TOP (Tobar-Fernández et al. 2026) | [`09/learnheuristics/`](09/learnheuristics/) | [`paper.pdf`](09/learnheuristics/report/paper.pdf) |
| **10** | Act. 22a | Self-Learning BR-DEH for RCPSP on Full PSPLIB (1,560 instances, Martin et al. 2024) | [`10/deh/`](10/deh/) | [`paper.pdf`](10/deh/report/paper.pdf) |
| **11** | Act. 22b | Agile Optimization for the Multi-Source TOP (56 instances, Neroni et al. 2025) | [`11/agile-optimization/`](11/agile-optimization/) | [`paper.pdf`](11/agile-optimization/report/paper.pdf) |
| **12** | Act. 23 | Genetic Algorithm for One-Max (Custom & DEAP `eaSimple`) and One-Factor Fine-Tuning | [`12/ga-onemax/`](12/ga-onemax/) | [`paper.pdf`](12/ga-onemax/report/paper.pdf) |
| **12** | Act. 24 | Genetic Algorithm for 0-1 Knapsack (Pisinger `f1`–`f10`, Operator Study & Applications) | [`12/ga-knapsack/`](12/ga-knapsack/) | [`paper.pdf`](12/ga-knapsack/report/paper.pdf) |
| **12** | Act. 25 | DEAP Genetic Algorithm for Portfolio Optimization vs. Exact QP (OSQP) & Applications | [`12/ga-portfolio/`](12/ga-portfolio/) | [`paper.pdf`](12/ga-portfolio/report/paper.pdf) |
| **13**\* | Act. 26 | Elitist DEAP Genetic Algorithm for TSP (Fine-Tuning & Multi-Seed Scaling) | [`11/ga-tsp/`](11/ga-tsp/) | [`paper.pdf`](11/ga-tsp/report/paper.pdf) |
| **13**\* | Act. 27 | Elitist DEAP GA for Balanced m-VRP & Optional Lagrange-Penalized CVRP (+ BR-CWS Seeding) | [`11/ga-vrp-deap/`](11/ga-vrp-deap/) | [`paper.pdf`](11/ga-vrp-deap/report/paper.pdf) |
| **13**\* | Act. 28 | Custom Zero-Dependency GA for CVRP (Crossover Rate & Operator Comparison) | [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) | [`paper.pdf`](11/ga-cvrp-custom/report/paper.pdf) |
| **13**\* | Act. 28 (Ext.) | Syllabus Extension: Elitist & BR-PJS-Seeded DEAP GA for TOP | [`11/ga-top-deap/`](11/ga-top-deap/) | [`paper.pdf`](11/ga-top-deap/report/paper.pdf) |

> **\* Note on the `11/` directory:** Under the earlier syllabus numbering, *Genetic Algorithms II* was Topic `11`; when *Learnheuristics*, *DEH*, and *Agile Optimization* were split into Topics `09`, `10`, and `11` (2026–27 syllabus), *Genetic Algorithms II* became **Topic 13**. The four `11/ga-*` directories retain their original paths to keep imports and links intact, while `11/agile-optimization/` corresponds to **Topic 11**. Inside [`informe_borja_erik.pdf`](informe_borja_erik.pdf), every paper is placed under its official syllabus topic (`Topic 11` and `Topic 13`).

---

## Repository Organization & Architecture

### Code Architecture

```mermaid
flowchart LR
  Data["shared/data/<br/>CLI fetchers -> data/ (git-ignored)"] -.-> Core
  Core["shared/core/ & shared/paper/<br/>SOLID Protocols · BiasedSampler · Plotting · LaTeX"] --> Alg["shared/algorithms/ (11 domains)<br/>tsp · vrp · top · ga · knapsack · portfolio<br/>pfsp · simulation · stochastic_top · rcpsp · mstop"]
  Alg --> Routing["Routing & Metaheuristics<br/>01b · 02b · 03a · 03c · 04 · 05 · 06 · 11/ga-*"]
  Alg --> SimX["Modeling, Scheduling, Simulation & X-Heuristics<br/>01a · 01d · 02a · 03a · 05 · 07 · 08 · 09 · 10 · 11/agile · 12"]
  Alg -.-> Tests["tests/<br/>78 offline pytest cases + ruff"]
  Routing --> Report["informe_borja_erik.pdf<br/>(100 pp. via icso_report.sty)"]
  SimX --> Report
```

### Directory Layout

```text
work-papers/
├── informe_borja_erik.pdf        # Unified submission report (100 pages)
├── informe_borja_erik.tex        # Master LaTeX file importing each report/paper.tex
├── README.md                     # Repository overview and navigation guide
├── TODO.md                       # Internal team checklist
├── exercises.md                  # Detailed breakdown of all 29 course activities
├── AGENTS.md                     # Architecture, SOLID conventions, and paper guidelines
├── requirements.txt              # Single shared Python dependency list (.venv)
├── pyproject.toml                # pytest and ruff configuration
├── shared/
│   ├── core/                     # Interfaces, BiasedSampler (O(1) geometric/triangular), SolveResult, CSV, plotting
│   ├── data/                     # Reproducible dataset fetchers (TSPLIB, CVRPLIB, TOP, OR-Library, Pisinger, Taillard, PSPLIB)
│   ├── algorithms/               # Immutable models, parsers, plotting, and reusable algorithms by domain:
│   │   ├── tsp/                  #   TSP (models, TSPLIB95 parser, 2-opt, double-bridge, plotting)
│   │   ├── vrp/                  #   CVRP (models, CVRPLIB parser, Parallel CWS, 2-opt, RouteCache, plotting)
│   │   ├── top/                  #   TOP (models, Chao parser, PJS, VND local search, plotting)
│   │   ├── ga/                   #   DEAP utilities (elitism)
│   │   ├── knapsack/             #   0-1 Knapsack (models, Pisinger parser, exact Pareto DP, greedy, random search)
│   │   ├── portfolio/            #   Markowitz QP (models, OR-Library/rpop parsers, OSQP, HiGHS, frontier sweep)
│   │   ├── pfsp/                 #   PFSP (models, Taillard parser, NEH, Numba kernels, ILS-ESP/IG, DES, DEH, Sim-ILS)
│   │   ├── simulation/           #   MCS, distribution fitting (AIC/KS/AD), SimPy queues, screenshot utilities
│   │   ├── stochastic_top/       #   Contextual stochastic TOP and GRASP/sim-learnheuristic
│   │   ├── rcpsp/                #   RCPSP (models, PSPLIB parser, Numba kernels, SL-BR-DEH)
│   │   └── mstop/                #   Multi-Source TOP and agile optimization
│   └── paper/
│       ├── icso_paper.sty        # Monochrome 3-page LaTeX paper template (MDPI Algorithms style)
│       └── icso_report.sty       # Unified report assembler (TOC, continuous pagination, isolated citations)
├── 01a/ ... 12/                  # Self-contained directory per activity (layout below)
├── presentations/
│   └── learnh-vrp-dyn/           # Joint class presentation: Arnau, Juan & Serra (2018) on 30 CVRPLIB instances
├── tests/                        # 8 pytest suites (78 offline cases) + mini-fixtures in tests/fixtures/
└── data/                         # [git-ignored] Public benchmarks downloaded via shared.data.fetch
```

### Standard Activity Folder Layout

Every `<topic>/<activity>/` directory follows the same structure:

```text
<topic>/<activity>/
├── main.py                       # Reproducible experiment runner (fixed seeds; generates results/ & figures/)
├── src/                          # Activity-specific logic (reusable modules live in shared/algorithms/)
├── results/                      # Exported experimental tables (*.csv)
├── figures/                      # Publication-grade 300-DPI figures (*.png) embedded in the paper
├── report/
│   ├── paper.tex                 # LaTeX source importing ../../../shared/paper/icso_paper
│   └── paper.pdf                 # Compiled 3-page PDF
└── todo.md                       # Activity specification and notes
```

---

## Reproducibility & Local Execution

### 1. Environment Setup and Benchmark Download

Public benchmark suites are excluded from Git to keep the repository lightweight. They can be downloaded in one command (and parsers also fetch missing files on demand):

```bash
git clone https://github.com/b0rxx/muceim-heuristics-work.git && cd muceim-heuristics-work
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m shared.data.fetch --all   # downloads TSPLIB, CVRPLIB, TOP, OR-Library, Pisinger, Taillard & PSPLIB into data/
```

### 2. Offline Verification (Tests & Linter)

All unit and integration tests run 100% offline using minimal fixtures in `tests/fixtures/`:

```bash
.venv/bin/pytest -v
.venv/bin/ruff check shared tests 01a 01b 01d 02a 02b 03a 03c 04 05 06 07 08 09 10 11 12
```

### 3. Re-Running Experiments & Recompiling Reports

- **Re-run any activity** (regenerates `results/*.csv` and `figures/*.png`):
  ```bash
  .venv/bin/python 04/pjs-top/main.py
  .venv/bin/python 05/pfsp-neh/main.py
  ```
- **Recompile an individual 3-page paper** (requires [Tectonic](https://tectonic-typesetting.github.io)):
  ```bash
  tectonic 04/pjs-top/report/paper.tex
  ```
- **Recompile the 100-page unified report**:
  ```bash
  tectonic informe_borja_erik.tex
  ```

---

## Authors

- **Borja Albert Gramaje** ([@b0rxx](https://github.com/b0rxx))
- **Erik Chao**

Master's Degree in MUCEIM · Universitat Politècnica de València (UPV).
