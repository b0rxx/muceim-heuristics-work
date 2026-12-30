# Metaheuristic Optimization — TODO de Homeworks y Lab Activities (TRA + LAB)

- **Total real en Drive (curso 2026–27):** **29 actividades** en 17 documentos (13 + 1 extensión Drive Diap. 51 de **Borja Albert Gramaje (A)**, 16 de **Erik Chao (B)**).
- **Equipo:** 2 personas (**Borja Albert Gramaje (A)** y **Erik Chao (B)**).
- **Entrega:** Informe único en PDF por PoliformaT (+ ficheros de código).
- **Fecha límite:** **31/12/2026**.

> **Nota sobre sincronización con `slides-md/` (Drive 2026–27):**
> 1. El antiguo bloque `09 Learnheuristics & DEH & Agile Optimization` está dividido en **3 decks independientes** (`09 Learnheuristics`, `10 Discrete-Event Heuristics`, `11 Agile Optimization`), cada uno con su propia diapositiva de Homework (código Python/Julia + artículo de 3 páginas), elevando el total real de **28 a 29 actividades**.
> 2. En `12 Genetic Algorithms I` (antiguo `10`), las actividades 23, 24 y 25 ahora exigen **artículo de 3 páginas** (y las aplicaciones de Knapsack y Portfolio ya no figuran como opcionales).
> 3. En `13 Genetic Algorithms II` (antiguo `11`), la Diap. 51 incorpora la extensión **"Using DEAP, write a 3-page paper on any TOP, CDP, PFSP, POP, or ARP variant"** (implementada por Borja Albert Gramaje (A) en [`11/ga-top-deap/`](11/ga-top-deap/)).
> 4. Los opcionales que requieren ver **vídeos de YouTube** o preparar **presentaciones de clase** quedan marcados como pendientes `[ ]` por decisión expresa.

---

## Resumen del reparto

| Métrica | Borja Albert Gramaje (A) | Erik Chao (B) |
|---------|-------------|-------------|
| **Perfil** | Rutas y metaheurísticas: TSP, VRP, TOP y GA para rutas | Modelado, mochila y carteras, scheduling, simulación y revisión bibliográfica |
| **Bloques** | **A1** TSP (11,5 pts) · **A2** VRP/TOP/BRA (14,5 pts) · **A3** GA Rutas + DEAP TOP (9,5 pts) | **B1** Mochila/Carteras/GA · **B2** Scheduling/Simulación/SimH · **B3** Bibliografía/LH/DEH/Agile |
| **Nº de actividades** | **13** (+ 1 extensión Slide 51 + 1 paper resumen INFORMS = **15 papers PDF**) | **16** (al desdoblar `10 DEH` y `11 Agile`) |
| **Estado programación + papers** | **15 / 15 papers PDF completados** (incluidos todos los opcionales de programación + tutorial INFORMS TS) | **16 / 16 actividades con paper PDF** (B1, B2 y B3 completos; pendientes: feedback personal de Act. 25 y opcionales de vídeo/presentación) |

---

## Índice rápido por código

