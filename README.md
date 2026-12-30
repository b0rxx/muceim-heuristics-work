<div align="center">
  <h1>muceim-heuristics-work</h1>
  <h3>Metaheuristic Optimization — Heuristic Algorithms in Transport and Finance (MUCEIM · UPV)</h3>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11" />
    <img src="https://img.shields.io/badge/Papers-31_PDFs_(3_pp.)-111111?style=flat-square" alt="31 Papers" />
    <img src="https://img.shields.io/badge/Joint_Report-105_pages-333333?style=flat-square" alt="Joint Report 105 pages" />
    <img src="https://img.shields.io/badge/pytest-78%2F78_passing-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest 78/78 passing" />
    <img src="https://img.shields.io/badge/Ruff-0_errors-242424?style=flat-square&logo=ruff&logoColor=white" alt="Ruff 0 errors" />
    <img src="https://img.shields.io/badge/LaTeX-Tectonic-008080?style=flat-square&logo=latex&logoColor=white" alt="LaTeX Tectonic" />
  </p>

  <p>
    Repositorio completo de código, experimentos reproducibles y artículos técnicos (formato ICSO-UPV / MDPI, 3 páginas por actividad) del equipo <strong>Borja Albert Gramaje</strong> y <strong>Erik Chao</strong>.<br />
    Curso 2026–27 · Prof. Dr. Angel A. Juan · Máster Universitario en Ciencia de Datos e Ingeniería / MUCEIM (UPV).
  </p>
</div>

---

## Punto de entrada rápido (para lectura y evaluación)

| Qué consultar | Ubicación | Descripción |
|---------------|-----------|-------------|
| **Informe conjunto completo (PDF)** | [`informe_borja_erik.pdf`](informe_borja_erik.pdf) | **105 páginas**: portada, índice por temas, los **31 artículos** (29 actividades + resumen INFORMS + extensión DEAP TOP), las diapositivas de Act. 8 y la presentación conjunta en clase. |
| **Fuente del informe conjunto** | [`informe_borja_erik.tex`](informe_borja_erik.tex) | Ensambla directamente el `report/paper.tex` de cada actividad usando [`shared/paper/icso_report.sty`](shared/paper/icso_report.sty) (sin copiar texto). |
| **Presentación conjunta en clase** | [`presentations/learnh-vrp-dyn/`](presentations/learnh-vrp-dyn/) | Replicación de Arnau, Juan & Serra (2018) sobre 30 instancias CVRPLIB ([`paper.pdf`](presentations/learnh-vrp-dyn/paper.pdf), [`presentation.pdf`](presentations/learnh-vrp-dyn/presentation.pdf), código Python + Numba). |
| **Núcleo reutilizable SOLID** | [`shared/`](shared/) | Contratos e interfaces, aleatorización sesgada ($O(1)$ geométrica y triangular), *fetchers* de benchmarks, 11 paquetes de algoritmos/modelos y plantillas LaTeX. |
| **Seguimiento interno del equipo** | [`TODO.md`](TODO.md) · [`exercises.md`](exercises.md) | Checklist de estado y desglose sub-tarea a sub-tarea de las 29 actividades del Drive 2026–27. |

---

## Índice de actividades por tema del curso

Todas las actividades están ordenadas exactamente según el temario del curso (*Drive 2026–27*). Cada artículo PDF tiene **3 páginas exactas**, incluye formulación matemática, pseudocódigo, sección de implementación con código Python real, tablas de resultados y figuras a 300 DPI.

