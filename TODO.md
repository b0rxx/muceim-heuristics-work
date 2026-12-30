# TODO — Checklist de seguimiento del equipo (Borja Albert Gramaje & Erik Chao)

Seguimiento interno de todas las actividades del curso *Metaheuristic Optimization — TRA + LAB (MUCEIM · UPV)*, extraído del `README.md` para mantener la portada del repositorio limpia y orientada a la lectura del profesor.

> Para el desglose sub-tarea a sub-tarea y los criterios de cada diapositiva, véase [`exercises.md`](exercises.md).

## Resumen de estado

- **Borja Albert Gramaje (A, `@b0rxx`)** — **13/13 actividades + 2 papers extra = 15 PDFs** (`DONE` al 100% en programación, opcionales de programación y resumen INFORMS; pendiente: feedback personal obligatorio de Act. 25 y 2 presentaciones opcionales).
- **Erik Chao (B)** — **16/16 actividades con paper PDF** (`DONE` en B1, B2 y B3; pendiente: feedback personal obligatorio de Act. 25 y 2 opcionales de vídeo/presentación).
- **Presentación conjunta** — [`presentations/learnh-vrp-dyn/`](presentations/learnh-vrp-dyn/) (`DONE`, Borja Albert Gramaje y Erik Chao).
- **Informe conjunto** — [`informe_borja_erik.pdf`](informe_borja_erik.pdf) (100 págs., 31 papers + diapositivas Act. 8 + presentación conjunta; todos los `.tex` con autoría conjunta **Borja Albert Gramaje y Erik Chao**; se recompila con `tectonic informe_borja_erik.tex`).

---

## Tareas pendientes antes de la entrega (31/12/2026)

### Obligatorias
- [ ] **`PENDING` (OBLIGATORIO — Act. 25, `12` Diap. 53 `Mandatory!!`)** — **Borja Albert Gramaje (A):** redactar feedback personal del curso y nota autoevaluada de participación en clase (0–10) justificada e incorporarlo al informe.
- [ ] **`PENDING` (OBLIGATORIO — Act. 25, `12` Diap. 53 `Mandatory!!`)** — **Erik Chao (B):** sustituir el *placeholder* de la sección `Course Feedback and Self-Assessment` en [`12/ga-portfolio/report/paper.tex`](12/ga-portfolio/report/paper.tex) por su feedback personal y nota autoevaluada (0–10) justificada.
- [ ] **`PENDING`** — Recompilar `12/ga-portfolio/report/paper.pdf` y [`informe_borja_erik.pdf`](informe_borja_erik.pdf) tras añadir ambos feedbacks.
- [ ] **`PENDING`** — Revisión cruzada A ↔ B para el examen oral.
- [ ] **`PENDING`** — Entrega final en PoliformaT (PDF unificado + código) antes del **31/12/2026**.

### Mejoras aplicadas (calidad de código y presentación)
- [x] **`DONE`** — Autoría conjunta **Borja Albert Gramaje and Erik Chao** unificada en [`shared/paper/icso_paper.sty`](shared/paper/icso_paper.sty), los 31 `.tex` y [`informe_borja_erik.tex`](informe_borja_erik.tex).
- [x] **`DONE`** — Eliminado el *placeholder* de Act. 25 y referencias internas de jerga (`Block B1/B2/B3`, `this block`, `slide 38/43/47`) en todos los `.tex`.
- [x] **`DONE`** — Incrustadas las dos diapositivas individuales monocromo de Act. 8 ([`slide_gonzalez2012.pdf`](03a/bra-literature/report/slide_gonzalez2012.pdf) y [`slide_juan2011.pdf`](03a/bra-literature/report/slide_juan2011.pdf)) tanto en el paper de Act. 8 como en [`informe_borja_erik.tex`](informe_borja_erik.tex).
- [x] **`DONE`** — Eliminadas las duplicaciones A ↔ B:
  - `render_console()` centralizado en [`shared/core/plotting.py`](shared/core/plotting.py) (reutilizado en `screenshots.py` y `12/ga-*`).
  - `03a/bra-tsp/src/bra_knapsack.py` refactorizado para reutilizar [`shared/algorithms/knapsack/models.py`](shared/algorithms/knapsack/models.py) y [`exact.py`](shared/algorithms/knapsack/exact.py).
  - `intra_route_two_opt` y `RouteCache` extraídos a [`shared/algorithms/vrp/local_search.py`](shared/algorithms/vrp/local_search.py) (reutilizados en `03c/bra-selected-app` y `06/grasp-ils-bra`).
  - `AdaptiveTabuSearchTSPSolver.solve` descompuesto en `_select_move` y `_record_elite` en [`05/ts-tsp/src/tabu_tsp.py`](05/ts-tsp/src/tabu_tsp.py).