| Código | Documento (Drive) | Actividades | Responsable | Carpeta / Estado | Slides MD |
|--------|-------------------|-------------|-------------|------------------|-----------|
| `01a` | Optimization Modeling 101 | Act. 1 (Diap. 69) | **Erik Chao (B)** (`B1`) | ✅ [`01a/portfolio-qp/`](01a/portfolio-qp/) | [01a](slides-md/01a%20Optimization%20Modeling%20101.md) |
| `01b` | Metaheuristic Optimization | Act. 2 (Diap. 26) | **Borja Albert Gramaje (A)** (`A1`) | ✅ [`01b/greedy-tsp/`](01b/greedy-tsp/) | [01b](slides-md/01b%20Metaheuristic%20Optimization.md) |
| `01d` | Modern X-Heuristics | Act. 3 (Diap. 16) | **Erik Chao (B)** (`B3`) | ✅ [`01d/x-heuristics-review/`](01d/x-heuristics-review/) | [01d](slides-md/01d%20Modern%20X-Heuristics.md) |
| `02a` | Random Search | Act. 4 (Diap. 47) | **Erik Chao (B)** (`B1`) | ✅ [`02a/knapsack-rs-greedy/`](02a/knapsack-rs-greedy/) | [02a](slides-md/02a%20Random%20Search.md) |
| `02b` | VRP and CWS Heuristic | Act. 5 (Diap. 25) | **Borja Albert Gramaje (A)** (`A2`) | ✅ [`02b/cws-vrp/`](02b/cws-vrp/) | [02b](slides-md/02b%20VRP%20and%20CWS%20Heuristic.md) |
| `03a` | Biased-Randomized Algorithms | Act. 6 (20), Act. 7 (33), Act. 8 (63) | **Borja Albert Gramaje (A)** (`A2`, `A1`) / **Erik Chao (B)** (`B3`) | ✅ [`03a/bra-analysis/`](03a/bra-analysis/) · ✅ [`03a/bra-tsp/`](03a/bra-tsp/) · ✅ [`03a/bra-literature/`](03a/bra-literature/) | [03a](slides-md/03a%20Biased-Randomized%20Algorithms.md) |
| `03c` | BRAs Selected Applications | Act. 9 (Diap. 28) | **Borja Albert Gramaje (A)** (`A2`) | ✅ [`03c/bra-selected-app/`](03c/bra-selected-app/) | [03c](slides-md/03c%20BRAs%20Selected%20Applications.md) |
| `04` | GRASP and PJS Heuristic TOP | Act. 10 (22), Act. 11 (34) | **Borja Albert Gramaje (A)** (`A1`, `A2`) | ✅ [`04/grasp-tsp/`](04/grasp-tsp/) · ✅ [`04/pjs-top/`](04/pjs-top/) | [04](slides-md/04%20GRASP%20and%20PJS%20Heuristic%20TOP.md) |
| `05` | ILS, TS and NEH Heuristic PFSP | Act. 12 (21), Act. 13 (37), Act. 14 (63) | **Borja Albert Gramaje (A)** (`A1`) / **Erik Chao (B)** (`B2`) | ✅ [`05/ils-tsp/`](05/ils-tsp/) · ✅ [`05/ts-tsp/`](05/ts-tsp/) · ✅ [`05/pfsp-neh/`](05/pfsp-neh/) | [05](slides-md/05%20ILS,%20TS%20and%20NEH%20Heuristic%20PFSP.md) |
| `06` | Recent Applications of BRAs | Act. 15 (Diap. 40) | **Borja Albert Gramaje (A)** (`A2`) | ✅ [`06/grasp-ils-bra/`](06/grasp-ils-bra/) | [06](slides-md/06%20Recent%20Applications%20of%20BRAs.md) |
| `07` | Simulation Modeling 101 | Act. 16 (15), 17 (27), 18 (34), 19 (63) | **Erik Chao (B)** (`B2`) | ✅ [`07/sim-intro-summary/`](07/sim-intro-summary/) · ✅ [`07/input-modeling/`](07/input-modeling/) · ✅ [`07/mcs-spreadsheet/`](07/mcs-spreadsheet/) · ✅ [`07/des-simulation/`](07/des-simulation/) | [07](slides-md/07%20Simulation%20Modeling%20101.md) |
| `08` | Simheuristics Theory & Practice | Act. 20 (Diap. 67) | **Erik Chao (B)** (`B2`) | ✅ [`08/simheuristics/`](08/simheuristics/) | [08](slides-md/08%20Simheuristics%20Theory%20&%20Practice.md) |
| `09` | Learnheuristics | Act. 21 (Diap. 21) | **Erik Chao (B)** (`B3`) | ✅ [`09/learnheuristics/`](09/learnheuristics/) | [09](slides-md/09%20Learnheuristics.md) |
| `10` | Discrete-Event Heuristics | Act. 22a (Diap. 8) | **Erik Chao (B)** (`B3`) | ✅ [`10/deh/`](10/deh/) | [10](slides-md/10%20Discrete-Event%20Heuristics.md) |
| `11` | Agile Optimization | Act. 22b / Act. 29 (Diap. 16) | **Erik Chao (B)** (`B3`) | ✅ [`11/agile-optimization/`](11/agile-optimization/) | [11](slides-md/11%20Agile%20Optimization.md) |
| `12` | Genetic Algorithms I | Act. 23 (36), Act. 24 (45), Act. 25 (53) | **Erik Chao (B)** (`B1`) *(+ A feedback)* | ✅ [`12/ga-onemax/`](12/ga-onemax/) · ✅ [`12/ga-knapsack/`](12/ga-knapsack/) · ✅ [`12/ga-portfolio/`](12/ga-portfolio/) (+ feedback A y B pendiente) | [12](slides-md/12%20Genetic%20Algorithms%20I.md) |
| `13` (`11/`) | Genetic Algorithms II | Act. 26 (27), Act. 27 (42), Act. 28 (51) | **Borja Albert Gramaje (A)** (`A3`) | ✅ [`11/ga-tsp/`](11/ga-tsp/) · ✅ [`11/ga-vrp-deap/`](11/ga-vrp-deap/) · ✅ [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) · ✅ [`11/ga-top-deap/`](11/ga-top-deap/) | [13](slides-md/13%20Genetic%20Algorithms%20II.md) |

---

## TODO por código de documento

### `01a` — Optimization Modeling 101
> Archivo: [01a Optimization Modeling 101.md](slides-md/01a%20Optimization%20Modeling%20101.md)

