<div align="center">
  <a href="https://github.com/b0rxx">
    <img src="https://github.com/b0rxx.png" alt="b0rxx" width="120" />
  </a>

  <h1>muceim-heuristics-work</h1>
  <h3>Metaheuristic Optimization — TRA + LAB (MUCEIM · UPV)</h3>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11" />
    <img src="https://img.shields.io/badge/DEAP-1.4-2496ED?style=flat-square&logo=python&logoColor=white" alt="DEAP 1.4" />
    <img src="https://img.shields.io/badge/NumPy-2.4-013243?style=flat-square&logo=numpy&logoColor=white" alt="NumPy" />
    <img src="https://img.shields.io/badge/LaTeX-Tectonic-008080?style=flat-square&logo=latex&logoColor=white" alt="LaTeX Tectonic" />
    <img src="https://img.shields.io/badge/pytest-9%2F9_passing-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest" />
    <img src="https://img.shields.io/badge/Ruff-0_errors-242424?style=flat-square&logo=ruff&logoColor=white" alt="Ruff" />
  </p>

  <p>
    Código SOLID, benchmarks y artículos de 3 páginas (formato ICSO-UPV / MDPI) para <strong>Heuristic Algorithms in Transport and Finance</strong>.<br />
    Un único <code>.venv</code> compartido, un núcleo común en <code>shared/</code> y <strong>15 papers PDF</strong> listos para entrega en PoliformaT (31/12/2026).
  </p>
</div>

---

## Índice