- [x] **`DONE`** — Dependencias de `requirements.txt` instaladas en `.venv` y suite completa verificada (**78/78 tests `pytest` en verde** + **0 errores `ruff`**).

---

## Presentaciones realizadas

- [x] **`DONE` · Learnheuristics en VRP con entradas dinámicas** · [`presentations/learnh-vrp-dyn/`](presentations/learnh-vrp-dyn/) · [`report/paper.pdf`](presentations/learnh-vrp-dyn/report/paper.pdf) · [artículo original](presentations/learnh-vrp-dyn/paper.pdf) · [diapositivas](presentations/learnh-vrp-dyn/presentation.pdf) — Replicación de Arnau, Juan & Serra (2018) (CWS voraz, BR-CWS, D-BR-CWS caja negra + regresión lineal + versión Numba sobre 30 instancias CVRPLIB). Autores: **Borja Albert Gramaje y Erik Chao**.

---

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
- [x] **`DONE` · Act. 9 (`03c`) — SR-GCWS-CS (BRA de artículo)** · [`03c/bra-selected-app/`](03c/bra-selected-app/) · [`paper.pdf`](03c/bra-selected-app/report/paper.pdf) — Versión simplificada de Juan et al. (2010/2011): BR-CWS + `RouteCache` + 2-opt + **Geometric Splitting** en 8 CVRPLIB (`5.74% -> 1.95%`).
- [x] **`DONE` · Act. 11 (`04`) — PJS, GRASP-PJS y BR-GRASP-PJS para TOP** · [`04/pjs-top/`](04/pjs-top/) · [`paper.pdf`](04/pjs-top/report/paper.pdf) — Barrido $\alpha$, BR-PJS y **Opcionales 1–2** (`GRASP-PJS` `1.14%` y `BR-GRASP-PJS` `0.97%`, 12/15 BKS exactos en Chao TOP).
- [x] **`DONE` · Act. 15 (`06`) — BR-ILS híbrido para CVRP** · [`06/grasp-ils-bra/`](06/grasp-ils-bra/) · [`paper.pdf`](06/grasp-ils-bra/report/paper.pdf) — *Destroy-and-repair* BR + VND + SA (`1.98%`) y mejora **Demon/Credit (0 parámetros) + RouteCache** (`1.77%`, `0.18%` en `A-n55-k9`, `0.85%` en `A-n80-k10`).
  - [ ] **`PENDING` (Opcional)** — Preparar presentación en clase sobre BRAs.

### Bloque A3 — Algoritmos Genéticos para rutas (`13 Genetic Algorithms II`)

- [x] **`DONE` · Act. 26 (`13`) — GA con DEAP para TSP** · [`11/ga-tsp/`](11/ga-tsp/) · [`paper.pdf`](11/ga-tsp/report/paper.pdf) — `eaSimpleWithElitism`, *fine-tuning* (`bayg29`: `9.75% -> 0.75%`) y escalado paralelo 1–12 semillas (`1,610` con la 2.ª semilla; con 30 semillas nuevas, 2/30 aciertos).
- [x] **`DONE` · Act. 27 (`13`) — GA con DEAP para VRP + Opcional CVRP** · [`11/ga-vrp-deap/`](11/ga-vrp-deap/) · [`paper.pdf`](11/ga-vrp-deap/report/paper.pdf) — m-VRP con separadores (`-9.3%` ruta máx.) + **Opcional CVRP (Diap. 42 & 55)** con **penalización de Lagrange** (`11.66%`) y mejora **BR-CWS Seeding + 2-opt** (`2.73%`, supera a CWS en 4/4, pero no a BR-CWS solo con el mismo tiempo: `2.64%` vs. `1.33%`).
- [x] **`DONE` · Act. 28 (`13`) — GA sin DEAP para CVRP** · [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) · [`paper.pdf`](11/ga-cvrp-custom/report/paper.pdf) — `solve-vrp-25.py`, tasa de cruce y comparativa con 30 semillas: 2-Point (`14.13%`) vs. OX (`13.03%`) vs. Route-Exchange BCRC (`3.94%`).
- [x] **`DONE` · Act. 28 (`13`, Extensión Drive Diap. 51) — GA con DEAP para TOP** · [`11/ga-top-deap/`](11/ga-top-deap/) · [`paper.pdf`](11/ga-top-deap/report/paper.pdf) — GA DEAP Puro (`10.35%`), GA+LS (`5.72%`) y mejora **BR-PJS Seeded + LS** (`2.45%` vs. `18.80%` PJS en 11 Chao TOP).

