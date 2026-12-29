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
- [Checklist de tareas — Borja Albert Gramaje (A)](#checklist-de-tareas--borja-albert-gramaje-a)
- [Checklist de tareas — Erik Chao (B)](#checklist-de-tareas--erik-chao-b)
- [Tareas comunes y entrega final](#tareas-comunes-y-entrega-final)
- [Cómo funciona la arquitectura](#cómo-funciona-la-arquitectura)
- [Estructura](#estructura)
- [Primeros pasos](#primeros-pasos)
- [Tareas habituales](#tareas-habituales)
- [Autor](#autor)

## Resumen de estado

- **Borja Albert Gramaje (A, `@b0rxx`)** — **13/13 actividades + 2 papers extra = 15 PDFs** (`DONE` al 100% en programación, opcionales de programación y resumen INFORMS; solo quedan 3 tareas `PENDING` no-programación).
- **Erik Chao (B)** — **16/16 actividades con paper PDF** (B1, B2 y B3 completos; `PENDING` el feedback personal obligatorio de Act. 25 y los opcionales de vídeo/presentación).
- **Presentaciones realizadas** — [`presentations/learnh-vrp-dyn/`](presentations/learnh-vrp-dyn/) (Borja Albert Gramaje y Erik Chao; `DONE`, replicación Arnau, Juan & Serra 2018 sobre 30 CVRPLIB + Numba) y [`presentations/ao-uflp-iov/`](presentations/ao-uflp-iov/) (Borja Albert Gramaje; `DONE`, optimización ágil, Martins et al.).

> El desglose sub-tarea a sub-tarea de las 29 actividades vive en [`exercises.md`](exercises.md).

## Presentaciones realizadas

- [x] **`DONE` · Learnheuristics en VRP con entradas dinámicas** · [`presentations/learnh-vrp-dyn/`](presentations/learnh-vrp-dyn/) · [`paper.pdf`](presentations/learnh-vrp-dyn/paper.pdf) — Replicación de Arnau, Juan & Serra (2018) (CWS voraz, BR-CWS, D-BR-CWS caja negra + regresión lineal + versión Numba sobre 30 instancias CVRPLIB). Autores: **Borja Albert Gramaje y Erik Chao**.
- [x] **`DONE` · Optimización ágil para el UFLP en Internet de los vehículos** · [`presentations/ao-uflp-iov/`](presentations/ao-uflp-iov/) · [`paper.pdf`](presentations/ao-uflp-iov/paper.pdf) — Replicación de Martins et al. Autor: **Borja Albert Gramaje**.

## Checklist de tareas — Borja Albert Gramaje (A)

### Bloque A1 — TSP

- [x] **`DONE` · Act. 2 (`01b`) — Greedy TSP** · [`01b/greedy-tsp/`](01b/greedy-tsp/) · [`paper.pdf`](01b/greedy-tsp/report/paper.pdf) — Nearest Neighbor single-start y multi-start en 7 TSPLIB95 (gap medio `23.50% -> 14.33%`).
- [x] **`DONE` · Act. 7 (`03a`) — BRA-TSP + Opcionales 1 y 2** · [`03a/bra-tsp/`](03a/bra-tsp/) · [`paper.pdf`](03a/bra-tsp/report/paper.pdf) — Inicio rotatorio, barrido de $\beta$, $O(1)$ log-formula ($24\times$), TSPLIB95 vs. BKS (`11.13%`) y **Opcional 2** BRA en **0-1 Knapsack** (`0.60% -> 0.01%`, 5/6 exactos).
- [x] **`DONE` · Act. 10 (`04`) — GRASP-TSP + Opcionales 1–3** · [`04/grasp-tsp/`](04/grasp-tsp/) · [`paper.pdf`](04/grasp-tsp/report/paper.pdf) — Review Ferone et al. (`9/10`), lógica oculta de `stochasticTwoOpt()`, 2-opt $O(1)$-delta y BR-GRASP en 5 TSPLIB95 (`49.91% -> 0.59%`, `0.00%` en `bayg29` y `berlin52`).
- [x] **`DONE` · Act. 12 (`05`) — ILS-TSP + Opcionales 1–2** · [`05/ils-tsp/`](05/ils-tsp/) · [`paper.pdf`](05/ils-tsp/report/paper.pdf) — Review Lourenço et al. (`9.5/10`), *double-bridge*, análisis de `stochasticTwoOpt()`, 2-opt + SA en 5 TSPLIB95 (gap medio `0.23%`, `0.00%` en `bayg29`, `berlin52` y `kroA100`).
- [x] **`DONE` · Act. 13 (`05`) — Tabu Search TSP** · [`05/ts-tsp/`](05/ts-tsp/) · [`paper.pdf`](05/ts-tsp/report/paper.pdf) — Baseline STM basado en aristas (`3.65%`) + mejora **Adaptive-TS** (LTM frecuencias + Path Relinking, `1.61%`, `0.00%` en `bayg29`).
- [x] **`DONE` · Act. 13 (`05`, Opcional Diap. 37) — Resumen tutorial INFORMS Tabu Search** · [`informs_ts_summary.pdf`](05/ts-tsp/report/informs_ts_summary.pdf) — Paper de 3 págs. resumiendo los 4 pilares de Manuel Laguna (min. 00:00–65:16, sin Scatter Search).

### Bloque A2 — VRP, TOP y Biased Randomization

- [x] **`DONE` · Act. 5 (`02b`) — Parallel CWS para CVRP** · [`02b/cws-vrp/`](02b/cws-vrp/) · [`paper.pdf`](02b/cws-vrp/report/paper.pdf) — Validación en 13 CVRPLIB con coincidencia exacta frente a la tabla JORS (gap medio `5.21%` en 1.89 ms).
- [x] **`DONE` · Act. 6 (`03a`) — Análisis artículo BRA + código ilustrativo** · [`03a/bra-analysis/`](03a/bra-analysis/) · [`paper.pdf`](03a/bra-analysis/report/paper.pdf) — Análisis de Grasas et al. (2017) y comparativa CWS vs. BR-CWS (`+2.77%` a `+5.02%`) vs. Uniforme (`-97%` a `-155%`).
  - [ ] **`PENDING` (Opcional)** — Preparar presentación en clase sobre el artículo.
- [x] **`DONE` · Act. 9 (`03c`) — SR-GCWS-CS (BRA de artículo)** · [`03c/bra-selected-app/`](03c/bra-selected-app/) · [`paper.pdf`](03c/bra-selected-app/report/paper.pdf) — Implementación completa de Juan et al. (2010/2011): BR-CWS + `RouteCache` + 2-opt + **Geometric Splitting** en 8 CVRPLIB (`5.74% -> 1.95%`).
- [x] **`DONE` · Act. 11 (`04`) — PJS, GRASP-PJS y BR-GRASP-PJS para TOP** · [`04/pjs-top/`](04/pjs-top/) · [`paper.pdf`](04/pjs-top/report/paper.pdf) — Barrido $\alpha$, BR-PJS y **Opcionales 1–2** (`GRASP-PJS` `2.47%` y `BR-GRASP-PJS` `2.30%`, 9/15 BKS exactos en Chao TOP).
- [x] **`DONE` · Act. 15 (`06`) — BR-ILS híbrido para CVRP** · [`06/grasp-ils-bra/`](06/grasp-ils-bra/) · [`paper.pdf`](06/grasp-ils-bra/report/paper.pdf) — *Destroy-and-repair* BR + VND + SA (`1.98%`) y mejora **Demon/Credit (0 parámetros) + RouteCache** (`1.77%`, `0.18%` en `A-n55-k9`, `0.85%` en `A-n80-k10`).
  - [ ] **`PENDING` (Opcional)** — Preparar presentación en clase sobre BRAs.

### Bloque A3 — Algoritmos Genéticos para rutas (`13 Genetic Algorithms II`)

- [x] **`DONE` · Act. 26 (`13`) — GA con DEAP para TSP** · [`11/ga-tsp/`](11/ga-tsp/) · [`paper.pdf`](11/ga-tsp/report/paper.pdf) — `eaSimpleWithElitism`, *fine-tuning* (`bayg29`: `9.75% -> 0.75%`) y escalado paralelo 1–12 semillas (`1,610` exacto con 2 semillas en 0.92 s).
- [x] **`DONE` · Act. 27 (`13`) — GA con DEAP para VRP + Opcional CVRP** · [`11/ga-vrp-deap/`](11/ga-vrp-deap/) · [`paper.pdf`](11/ga-vrp-deap/report/paper.pdf) — m-VRP con separadores (`-9.3%` ruta máx.) + **Opcional CVRP (Diap. 42 & 55)** con **penalización de Lagrange** (`11.66%`) y mejora **BR-CWS Seeding + 2-opt** (`2.73%`, supera a CWS en 4/4).
- [x] **`DONE` · Act. 28 (`13`) — GA sin DEAP para CVRP** · [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) · [`paper.pdf`](11/ga-cvrp-custom/report/paper.pdf) — `solve-vrp-25.py`, tasa de cruce y comparativa 2-Point vs. Order-Split OX (`-18.3%`) vs. Route-Exchange.
- [x] **`DONE` · Act. 28 (`13`, Extensión Drive Diap. 51) — GA con DEAP para TOP** · [`11/ga-top-deap/`](11/ga-top-deap/) · [`paper.pdf`](11/ga-top-deap/report/paper.pdf) — GA DEAP Puro (`12.06%`), GA+LS (`7.45%`) y mejora **BR-PJS Seeded + LS** (`4.26%` vs. `20.37%` PJS en 11 Chao TOP).

### Pendiente obligatorio de Borja Albert Gramaje (A)

- [ ] **`PENDING` (OBLIGATORIO — Act. 25, `12` Diap. 53 `Mandatory!!`)** — Escribir feedback personal del curso y nota autoevaluada de participación en clase (0–10) justificada.

## Checklist de tareas — Erik Chao (B)

> **Cambios en Drive 2026–27**: `09 Learnheuristics`, `10 DEH` y `11 Agile Optimization` se desdoblaron en **3 actividades independientes** con código + paper de 3 págs.; en `12 Genetic Algorithms I`, las 3 actividades exigen **paper de 3 págs.** (Knapsack y Portfolio dejaron de ser opcionales).

### Bloque B1 — Modelado, Mochila, Carteras y GA I

- [x] **`DONE` · Act. 1 (`01a`) — Portfolio QP (Markowitz)** · [`01a/portfolio-qp/`](01a/portfolio-qp/) · [`paper.pdf`](01a/portfolio-qp/report/paper.pdf) — QP convexo resuelto con OSQP y HiGHS en `port1`–`port5` (frontera de 100 puntos: `832.1 ms` OSQP / `108.6 ms` HiGHS de media; acuerdo `1e-10` entre solvers y desviación máx. `2.7e-3 %` frente a `portf`).
- [x] **`DONE` · Act. 4 (`02a`) — Random Search y Greedy (Mochila 0-1)** · [`02a/knapsack-rs-greedy/`](02a/knapsack-rs-greedy/) · [`paper.pdf`](02a/knapsack-rs-greedy/report/paper.pdf) — instancias Pisinger `f1`–`f10`: *greedy* por ratio óptimo en 4/10 (gap medio `3.68 %`, peor `30.43 %` en `f4`); random search con 10 000 muestras x 30 semillas: gap medio `1.20 %`, tasa de acierto `0.64`, óptimo hallado en 9/10 instancias (10/10 con reparación por peor ratio).
- [x] **`DONE` · Act. 23 (`12`) — GA One-Max (DEAP) y *fine-tuning*** · [`12/ga-onemax/`](12/ga-onemax/) · [`paper.pdf`](12/ga-onemax/report/paper.pdf) — reproducción del GA propio y de DEAP `eaSimple`; ajuste en 100 bits (30 semillas por valor + refinamiento): la configuración básica no alcanza el óptimo (mejor fitness medio `95.80`, éxito `0.00`) y la ajustada (`N=100`, `pc=0.6`, `pm=0.3`, `indpb=0.02`, torneo `k=50`) lo alcanza en 30/30 semillas nuevas con `37.3` generaciones de media.
- [x] **`DONE` · Act. 24 (`12`) — GA para Mochila 0-1 (`Knapsack_GA.py`)** · [`12/ga-knapsack/`](12/ga-knapsack/) · [`paper.pdf`](12/ga-knapsack/report/paper.pdf) — reproducción del GA con la instancia del turista (óptimo `1030` a peso `396` verificado por DP exacta): el GA de las slides lo halla en 27/30 semillas (torneo + 2 puntos; ruleta `0.60`); en `f1`–`f10` con 10 000 evaluaciones el gap medio es `0.007 %` (búsqueda aleatoria `1.20 %`, *greedy* `3.68 %`); incluye sección de aplicaciones de la mochila.
- [ ] **`PENDING` (código y paper hechos; falta el feedback) · Act. 25 (`12`) — GA con DEAP para Carteras (`POP_GA_DEAP.py`)** · [`12/ga-portfolio/`](12/ga-portfolio/) · [`paper.pdf`](12/ga-portfolio/report/paper.pdf) — reproducción del GA con reinicios y *Hall of Fame* en `rpop_data_1`/`rpop_data_2` frente al QP exacto (OSQP): 30 semillas, siempre factible, gap medio `3.4 %` / `1.3 %` (mejor semilla `0.64 %` / `0.38 %`), 5–8 s por ejecución frente a ~2 ms del QP; arreglo del `indpb` re-sorteado en los reinicios (sin efecto apreciable); incluye aplicaciones de carteras. **Pendiente: feedback obligatorio B.**
- [ ] **`PENDING` (OBLIGATORIO — Act. 25, `12` Diap. 53 `Mandatory!!`)** — Erik Chao (B): redactar feedback personal del curso y nota autoevaluada (0–10) justificada en la sección `Course Feedback and Self-Assessment` de [`12/ga-portfolio/report/paper.tex`](12/ga-portfolio/report/paper.tex).

### Bloque B2 — Scheduling (PFSP), Simulación y Simheurísticas

- [x] **`DONE` · Act. 14 (`05`) — ILS-ESP para el PFSP + Opcionales 1 y 2** · [`05/pfsp-neh/`](05/pfsp-neh/) · [`paper.pdf`](05/pfsp-neh/report/paper.pdf) — reproducción de Juan et al. (2014) en 90 instancias de Taillard (10 réplicas de `0,01·n·m` s): ILS-ESP `0.23 %`/`0.35 %` (BEST10/AVG10; artículo `0.27 %`/`0.44 %`), IG-D4T04 `0.22 %`/`0.32 %`, RandIG `0.20 %`/`0.31 %`; **Opcional 1** agentes paralelos en 50×20 (`0.353 %` con arranque BR vs `0.386 %` con NEH); **Opcional 2** Numba `122–329×` más rápido.
- [x] **`DONE` · Act. 16 (`07`) — Resúmenes de introducción a la simulación** · [`07/sim-intro-summary/`](07/sim-intro-summary/) · [`paper.pdf`](07/sim-intro-summary/report/paper.pdf) — Raychaudhuri (2008) y White & Ingalls (2015) comentados; ejemplos reproducidos (AD `0.1763`/`0.1871`, IC de los dados `[6.8847, 7.0493]` exactos; el IC publicado usa el cuantil normal).
- [x] **`DONE` · Act. 17 (`07`) — Input modeling** · [`07/input-modeling/`](07/input-modeling/) · [`paper.pdf`](07/input-modeling/report/paper.pdf) — resúmenes de Biller & Nelson (2002) y Law (2011); 3×50 observaciones generadas en Excel (COM) y ajustadas con 6 candidatos (AIC, KS/AD con *p*-valores *bootstrap*): lognormal recuperada, exponencial empatada con Weibull/gamma (ΔAIC ≤ `0.30`); detectado error en Biller & Nelson (vida uniforme: `−250 $`, no `−3500 $`).
- [x] **`DONE` · Act. 18 (`07`) — Monte Carlo en hoja de cálculo** · [`07/mcs-spreadsheet/`](07/mcs-spreadsheet/) · [`paper.pdf`](07/mcs-spreadsheet/report/paper.pdf) — libro de Excel reconstruido con fórmulas reales (media `197.38 €`, IC `[177.03, 217.72]`, exacto `200 €`); Python reproduce cada réplica; cobertura del IC `95.3 %`; cantidad óptima `Q = 150` (`262.50 €`), números aleatorios comunes reducen la desviación de la comparación de `11.78` a `5.96`.
  - [ ] **`PENDING` (Opcional)** — Truco de Excel del vídeo para múltiples réplicas.
- [x] **`DONE` · Act. 19 (`07`) — DES en SimPy + heurística de eventos discretos** · [`07/des-simulation/`](07/des-simulation/) · [`paper.pdf`](07/des-simulation/report/paper.pdf) — *flow shop* con servidores paralelos y reentrada en SimPy (traza + Gantt) y simulador por lista de eventos (2399/2400 iguales); reproducción de Juan et al. (2020): medias `1345.8`/`1329.7`/`2341.8`/`2261.7` frente a `1392.7`/`1372.0`/`2397.3`/`2265.5`.
- [x] **`DONE` · Act. 20 (`08`) — Simheurística para el PFSP estocástico** · [`08/simheuristics/`](08/simheuristics/) · [`paper.pdf`](08/simheuristics/report/paper.pdf) — Juan et al. (2022) `8.5/10` y Castaneda et al. (2022) `7/10`; Sim-ILS en 30 instancias de Taillard con tiempos log-normales: reducción del makespan esperado `0.28 %` (artículo `0.20 %`), mejor en 78/90 ejecuciones; supervivencia de ta002 reproducida (P(Cmax > 1386) = `0.23` vs `0.25`).
  - [ ] **`PENDING` (Opcional)** — Presentación en clase.

### Bloque B3 — Bibliografía, Learnheuristics, DEH y Agile Optimization

- [x] **`DONE` · Act. 3 (`01d`) — Tutorial sobre X-Heuristics** · [`01d/x-heuristics-review/`](01d/x-heuristics-review/) · [`paper.pdf`](01d/x-heuristics-review/report/paper.pdf) — taxonomía por característica del problema (Juan et al. 2023; tesis Martín Solano 2025), aplicaciones por sector y *gaps* recalculados (simheurística `+6.86 %`; heurística/BRA/metaheurística `4.17`/`1.82`/`0.71 %`), conectados con las implementaciones del bloque B.
- [x] **`DONE` · Act. 8 (`03a`) — Revisión bibliográfica de *biased randomization*** · [`03a/bra-literature/`](03a/bra-literature/) · [`paper.pdf`](03a/bra-literature/report/paper.pdf) — búsqueda reproducible en OpenAlex (Scopus/Scholar sin API): 119 artículos con el término exacto, tabla por áreas (rutas `42 %`, *scheduling* `10 %`, ...); resúmenes y diapositiva de González-Martín et al. (2012) y Juan et al. (2011).
- [x] **`DONE` · Act. 21 (`09`) — Sim-learnheuristic para el TOP estocástico contextual** · [`09/learnheuristics/`](09/learnheuristics/) · [`paper.pdf`](09/learnheuristics/report/paper.pdf) — Tobar-Fernández et al. (2026) `7.5/10`; MH / SH / SLH en 12 instancias × 5 contextos: recompensa media `214.7` / `216.8` / `242.9`; SLH el mejor en las 12 instancias (+`12.4 %` sobre SH por instancia; artículo +`14.3 %`).
- [x] **`DONE` · Act. 22a (`10`) — BR-DEH autoadaptativo para el RCPSP** · [`10/deh/`](10/deh/) · [`paper.pdf`](10/deh/report/paper.pdf) — Martin et al. (2024) `8/10`; PSPLIB completo (1560 instancias, 8 semillas, Numba): BEST `0.05`/`11.40`/`34.23 %` en j30/j60/j120 (artículo `0.01`/`10.91`/`32.55 %`), ~1,5 s por ejecución en j120; ablación: β fijo `+0.39` pp, sin FBI `+0.93` pp.
- [x] **`DONE` · Act. 22b (`11`) — Optimización ágil para el MS-TOP** · [`11/agile-optimization/`](11/agile-optimization/) · [`paper.pdf`](11/agile-optimization/report/paper.pdf) — Neroni et al. (2025) `7/10`; Tablas 1 y 2 completas (56 instancias): Heur/RTMeta/IntMeta `897.0`/`1003.1`/`1060.4` con dos fuentes (artículo `990.6`/`1043.9`/`1090.2`) y `1513.4`/`1614.6`/`1695.4` con tres (`1580.5`/`1655.8`/`1741.9`), conjunto vs separado `+20.4 %` y `+19.5 %` (artículo `+19.9 %` y `+20.3 %`); hallazgo: la referencia separada del artículo usa el `T_max` relajado.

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
- **Guía para colaboradores y agentes**: consultar [`AGENTS.md`](AGENTS.md) antes de añadir nuevas actividades de Erik Chao (B).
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
    ├── ao-uflp-iov/              # Optimización ágil para el UFLP (Borja Albert Gramaje)
    └── learnh-vrp-dyn/           # Arnau, Juan & Serra (2018) + 30 CVRPLIB (Borja Albert Gramaje y Erik Chao)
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
python -m shared.data.fetch --all   # descarga TSP, CVRP, TOP, Portfolio, Knapsack, PFSP y RCPSP en data/
```

### Verificación en local (funciona 100% offline gracias a `tests/fixtures/`)

```bash
.venv/bin/pytest -v
.venv/bin/ruff check shared tests 01a 01b 01d 02a 02b 03a 03c 04 05 06 07 08 09 10 11 12
```

## Tareas habituales

- **Descargar solo un bloque de datasets**: `.venv/bin/python -m shared.data.fetch --domain portfolio knapsack pfsp rcpsp` (o `--domain tsp vrp top`). Los parsers además descargan al vuelo si falta alguna instancia.
- **Re-ejecutar un ejercicio**: `.venv/bin/python 04/pjs-top/main.py` (regenera `results/*.csv` y `figures/*.png`).
- **Recompilar un paper**: `tectonic 04/pjs-top/report/paper.tex` (o `05/ts-tsp/report/informs_ts_summary.tex`).
- **Añadir una actividad de Erik Chao (B)**: seguir [`AGENTS.md`](AGENTS.md), crear `<codigo>/<nombre>/` con `src/`, `main.py`, `todo.md`, `results/`, `figures/` y `report/paper.tex` importando `../../../shared/paper/icso_paper`, y marcarla aquí y en [`exercises.md`](exercises.md).
- **Mantener fuera del repo**: `data/`, `slides/`, `slides-md/`, `*.pptx`, `.venv/`, cachés y temporales LaTeX ya están excluidos en [`.gitignore`](.gitignore).

## Autores

**Borja Albert Gramaje** ([@b0rxx](https://github.com/b0rxx), A) y **Erik Chao** (B) — Equipo TRA+LAB, Máster MUCEIM (UPV).