- [x] **Actividad 1 (Diap. 69) — Portfolio Optimization (QP)** · 👤 **Erik Chao (B)** (`B1`) · ⚖️ `3 pts`
  - [x] Explicar la versión básica del problema de optimización de carteras y su modelo de programación cuadrática (QP).
  - [x] Resolver las instancias `port1` a `port5` (OR-Library de Beasley) con un solver (Gurobi, Cplex, OSQP, HiGHS o SCIP) y justificar la elección.
  - [x] Reportar tiempos de cómputo y representar gráficamente la frontera eficiente sin restricciones y la generada con `portf1` a `portf5`.
  - [x] Redactar artículo tutorial de 3 páginas en PDF y entregar el código Python/Julia en fichero aparte.

---

### `01b` — Metaheuristic Optimization
> Archivo: [01b Metaheuristic Optimization.md](slides-md/01b%20Metaheuristic%20Optimization.md) · Carpeta: [`01b/greedy-tsp/`](01b/greedy-tsp/)

- [x] **Actividad 2 (Diap. 26) — Heurística Greedy para el TSP** · 👤 **Borja Albert Gramaje (A)** (`A1`) · ⚖️ `2 pts`
  - [x] Implementar heurística voraz (*greedy*, single-start y multi-start NN) para el TSP usando instancias de TSPLIB95 (`burma14` a `ch150`).
  - [x] Medir tiempos de cómputo y generar representación gráfica de las soluciones (`01b/greedy-tsp/figures/`).
  - [x] Redactar artículo tutorial de 3 páginas en PDF ([`01b/greedy-tsp/report/paper.pdf`](01b/greedy-tsp/report/paper.pdf)) e incluir código Python SOLID separado.

---

### `01d` — Modern X-Heuristics
> Archivo: [01d Modern X-Heuristics.md](slides-md/01d%20Modern%20X-Heuristics.md)

- [x] **Actividad 3 (Diap. 16) — Artículo sobre X-Heuristics** · 👤 **Erik Chao (B)** (`B3`) · ⚖️ `1,5 pts` · [`01d/x-heuristics-review/`](01d/x-heuristics-review/)
  - [x] Revisar las referencias: Juan et al. (2023, *Annals of Operations Research*) y la tesis doctoral de Martín Solano (2025).
  - [x] Redactar artículo tutorial de 3 páginas (taxonomía por característica del problema, aplicaciones por sector, *gaps* recalculados de Juan et al. 2023: simheurística `+6.86 %`, heurística/BRA/metaheurística `4.17`/`1.82`/`0.71 %`, conexión con el bloque B); [`paper.pdf`](01d/x-heuristics-review/report/paper.pdf).

---

### `02a` — Random Search
> Archivo: [02a Random Search.md](slides-md/02a%20Random%20Search.md)

- [x] **Actividad 4 (Diap. 47) — Random Search & Greedy para Mochila (Pisinger)** · 👤 **Erik Chao (B)** (`B1`) · ⚖️ `2,5 pts`
  - [x] Implementar búsqueda aleatoria (*random search*) y heurística *greedy* para las instancias clásicas de baja dimensión de Pisinger (GitHub).
  - [x] Comparar los resultados obtenidos frente a las soluciones óptimas.
  - [x] Redactar artículo de 3 páginas en PDF y entregar el código Python/Julia en fichero aparte.

---

### `02b` — VRP and CWS Heuristic
> Archivo: [02b VRP and CWS Heuristic.md](slides-md/02b%20VRP%20and%20CWS%20Heuristic.md) · Carpeta: [`02b/cws-vrp/`](02b/cws-vrp/)

- [x] **Actividad 5 (Diap. 25) — Heurística de ahorros (CWS) para el VRP** · 👤 **Borja Albert Gramaje (A)** (`A2`) · ⚖️ `3 pts`
  - [x] Implementar la heurística paralela de ahorros de Clarke & Wright (`shared/algorithms/vrp/savings.py`).
  - [x] Probarla en 13 instancias CVRPLIB y comparar los resultados con la tabla del artículo JORS.
  - [x] Redactar artículo de 3 páginas ([`02b/cws-vrp/report/paper.pdf`](02b/cws-vrp/report/paper.pdf)).

---

### `03a` — Biased-Randomized Algorithms
> Archivo: [03a Biased-Randomized Algorithms.md](slides-md/03a%20Biased-Randomized%20Algorithms.md)

- [x] **Actividad 6 (Diap. 20) — Análisis de artículo BRA + código ilustrativo** · 👤 **Borja Albert Gramaje (A)** (`A2`) · ⚖️ `2 pts` · [`03a/bra-analysis/`](03a/bra-analysis/)
  - [x] Elegir al menos uno de los artículos (Grasas et al., 2017) y preparar un análisis comentado ([`03a/bra-analysis/report/paper.pdf`](03a/bra-analysis/report/paper.pdf)).
  - [ ] **[PENDING]** *(Opcional — presentación, pospuesto)* Preparar presentación en clase sobre el artículo.
  - [x] Desarrollar código que ilustre cómo la aleatorización sesgada (BR) mejora una heurística constructiva dada (CWS vs. BR-CWS vs. Uniforme).