---

## Checklist de tareas — Erik Chao (B)

### Bloque B1 — Modelado, Mochila, Carteras y GA I

- [x] **`DONE` · Act. 1 (`01a`) — Portfolio QP (Markowitz)** · [`01a/portfolio-qp/`](01a/portfolio-qp/) · [`paper.pdf`](01a/portfolio-qp/report/paper.pdf) — QP convexo resuelto con OSQP y HiGHS en `port1`–`port5` (frontera de 100 puntos: `832.1 ms` OSQP / `108.6 ms` HiGHS de media; acuerdo `1e-10` entre solvers y desviación máx. `2.7e-3 %` frente a `portf`).
- [x] **`DONE` · Act. 4 (`02a`) — Random Search y Greedy (Mochila 0-1)** · [`02a/knapsack-rs-greedy/`](02a/knapsack-rs-greedy/) · [`paper.pdf`](02a/knapsack-rs-greedy/report/paper.pdf) — instancias Pisinger `f1`–`f10`: *greedy* por ratio óptimo en 4/10 (gap medio `3.68 %`, peor `30.43 %` en `f4`); random search con 10 000 muestras x 30 semillas: gap medio `1.20 %`, tasa de acierto `0.64`, óptimo hallado en 9/10 instancias (10/10 con reparación por peor ratio).
- [x] **`DONE` · Act. 23 (`12`) — GA One-Max (DEAP) y *fine-tuning*** · [`12/ga-onemax/`](12/ga-onemax/) · [`paper.pdf`](12/ga-onemax/report/paper.pdf) — reproducción del GA propio y de DEAP `eaSimple`; ajuste en 100 bits (30 semillas por valor + refinamiento): la configuración básica no alcanza el óptimo (`95.80`, éxito `0.00`) y la ajustada (`N=100`, `pc=0.6`, `pm=0.3`, `indpb=0.02`, torneo `k=50`) lo alcanza en 30/30 semillas nuevas en `37.3` generaciones de media.
- [x] **`DONE` · Act. 24 (`12`) — GA para Mochila 0-1 (`Knapsack_GA.py`)** · [`12/ga-knapsack/`](12/ga-knapsack/) · [`paper.pdf`](12/ga-knapsack/report/paper.pdf) — óptimo del turista `1030` (peso `396`, DP exacta), 27/30 semillas; en `f1`–`f10` con 10 000 evaluaciones gap medio `0.007 %`; incluye aplicaciones de la mochila.
- [ ] **`PENDING` (código y paper hechos; falta el feedback) · Act. 25 (`12`) — GA con DEAP para Carteras (`POP_GA_DEAP.py`)** · [`12/ga-portfolio/`](12/ga-portfolio/) · [`paper.pdf`](12/ga-portfolio/report/paper.pdf) — 30 semillas frente a OSQP en `rpop_data_1`/`rpop_data_2` (gap medio `3.4 %` / `1.3 %`), arreglo del `indpb` en reinicios y aplicaciones de carteras. **Pendiente: feedback obligatorio A y B.**

### Bloque B2 — Scheduling (PFSP), Simulación y Simheurísticas