| Tema | Act. | Título / Contenido | Responsable | Carpeta (código y resultados) | Artículo PDF |
|------|------|--------------------|-------------|-------------------------------|--------------|
| **01a** | Act. 1 | Markowitz Portfolio Optimization (QP con OSQP y HiGHS en `port1`–`port5`) | Erik Chao | [`01a/portfolio-qp/`](01a/portfolio-qp/) | [`paper.pdf`](01a/portfolio-qp/report/paper.pdf) |
| **01b** | Act. 2 | Greedy Nearest-Neighbor Heuristics para TSP (TSPLIB95) | Borja Albert Gramaje | [`01b/greedy-tsp/`](01b/greedy-tsp/) | [`paper.pdf`](01b/greedy-tsp/report/paper.pdf) |
| **01d** | Act. 3 | Tutorial sobre Modern X-Heuristics (Juan et al. 2023; Solano 2025) | Erik Chao | [`01d/x-heuristics-review/`](01d/x-heuristics-review/) | [`paper.pdf`](01d/x-heuristics-review/report/paper.pdf) |
| **02a** | Act. 4 | Random Search y Greedy para 0-1 Knapsack (Pisinger `f1`–`f10`) | Erik Chao | [`02a/knapsack-rs-greedy/`](02a/knapsack-rs-greedy/) | [`paper.pdf`](02a/knapsack-rs-greedy/report/paper.pdf) |
| **02b** | Act. 5 | Parallel Clarke & Wright Savings (CWS) para CVRP (13 CVRPLIB) | Borja Albert Gramaje | [`02b/cws-vrp/`](02b/cws-vrp/) | [`paper.pdf`](02b/cws-vrp/report/paper.pdf) |
| **03a** | Act. 6 | Análisis de Biased Randomization (Grasas et al. 2017) + código CWS vs. BR-CWS | Borja Albert Gramaje | [`03a/bra-analysis/`](03a/bra-analysis/) | [`paper.pdf`](03a/bra-analysis/report/paper.pdf) |
| **03a** | Act. 7 | BRA mejorado para TSP ($O(1)$, inicio rotatorio) + Opcionales TSPLIB95 y 0-1 Knapsack | Borja Albert Gramaje | [`03a/bra-tsp/`](03a/bra-tsp/) | [`paper.pdf`](03a/bra-tsp/report/paper.pdf) |
| **03a** | Act. 8 | Revisión bibliográfica reproducible de BRA (OpenAlex) + 2 resúmenes y diapositivas | Erik Chao | [`03a/bra-literature/`](03a/bra-literature/) | [`paper.pdf`](03a/bra-literature/report/paper.pdf) · [slides](03a/bra-literature/report/) |
| **03c** | Act. 9 | Implementación de artículo: SR-GCWS-CS (Juan et al. 2010/2011) con Cache y Geometric Splitting | Borja Albert Gramaje | [`03c/bra-selected-app/`](03c/bra-selected-app/) | [`paper.pdf`](03c/bra-selected-app/report/paper.pdf) |
| **04** | Act. 10 | GRASP y BR-GRASP con 2-opt para TSP + Opcionales (`stochasticTwoOpt`, TSPLIB95) | Borja Albert Gramaje | [`04/grasp-tsp/`](04/grasp-tsp/) | [`paper.pdf`](04/grasp-tsp/report/paper.pdf) |
| **04** | Act. 11 | Parallel Juan Savings (PJS), GRASP-PJS y BR-GRASP-PJS para TOP (15 Chao) | Borja Albert Gramaje | [`04/pjs-top/`](04/pjs-top/) | [`paper.pdf`](04/pjs-top/report/paper.pdf) |
| **05** | Act. 12 | Double-Bridge ILS + SA para TSP + Opcionales (Lourenço et al., TSPLIB95) | Borja Albert Gramaje | [`05/ils-tsp/`](05/ils-tsp/) | [`paper.pdf`](05/ils-tsp/report/paper.pdf) |
| **05** | Act. 13 | Tabu Search para TSP (Baseline STM + Adaptive-TS con LTM y Path Relinking) | Borja Albert Gramaje | [`05/ts-tsp/`](05/ts-tsp/) | [`paper.pdf`](05/ts-tsp/report/paper.pdf) |
| **05** | Act. 13 (Opc.) | Resumen crítico del tutorial INFORMS sobre Tabu Search (Manuel Laguna) | Borja Albert Gramaje | [`05/ts-tsp/`](05/ts-tsp/) | [`informs_ts_summary.pdf`](05/ts-tsp/report/informs_ts_summary.pdf) |
| **05** | Act. 14 | ILS-ESP, IG y RandIG para PFSP (90 Taillard) + Opcionales (agentes paralelos, Numba) | Erik Chao | [`05/pfsp-neh/`](05/pfsp-neh/) | [`paper.pdf`](05/pfsp-neh/report/paper.pdf) |
| **06** | Act. 15 | Hybrid BR-ILS para CVRP (SA vs. Demon/Credit sin parámetros + RouteCache) | Borja Albert Gramaje | [`06/grasp-ils-bra/`](06/grasp-ils-bra/) | [`paper.pdf`](06/grasp-ils-bra/report/paper.pdf) |
| **07** | Act. 16 | Monte Carlo y DES en la práctica: Raychaudhuri (2008) y White & Ingalls (2015) | Erik Chao | [`07/sim-intro-summary/`](07/sim-intro-summary/) | [`paper.pdf`](07/sim-intro-summary/report/paper.pdf) |
| **07** | Act. 17 | Input Modeling (Biller & Nelson 2002; Law 2011) + ajuste de distribuciones (Excel + Python) | Erik Chao | [`07/input-modeling/`](07/input-modeling/) | [`paper.pdf`](07/input-modeling/report/paper.pdf) |
| **07** | Act. 18 | Simulación Monte Carlo en hoja de cálculo (librería, Excel + Python + CRN) | Erik Chao | [`07/mcs-spreadsheet/`](07/mcs-spreadsheet/) | [`paper.pdf`](07/mcs-spreadsheet/report/paper.pdf) |
| **07** | Act. 19 | DES en SimPy (servidores paralelos y reentrada) + DEH (Juan et al. 2020) | Erik Chao | [`07/des-simulation/`](07/des-simulation/) | [`paper.pdf`](07/des-simulation/report/paper.pdf) |
| **08** | Act. 20 | Simheurística Sim-ILS para PFSP estocástico (Juan et al. 2022; Castaneda et al. 2022) | Erik Chao | [`08/simheuristics/`](08/simheuristics/) | [`paper.pdf`](08/simheuristics/report/paper.pdf) |
| **09** | Act. 21 | Sim-Learnheuristic para TOP estocástico contextual (Tobar-Fernández et al. 2026) | Erik Chao | [`09/learnheuristics/`](09/learnheuristics/) | [`paper.pdf`](09/learnheuristics/report/paper.pdf) |
| **10** | Act. 22a | Self-Learning BR-DEH para RCPSP en PSPLIB completo (1560 instancias, Martin et al. 2024) | Erik Chao | [`10/deh/`](10/deh/) | [`paper.pdf`](10/deh/report/paper.pdf) |
| **11** | Act. 22b | Agile Optimization para Multi-Source TOP (56 instancias, Neroni et al. 2025) | Erik Chao | [`11/agile-optimization/`](11/agile-optimization/) | [`paper.pdf`](11/agile-optimization/report/paper.pdf) |
| **12** | Act. 23 | GA para One-Max (propio + DEAP `eaSimple`) y *fine-tuning* | Erik Chao | [`12/ga-onemax/`](12/ga-onemax/) | [`paper.pdf`](12/ga-onemax/report/paper.pdf) |
| **12** | Act. 24 | GA para 0-1 Knapsack (`Knapsack_GA.py`, Pisinger `f1`–`f10` y aplicaciones) | Erik Chao | [`12/ga-knapsack/`](12/ga-knapsack/) | [`paper.pdf`](12/ga-knapsack/report/paper.pdf) |
| **12** | Act. 25 | GA con DEAP para Portfolio Optimization (`POP_GA_DEAP.py`, vs. OSQP y aplicaciones) | Erik Chao | [`12/ga-portfolio/`](12/ga-portfolio/) | [`paper.pdf`](12/ga-portfolio/report/paper.pdf) |
| **13**\* | Act. 26 | GA elitista con DEAP para TSP (*fine-tuning* y escalado multi-semilla) | Borja Albert Gramaje | [`11/ga-tsp/`](11/ga-tsp/) | [`paper.pdf`](11/ga-tsp/report/paper.pdf) |
| **13**\* | Act. 27 | GA con DEAP para m-VRP + Opcional CVRP (penalización de Lagrange y BR-CWS seeding) | Borja Albert Gramaje | [`11/ga-vrp-deap/`](11/ga-vrp-deap/) | [`paper.pdf`](11/ga-vrp-deap/report/paper.pdf) |
| **13**\* | Act. 28 | GA propio sin DEAP para CVRP (tasa y operadores de cruce) | Borja Albert Gramaje | [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) | [`paper.pdf`](11/ga-cvrp-custom/report/paper.pdf) |
| **13**\* | Act. 28 (Ext.) | Extensión Drive Diap. 51: GA elitista DEAP + BR-PJS Seeding y LS para TOP | Borja Albert Gramaje | [`11/ga-top-deap/`](11/ga-top-deap/) | [`paper.pdf`](11/ga-top-deap/report/paper.pdf) |