- [x] **Actividad 7 (Diap. 33) — Mejoras del BRA para el TSP** · 👤 **Borja Albert Gramaje (A)** (`A1`) · ⚖️ `2 pts` · [`03a/bra-tsp/`](03a/bra-tsp/)
  - [x] Empezar cada ejecución desde una ciudad distinta (rotación cíclica).
  - [x] Estudiar el mejor rango del parámetro $\alpha$ / $\beta$.
  - [x] Mejorar la generación geométrica ($O(1)$ analítico vs. $O(k)$ explícito, speedup ~24$\times$) y analizar convergencia con iteraciones.
  - [x] *(Opcional 1)* Comparar el rendimiento de *greedy* y BRA en distintas instancias TSPLIB95 frente a las BKS y extraer conclusiones (marcado como *Optional Activity 1* en [`03a/bra-tsp/report/paper.pdf`](03a/bra-tsp/report/paper.pdf)).
  - [x] *(Opcional 2)* Transformar una heurística constructiva en BRA en otro problema de optimización: **0-1 Knapsack** (`03a/bra-tsp/src/bra_knapsack.py`, marcado como *Optional Activity 2* en el paper).

- [x] **Actividad 8 (Diap. 63) — Revisión bibliográfica de Biased Randomization** · 👤 **Erik Chao (B)** (`B3`) · ⚖️ `2 pts` · [`03a/bra-literature/`](03a/bra-literature/)
  - [x] Buscar artículos con `'biased randomization'` / `'biased randomisation'` y construir una tabla por área de aplicación (Scopus/Scholar sin API abierta → **OpenAlex**, consulta reproducible del 27-dic-2026: 119 artículos con el término exacto; rutas de vehículos 50, *scheduling* 12, localización 8, TOP/drones 8).
  - [x] Elegir dos artículos de las diapositivas y preparar un resumen y una presentación de una diapositiva de cada uno (González-Martín et al. 2012 RandSHARP y Juan et al. 2011 SR-GCWS-CS; [`paper.pdf`](03a/bra-literature/report/paper.pdf)).

---

### `03c` — BRAs Selected Applications
> Archivo: [03c BRAs Selected Applications.md](slides-md/03c%20BRAs%20Selected%20Applications.md) · Carpeta: [`03c/bra-selected-app/`](03c/bra-selected-app/)

- [x] **Actividad 9 (Diap. 28) — Implementación propia de un BRA de artículo (SR-GCWS-CS)** · 👤 **Borja Albert Gramaje (A)** (`A2`) · ⚖️ `3 pts`
  - [x] Elegir uno de los artículos presentados (Juan et al., 2010/2011 — SR-GCWS-CS).
  - [x] Implementar una versión simplificada del artículo (Juan et al., 2010/2011: BR-CWS + caché de rutas + 2-opt intra-ruta + **Geometric Splitting** por sectores polares, gap medio `5.74% -> 1.95%`).
  - [x] Redactar artículo de 3 páginas ([`03c/bra-selected-app/report/paper.pdf`](03c/bra-selected-app/report/paper.pdf)).

---

### `04` — GRASP and PJS Heuristic TOP
> Archivo: [04 GRASP and PJS Heuristic TOP.md](slides-md/04%20GRASP%20and%20PJS%20Heuristic%20TOP.md)

- [x] **Actividad 10 (Diap. 22) — GRASP para el TSP** · 👤 **Borja Albert Gramaje (A)** (`A1`) · ⚖️ `2,5 pts` · [`04/grasp-tsp/`](04/grasp-tsp/)
  - [x] Leer un artículo sobre GRASP (Ferone et al., 2019), escribir resumen breve y asignarle nota (9/10).
  - [x] Programar en Python un algoritmo GRASP propio para el TSP (`04/grasp-tsp/src/grasp_tsp.py`).
  - [x] *(Opcional 1)* Explicar la lógica "oculta" de `stochasticTwoOpt()` (marcado como *Optional Activity 1* en [`04/grasp-tsp/report/paper.pdf`](04/grasp-tsp/report/paper.pdf)).
  - [x] *(Opcional 2)* Mejorar el GRASP (2-opt determinista $O(1)$-delta + BR-GRASP) y documentar resultados (*Optional Activities 2 & 3* en el paper).
  - [x] *(Opcional 3)* Ejecutar experimentos computacionales en otras instancias de TSPLIB95 (5 instancias: `bayg29` a `kroA100`).

- [x] **Actividad 11 (Diap. 34) — Heurística PJS para el TOP** · 👤 **Borja Albert Gramaje (A)** (`A2`) · ⚖️ `3 pts` · [`04/pjs-top/`](04/pjs-top/)
  - [x] Programar en Python la heurística PJS (*Parallel Juan Savings*) para el TOP (`shared/algorithms/top/pjs.py`).
  - [x] Probarla en 15 instancias Chao et al. y realizar análisis de datos de sensibilidad a $\alpha$.
  - [x] *(Opcional 1)* Combinar conceptos GRASP con la heurística PJS (`GRASP-PJS`: Value RCL + `TOPLocalSearch` VND en `04/pjs-top/src/grasp_pjs.py`, gap medio **1,14%**).
  - [x] *(Opcional 2)* Mejorar GRASP-PJS usando *biased randomization* (`BR-GRASP-PJS`, gap medio **0,97%**, 12/15 BKS exactos, marcado como *Optional Activities* en [`04/pjs-top/report/paper.pdf`](04/pjs-top/report/paper.pdf)).