- [Resumen de estado](#resumen-de-estado)
- [Presentaciones realizadas](#presentaciones-realizadas)
- [Checklist de tareas — Compañero A](#checklist-de-tareas--compañero-a)
- [Checklist de tareas — Compañero B](#checklist-de-tareas--compañero-b)
- [Tareas comunes y entrega final](#tareas-comunes-y-entrega-final)
- [Cómo funciona la arquitectura](#cómo-funciona-la-arquitectura)
- [Estructura](#estructura)
- [Primeros pasos](#primeros-pasos)
- [Tareas habituales](#tareas-habituales)
- [Autor](#autor)

## Resumen de estado

- **Compañero A (`@b0rxx`)** — **13/13 actividades + 2 papers extra = 15 PDFs** (`DONE` al 100% en programación, opcionales de programación y resumen INFORMS; solo quedan 3 tareas `PENDING` no-programación).
- **Compañero B** — **0/16 actividades** (`PENDING`; 16 actividades al desdoblar `09`, `10` y `11` en Drive 2026–27).
- **Presentaciones realizadas** — [`presentations/learnh-vrp-dyn/`](presentations/learnh-vrp-dyn/) (`DONE`, replicación Arnau, Juan & Serra 2018 sobre 30 CVRPLIB + Numba).

> El desglose sub-tarea a sub-tarea de las 29 actividades vive en [`exercises.md`](exercises.md).

## Presentaciones realizadas

- [x] **`DONE` · Learnheuristics en VRP con entradas dinámicas** · [`presentations/learnh-vrp-dyn/`](presentations/learnh-vrp-dyn/) · [`paper.pdf`](presentations/learnh-vrp-dyn/paper.pdf) — Replicación de Arnau, Juan & Serra (2018) (CWS voraz, BR-CWS, D-BR-CWS caja negra + regresión lineal + versión Numba sobre 30 instancias CVRPLIB).

## Checklist de tareas — Compañero A

### Bloque A1 — TSP

- [x] **`DONE` · Act. 2 (`01b`) — Greedy TSP** · [`01b/greedy-tsp/`](01b/greedy-tsp/) · [`paper.pdf`](01b/greedy-tsp/report/paper.pdf) — Nearest Neighbor single-start y multi-start en 7 TSPLIB95 (gap medio `23.50% -> 14.33%`).
- [x] **`DONE` · Act. 7 (`03a`) — BRA-TSP + Opcionales 1 y 2** · [`03a/bra-tsp/`](03a/bra-tsp/) · [`paper.pdf`](03a/bra-tsp/report/paper.pdf) — Inicio rotatorio, barrido de $\beta$, $O(1)$ log-formula ($24\times$), TSPLIB95 vs. BKS (`11.13%`) y **Opcional 2** BRA en **0-1 Knapsack** (`0.60% -> 0.01%`, 5/6 exactos).
- [x] **`DONE` · Act. 10 (`04`) — GRASP-TSP + Opcionales 1–3** · [`04/grasp-tsp/`](04/grasp-tsp/) · [`paper.pdf`](04/grasp-tsp/report/paper.pdf) — Review Ferone et al. (`9/10`), lógica oculta de `stochasticTwoOpt()`, 2-opt $O(1)$-delta y BR-GRASP en 5 TSPLIB95 (`49.91% -> 0.59%`, `0.00%` en `bayg29` y `berlin52`).
- [x] **`DONE` · Act. 12 (`05`) — ILS-TSP + Opcionales 1–2** · [`05/ils-tsp/`](05/ils-tsp/) · [`paper.pdf`](05/ils-tsp/report/paper.pdf) — Review Lourenço et al. (`9.5/10`), *double-bridge*, análisis de `stochasticTwoOpt()`, 2-opt + SA en 5 TSPLIB95 (gap medio `0.23%`, `0.00%` en `bayg29`, `berlin52` y `kroA100`).
- [x] **`DONE` · Act. 13 (`05`) — Tabu Search TSP** · [`05/ts-tsp/`](05/ts-tsp/) · [`paper.pdf`](05/ts-tsp/report/paper.pdf) — TS basado en aristas + aspiración global en 5 TSPLIB95 (gap medio `3.65%` en 257 ms).
- [x] **`DONE` · Act. 13 (`05`, Opcional Diap. 37) — Resumen tutorial INFORMS Tabu Search** · [`informs_ts_summary.pdf`](05/ts-tsp/report/informs_ts_summary.pdf) — Paper de 3 págs. resumiendo los 4 pilares de Manuel Laguna (min. 00:00–65:16, sin Scatter Search).

### Bloque A2 — VRP, TOP y Biased Randomization

- [x] **`DONE` · Act. 5 (`02b`) — Parallel CWS para CVRP** · [`02b/cws-vrp/`](02b/cws-vrp/) · [`paper.pdf`](02b/cws-vrp/report/paper.pdf) — Validación en 13 CVRPLIB con coincidencia exacta frente a la tabla JORS (gap medio `5.21%` en 1.89 ms).
- [x] **`DONE` · Act. 6 (`03a`) — Análisis artículo BRA + código ilustrativo** · [`03a/bra-analysis/`](03a/bra-analysis/) · [`paper.pdf`](03a/bra-analysis/report/paper.pdf) — Análisis de Grasas et al. (2017) y comparativa CWS vs. BR-CWS (`+2.77%` a `+5.02%`) vs. Uniforme (`-97%` a `-155%`).
  - [ ] **`PENDING` (Opcional)** — Preparar presentación en clase sobre el artículo.
- [x] **`DONE` · Act. 9 (`03c`) — SR-GCWS-CS (BRA de artículo)** · [`03c/bra-selected-app/`](03c/bra-selected-app/) · [`paper.pdf`](03c/bra-selected-app/report/paper.pdf) — Implementación SOLID de Juan et al. (2010/2011) con `RouteCache` + 2-opt intra-ruta en 8 CVRPLIB (`6.24% -> 2.25%`).
- [x] **`DONE` · Act. 11 (`04`) — PJS, GRASP-PJS y BR-GRASP-PJS para TOP** · [`04/pjs-top/`](04/pjs-top/) · [`paper.pdf`](04/pjs-top/report/paper.pdf) — Barrido $\alpha$, BR-PJS y **Opcionales 1–2** (`GRASP-PJS` `2.47%` y `BR-GRASP-PJS` `2.30%`, 9/15 BKS exactos en Chao TOP).
- [x] **`DONE` · Act. 15 (`06`) — BR-ILS híbrido para CVRP** · [`06/grasp-ils-bra/`](06/grasp-ils-bra/) · [`paper.pdf`](06/grasp-ils-bra/report/paper.pdf) — *Destroy-and-repair* BR + VND + SA con ablación en 7 CVRPLIB (`5.60% -> 1.98%` en 109 ms, $2.43\times$ más rápido que BR-CWS).
  - [ ] **`PENDING` (Opcional)** — Preparar presentación en clase sobre BRAs.

### Bloque A3 — Algoritmos Genéticos para rutas (`13 Genetic Algorithms II`)

- [x] **`DONE` · Act. 26 (`13`) — GA con DEAP para TSP** · [`11/ga-tsp/`](11/ga-tsp/) · [`paper.pdf`](11/ga-tsp/report/paper.pdf) — `eaSimpleWithElitism`, *fine-tuning* (`bayg29`: `9.75% -> 0.75%`) y escalado paralelo 1–12 semillas (`1,610` exacto con 2 semillas en 0.92 s).
- [x] **`DONE` · Act. 27 (`13`) — GA con DEAP para VRP + Opcional CVRP** · [`11/ga-vrp-deap/`](11/ga-vrp-deap/) · [`paper.pdf`](11/ga-vrp-deap/report/paper.pdf) — m-VRP con separadores (`-9.3%` ruta máx.) + **Opcional CVRP (Diap. 42)** con **Prins Optimal Split** en CVRPLIB (`5.90%` gap medio).
- [x] **`DONE` · Act. 28 (`13`) — GA sin DEAP para CVRP** · [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) · [`paper.pdf`](11/ga-cvrp-custom/report/paper.pdf) — `solve-vrp-25.py`, tasa de cruce y comparativa 2-Point vs. Order-Split OX (`-18.3%`) vs. Route-Exchange.
- [x] **`DONE` · Act. 28 (`13`, Extensión Drive Diap. 51) — GA con DEAP para TOP** · [`11/ga-top-deap/`](11/ga-top-deap/) · [`paper.pdf`](11/ga-top-deap/report/paper.pdf) — GA DEAP Puro (`12.06%`) y Memético con `TOPLocalSearch` (`7.45%` vs. `20.37%` PJS en 11 Chao TOP).

### Pendiente obligatorio del Compañero A

- [ ] **`PENDING` (OBLIGATORIO — Act. 25, `12` Diap. 53 `Mandatory!!`)** — Escribir feedback personal del curso y nota autoevaluada de participación en clase (0–10) justificada.

## Checklist de tareas — Compañero B

> **Cambios en Drive 2026–27**: `09 Learnheuristics`, `10 DEH` y `11 Agile Optimization` se desdoblaron en **3 actividades independientes** con código + paper de 3 págs.; en `12 Genetic Algorithms I`, las 3 actividades exigen **paper de 3 págs.** (Knapsack y Portfolio dejaron de ser opcionales).

### Bloque B1 — Modelado, Mochila, Carteras y GA I

- [ ] **`PENDING` · Act. 1 (`01a`, Diap. 69)** — Modelo QP de carteras (`port1`–`port5`, OR-Library), frontera eficiente y paper de 3 págs. + código.
- [ ] **`PENDING` · Act. 4 (`02a`, Diap. 47)** — Random Search y Greedy para instancias Pisinger (Mochila 0-1) + paper de 3 págs. + código.
- [ ] **`PENDING` · Act. 23 (`12`, Diap. 36)** — Reproducir GA One-Max + *fine-tuning* + paper de 3 págs.
- [ ] **`PENDING` · Act. 24 (`12`, Diap. 45)** — Reproducir `Knapsack_GA.py` + aplicaciones de Mochila + paper de 3 págs.
- [ ] **`PENDING` · Act. 25 (`12`, Diap. 53)** — Reproducir `POP_GA_DEAP.py` + aplicaciones de Carteras + paper de 3 págs. + **Feedback obligatorio B**.

### Bloque B2 — Scheduling (PFSP), Simulación y Simheurísticas

- [ ] **`PENDING` · Act. 14 (`05`, Diap. 63)** — Resolver 1 artículo PFSP de `selected papers` + paper de 3 págs.
  - [ ] **`PENDING` (Opcional 1)** — Mejorar con *biased randomization*.
  - [ ] **`PENDING` (Opcional 2)** — Acelerar código con PyPy o Numba.
- [ ] **`PENDING` · Act. 16 (`07`, Diap. 15)** — Resúmenes cortos de Raychaudhuri (2008) y White & Ingalls (2015).
- [ ] **`PENDING` · Act. 17 (`07`, Diap. 27)** — Resúmenes de Biller & Nelson (2002) y Law (2011) + ajuste de 3 distribuciones en Python.
- [ ] **`PENDING` · Act. 18 (`07`, Diap. 34)** — Hoja de cálculo Monte Carlo (pedido óptimo de libros) + informe corto.
  - [ ] **`PENDING` (Opcional)** — Truco de Excel del vídeo para múltiples réplicas.
- [ ] **`PENDING` · Act. 19 (`07`, Diap. 63)** — Ejemplo DES (SimPy/Simio) + reproducir 1 artículo + paper de 3 págs.
- [ ] **`PENDING` · Act. 20 (`08`, Diap. 67)** — Resumir/puntuar 2 artículos de simheurísticas + implementar 1 + paper de 3 págs.
  - [ ] **`PENDING` (Opcional)** — Presentación en clase.

### Bloque B3 — Bibliografía, Learnheuristics, DEH y Agile Optimization

- [ ] **`PENDING` · Act. 3 (`01d`, Diap. 16)** — Artículo tutorial de 3 págs. sobre X-Heuristics (Juan 2023 + tesis Martín Solano 2025).
- [ ] **`PENDING` · Act. 8 (`03a`, Diap. 63)** — Tabla Scopus/Scholar de *biased randomization* por área + resumen y 1 slide de 2 artículos.
- [ ] **`PENDING` · Act. 21 (`09`, Diap. 21)** — Resumir/puntuar 1 artículo de Learnheuristics + código Python/Julia + paper de 3 págs.
- [ ] **`PENDING` · Act. 22a (`10`, Diap. 8)** — Resumir/puntuar 1 artículo de DEH + código Python/Julia + paper de 3 págs.
- [ ] **`PENDING` · Act. 22b (`11`, Diap. 16)** — Resumir/puntuar 1 artículo de Agile Optimization + código Python/Julia + paper de 3 págs.

## Tareas comunes y entrega final

- [x] **`DONE`** — Plantilla LaTeX compartida estilo MDPI *Algorithms* ([`shared/paper/icso_paper.sty`](shared/paper/icso_paper.sty)).
- [x] **`DONE`** — Núcleo común SOLID en [`shared/`](shared/) con `pytest` (9/9 offline) y `ruff` (0 errores).
- [ ] **`PENDING`** — Feedback y autoevaluación obligatoria (Act. 25) de ambos integrantes.
- [ ] **`PENDING`** — Revisión cruzada A ↔ B para el examen oral.
- [ ] **`PENDING`** — Montaje del PDF unificado y entrega en PoliformaT antes del **31/12/2026**.

## Cómo funciona la arquitectura

```mermaid
flowchart LR
  Data["shared/data/<br/>fetchers CLI -> data/ (git-ignored)"] -.-> Core
  Core["shared/core + paper/<br/>SOLID · BiasedSampler · icso_paper"] --> Alg["shared/algorithms/<br/>tsp/ · vrp/ · top/ · ga/"]
  Alg --> A1["A1 — TSP<br/>01b · 03a · 04 · 05"]
  Alg --> A2["A2 — VRP / TOP / BRA<br/>02b · 03a · 03c · 04 · 06"]
  Alg --> A3["A3 — GA Rutas<br/>11/ga-*"]
  Alg -.-> Tests["tests/ (pytest 9/9 offline + ruff)"]
```

- **Sin duplicación**: contratos SOLID, `BiasedSampler` ($O(1)$ analítico y explícito), fetchers y `icso_paper.sty` viven en `shared/`; **cada problema/técnica agrupa sus modelos, parser, plotting y algoritmos reutilizables en su propia carpeta** dentro de `shared/algorithms/` (`tsp/`, `vrp/`, `top/`, `ga/`).
- **Guía para colaboradores y agentes**: consultar [`AGENTS.md`](AGENTS.md) antes de añadir nuevas actividades del Compañero B.
- **Inyección de dependencias**: cada solver recibe sus estrategias (`BiasedSampler`, `LocalSearchOperator`, `CrossoverOperator`, `SavingsEdgeSelector`) por constructor.
- **Reproducibilidad**: semillas fijas, salidas en `results/*.csv`, figuras a 300 DPI en `figures/*.png` y papers compilados en `report/*.pdf`.

## Estructura

```text
work-papers/
├── AGENTS.md                     # Guía de arquitectura, convenciones SOLID y reglas para A / B y agentes IA
├── exercises.md                  # Checklist detallado de las 29 actividades (reparto A / B)
├── requirements.txt              # Dependencias únicas del .venv compartido
├── pyproject.toml                # Configuración de pytest y ruff
├── shared/
│   ├── core/                     # Protocolos SOLID, BiasedSampler, SolveResult, CSV y plotting
│   ├── data/                     # Fetchers SOLID (TSP, CVRPLIB, TOP, Portfolio, Knapsack, PFSP) + CLI fetch.py
│   ├── algorithms/               # Una carpeta por problema/técnica (modelos, parsers, plotting y algoritmos)
│   │   ├── tsp/                  #   models.py, parser.py, plotting.py, local_search.py
│   │   ├── vrp/                  #   models.py, parser.py, plotting.py, savings.py
│   │   ├── top/                  #   models.py, parser.py, plotting.py, pjs.py, local_search.py
│   │   └── ga/                   #   elitism.py
│   └── paper/icso_paper.sty      # Plantilla LaTeX compartida estilo MDPI Algorithms (3 págs.)
├── data/                         # [git-ignored] Benchmarks descargados vía: python -m shared.data.fetch --all
├── 01b/ 02b/ 03a/ 03c/ 04/ 05/ 06/ 11/
│   └── <ejercicio>/              # src/, main.py, todo.md, results/, figures/, report/paper.{tex,pdf}
├── tests/                        # Suite pytest (9/9 offline usando tests/fixtures/)
└── presentations/
    └── learnh-vrp-dyn/           # Presentaciones realizadas: Arnau, Juan & Serra (2018) + 30 CVRPLIB
```

## Primeros pasos

### Requisitos

- Python 3.11+ (`uv` o `pip`).
- Opcional: [Tectonic](https://tectonic-typesetting.github.io) para recompilar los `.tex` (todos los PDFs ya están compilados).

### Instalación y descarga de datasets

```bash
git clone https://github.com/b0rxx/muceim-heuristics-work.git && cd muceim-heuristics-work
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m shared.data.fetch --all   # descarga TSP, CVRP, TOP, Portfolio, Knapsack y PFSP en data/
```

### Verificación en local (funciona 100% offline gracias a `tests/fixtures/`)

```bash
.venv/bin/pytest -v
.venv/bin/ruff check shared tests 01b 02b 03a 03c 04 05 06 11
```

## Tareas habituales

- **Descargar solo un bloque de datasets**: `.venv/bin/python -m shared.data.fetch --domain portfolio knapsack pfsp` (o `--domain tsp vrp top`). Los parsers además descargan al vuelo si falta alguna instancia.
- **Re-ejecutar un ejercicio**: `.venv/bin/python 04/pjs-top/main.py` (regenera `results/*.csv` y `figures/*.png`).
- **Recompilar un paper**: `tectonic 04/pjs-top/report/paper.tex` (o `05/ts-tsp/report/informs_ts_summary.tex`).
- **Añadir una actividad del Compañero B**: seguir [`AGENTS.md`](AGENTS.md), crear `<codigo>/<nombre>/` con `src/`, `main.py`, `todo.md`, `results/`, `figures/` y `report/paper.tex` importando `../../../shared/paper/icso_paper`, y marcarla aquí y en [`exercises.md`](exercises.md).
- **Mantener fuera del repo**: `data/`, `slides/`, `slides-md/`, `*.pptx`, `.venv/`, cachés y temporales LaTeX ya están excluidos en [`.gitignore`](.gitignore).

## Autor

Hecho por **[@b0rxx](https://github.com/b0rxx)** (Compañero A) — Equipo TRA+LAB, Máster MUCEIM (UPV).
