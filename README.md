# Metaheuristic Optimization — TRA + LAB (MUCEIM · UPV)

Repositorio de código, experimentos computacionales y artículos tutoriales (3 páginas, formato MDPI *Algorithms* / ICSO-UPV) para la asignatura **Metaheuristic Optimization — Heuristic Algorithms in Transport and Finance** (Prof. Dr. Angel A. Juan, Máster MUCEIM, Universitat Politècnica de València).

- **Equipo:** 2 personas (**Compañero A** y **Compañero B**)
- **Total de actividades (Drive 2026–27):** **29 actividades** en 17 bloques (ver checklist completo en [`exercises.md`](exercises.md))
- **Fecha límite de entrega (PoliformaT):** **31/12/2026**
- **Principios de ingeniería:** Clean Code & SOLID (núcleo reutilizable en [`shared/`](shared/)), entorno único compartido `.venv`, tests automatizados (`pytest`: **8/8 passing**) y linting limpio (`ruff`: **0 errores**).

---

## Progreso global

| Bloque / Responsable | Estado | Entregables listos | Pendiente |
|---|---|---|---|
| **Compañero A** (`A1` TSP · `A2` VRP/TOP/BRA · `A3` GA Rutas) | ✅ **Programación + Papers 100%** | **14 proyectos SOLID** + **15 papers PDF** (3 págs., 0 `Overfull \hbox`), incluyendo **todos los opcionales de programación** y el resumen del tutorial INFORMS de Tabu Search | Feedback obligatorio Act. 25 + 2 presentaciones opcionales de clase |
| **Compañero B** (`B1` Mochila/Carteras/GA · `B2` Scheduling/Simulación/SimH · `B3` LH/DEH/Agile) | ⏳ **Pendiente (0 / 16)** | — | 16 actividades (ver tabla inferior y [`exercises.md`](exercises.md)) |
| **Trabajo previo** ([`learnh-vrp-dyn/`](learnh-vrp-dyn/)) | ✅ **Completado** | Replicación de Arnau, Juan & Serra (2018) sobre 30 instancias CVRPLIB (+ versión Numba) | — |

---

## Arquitectura del repositorio (SOLID)

Todos los ejercicios del Compañero A comparten un núcleo desacoplado en `shared/` siguiendo **Single Responsibility**, **Open/Closed** y **Dependency Inversion** (p. ej., inyección de `BiasedSampler`, `LocalSearchOperator`, `CrossoverOperator` y `SavingsEdgeSelector`):

```mermaid
flowchart LR
  subgraph CORE["shared/ (Núcleo SOLID)"]
    C1["core/<br/>interfaces, randomization,<br/>results, io, plotting"]
    C2["tsp/<br/>models, parser,<br/>local_search, plotting"]
    C3["vrp/<br/>models, parser,<br/>savings, plotting"]
    C4["top/<br/>models, parser,<br/>pjs, local_search, plotting"]
    C5["ga/<br/>elitism (DEAP)"]
    C6["paper/<br/>icso_paper.sty"]
  end

  CORE --> A1["Bloque A1 — TSP<br/>01b/greedy-tsp · 03a/bra-tsp<br/>04/grasp-tsp · 05/ils-tsp · 05/ts-tsp"]
  CORE --> A2["Bloque A2 — VRP / TOP / BRA<br/>02b/cws-vrp · 03a/bra-analysis<br/>03c/bra-selected-app · 04/pjs-top<br/>06/grasp-ils-bra"]
  CORE --> A3["Bloque A3 — GA Rutas (DEAP / Custom)<br/>11/ga-tsp · 11/ga-vrp-deap<br/>11/ga-cvrp-custom · 11/ga-top-deap"]
  CORE --> TST["tests/<br/>pytest (8/8) + ruff (0)"]
```

---

## Actividades completadas — Compañero A (15 papers PDF)

### Bloque A1 — Heurísticas y metaheurísticas para el TSP