---

### `05` — ILS, TS and NEH Heuristic PFSP
> Archivo: [05 ILS, TS and NEH Heuristic PFSP.md](slides-md/05%20ILS,%20TS%20and%20NEH%20Heuristic%20PFSP.md)

- [x] **Actividad 12 (Diap. 21) — ILS para el TSP** · 👤 **Borja Albert Gramaje (A)** (`A1`) · ⚖️ `2,5 pts` · [`05/ils-tsp/`](05/ils-tsp/)
  - [x] Leer un artículo sobre ILS (Lourenço et al., 2010), escribir resumen breve y puntuarlo (9,5/10).
  - [x] Programar en Python un algoritmo ILS propio para el TSP con perturbación *double-bridge* (`05/ils-tsp/src/ils_tsp.py`).
  - [x] Explicar la lógica "oculta" de `stochasticTwoOpt()`.
  - [x] *(Opcional 1)* Mejorar el ILS (2-opt determinista $O(1)$-delta + aceptación SA $T_0=25$, marcado como *Optional Activities* en [`05/ils-tsp/report/paper.pdf`](05/ils-tsp/report/paper.pdf)).
  - [x] *(Opcional 2)* Realizar experimentos computacionales en 5 instancias TSPLIB95 (0,23% gap medio; óptimo exacto en `bayg29`, `berlin52` y `kroA100`).

- [x] **Actividad 13 (Diap. 37) — Tabu Search para el TSP** *(Parte III marcada como opcional en índice)* · 👤 **Borja Albert Gramaje (A)** (`A1`) · ⚖️ `2,5 pts` · [`05/ts-tsp/`](05/ts-tsp/)
  - [x] Programar en Python un algoritmo de Búsqueda Tabú (TS) basado en aristas + aspiración global (`3.65%`) y mejora **Adaptive-TS** (LTM frecuencias + Path Relinking, `1.61%`, `0.00%` en `bayg29`).
  - [x] Ejecutar experimentos computacionales con 5 instancias TSPLIB95 y redactar paper ([`05/ts-tsp/report/paper.pdf`](05/ts-tsp/report/paper.pdf)).
  - [x] *(Opcional — vídeo YouTube INFORMS)* Resumen crítico del tutorial de INFORMS sobre Tabu Search por Manuel Laguna (`youtu.be/-k859txmZgI`, sin *Scatter Search*, min. 00:00–65:16) en paper propio de 3 páginas ([`05/ts-tsp/report/informs_ts_summary.pdf`](05/ts-tsp/report/informs_ts_summary.pdf)).

- [x] **Actividad 14 (Diap. 63) — Artículo de 3 páginas sobre PFSP** · 👤 **Erik Chao (B)** (`B2`) · ⚖️ `3,5 pts` · [`05/pfsp-neh/`](05/pfsp-neh/)
  - [x] Reproducir Juan et al. (2014) ILS-ESP frente a IG-D4T04 y RandIG en 90 instancias de Taillard (10 réplicas de `0,01·n·m` s): gaps BEST10/AVG10 `0,23 %`/`0,35 %` (artículo `0,27 %`/`0,44 %`), RandIG el mejor (`0,20 %`/`0,31 %`); [`paper.pdf`](05/pfsp-neh/report/paper.pdf).
  - [x] *(Opcional 1)* *Biased randomization*: ablación con NEH determinista y agentes paralelos en 50×20 (`0,353 %` vs `0,386 %` con 30 agentes).
  - [x] *(Opcional 2)* Numba: NEH `122–329×` más rápido que Python puro.

---

### `06` — Recent Applications of BRAs
> Archivo: [06 Recent Applications of BRAs.md](slides-md/06%20Recent%20Applications%20of%20BRAs.md) · Carpeta: [`06/grasp-ils-bra/`](06/grasp-ils-bra/)

- [x] **Actividad 15 (Diap. 40) — GRASP/ILS + BRA sobre artículo reciente** · 👤 **Borja Albert Gramaje (A)** (`A2`) · ⚖️ `3,5 pts`
  - [x] Desarrollar en Python un algoritmo híbrido **BR-ILS** (*destroy-and-repair* BR + VND + SA `1.98%` + mejora **Demon/Credit sin parámetros + RouteCache** `1.77%`).
  - [x] Resolver 7 benchmarks CVRPLIB con estudio de ablación (CWS 5,60% $\rightarrow$ BR-CWS 3,37% $\rightarrow$ BR-ILS 1,98%) y redactar paper ([`06/grasp-ils-bra/report/paper.pdf`](06/grasp-ils-bra/report/paper.pdf)).
  - [ ] **[PENDING]** *(Opcional — presentación, pospuesto)* Preparar presentación en clase explicando el trabajo sobre BRAs.