- [x] **`DONE` · Act. 14 (`05`) — ILS-ESP para el PFSP + Opcionales 1 y 2** · [`05/pfsp-neh/`](05/pfsp-neh/) · [`paper.pdf`](05/pfsp-neh/report/paper.pdf) — Juan et al. (2014) en 90 instancias Taillard: ILS-ESP `0.23 %`/`0.35 %`, IG-D4T04 `0.22 %`/`0.32 %`, RandIG `0.20 %`/`0.31 %`; **Opcional 1** agentes paralelos en 50×20; **Opcional 2** Numba `122–329×`.
- [x] **`DONE` · Act. 16 (`07`) — Resúmenes de introducción a la simulación** · [`07/sim-intro-summary/`](07/sim-intro-summary/) · [`paper.pdf`](07/sim-intro-summary/report/paper.pdf) — Raychaudhuri (2008) y White & Ingalls (2015) comentados con ejemplos reproducidos.
- [x] **`DONE` · Act. 17 (`07`) — Input modeling** · [`07/input-modeling/`](07/input-modeling/) · [`paper.pdf`](07/input-modeling/report/paper.pdf) — Biller & Nelson (2002) y Law (2011) + 3×50 muestras en Excel ajustadas en Python (AIC, KS/AD *bootstrap*).
- [x] **`DONE` · Act. 18 (`07`) — Monte Carlo en hoja de cálculo** · [`07/mcs-spreadsheet/`](07/mcs-spreadsheet/) · [`paper.pdf`](07/mcs-spreadsheet/report/paper.pdf) — modelo librería reconstruido en Excel y Python (`197.38 €`, exacto `200 €`, óptimo `Q = 150` con `262.50 €`, CRN).
  - [ ] **`PENDING` (Opcional)** — Truco de Excel del vídeo para múltiples réplicas.
- [x] **`DONE` · Act. 19 (`07`) — DES en SimPy + heurística de eventos discretos** · [`07/des-simulation/`](07/des-simulation/) · [`paper.pdf`](07/des-simulation/report/paper.pdf) — *flow shop* con servidores paralelos y reentrada en SimPy + reproducción de Juan et al. (2020).
- [x] **`DONE` · Act. 20 (`08`) — Simheurística para el PFSP estocástico** · [`08/simheuristics/`](08/simheuristics/) · [`paper.pdf`](08/simheuristics/report/paper.pdf) — Juan et al. (2022) `8.5/10`, Castaneda et al. (2022) `7/10`, Sim-ILS en 30 Taillard (`-0.28 %` makespan esperado, mejor en 78/90 ejecuciones).
  - [ ] **`PENDING` (Opcional)** — Presentación en clase.

### Bloque B3 — Bibliografía, Learnheuristics, DEH y Agile Optimization

- [x] **`DONE` · Act. 3 (`01d`) — Tutorial sobre X-Heuristics** · [`01d/x-heuristics-review/`](01d/x-heuristics-review/) · [`paper.pdf`](01d/x-heuristics-review/report/paper.pdf) — taxonomía Juan et al. (2023) y tesis Martín Solano (2025) conectada con el bloque B.
- [x] **`DONE` · Act. 8 (`03a`) — Revisión bibliográfica de *biased randomization*** · [`03a/bra-literature/`](03a/bra-literature/) · [`paper.pdf`](03a/bra-literature/report/paper.pdf) — consulta reproducible en OpenAlex (119 artículos) + resúmenes y diapositivas ([`slide_gonzalez2012.pdf`](03a/bra-literature/report/slide_gonzalez2012.pdf), [`slide_juan2011.pdf`](03a/bra-literature/report/slide_juan2011.pdf)).
- [x] **`DONE` · Act. 21 (`09`) — Sim-learnheuristic para el TOP estocástico contextual** · [`09/learnheuristics/`](09/learnheuristics/) · [`paper.pdf`](09/learnheuristics/report/paper.pdf) — Tobar-Fernández et al. (2026) `7.5/10`; MH / SH / SLH en 12 instancias × 5 contextos (`+12.4 %` sobre SH).
- [x] **`DONE` · Act. 22a (`10`) — BR-DEH autoadaptativo para el RCPSP** · [`10/deh/`](10/deh/) · [`paper.pdf`](10/deh/report/paper.pdf) — Martin et al. (2024) `8/10`; PSPLIB completo (1560 instancias, 8 semillas, Numba) + ablaciones.
- [x] **`DONE` · Act. 22b (`11`) — Optimización ágil para el MS-TOP** · [`11/agile-optimization/`](11/agile-optimization/) · [`paper.pdf`](11/agile-optimization/report/paper.pdf) — Neroni et al. (2025) `7/10`; Tablas 1 y 2 completas (56 instancias).

---

## Tareas comunes completadas

- [x] **`DONE`** — Plantilla LaTeX monocroma compartida estilo MDPI *Algorithms* ([`shared/paper/icso_paper.sty`](shared/paper/icso_paper.sty)) y compilador de informe conjunto ([`shared/paper/icso_report.sty`](shared/paper/icso_report.sty)).
- [x] **`DONE`** — Núcleo común SOLID en [`shared/`](shared/) (11 dominios en `shared/algorithms/`), 78 tests offline en `tests/` y `ruff` con 0 errores.