> **\* Nota sobre la carpeta `11/`:** en la numeración inicial del curso, *Genetic Algorithms II* era el tema `11` y al desdoblarse *Learnheuristics / DEH / Agile Optimization* en `09`, `10` y `11` (Drive 2026–27) pasó a ser el **Tema 13**. Las cuatro carpetas `11/ga-*` conservan su ruta original para preservar enlaces e imports, mientras que `11/agile-optimization/` corresponde al **Tema 11**; en [`informe_borja_erik.pdf`](informe_borja_erik.pdf) cada artículo aparece bajo su tema oficial (`Topic 11` y `Topic 13`).

---

## Cómo está organizada la información

### Arquitectura del código

```mermaid
flowchart LR
  Data["shared/data/<br/>fetchers CLI -> data/ (git-ignored)"] -.-> Core
  Core["shared/core/ & shared/paper/<br/>Protocolos SOLID · BiasedSampler · Plotting · LaTeX"] --> Alg["shared/algorithms/ (11 dominios)<br/>tsp · vrp · top · ga · knapsack · portfolio<br/>pfsp · simulation · stochastic_top · rcpsp · mstop"]
  Alg --> A["Actividades Borja (A)<br/>01b · 02b · 03a · 03c · 04 · 05 · 06 · 11/ga-*"]
  Alg --> B["Actividades Erik (B)<br/>01a · 01d · 02a · 03a · 05 · 07 · 08 · 09 · 10 · 11/agile · 12"]
  Alg -.-> Tests["tests/<br/>78 tests offline (pytest) + ruff"]
  A --> Report["informe_borja_erik.pdf<br/>(105 págs. vía icso_report.sty)"]
  B --> Report
```