---

### `07` — Simulation Modeling 101
> Archivo: [07 Simulation Modeling 101.md](slides-md/07%20Simulation%20Modeling%20101.md)

- [x] **Actividad 16 (Diap. 15) — Lectura y resumen de introducción a simulación** · 👤 **Erik Chao (B)** (`B2`) · ⚖️ `1 pt` · [`07/sim-intro-summary/`](07/sim-intro-summary/)
  - [x] Leer y resumir Raychaudhuri (2008) y White & Ingalls (2015), con reproducción de sus ejemplos (AD `0,1763`/`0,1871` e IC de los dados `[6,8847; 7,0493]` exactos); [`paper.pdf`](07/sim-intro-summary/report/paper.pdf).

- [x] **Actividad 17 (Diap. 27) — Input Modeling y ajuste de distribuciones** · 👤 **Erik Chao (B)** (`B2`) · ⚖️ `2 pts` · [`07/input-modeling/`](07/input-modeling/)
  - [x] Leer y resumir Biller & Nelson (2002) y Law (2011) (detectado error en Biller & Nelson: la pérdida con vida uniforme es `250 $`, no `3500 $`).
  - [x] Generar 50 observaciones de 3 distribuciones en Excel (COM), ajustarlas en Python (6 candidatos, AIC, KS/AD con *p*-valores *bootstrap*) e informe con capturas; [`paper.pdf`](07/input-modeling/report/paper.pdf).

- [x] **Actividad 18 (Diap. 34) — Simulación Monte Carlo en hoja de cálculo (librería)** · 👤 **Erik Chao (B)** (`B2`) · ⚖️ `1,5 pts` · [`07/mcs-spreadsheet/`](07/mcs-spreadsheet/)
  - [x] Reconstruir el modelo en Excel y explicar fórmulas (media `197,38 €`, IC `[177,03; 217,72]` con exacto `200 €`; Python reproduce cada réplica; óptimo `Q = 150`, `262,50 €`); [`paper.pdf`](07/mcs-spreadsheet/report/paper.pdf).
  - [ ] *(Opcional — vídeo YouTube)* Aplicar el truco de Excel del vídeo para múltiples réplicas y documentarlo con capturas.

- [x] **Actividad 19 (Diap. 63) — Simulación de Eventos Discretos (DES) + reproducción de artículo** · 👤 **Erik Chao (B)** (`B2`) · ⚖️ `3,5 pts` · [`07/des-simulation/`](07/des-simulation/)
  - [x] Ejemplo DES en SimPy (*flow shop* con servidores paralelos y reentrada al mismo servidor), traza de eventos y Gantt.
  - [x] Reproducir Juan et al. (2020, WSC) heurística de eventos discretos: medias `1345,8`/`1329,7`/`2341,8`/`2261,7` frente a `1392,7`/`1372,0`/`2397,3`/`2265,5`; [`paper.pdf`](07/des-simulation/report/paper.pdf).

---

### `08` — Simheuristics Theory & Practice
> Archivo: [08 Simheuristics Theory & Practice.md](slides-md/08%20Simheuristics%20Theory%20&%20Practice.md)

- [x] **Actividad 20 (Diap. 67) — Simheurísticas: lecturas + implementación + artículo** · 👤 **Erik Chao (B)** (`B2`) · ⚖️ `4 pts` · [`08/simheuristics/`](08/simheuristics/)
  - [x] Leer dos artículos sobre simheurísticas y puntuarlos: Juan et al. (2022) tutorial `8,5/10`; Castaneda et al. (2022) PFSP difuso-estocástico `7/10`.
  - [x] Implementar la simheurística (escenario estocástico de Castaneda et al.) en 30 instancias de Taillard: reducción del makespan esperado `0,28 %` (artículo `0,20 %`), mejor en 78/90 ejecuciones; supervivencia de ta002 reproducida; [`paper.pdf`](08/simheuristics/report/paper.pdf).
  - [ ] *(Opcional)* Presentar el trabajo en clase.

---

### `09` — Learnheuristics *(actualizado a Drive 2026–27)*
> Archivo: [09 Learnheuristics.md](slides-md/09%20Learnheuristics.md)

- [x] **Actividad 21 (Diap. 21) — Learnheuristics (código + paper 3 págs.)** · 👤 **Erik Chao (B)** (`B3`) · [`09/learnheuristics/`](09/learnheuristics/)
  - [x] Leer, resumir y puntuar Tobar-Fernández et al. (2026, sim-learnheuristic para el TOP estocástico contextual): `7.5/10`.
  - [x] Reproducir sus experimentos (12 instancias × 5 contextos, MH / SH / SLH): `214.7` / `216.8` / `242.9`, SLH el mejor en las 12 instancias (+`12.4 %` sobre SH); [`paper.pdf`](09/learnheuristics/report/paper.pdf).