| Act. | Tema / Carpeta | Contenido y opcionales incluidos | Resultado clave | Paper PDF (3 págs.) |
|---|---|---|---|---|
| **Act. 2** | [`01b/greedy-tsp/`](01b/greedy-tsp/) | Nearest Neighbor single-start y multi-start en 7 instancias TSPLIB95 (`burma14`–`ch150`) | Gap medio **23.50% → 14.33%** en 37.7 ms | [`paper.pdf`](01b/greedy-tsp/report/paper.pdf) |
| **Act. 7** | [`03a/bra-tsp/`](03a/bra-tsp/) | BRA-TSP (inicio rotatorio, barrido $\beta$, $O(1)$ log-formula 24$\times$ más rápido) + **Opcional 1** (TSPLIB95 vs. BKS) + **Opcional 2** (BRA en **0-1 Knapsack**) | TSP: **22.49% → 11.13%**; Knapsack: **0.60% → 0.01%** (5/6 exactos en 12.7 ms) | [`paper.pdf`](03a/bra-tsp/report/paper.pdf) |
| **Act. 10** | [`04/grasp-tsp/`](04/grasp-tsp/) | Review puntuado Ferone et al. (9/10) + GRASP + **Opcionales 1–3** (`stochasticTwoOpt`, 2-opt $O(1)$-delta, BR-GRASP, 5 TSPLIB95) | Gap medio **49.91% → 0.59%** (**0.00%** en `bayg29` y `berlin52`) | [`paper.pdf`](04/grasp-tsp/report/paper.pdf) |
| **Act. 12** | [`05/ils-tsp/`](05/ils-tsp/) | Review puntuado Lourenço et al. (9.5/10) + ILS *double-bridge* + lógica `stochasticTwoOpt` + **Opcionales 1–2** (2-opt + SA, 5 TSPLIB95) | Gap medio **0.23%** (**0.00%** exacto en `bayg29`, `berlin52` y `kroA100`) | [`paper.pdf`](05/ils-tsp/report/paper.pdf) |
| **Act. 13** | [`05/ts-tsp/`](05/ts-tsp/) | Tabu Search basado en aristas + aspiración global en 5 TSPLIB95 | Gap medio **3.65%** en 257 ms (`eil51`: **0.94%**) | [`paper.pdf`](05/ts-tsp/report/paper.pdf) |
| **Act. 13 (Opt.)** | [`05/ts-tsp/`](05/ts-tsp/) | **Opcional (Diap. 37):** Resumen crítico del tutorial INFORMS sobre Tabu Search (Prof. Manuel Laguna, min. 00:00–65:16, sin Scatter Search) | 4 pilares de memoria adaptativa + conexión con `tabu_tsp.py` | [`informs_ts_summary.pdf`](05/ts-tsp/report/informs_ts_summary.pdf) |

### Bloque A2 — Rutas de vehículos (VRP / TOP) y Biased Randomization

| Act. | Tema / Carpeta | Contenido y opcionales incluidos | Resultado clave | Paper PDF (3 págs.) |
|---|---|---|---|---|
| **Act. 5** | [`02b/cws-vrp/`](02b/cws-vrp/) | Heurística paralela Clarke & Wright Savings en 13 instancias CVRPLIB frente a tabla JORS | Coincidencia exacta a la centésima con JORS; gap medio **5.21%** en 1.89 ms | [`paper.pdf`](02b/cws-vrp/report/paper.pdf) |
| **Act. 6** | [`03a/bra-analysis/`](03a/bra-analysis/) | Análisis crítico de Grasas et al. (2017) + demostración CWS vs. BR-CWS ($\beta \in \{0.15, 0.30, 0.50\}$) vs. Uniforme | BR mejora **+2.77% a +5.02%**; Uniforme empeora **−97% a −155%** | [`paper.pdf`](03a/bra-analysis/report/paper.pdf) |
| **Act. 9** | [`03c/bra-selected-app/`](03c/bra-selected-app/) | Implementación propia de **SR-GCWS-CS** (Juan et al., 2010/2011) con `RouteCache` (`frozenset`) + 2-opt intra-ruta en 8 CVRPLIB | Gap medio **6.24% → 2.98% → 2.25%** en 521 ms (<1.9% sobrecoste de caché) | [`paper.pdf`](03c/bra-selected-app/report/paper.pdf) |
| **Act. 11** | [`04/pjs-top/`](04/pjs-top/) | PJS ($\alpha=0.7$ y barrido $\alpha^*$) + BR-PJS + **Opcionales 1–2** (**GRASP-PJS** y **BR-GRASP-PJS** con VND TOP) en 15 Chao TOP | Gap medio **14.94% → 7.04% → 2.47% → 2.30%** (**9/15 BKS exactos**, `p3.2.l` = 590/590) | [`paper.pdf`](04/pjs-top/report/paper.pdf) |
| **Act. 15** | [`06/grasp-ils-bra/`](06/grasp-ils-bra/) | Híbrido **BR-ILS** (*destroy-and-repair* BR + VND 2-opt/relocate/swap + SA) con ablación en 7 CVRPLIB | Gap medio **5.60% → 3.37% → 1.98%** en 109 ms (**2.43$\times$ más rápido** que BR-CWS) | [`paper.pdf`](06/grasp-ils-bra/report/paper.pdf) |