### Estructura de carpetas

```text
work-papers/
├── informe_borja_erik.pdf        # Informe conjunto listo para entrega (105 págs.)
├── informe_borja_erik.tex        # Ensamblador LaTeX que importa cada report/paper.tex
├── README.md                     # Esta guía de navegación y arquitectura
├── TODO.md                       # Checklist interna de tareas del equipo
├── exercises.md                  # Desglose completo de las 29 actividades (Drive 2026–27)
├── AGENTS.md                     # Convenciones SOLID, estilo de papers y reglas del repositorio
├── requirements.txt              # Dependencias únicas del entorno virtual .venv
├── pyproject.toml                # Configuración de pytest y ruff
├── shared/
│   ├── core/                     # Interfaces, BiasedSampler (O(1) geométrico/triangular), SolveResult, CSV, plotting
│   ├── data/                     # Descargadores reproducibles (TSPLIB, CVRPLIB, Chao TOP, OR-Library, Pisinger, Taillard, PSPLIB)
│   ├── algorithms/               # Modelos inmutables, parsers, gráficas y algoritmos reutilizables por dominio:
│   │   ├── tsp/                  #   TSP (modelos, parser TSPLIB95, 2-opt, double-bridge, plotting)
│   │   ├── vrp/                  #   CVRP (modelos, parser CVRPLIB, Parallel CWS, 2-opt, RouteCache, plotting)
│   │   ├── top/                  #   TOP (modelos, parser Chao, PJS, búsqueda local VND, plotting)
│   │   ├── ga/                   #   Utilidades DEAP (elitismo)
│   │   ├── knapsack/             #   0-1 Knapsack (modelos, Pisinger, DP exacta, greedy, random search)
│   │   ├── portfolio/            #   Markowitz QP (modelos, OR-Library/rpop, OSQP, HiGHS, frontera)
│   │   ├── pfsp/                 #   PFSP (modelos, Taillard, NEH, kernels Numba, ILS-ESP/IG, DES, DEH, Sim-ILS)
│   │   ├── simulation/           #   MCS, ajuste de distribuciones (AIC/KS/AD), colas SimPy, utilidades gráficas
│   │   ├── stochastic_top/       #   TOP estocástico contextual y GRASP/sim-learnheuristic
│   │   ├── rcpsp/                #   RCPSP (modelos, parser PSPLIB, kernels Numba, SL-BR-DEH)
│   │   └── mstop/                #   Multi-Source TOP y optimización ágil
│   └── paper/
│       ├── icso_paper.sty        # Plantilla LaTeX monocroma (3 págs., estilo MDPI Algorithms)
│       └── icso_report.sty       # Plantilla de ensamblaje del informe conjunto (índice + citas aisladas)
├── 01a/ ... 12/                  # Una subcarpeta autocontenida por actividad (ver abajo)
├── presentations/
│   └── learnh-vrp-dyn/           # Presentación conjunta: Arnau, Juan & Serra (2018) sobre 30 CVRPLIB
├── tests/                        # 8 suites pytest (78 casos offline) + mini-fixtures en tests/fixtures/
└── data/                         # [git-ignored] Benchmarks descargados mediante shared.data.fetch
```