---

### `10` — Discrete-Event Heuristics *(desdoblado en Drive 2026–27)*
> Archivo: [10 Discrete-Event Heuristics.md](slides-md/10%20Discrete-Event%20Heuristics.md)

- [x] **Actividad 22a (Diap. 8) — Discrete-Event Heuristics (código + paper 3 págs.)** · 👤 **Erik Chao (B)** (`B3`) · [`10/deh/`](10/deh/)
  - [x] Leer, resumir y puntuar Martin et al. (2024, BR-DEH autoadaptativo para el RCPSP): `8/10`.
  - [x] Reproducir sus experimentos en PSPLIB (1560 instancias, 8 semillas): BEST `0.05`/`11.40`/`34.23 %` en j30/j60/j120 (artículo `0.01`/`10.91`/`32.55 %`) + ablación; [`paper.pdf`](10/deh/report/paper.pdf).

---

### `11` — Agile Optimization *(Actividad 29 — desdoblado en Drive 2026–27)*
> Archivo: [11 Agile Optimization.md](slides-md/11%20Agile%20Optimization.md)

- [x] **Actividad 22b / Act. 29 (Diap. 16) — Agile Optimization (código + paper 3 págs.)** · 👤 **Erik Chao (B)** (`B3`) · [`11/agile-optimization/`](11/agile-optimization/)
  - [x] Leer, resumir y puntuar Neroni et al. (2025, algoritmo ágil para el MS-TOP): `7/10`.
  - [x] Reproducir sus Tablas 1 y 2 (56 instancias): Heur/RTMeta/IntMeta `897.0`/`1003.1`/`1060.4` con dos fuentes (artículo `990.6`/`1043.9`/`1090.2`) y `1513.4`/`1614.6`/`1695.4` con tres (`1580.5`/`1655.8`/`1741.9`), conjunto vs separado `+20.4 %` y `+19.5 %` (artículo `+19.9 %` y `+20.3 %`); la referencia separada del artículo usa el `T_max` relajado; [`paper.pdf`](11/agile-optimization/report/paper.pdf).

---

### `12` (antiguo `10`) — Genetic Algorithms I *(actualizado a Drive 2026–27)*
> Archivo: [12 Genetic Algorithms I.md](slides-md/12%20Genetic%20Algorithms%20I.md)

- [x] **Actividad 23 (Diap. 36) — GA para One-Max** · 👤 **Erik Chao (B)** (`B1`) · ⚖️ `2 pts` · [`12/ga-onemax/`](12/ga-onemax/)
  - [x] Reproducir el código del GA para One-Max (`src/onemax_ga.py`, `src/onemax_deap.py`) con capturas reales (`figures/console_onemax.png`) y explicaciones en el informe.
  - [x] Realizar *fine tuning* de parámetros (éxito 0,00 → 1,00 en 100 bits; `N=100`, `pc=0,6`, `pm=0,3`, `indpb=0,02`, `k=50`), reportar mejores valores y redactar **artículo de 3 páginas** ([`12/ga-onemax/report/paper.pdf`](12/ga-onemax/report/paper.pdf)).

- [x] **Actividad 24 (Diap. 45) — GA para la Mochila 0-1 (`Knapsack_GA.py`)** · 👤 **Erik Chao (B)** (`B1`) · ⚖️ `1,5 pts` · [`12/ga-knapsack/`](12/ga-knapsack/)
  - [x] Reproducir `Knapsack_GA.py` con capturas reales (`figures/console_knapsack.png`) y explicaciones; óptimo del turista `1030` verificado por DP exacta (`shared/algorithms/knapsack/exact.py`).
  - [x] Buscar ejemplos de aplicaciones del problema de la mochila en distintos campos y redactar **artículo de 3 páginas** ([`12/ga-knapsack/report/paper.pdf`](12/ga-knapsack/report/paper.pdf)).

- [ ] **Actividad 25 (Diap. 53) — GA con DEAP para Carteras (`POP_GA_DEAP.py`) + Feedback obligatorio** · 👤 **Erik Chao (B)** (`B1`) *(+ **Borja Albert Gramaje (A)** en feedback)* · ⚖️ `1,5 pts`
  - [x] Reproducir `POP_GA_DEAP.py` con capturas reales (`figures/console_pop.png`) y explicaciones; comparación con el QP exacto (OSQP) en `rpop_data_1`/`rpop_data_2` (`12/ga-portfolio/`).
  - [x] Buscar aplicaciones de optimización de carteras en distintos campos y redactar **artículo de 3 páginas** ([`12/ga-portfolio/report/paper.pdf`](12/ga-portfolio/report/paper.pdf)) *(ya no figura como opcional en Drive 2026–27)*.
  - [ ] **[PENDING — OBLIGATORIO (`Mandatory!!`)]** — **Borja Albert Gramaje (A):** escribir feedback breve del curso y autoevaluación de participación en clase (0–10) justificada.
  - [ ] **[PENDING — OBLIGATORIO (`Mandatory!!`)]** — **Erik Chao (B):** escribir feedback breve del curso y autoevaluación de participación en clase (0–10) justificada.

