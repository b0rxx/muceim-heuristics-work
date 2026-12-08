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
    <img src="https://img.shields.io/badge/pytest-8%2F8_passing-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest" />
    <img src="https://img.shields.io/badge/Ruff-0_errors-242424?style=flat-square&logo=ruff&logoColor=white" alt="Ruff" />
  </p>

  <p>
    Código SOLID, benchmarks y artículos de 3 páginas (formato ICSO-UPV / MDPI) para <strong>Heuristic Algorithms in Transport and Finance</strong>.<br />
    Un único <code>.venv</code> compartido, un núcleo común en <code>shared/</code> y <strong>15 papers PDF</strong> listos para entrega en PoliformaT (31/12/2026).
  </p>
</div>

---

## Índice

- [Estado y reparto](#estado-y-reparto)
- [Actividades completadas (Compañero A)](#actividades-completadas-compañero-a)
- [Pendientes](#pendientes)
- [Cómo funciona la arquitectura](#cómo-funciona-la-arquitectura)
- [Estructura](#estructura)
- [Primeros pasos](#primeros-pasos)
- [Tareas habituales](#tareas-habituales)
- [Autor](#autor)

## Estado y reparto

El trabajo de la asignatura (Prof. Dr. Angel A. Juan) reúne **29 actividades** en 17 bloques de Drive (curso 2026–27) repartidas en un equipo de 2 personas. El checklist detallado sub-tarea a sub-tarea vive en [`exercises.md`](exercises.md).

| Perfil | Bloques | Estado | Entregables listos | Pendiente |
| :--- | :--- | :--- | :--- | :--- |
| **Compañero A** (`@b0rxx`) | `A1` TSP · `A2` VRP/TOP/BRA · `A3` GA Rutas | Programación y papers al **100%** | **14 proyectos SOLID** + **15 papers PDF** (3 págs., 0 `Overfull \hbox`), incluidos todos los opcionales de programación y el resumen INFORMS | Feedback obligatorio Act. 25 + 2 presentaciones opcionales |
| **Compañero B** | `B1` Mochila/Carteras/GA · `B2` PFSP/Simulación/SimH · `B3` LH/DEH/Agile | **0 / 16** | — | 16 actividades (ver tabla de pendientes) |
| **Trabajo previo** | [`learnh-vrp-dyn/`](learnh-vrp-dyn/) | **Completado** | Replicación de Arnau, Juan & Serra (2018) sobre 30 instancias CVRPLIB (+ Numba) | — |

## Actividades completadas (Compañero A)

Todos los papers están compilados a **3 páginas exactas** sin desbordamientos y con sus secciones opcionales etiquetadas explícitamente como `Optional Activity`.

### Bloque A1 — TSP

| Act. | Carpeta | Algoritmo y opcionales incluidos | Resultado clave | Paper PDF |
| :--- | :--- | :--- | :--- | :--- |
| Act. 2 | [`01b/greedy-tsp/`](01b/greedy-tsp/) | Nearest Neighbor single-start y multi-start en 7 TSPLIB95 (`burma14`–`ch150`) | Gap medio **23.50% → 14.33%** (37.7 ms) | [`paper.pdf`](01b/greedy-tsp/report/paper.pdf) |
| Act. 7 | [`03a/bra-tsp/`](03a/bra-tsp/) | BRA-TSP (rotación de inicio, barrido $\beta$, $O(1)$ 24$\times$ más rápido) + **Opt. 1** (TSPLIB95) + **Opt. 2** (BRA en **0-1 Knapsack**) | TSP **22.49% → 11.13%**; Knapsack **0.60% → 0.01%** (5/6 exactos) | [`paper.pdf`](03a/bra-tsp/report/paper.pdf) |
| Act. 10 | [`04/grasp-tsp/`](04/grasp-tsp/) | Review Ferone et al. (9/10) + GRASP + **Opts. 1–3** (`stochasticTwoOpt`, 2-opt $O(1)$-delta, BR-GRASP, 5 TSPLIB95) | Gap medio **49.91% → 0.59%** (**0.00%** en `bayg29`, `berlin52`) | [`paper.pdf`](04/grasp-tsp/report/paper.pdf) |
| Act. 12 | [`05/ils-tsp/`](05/ils-tsp/) | Review Lourenço et al. (9.5/10) + ILS *double-bridge* + lógica `stochasticTwoOpt` + **Opts. 1–2** (2-opt + SA) | Gap medio **0.23%** (**0.00%** en `bayg29`, `berlin52`, `kroA100`) | [`paper.pdf`](05/ils-tsp/report/paper.pdf) |
| Act. 13 | [`05/ts-tsp/`](05/ts-tsp/) | Tabu Search basado en aristas + aspiración global en 5 TSPLIB95 | Gap medio **3.65%** en 257 ms (`eil51`: **0.94%**) | [`paper.pdf`](05/ts-tsp/report/paper.pdf) |
| Act. 13 *(Opt.)* | [`05/ts-tsp/`](05/ts-tsp/) | **Opcional Diap. 37**: resumen crítico del tutorial INFORMS sobre Tabu Search (Manuel Laguna, min. 00:00–65:16, sin Scatter Search) | 4 pilares de memoria adaptativa + puente con `tabu_tsp.py` | [`informs_ts_summary.pdf`](05/ts-tsp/report/informs_ts_summary.pdf) |

### Bloque A2 — VRP, TOP y Biased Randomization

| Act. | Carpeta | Algoritmo y opcionales incluidos | Resultado clave | Paper PDF |
| :--- | :--- | :--- | :--- | :--- |
| Act. 5 | [`02b/cws-vrp/`](02b/cws-vrp/) | Clarke & Wright Savings paralelo en 13 CVRPLIB frente a la tabla JORS | Coincidencia exacta con JORS; gap medio **5.21%** (1.89 ms) | [`paper.pdf`](02b/cws-vrp/report/paper.pdf) |
| Act. 6 | [`03a/bra-analysis/`](03a/bra-analysis/) | Análisis comentado de Grasas et al. (2017) + experimento CWS vs. BR-CWS ($\beta \in \{0.15, 0.30, 0.50\}$) vs. Uniforme | BR mejora **+2.77% a +5.02%**; Uniforme empeora **−97% a −155%** | [`paper.pdf`](03a/bra-analysis/report/paper.pdf) |
| Act. 9 | [`03c/bra-selected-app/`](03c/bra-selected-app/) | Implementación propia de **SR-GCWS-CS** (Juan et al., 2010/2011) con `RouteCache` (`frozenset`) + 2-opt intra-ruta | Gap medio **6.24% → 2.98% → 2.25%** en 521 ms (<1.9% overhead) | [`paper.pdf`](03c/bra-selected-app/report/paper.pdf) |
| Act. 11 | [`04/pjs-top/`](04/pjs-top/) | PJS ($\alpha=0.7$, barrido $\alpha^*$) + BR-PJS + **Opts. 1–2** (**GRASP-PJS** y **BR-GRASP-PJS** con VND TOP) en 15 Chao TOP | Gap medio **14.94% → 7.04% → 2.47% → 2.30%** (**9/15 BKS exactos**) | [`paper.pdf`](04/pjs-top/report/paper.pdf) |
| Act. 15 | [`06/grasp-ils-bra/`](06/grasp-ils-bra/) | Híbrido **BR-ILS** (*destroy-and-repair* BR + VND 2-opt/relocate/swap + SA) con ablación en 7 CVRPLIB | Gap medio **5.60% → 3.37% → 1.98%** en 109 ms (**2.43$\times$ más rápido**) | [`paper.pdf`](06/grasp-ils-bra/report/paper.pdf) |

### Bloque A3 — Algoritmos Genéticos para rutas

| Act. | Carpeta | Algoritmo y opcionales incluidos | Resultado clave | Paper PDF |
| :--- | :--- | :--- | :--- | :--- |
| Act. 26 | [`11/ga-tsp/`](11/ga-tsp/) | GA DEAP con `eaSimpleWithElitism` (`bayg29`, `berlin52`), *fine-tuning* y escalado paralelo 1–12 semillas | Gap `bayg29` **9.75% → 0.75%**; óptimo **1,610** con 2 semillas (0.92 s) | [`paper.pdf`](11/ga-tsp/report/paper.pdf) |
| Act. 27 | [`11/ga-vrp-deap/`](11/ga-vrp-deap/) | GA DEAP m-VRP con separadores (`bayg29`) + **Opt. CVRP (Diap. 42)** con **Prins Optimal Split** en CVRPLIB | m-VRP **−9.3%** ruta máx.; DEAP-CVRP **5.90%** gap (bate CWS en `A-n32-k5`, `B-n35-k5`) | [`paper.pdf`](11/ga-vrp-deap/report/paper.pdf) |
| Act. 28 | [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) | GA sin DEAP para CVRP (`solve-vrp-25.py`), tasa de cruce y comparación 2-Point vs. OX vs. Route-Exchange | Order-Split OX reduce coste **−18.3%** frente a 2-Point en `A-n32-k5` | [`paper.pdf`](11/ga-cvrp-custom/report/paper.pdf) |
| Act. 28 *(Ext.)* | [`11/ga-top-deap/`](11/ga-top-deap/) | **Extensión Drive Diap. 51** (*DEAP sobre TOP*): GA DEAP Puro y Memético (`TOPLocalSearch`) en 11 Chao TOP | Gap medio **20.37% (PJS) → 12.06% (GA) → 7.45% (Memético)** (`p3.2.l`: 570/590) | [`paper.pdf`](11/ga-top-deap/report/paper.pdf) |

## Pendientes

### Compañero A (solo tareas no-programación)

- [ ] **Act. 25 (Diap. 53 — `Mandatory!!`)**: feedback breve del curso y nota autoevaluada de participación en clase (0–10) justificada.
- [ ] **Act. 6 (Diap. 20 — Opcional)**: presentación en clase sobre Grasas et al. (2017).
- [ ] **Act. 15 (Diap. 40 — Opcional)**: presentación en clase sobre el trabajo de BRAs.

### Compañero B (16 actividades)

| Act. | Código | Tema (Diap.) | Qué pide | Opcionales en slide |
| :--- | :--- | :--- | :--- | :--- |
| Act. 1 | `01a` | Optimization Modeling 101 (69) | Modelo QP de carteras (`port1`–`port5`) + frontera eficiente + paper 3 págs. | — |
| Act. 3 | `01d` | Modern X-Heuristics (16) | Artículo tutorial de 3 págs. (Juan 2023 + tesis Martín Solano 2025) | — |
| Act. 4 | `02a` | Random Search (47) | Random Search + Greedy en instancias Pisinger (Mochila) + paper 3 págs. | — |
| Act. 8 | `03a` | Biased-Randomized Algorithms (63) | Tabla Scopus/Scholar por área + resumen y 1 slide de 2 artículos | — |
| Act. 14 | `05` | ILS, TS & NEH PFSP (63) | Resolver 1 artículo PFSP de `selected papers` + paper 3 págs. | *(Opt. 1)* BR · *(Opt. 2)* PyPy/Numba |
| Act. 16 | `07` | Simulation Modeling 101 (15) | Resúmenes cortos: Raychaudhuri (2008) y White & Ingalls (2015) | — |
| Act. 17 | `07` | Simulation Modeling 101 (27) | Resúmenes Biller & Nelson (2002) y Law (2011) + ajuste de 3 distribuciones en Python | — |
| Act. 18 | `07` | Simulation Modeling 101 (34) | Hoja de cálculo Monte Carlo (pedido de libros) + informe corto | *(Opt.)* Vídeo Excel múltiples réplicas |
| Act. 19 | `07` | Simulation Modeling 101 (63) | Ejemplo DES (SimPy/Simio) + reproducir 1 artículo + paper 3 págs. | — |
| Act. 20 | `08` | Simheuristics Theory & Practice (67) | Resumir/puntuar 2 artículos + implementar 1 simheurística + paper 3 págs. | *(Opt.)* Presentación en clase |
| Act. 21 | `09` | Learnheuristics (21) | Resumir/puntuar 1 artículo + código Python/Julia + paper 3 págs. | — |
| Act. 22a | `10` | Discrete-Event Heuristics (8) | Resumir/puntuar 1 artículo DEH + código Python/Julia + paper 3 págs. | — |
| Act. 22b | `11` | Agile Optimization (16) | Resumir/puntuar 1 artículo Agile Opt. + código Python/Julia + paper 3 págs. | — |
| Act. 23 | `12` | Genetic Algorithms I (36) | Reproducir GA One-Max + *fine-tuning* + paper 3 págs. | — |
| Act. 24 | `12` | Genetic Algorithms I (45) | Reproducir `Knapsack_GA.py` + aplicaciones de Mochila + paper 3 págs. | — |
| Act. 25 | `12` | Genetic Algorithms I (53) | Reproducir `POP_GA_DEAP.py` + aplicaciones de Carteras + paper 3 págs. + **Feedback B** | — |

> **Cambios detectados en Drive 2026–27**: `09 Learnheuristics`, `10 DEH` y `11 Agile Optimization` son ahora 3 actividades separadas con código + paper de 3 páginas; en `12 Genetic Algorithms I`, las 3 actividades exigen paper de 3 páginas y las aplicaciones de Mochila y Carteras ya no son opcionales.

## Cómo funciona la arquitectura

```mermaid
flowchart LR
  Shared["shared/ (SOLID)<br/>core · tsp · vrp · top · ga · paper"] --> A1["A1 — TSP<br/>01b · 03a · 04 · 05"]
  Shared --> A2["A2 — VRP / TOP / BRA<br/>02b · 03a · 03c · 04 · 06"]
  Shared --> A3["A3 — GA Rutas<br/>11/ga-*"]
  Shared -.-> Tests["tests/ (pytest 8/8 + ruff)"]
```

- **Sin duplicación**: parsers TSPLIB95/CVRPLIB/Chao TOP, validación de factibilidad, `BiasedSampler` ($O(1)$ analítico y explícito), operadores 2-opt, `TOPLocalSearch`, `ea_simple_with_elitism` y la hoja de estilo LaTeX `icso_paper.sty` viven una sola vez en `shared/`.
- **Inyección de dependencias**: cada solver recibe sus estrategias (`BiasedSampler`, `LocalSearchOperator`, `CrossoverOperator`, `SavingsEdgeSelector`) por constructor, permitiendo comparar variantes deterministas, RCL y sesgadas sin tocar el motor base.
- **Reproducibilidad**: todas las corridas fijan semilla explícita, persisten resultados en `results/*.csv`, figuras a 300 DPI en `figures/*.png` y papers compilados en `report/*.pdf`.

## Estructura

```text
work-papers/
├── exercises.md                  # Checklist maestro de las 29 actividades (reparto A / B)
├── requirements.txt              # Dependencias únicas del .venv compartido
├── pyproject.toml                # Configuración de pytest y ruff
├── shared/
│   ├── core/                     # Protocolos SOLID, BiasedSampler, SolveResult, CSV y estilo de figuras
│   ├── tsp/                      # Modelos TSPLIB95, parser, 2-opt O(1)-delta y plotting
│   ├── vrp/                      # Modelos CVRP, parser CVRPLIB, Clarke & Wright y plotting
│   ├── top/                      # Modelos Chao TOP, parser, PJS, TOPLocalSearch (VND) y plotting
│   ├── ga/                       # ea_simple_with_elitism reutilizado por los solvers DEAP
│   └── paper/icso_paper.sty      # Plantilla LaTeX compartida estilo MDPI Algorithms (3 págs.)
├── data/
│   ├── tsp/                      # Instancias estándar TSPLIB95 (burma14 .. ch150)
│   └── top/                      # 15 instancias oficiales Chao et al. (p1, p2, p3)
├── 01b/ 02b/ 03a/ 03c/ 04/ 05/ 06/ 11/
│   └── <ejercicio>/              # src/, main.py, todo.md, results/, figures/, report/paper.{tex,pdf}
├── tests/                        # Suite pytest (núcleo compartido + bloques A1–A3 + opcionales)
└── learnh-vrp-dyn/               # Replicación Arnau, Juan & Serra (2018) + 30 instancias CVRPLIB
```

## Primeros pasos

### Requisitos

- Python 3.11+ (y `uv` o `pip`).
- Opcional: [Tectonic](https://tectonic-typesetting.github.io) si quieres recompilar los `.tex` (todos los PDFs ya vienen compilados).

### Instalación

```bash
git clone https://github.com/b0rxx/muceim-heuristics-work.git && cd muceim-heuristics-work
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Verificación en local

```bash
.venv/bin/pytest -v
.venv/bin/ruff check shared tests 01b 02b 03a 03c 04 05 06 11
```

## Tareas habituales

- **Re-ejecutar un ejercicio**: `.venv/bin/python 04/pjs-top/main.py` (actualiza `results/*.csv` y `figures/*.png`).
- **Recompilar un paper**: `tectonic 04/pjs-top/report/paper.tex` (o `05/ts-tsp/report/informs_ts_summary.tex`).
- **Añadir una actividad del Compañero B**: crear `<codigo>/<nombre>/` con `src/`, `main.py`, `todo.md`, `results/`, `figures/` y `report/paper.tex` importando `../../../shared/paper/icso_paper`, y marcarla en [`exercises.md`](exercises.md).
- **Mantener fuera del repo**: `slides/`, `slides-md/`, `*.pptx`, `.venv/`, cachés y temporales LaTeX ya están filtrados en [`.gitignore`](.gitignore).

## Autor

Hecho por **[@b0rxx](https://github.com/b0rxx)** (Compañero A) — Equipo TRA+LAB, Máster MUCEIM (UPV).