### Bloque A3 — Algoritmos Genéticos para rutas (`13 Genetic Algorithms II`)

| Act. | Tema / Carpeta | Contenido y opcionales incluidos | Resultado clave | Paper PDF (3 págs.) |
|---|---|---|---|---|
| **Act. 26** | [`11/ga-tsp/`](11/ga-tsp/) | GA DEAP con `eaSimpleWithElitism` (`bayg29`, `berlin52`), *fine-tuning* y escalado paralelo 1–12 semillas | Gap `bayg29` **9.75% → 0.75%**; óptimo exacto **1,610** con 2 semillas en 0.92 s | [`paper.pdf`](11/ga-tsp/report/paper.pdf) |
| **Act. 27** | [`11/ga-vrp-deap/`](11/ga-vrp-deap/) | GA DEAP m-VRP con separadores (`bayg29`) + **Opcional CVRP (Diap. 42)** con **Prins Optimal Split** en CVRPLIB | m-VRP: **−9.3%** ruta máx.; DEAP-CVRP: **5.90%** gap (mejora CWS en `A-n32-k5` y `B-n35-k5`) | [`paper.pdf`](11/ga-vrp-deap/report/paper.pdf) |
| **Act. 28** | [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) | GA sin DEAP para CVRP (`solve-vrp-25.py`), *fine-tuning* de tasa de cruce y comparación 2-Point vs. OX vs. Route-Exchange | Order-Split OX reduce coste **−18.3%** sobre 2-Point en `A-n32-k5` | [`paper.pdf`](11/ga-cvrp-custom/report/paper.pdf) |
| **Act. 28 (Ext.)** | [`11/ga-top-deap/`](11/ga-top-deap/) | **Extensión Drive Diap. 51** (*DEAP sobre variante TOP*): GA DEAP Puro y Memético (`TOPLocalSearch`) en 11 Chao TOP | Gap medio **20.37% (PJS) → 12.06% (GA) → 7.45% (Memético)** (`p3.2.l`: 570/590) | [`paper.pdf`](11/ga-top-deap/report/paper.pdf) |

---

## Lista de pendientes (`PENDING`)

### Pendientes del Compañero A (solo tareas no-programación)
- [ ] **[OBLIGATORIO — Act. 25, Diap. 53 (`Mandatory!!`)]** Redactar feedback personal del curso y autoevaluación de participación en clase (0–10) justificada.
- [ ] **[Opcional — Act. 6, Diap. 20]** Preparar presentación breve en clase sobre Grasas et al. (2017).
- [ ] **[Opcional — Act. 15, Diap. 40]** Preparar presentación de clase explicando el trabajo sobre BRAs.

### Pendientes del Compañero B (16 actividades)

> **Aviso de sincronización con Drive 2026–27:** los temas `09`, `10` y `11` ahora son **3 actividades independientes con código + paper de 3 páginas**, y en `12 Genetic Algorithms I` las tres actividades piden **paper de 3 páginas** (Knapsack y Portfolio ya no figuran como opcionales). El detalle completo por sub-tarea está en [`exercises.md`](exercises.md).