---

### `13` (antiguo `11`) — Genetic Algorithms II
> Archivo: [13 Genetic Algorithms II.md](slides-md/13%20Genetic%20Algorithms%20II.md)

- [x] **Actividad 26 (Diap. 27) — GA con DEAP para el TSP** · 👤 **Borja Albert Gramaje (A)** (`A3`) · ⚖️ `2,5 pts` · [`11/ga-tsp/`](11/ga-tsp/)
  - [x] Reproducir el código DEAP del TSP (`shared/algorithms/ga/elitism.py` + `11/ga-tsp/src/tsp_ga.py`) comparando sin/con elitismo.
  - [x] Realizar análisis de *fine tuning* de parámetros (`bayg29`: 9,75% $\rightarrow$ 0,75% gap).
  - [x] Ejecutar múltiples semillas (1 a 12) simulando paralelo (óptimo 1,610 con la 2.ª semilla; 2/30 aciertos con semillas nuevas) y redactar paper de 3 páginas ([`11/ga-tsp/report/paper.pdf`](11/ga-tsp/report/paper.pdf)).

- [x] **Actividad 27 (Diap. 42) — GA con DEAP para VRP (`vrp.py`) + Extensión CVRP** · 👤 **Borja Albert Gramaje (A)** (`A3`) · ⚖️ `2 pts` · [`11/ga-vrp-deap/`](11/ga-vrp-deap/)
  - [x] Reproducir `vrp.py` (`11/ga-vrp-deap/src/vrp_deap.py`) con codificación por separadores en `bayg29` ($m=3$, depósito 12).
  - [x] Realizar *fine tuning* (mejora del 9,3% en ruta máxima media y 10,8% en distancia total).
  - [x] *(Opcional / Slide 42 & 55 CVRP)* Extender el código DEAP a **CVRP con demandas y capacidad** mediante **penalización de Lagrange** (`11.66%`) y mejora **BR-CWS Seeding + reparación + 2-opt** (`2.73%`, supera a CWS en 4/4 instancias CVRPLIB), marcado como *Optional Activity* en [`11/ga-vrp-deap/report/paper.pdf`](11/ga-vrp-deap/report/paper.pdf).

- [x] **Actividad 28 (Diap. 51) — GA sin DEAP para CVRP + Extensión DEAP TOP (Drive Slide 51)** · 👤 **Borja Albert Gramaje (A)** (`A3`) · ⚖️ `2,5 + 2,5 pts`
  - [x] Reproducir `solve-vrp-25.py` sin DEAP (`11/ga-cvrp-custom/src/cvrp_ga.py`), hacer *fine tuning*, probar *crossover rate* y nuevos operadores de cruce (2-Point Repair vs. Order-Split OX vs. Route-Exchange), y redactar paper ([`11/ga-cvrp-custom/report/paper.pdf`](11/ga-cvrp-custom/report/paper.pdf)).
  - [x] *(Extensión Opcional / Drive Diap. 51)* **"Using DEAP, write a 3-page paper on any TOP, CDP, PFSP, POP, or ARP variant"**: implementado **GA DEAP Elitista + LS + mejora BR-PJS Seeding para TOP** ([`11/ga-top-deap/`](11/ga-top-deap/), gap medio `2.45%` vs. `18.80%` de PJS) con artículo propio de 3 páginas ([`11/ga-top-deap/report/paper.pdf`](11/ga-top-deap/report/paper.pdf)).

---

## Tareas comunes y coordinación (`A + B`)

- [x] **Plantilla común:** plantilla LaTeX estilo MDPI *Algorithms* (Prof. Angel A. Juan) unificada en [`shared/paper/icso_paper.sty`](shared/paper/icso_paper.sty).
- [x] **Reutilización de código SOLID:** núcleo común en [`shared/`](shared/) compartido por los 14 proyectos de Borja Albert Gramaje (A) (`pytest`: 8/8 passing, `ruff`: 0 errores).
- [ ] **[PENDING]** **Feedback y autoevaluación (Act. 25, obligatorio):** ambos redactan su propio feedback y nota (0–10) justificada.
- [ ] **[PENDING]** **Revisión cruzada:** antes de entregar, cada uno revisa las actividades del otro para defenderlas en el examen oral.
- [ ] **[PENDING]** **Montaje y entrega final:** compilar el informe final (+ código) y subirlo a PoliformaT antes del **31/12/2026**.

---

## Documentos sin homeworks (52 presentaciones)

Ninguna de las otras 52 presentaciones de `slides-md/` contiene diapositivas de Homework/Lab: `00 UPV Course Overview`, `01c`, `02c`, `03b`, `05a..05e`, `06b..06f`, `07a..07f`, `08a..08h`, `09a..09e`, `10a..10f`, `11a..11g`, `12a..12d`, `14a`, `14b`.