### Anatomía de cada carpeta de actividad

Todas las carpetas `<tema>/<actividad>/` siguen el mismo convenio para facilitar la inspección:

```text
<tema>/<actividad>/
├── main.py                       # Script reproducible (semillas fijas; genera results/ y figures/)
├── src/                          # Lógica específica de la actividad (lo reutilizable vive en shared/algorithms/)
├── results/                      # Tablas experimentales exportadas (*.csv)
├── figures/                      # Figuras a 300 DPI (*.png) incluidas en el artículo
├── report/
│   ├── paper.tex                 # Fuente LaTeX (importa ../../../shared/paper/icso_paper)
│   └── paper.pdf                 # PDF compilado (exactamente 3 páginas)
└── todo.md                       # Especificación y notas de la actividad
```

---

## Reproducibilidad y ejecución local

### 1. Entorno Python y descarga de benchmarks

Los datasets públicos no se suben a Git (para mantener el repositorio ligero), pero se descargan automáticamente con un único comando y también al vuelo desde cada parser:

```bash
git clone https://github.com/b0rxx/muceim-heuristics-work.git && cd muceim-heuristics-work
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m shared.data.fetch --all   # descarga TSPLIB, CVRPLIB, TOP, OR-Library, Pisinger, Taillard y PSPLIB en data/
```

### 2. Verificación rápida (100% offline)

La suite de pruebas usa *mini-fixtures* autocontenidos en `tests/fixtures/` y valida contratos, modelos, parsers y algoritmos sin conexión a internet:

```bash
.venv/bin/pytest -v
.venv/bin/ruff check shared tests 01a 01b 01d 02a 02b 03a 03c 04 05 06 07 08 09 10 11 12
```

### 3. Re-ejecutar una actividad o recompilar informes

- **Re-ejecutar un experimento** (regenera `results/*.csv` y `figures/*.png`):
  ```bash
  .venv/bin/python 04/pjs-top/main.py
  .venv/bin/python 05/pfsp-neh/main.py
  ```
- **Recompilar un paper individual** (requiere [Tectonic](https://tectonic-typesetting.github.io)):
  ```bash
  tectonic 04/pjs-top/report/paper.tex
  ```
- **Recompilar el informe conjunto de 105 páginas**:
  ```bash
  tectonic informe_borja_erik.tex
  ```

---

## Autores

- **Borja Albert Gramaje** ([@b0rxx](https://github.com/b0rxx))
- **Erik Chao**

Máster MUCEIM · Universitat Politècnica de València (UPV).