| Act. | Código | Tema (Diapositiva) | Entregable principal | Opcionales en slide |
|---|---|---|---|---|
| **Act. 1** | `01a` | Optimization Modeling 101 (Diap. 69) | Modelo QP de carteras (`port1`–`port5`, OR-Library) + frontera eficiente + paper 3 págs. | — |
| **Act. 3** | `01d` | Modern X-Heuristics (Diap. 16) | Artículo tutorial de 3 págs. sobre X-Heuristics (Juan 2023 + Martín Solano 2025) | — |
| **Act. 4** | `02a` | Random Search (Diap. 47) | Random Search + Greedy en instancias Pisinger de Mochila + paper 3 págs. | — |
| **Act. 8** | `03a` | Biased-Randomized Algorithms (Diap. 63) | Tabla Scopus/Scholar por área + resumen y 1 slide de 2 artículos | — |
| **Act. 14** | `05` | ILS, TS & NEH PFSP (Diap. 63) | Resolver 1 artículo PFSP de `selected papers` + paper 3 págs. | *(Opt. 1)* BR en PFSP · *(Opt. 2)* PyPy/Numba |
| **Act. 16** | `07` | Simulation Modeling 101 (Diap. 15) | Resúmenes cortos: Raychaudhuri (2008) y White & Ingalls (2015) | — |
| **Act. 17** | `07` | Simulation Modeling 101 (Diap. 27) | Resúmenes Biller & Nelson (2002) y Law (2011) + ajuste de 3 distribuciones en Python | — |
| **Act. 18** | `07` | Simulation Modeling 101 (Diap. 34) | Hoja de cálculo Monte Carlo (pedido de libros) + informe corto | *(Opt.)* Vídeo Excel múltiples réplicas |
| **Act. 19** | `07` | Simulation Modeling 101 (Diap. 63) | Ejemplo DES (SimPy/Simio) + reproducir 1 artículo + paper 3 págs. | — |
| **Act. 20** | `08` | Simheuristics Theory & Practice (Diap. 67) | Resumir/puntuar 2 artículos + implementar 1 simheurística + paper 3 págs. | *(Opt.)* Presentación en clase |
| **Act. 21** | `09` | Learnheuristics (Diap. 21) | Resumir/puntuar 1 artículo + código Python/Julia + paper 3 págs. | — |
| **Act. 22a** | `10` | Discrete-Event Heuristics (Diap. 8) | Resumir/puntuar 1 artículo DEH + código Python/Julia + paper 3 págs. | — |
| **Act. 22b** | `11` | Agile Optimization (Diap. 16) | Resumir/puntuar 1 artículo Agile Opt. + código Python/Julia + paper 3 págs. | — |
| **Act. 23** | `12` | Genetic Algorithms I (Diap. 36) | Reproducir GA One-Max + *fine-tuning* + paper 3 págs. | — |
| **Act. 24** | `12` | Genetic Algorithms I (Diap. 45) | Reproducir `Knapsack_GA.py` + aplicaciones de Mochila + paper 3 págs. | — |
| **Act. 25** | `12` | Genetic Algorithms I (Diap. 53) | Reproducir `POP_GA_DEAP.py` + aplicaciones de Carteras + paper 3 págs. + **Feedback obligatorio B** | — |

---

## Estructura de carpetas

| Ruta | Descripción |
|---|---|
| [`exercises.md`](exercises.md) | Checklist maestro de las 29 actividades, sub-tareas y reparto A/B |
| [`shared/`](shared/) | Núcleo Python SOLID (`core`, `tsp`, `vrp`, `top`, `ga`) y plantilla LaTeX [`icso_paper.sty`](shared/paper/icso_paper.sty) |
| [`data/`](data/) | Instancias estándar TSPLIB95 (`data/tsp/`) y Chao et al. TOP (`data/top/`) |
| [`01b/`](01b/) … [`11/`](11/) | Carpetas autocontenidas por ejercicio (`src/`, `main.py`, `todo.md`, `results/`, `figures/`, `report/`) |
| [`tests/`](tests/) | Suite `pytest` cubriendo núcleo compartido, bloques A1–A3 y extensiones opcionales |
| [`learnh-vrp-dyn/`](learnh-vrp-dyn/) | Replicación de Arnau, Juan & Serra (2018) + 30 instancias CVRPLIB reutilizadas por `shared/vrp/` |
| [`requirements.txt`](requirements.txt) · [`pyproject.toml`](pyproject.toml) | Dependencias del `.venv` compartido y configuración de `pytest` / `ruff` |

---

## Cómo reproducir

### 1. Crear el entorno compartido (`.venv`)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# o con uv:
# uv venv && uv pip install -r requirements.txt
```

### 2. Ejecutar tests y verificación de calidad

```bash
.venv/bin/pytest -v
.venv/bin/ruff check shared tests 01b 02b 03a 03c 04 05 06 11
```

### 3. Re-ejecutar cualquier experimento

```bash
.venv/bin/python 01b/greedy-tsp/main.py
.venv/bin/python 02b/cws-vrp/main.py
.venv/bin/python 03a/bra-tsp/main.py
.venv/bin/python 04/pjs-top/main.py
.venv/bin/python 06/grasp-ils-bra/main.py
.venv/bin/python 11/ga-top-deap/main.py
```

### 4. Recompilar cualquier paper PDF (opcional, ya vienen compilados)

```bash
tectonic 04/pjs-top/report/paper.tex
```
