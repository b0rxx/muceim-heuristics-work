# Metaheuristic Optimization — TODO de Homeworks y Lab Activities (TRA + LAB)

- **Total real en Drive (curso 2026–27):** **29 actividades** en 17 documentos (13 + 1 extensión Drive Diap. 51 del **Compañero A**, 16 del **Compañero B**).
- **Equipo:** 2 personas (**Compañero A** y **Compañero B**).
- **Entrega:** Informe único en PDF por PoliformaT (+ ficheros de código).
- **Fecha límite:** **31/12/2026**.

> **Nota sobre sincronización con `slides-md/` (Drive 2026–27):**
> 1. El antiguo bloque `09 Learnheuristics & DEH & Agile Optimization` está dividido en **3 decks independientes** (`09 Learnheuristics`, `10 Discrete-Event Heuristics`, `11 Agile Optimization`), cada uno con su propia diapositiva de Homework (código Python/Julia + artículo de 3 páginas), elevando el total real de **28 a 29 actividades**.
> 2. En `12 Genetic Algorithms I` (antiguo `10`), las actividades 23, 24 y 25 ahora exigen **artículo de 3 páginas** (y las aplicaciones de Knapsack y Portfolio ya no figuran como opcionales).
> 3. En `13 Genetic Algorithms II` (antiguo `11`), la Diap. 51 incorpora la extensión **"Using DEAP, write a 3-page paper on any TOP, CDP, PFSP, POP, or ARP variant"** (implementada por Compañero A en [`11/ga-top-deap/`](11/ga-top-deap/)).
> 4. Los opcionales que requieren ver **vídeos de YouTube** o preparar **presentaciones de clase** quedan marcados como pendientes `[ ]` por decisión expresa.

---

## Resumen del reparto

| Métrica | Compañero A | Compañero B |
|---------|-------------|-------------|
| **Perfil** | Rutas y metaheurísticas: TSP, VRP, TOP y GA para rutas | Modelado, mochila y carteras, scheduling, simulación y revisión bibliográfica |
| **Bloques** | **A1** TSP (11,5 pts) · **A2** VRP/TOP/BRA (14,5 pts) · **A3** GA Rutas + DEAP TOP (9,5 pts) | **B1** Mochila/Carteras/GA · **B2** Scheduling/Simulación/SimH · **B3** Bibliografía/LH/DEH/Agile |
| **Nº de actividades** | **13** (+ 1 extensión Slide 51 + 1 paper resumen INFORMS = **15 papers PDF**) | **16** (al desdoblar `10 DEH` y `11 Agile`) |
| **Estado programación + papers** | **15 / 15 papers PDF completados** (incluidos todos los opcionales de programación + tutorial INFORMS TS) | Pendiente (Compañero B) |

---

## Índice rápido por código

| Código | Documento (Drive) | Actividades | Responsable | Carpeta / Estado | Slides MD |
|--------|-------------------|-------------|-------------|------------------|-----------|
| `01a` | Optimization Modeling 101 | Act. 1 (Diap. 69) | **Compañero B** (`B1`) | Pendiente B | [01a](slides-md/01a%20Optimization%20Modeling%20101.md) |
| `01b` | Metaheuristic Optimization | Act. 2 (Diap. 26) | **Compañero A** (`A1`) | ✅ [`01b/greedy-tsp/`](01b/greedy-tsp/) | [01b](slides-md/01b%20Metaheuristic%20Optimization.md) |
| `01d` | Modern X-Heuristics | Act. 3 (Diap. 16) | **Compañero B** (`B3`) | Pendiente B | [01d](slides-md/01d%20Modern%20X-Heuristics.md) |
| `02a` | Random Search | Act. 4 (Diap. 47) | **Compañero B** (`B1`) | Pendiente B | [02a](slides-md/02a%20Random%20Search.md) |
| `02b` | VRP and CWS Heuristic | Act. 5 (Diap. 25) | **Compañero A** (`A2`) | ✅ [`02b/cws-vrp/`](02b/cws-vrp/) | [02b](slides-md/02b%20VRP%20and%20CWS%20Heuristic.md) |
| `03a` | Biased-Randomized Algorithms | Act. 6 (20), Act. 7 (33), Act. 8 (63) | **A** (`A2`, `A1`) / **B** (`B3`) | ✅ [`03a/bra-analysis/`](03a/bra-analysis/) · ✅ [`03a/bra-tsp/`](03a/bra-tsp/) | [03a](slides-md/03a%20Biased-Randomized%20Algorithms.md) |
| `03c` | BRAs Selected Applications | Act. 9 (Diap. 28) | **Compañero A** (`A2`) | ✅ [`03c/bra-selected-app/`](03c/bra-selected-app/) | [03c](slides-md/03c%20BRAs%20Selected%20Applications.md) |
| `04` | GRASP and PJS Heuristic TOP | Act. 10 (22), Act. 11 (34) | **Compañero A** (`A1`, `A2`) | ✅ [`04/grasp-tsp/`](04/grasp-tsp/) · ✅ [`04/pjs-top/`](04/pjs-top/) | [04](slides-md/04%20GRASP%20and%20PJS%20Heuristic%20TOP.md) |
| `05` | ILS, TS and NEH Heuristic PFSP | Act. 12 (21), Act. 13 (37), Act. 14 (63) | **A** (`A1`) / **B** (`B2`) | ✅ [`05/ils-tsp/`](05/ils-tsp/) · ✅ [`05/ts-tsp/`](05/ts-tsp/) | [05](slides-md/05%20ILS,%20TS%20and%20NEH%20Heuristic%20PFSP.md) |
| `06` | Recent Applications of BRAs | Act. 15 (Diap. 40) | **Compañero A** (`A2`) | ✅ [`06/grasp-ils-bra/`](06/grasp-ils-bra/) | [06](slides-md/06%20Recent%20Applications%20of%20BRAs.md) |
| `07` | Simulation Modeling 101 | Act. 16 (15), 17 (27), 18 (34), 19 (63) | **Compañero B** (`B2`) | Pendiente B | [07](slides-md/07%20Simulation%20Modeling%20101.md) |
| `08` | Simheuristics Theory & Practice | Act. 20 (Diap. 67) | **Compañero B** (`B2`) | Pendiente B | [08](slides-md/08%20Simheuristics%20Theory%20&%20Practice.md) |
| `09` | Learnheuristics | Act. 21 (Diap. 21) | **Compañero B** (`B3`) | Pendiente B | [09](slides-md/09%20Learnheuristics.md) |
| `10` | Discrete-Event Heuristics | Act. 22a (Diap. 8) | **Compañero B** (`B3`) | Pendiente B | [10](slides-md/10%20Discrete-Event%20Heuristics.md) |
| `11` | Agile Optimization | Act. 22b / Act. 29 (Diap. 16) | **Compañero B** (`B3`) | Pendiente B | [11](slides-md/11%20Agile%20Optimization.md) |
| `12` | Genetic Algorithms I | Act. 23 (36), Act. 24 (45), Act. 25 (53) | **Compañero B** (`B1`) *(+ A feedback)* | Pendiente B (+ feedback A) | [12](slides-md/12%20Genetic%20Algorithms%20I.md) |
| `13` (`11/`) | Genetic Algorithms II | Act. 26 (27), Act. 27 (42), Act. 28 (51) | **Compañero A** (`A3`) | ✅ [`11/ga-tsp/`](11/ga-tsp/) · ✅ [`11/ga-vrp-deap/`](11/ga-vrp-deap/) · ✅ [`11/ga-cvrp-custom/`](11/ga-cvrp-custom/) · ✅ [`11/ga-top-deap/`](11/ga-top-deap/) | [13](slides-md/13%20Genetic%20Algorithms%20II.md) |

---

## TODO por código de documento

### `01a` — Optimization Modeling 101
> Archivo: [01a Optimization Modeling 101.md](slides-md/01a%20Optimization%20Modeling%20101.md)

- [ ] **Actividad 1 (Diap. 69) — Portfolio Optimization (QP)** · 👤 **Compañero B** (`B1`) · ⚖️ `3 pts`
  - [ ] Explicar la versión básica del problema de optimización de carteras y su modelo de programación cuadrática (QP).
  - [ ] Resolver las instancias `port1` a `port5` (OR-Library de Beasley) con un solver (Gurobi, Cplex, OSQP, HiGHS o SCIP) y justificar la elección.
  - [ ] Reportar tiempos de cómputo y representar gráficamente la frontera eficiente sin restricciones y la generada con `portf1` a `portf5`.
  - [ ] Redactar artículo tutorial de 3 páginas en PDF y entregar el código Python/Julia en fichero aparte.

---

### `01b` — Metaheuristic Optimization
> Archivo: [01b Metaheuristic Optimization.md](slides-md/01b%20Metaheuristic%20Optimization.md) · Carpeta: [`01b/greedy-tsp/`](01b/greedy-tsp/)

- [x] **Actividad 2 (Diap. 26) — Heurística Greedy para el TSP** · 👤 **Compañero A** (`A1`) · ⚖️ `2 pts`
  - [x] Implementar heurística voraz (*greedy*, single-start y multi-start NN) para el TSP usando instancias de TSPLIB95 (`burma14` a `ch150`).
  - [x] Medir tiempos de cómputo y generar representación gráfica de las soluciones (`01b/greedy-tsp/figures/`).
  - [x] Redactar artículo tutorial de 3 páginas en PDF ([`01b/greedy-tsp/report/paper.pdf`](01b/greedy-tsp/report/paper.pdf)) e incluir código Python SOLID separado.

---

### `01d` — Modern X-Heuristics
> Archivo: [01d Modern X-Heuristics.md](slides-md/01d%20Modern%20X-Heuristics.md)

- [ ] **Actividad 3 (Diap. 16) — Artículo sobre X-Heuristics** · 👤 **Compañero B** (`B3`) · ⚖️ `1,5 pts`
  - [ ] Revisar las referencias: Juan et al. (2023, *Annals of Operations Research*) y la tesis doctoral de Martín Solano (2025).
  - [ ] Redactar artículo tutorial de 3 páginas en PDF sobre el concepto de X-Heuristics y sus aplicaciones en distintos sectores.

---

### `02a` — Random Search
> Archivo: [02a Random Search.md](slides-md/02a%20Random%20Search.md)

- [ ] **Actividad 4 (Diap. 47) — Random Search & Greedy para Mochila (Pisinger)** · 👤 **Compañero B** (`B1`) · ⚖️ `2,5 pts`
  - [ ] Implementar búsqueda aleatoria (*random search*) y heurística *greedy* para las instancias clásicas de baja dimensión de Pisinger (GitHub).
  - [ ] Comparar los resultados obtenidos frente a las soluciones óptimas.
  - [ ] Redactar artículo de 3 páginas en PDF y entregar el código Python/Julia en fichero aparte.

---

### `02b` — VRP and CWS Heuristic
> Archivo: [02b VRP and CWS Heuristic.md](slides-md/02b%20VRP%20and%20CWS%20Heuristic.md) · Carpeta: [`02b/cws-vrp/`](02b/cws-vrp/)

- [x] **Actividad 5 (Diap. 25) — Heurística de ahorros (CWS) para el VRP** · 👤 **Compañero A** (`A2`) · ⚖️ `3 pts`
  - [x] Implementar la heurística paralela de ahorros de Clarke & Wright (`shared/algorithms/vrp_savings.py`).
  - [x] Probarla en 13 instancias CVRPLIB y comparar los resultados con la tabla del artículo JORS.
  - [x] Redactar artículo de 3 páginas ([`02b/cws-vrp/report/paper.pdf`](02b/cws-vrp/report/paper.pdf)).

---

### `03a` — Biased-Randomized Algorithms
> Archivo: [03a Biased-Randomized Algorithms.md](slides-md/03a%20Biased-Randomized%20Algorithms.md)

- [x] **Actividad 6 (Diap. 20) — Análisis de artículo BRA + código ilustrativo** · 👤 **Compañero A** (`A2`) · ⚖️ `2 pts` · [`03a/bra-analysis/`](03a/bra-analysis/)
  - [x] Elegir al menos uno de los artículos (Grasas et al., 2017) y preparar un análisis comentado ([`03a/bra-analysis/report/paper.pdf`](03a/bra-analysis/report/paper.pdf)).
  - [ ] **[PENDING]** *(Opcional — presentación, pospuesto)* Preparar presentación en clase sobre el artículo.
  - [x] Desarrollar código que ilustre cómo la aleatorización sesgada (BR) mejora una heurística constructiva dada (CWS vs. BR-CWS vs. Uniforme).

- [x] **Actividad 7 (Diap. 33) — Mejoras del BRA para el TSP** · 👤 **Compañero A** (`A1`) · ⚖️ `2 pts` · [`03a/bra-tsp/`](03a/bra-tsp/)
  - [x] Empezar cada ejecución desde una ciudad distinta (rotación cíclica).
  - [x] Estudiar el mejor rango del parámetro $\alpha$ / $\beta$.
  - [x] Mejorar la generación geométrica ($O(1)$ analítico vs. $O(k)$ explícito, speedup ~24$\times$) y analizar convergencia con iteraciones.
  - [x] *(Opcional 1)* Comparar el rendimiento de *greedy* y BRA en distintas instancias TSPLIB95 frente a las BKS y extraer conclusiones (marcado como *Optional Activity 1* en [`03a/bra-tsp/report/paper.pdf`](03a/bra-tsp/report/paper.pdf)).
  - [x] *(Opcional 2)* Transformar una heurística constructiva en BRA en otro problema de optimización: **0-1 Knapsack** (`03a/bra-tsp/src/bra_knapsack.py`, marcado como *Optional Activity 2* en el paper).

- [ ] **Actividad 8 (Diap. 63) — Revisión bibliográfica de Biased Randomization** · 👤 **Compañero B** (`B3`) · ⚖️ `2 pts`
  - [ ] Buscar en Google Scholar o Scopus artículos con `'biased randomization'` / `'biased randomisation'` y construir una tabla por área de aplicación.
  - [ ] Elegir dos artículos de las diapositivas y preparar un resumen y una presentación de una diapositiva de cada uno.

---

### `03c` — BRAs Selected Applications
> Archivo: [03c BRAs Selected Applications.md](slides-md/03c%20BRAs%20Selected%20Applications.md) · Carpeta: [`03c/bra-selected-app/`](03c/bra-selected-app/)

- [x] **Actividad 9 (Diap. 28) — Implementación propia de un BRA de artículo (SR-GCWS-CS)** · 👤 **Compañero A** (`A2`) · ⚖️ `3 pts`
  - [x] Elegir uno de los artículos presentados (Juan et al., 2010/2011 — SR-GCWS-CS).
  - [x] Implementar versión propia SOLID (`03c/bra-selected-app/src/br_cws_cache.py`: caché de rutas + 2-opt intra-ruta).
  - [x] Redactar artículo de 3 páginas ([`03c/bra-selected-app/report/paper.pdf`](03c/bra-selected-app/report/paper.pdf)).

---

### `04` — GRASP and PJS Heuristic TOP
> Archivo: [04 GRASP and PJS Heuristic TOP.md](slides-md/04%20GRASP%20and%20PJS%20Heuristic%20TOP.md)

- [x] **Actividad 10 (Diap. 22) — GRASP para el TSP** · 👤 **Compañero A** (`A1`) · ⚖️ `2,5 pts` · [`04/grasp-tsp/`](04/grasp-tsp/)
  - [x] Leer un artículo sobre GRASP (Ferone et al., 2019), escribir resumen breve y asignarle nota (9/10).
  - [x] Programar en Python un algoritmo GRASP propio para el TSP (`04/grasp-tsp/src/grasp_tsp.py`).
  - [x] *(Opcional 1)* Explicar la lógica "oculta" de `stochasticTwoOpt()` (marcado como *Optional Activity 1* en [`04/grasp-tsp/report/paper.pdf`](04/grasp-tsp/report/paper.pdf)).
  - [x] *(Opcional 2)* Mejorar el GRASP (2-opt determinista $O(1)$-delta + BR-GRASP) y documentar resultados (*Optional Activities 2 & 3* en el paper).
  - [x] *(Opcional 3)* Ejecutar experimentos computacionales en otras instancias de TSPLIB95 (5 instancias: `bayg29` a `kroA100`).

- [x] **Actividad 11 (Diap. 34) — Heurística PJS para el TOP** · 👤 **Compañero A** (`A2`) · ⚖️ `3 pts` · [`04/pjs-top/`](04/pjs-top/)
  - [x] Programar en Python la heurística PJS (*Parallel Juan Savings*) para el TOP (`shared/algorithms/top_pjs.py`).
  - [x] Probarla en 15 instancias Chao et al. y realizar análisis de datos de sensibilidad a $\alpha$.
  - [x] *(Opcional 1)* Combinar conceptos GRASP con la heurística PJS (`GRASP-PJS`: Value RCL + `TOPLocalSearch` VND en `04/pjs-top/src/grasp_pjs.py`, gap medio **2,47%**).
  - [x] *(Opcional 2)* Mejorar GRASP-PJS usando *biased randomization* (`BR-GRASP-PJS`, gap medio **2,30%**, 9/15 BKS exactos, marcado como *Optional Activities* en [`04/pjs-top/report/paper.pdf`](04/pjs-top/report/paper.pdf)).

---

### `05` — ILS, TS and NEH Heuristic PFSP
> Archivo: [05 ILS, TS and NEH Heuristic PFSP.md](slides-md/05%20ILS,%20TS%20and%20NEH%20Heuristic%20PFSP.md)

- [x] **Actividad 12 (Diap. 21) — ILS para el TSP** · 👤 **Compañero A** (`A1`) · ⚖️ `2,5 pts` · [`05/ils-tsp/`](05/ils-tsp/)
  - [x] Leer un artículo sobre ILS (Lourenço et al., 2010), escribir resumen breve y puntuarlo (9,5/10).
  - [x] Programar en Python un algoritmo ILS propio para el TSP con perturbación *double-bridge* (`05/ils-tsp/src/ils_tsp.py`).
  - [x] Explicar la lógica "oculta" de `stochasticTwoOpt()`.
  - [x] *(Opcional 1)* Mejorar el ILS (2-opt determinista $O(1)$-delta + aceptación SA $T_0=25$, marcado como *Optional Activities* en [`05/ils-tsp/report/paper.pdf`](05/ils-tsp/report/paper.pdf)).
  - [x] *(Opcional 2)* Realizar experimentos computacionales en 5 instancias TSPLIB95 (0,23% gap medio; óptimo exacto en `bayg29`, `berlin52` y `kroA100`).

- [x] **Actividad 13 (Diap. 37) — Tabu Search para el TSP** *(Parte III marcada como opcional en índice)* · 👤 **Compañero A** (`A1`) · ⚖️ `2,5 pts` · [`05/ts-tsp/`](05/ts-tsp/)
  - [x] Programar en Python un algoritmo de Búsqueda Tabú (TS) basado en aristas + aspiración global (`05/ts-tsp/src/tabu_tsp.py`).
  - [x] Ejecutar experimentos computacionales con 5 instancias TSPLIB95 y redactar paper ([`05/ts-tsp/report/paper.pdf`](05/ts-tsp/report/paper.pdf)).
  - [x] *(Opcional — vídeo YouTube INFORMS)* Resumen crítico del tutorial de INFORMS sobre Tabu Search por Manuel Laguna (`youtu.be/-k859txmZgI`, sin *Scatter Search*, min. 00:00–65:16) en paper propio de 3 páginas ([`05/ts-tsp/report/informs_ts_summary.pdf`](05/ts-tsp/report/informs_ts_summary.pdf)).

- [ ] **Actividad 14 (Diap. 63) — Artículo de 3 páginas sobre PFSP** · 👤 **Compañero B** (`B2`) · ⚖️ `3,5 pts`
  - [ ] Elegir y resolver uno de los artículos sobre PFSP de `selected papers` (Juan 2014, Ferrer 2016, Ferone 2019, Martins 2021 o Garrido 2026) y redactar artículo de 3 páginas.
  - [ ] *(Opcional 1)* Mejorar el algoritmo usando conceptos de *biased randomization*.
  - [ ] *(Opcional 2)* Acelerar el código con PyPy o Numba.

---

### `06` — Recent Applications of BRAs
> Archivo: [06 Recent Applications of BRAs.md](slides-md/06%20Recent%20Applications%20of%20BRAs.md) · Carpeta: [`06/grasp-ils-bra/`](06/grasp-ils-bra/)

- [x] **Actividad 15 (Diap. 40) — GRASP/ILS + BRA sobre artículo reciente** · 👤 **Compañero A** (`A2`) · ⚖️ `3,5 pts`
  - [x] Desarrollar en Python un algoritmo híbrido **BR-ILS** (*destroy-and-repair* BR + VND + SA, `06/grasp-ils-bra/src/br_ils.py`).
  - [x] Resolver 7 benchmarks CVRPLIB con estudio de ablación (CWS 5,60% $\rightarrow$ BR-CWS 3,37% $\rightarrow$ BR-ILS 1,98%) y redactar paper ([`06/grasp-ils-bra/report/paper.pdf`](06/grasp-ils-bra/report/paper.pdf)).
  - [ ] **[PENDING]** *(Opcional — presentación, pospuesto)* Preparar presentación en clase explicando el trabajo sobre BRAs.

---

### `07` — Simulation Modeling 101
> Archivo: [07 Simulation Modeling 101.md](slides-md/07%20Simulation%20Modeling%20101.md)

- [ ] **Actividad 16 (Diap. 15) — Lectura y resumen de introducción a simulación** · 👤 **Compañero B** (`B2`) · ⚖️ `1 pt`
  - [ ] Leer y resumir Raychaudhuri (2008) y White & Ingalls (2015).

- [ ] **Actividad 17 (Diap. 27) — Input Modeling y ajuste de distribuciones** · 👤 **Compañero B** (`B2`) · ⚖️ `2 pts`
  - [ ] Leer y resumir Biller & Nelson (2002) y Law (2011).
  - [ ] Generar 50 observaciones de 3 distribuciones, ajustarlas en Python y entregar informe con capturas.

- [ ] **Actividad 18 (Diap. 34) — Simulación Monte Carlo en hoja de cálculo (librería)** · 👤 **Compañero B** (`B2`) · ⚖️ `1,5 pts`
  - [ ] Reconstruir el modelo de hoja de cálculo del pedido óptimo de libros y explicar fórmulas en informe corto.
  - [ ] *(Opcional — vídeo YouTube)* Aplicar el truco de Excel del vídeo para múltiples réplicas y documentarlo con capturas.

- [ ] **Actividad 19 (Diap. 63) — Simulación de Eventos Discretos (DES) + reproducción de artículo** · 👤 **Compañero B** (`B2`) · ⚖️ `3,5 pts`
  - [ ] Desarrollar y documentar un ejemplo de DES con Simio, SimPy u otra herramienta.
  - [ ] Reproducir resultados de uno de los artículos anteriores y redactar artículo de 3 páginas.

---

### `08` — Simheuristics Theory & Practice
> Archivo: [08 Simheuristics Theory & Practice.md](slides-md/08%20Simheuristics%20Theory%20&%20Practice.md)

- [ ] **Actividad 20 (Diap. 67) — Simheurísticas: lecturas + implementación + artículo** · 👤 **Compañero B** (`B2`) · ⚖️ `4 pts`
  - [ ] Leer dos artículos sobre simheurísticas, escribir resumen breve de cada uno y puntuarlos (0–10).
  - [ ] Implementar en Python/Julia un algoritmo para uno de los artículos, comparar resultados y redactar artículo de 3 páginas.
  - [ ] *(Opcional)* Presentar el trabajo en clase.

---

### `09` — Learnheuristics *(actualizado a Drive 2026–27)*
> Archivo: [09 Learnheuristics.md](slides-md/09%20Learnheuristics.md)

- [ ] **Actividad 21 (Diap. 21) — Learnheuristics (código + paper 3 págs.)** · 👤 **Compañero B** (`B3`)
  - [ ] Leer al menos un artículo sobre *learnheuristics*, resumirlo y puntuarlo (0–10).
  - [ ] Preparar código en Python o Julia reproduciendo los experimentos del artículo (u otro elegido) y redactar un artículo de 3 páginas.

---

### `10` — Discrete-Event Heuristics *(desdoblado en Drive 2026–27)*
> Archivo: [10 Discrete-Event Heuristics.md](slides-md/10%20Discrete-Event%20Heuristics.md)

- [ ] **Actividad 22a (Diap. 8) — Discrete-Event Heuristics (código + paper 3 págs.)** · 👤 **Compañero B** (`B3`)
  - [ ] Leer al menos un artículo sobre DEH, resumirlo y puntuarlo (0–10).
  - [ ] Preparar código en Python o Julia reproduciendo los experimentos del artículo y redactar un artículo de 3 páginas.

---

### `11` — Agile Optimization *(Actividad 29 — desdoblado en Drive 2026–27)*
> Archivo: [11 Agile Optimization.md](slides-md/11%20Agile%20Optimization.md)

- [ ] **Actividad 22b / Act. 29 (Diap. 16) — Agile Optimization (código + paper 3 págs.)** · 👤 **Compañero B** (`B3`)
  - [ ] Leer al menos un artículo sobre Agile Optimization, resumirlo y puntuarlo (0–10).
  - [ ] Preparar código en Python o Julia reproduciendo los experimentos del artículo y redactar un artículo de 3 páginas.

---

### `12` (antiguo `10`) — Genetic Algorithms I *(actualizado a Drive 2026–27)*
> Archivo: [12 Genetic Algorithms I.md](slides-md/12%20Genetic%20Algorithms%20I.md)

- [ ] **Actividad 23 (Diap. 36) — GA para One-Max** · 👤 **Compañero B** (`B1`) · ⚖️ `2 pts`
  - [ ] Reproducir el código del GA para One-Max con capturas y explicaciones en un informe corto.
  - [ ] Realizar *fine tuning* de parámetros, reportar mejores valores y redactar **artículo de 3 páginas**.

- [ ] **Actividad 24 (Diap. 45) — GA para la Mochila 0-1 (`Knapsack_GA.py`)** · 👤 **Compañero B** (`B1`) · ⚖️ `1,5 pts`
  - [ ] Reproducir `Knapsack_GA.py` con capturas y explicaciones en un informe corto.
  - [ ] Buscar ejemplos de aplicaciones del problema de la mochila en distintos campos y redactar **artículo de 3 páginas** *(ya no figura como opcional en Drive 2026–27)*.

- [ ] **Actividad 25 (Diap. 53) — GA con DEAP para Carteras (`POP_GA_DEAP.py`) + Feedback obligatorio** · 👤 **Compañero B** (`B1`) *(+ **Compañero A** en feedback)* · ⚖️ `1,5 pts`
  - [ ] Reproducir `POP_GA_DEAP.py` con capturas y explicaciones en un informe corto.
  - [ ] Buscar aplicaciones de optimización de carteras en distintos campos y redactar **artículo de 3 páginas** *(ya no figura como opcional en Drive 2026–27)*.
  - [ ] **[PENDING — OBLIGATORIO (`Mandatory!!`)]** — **Compañero A:** escribir feedback breve del curso y autoevaluación de participación en clase (0–10) justificada.
  - [ ] **[PENDING — OBLIGATORIO (`Mandatory!!`)]** — **Compañero B:** escribir feedback breve del curso y autoevaluación de participación en clase (0–10) justificada.

---

### `13` (antiguo `11`) — Genetic Algorithms II
> Archivo: [13 Genetic Algorithms II.md](slides-md/13%20Genetic%20Algorithms%20II.md)

- [x] **Actividad 26 (Diap. 27) — GA con DEAP para el TSP** · 👤 **Compañero A** (`A3`) · ⚖️ `2,5 pts` · [`11/ga-tsp/`](11/ga-tsp/)
  - [x] Reproducir el código DEAP del TSP (`shared/algorithms/ga_elitism.py` + `11/ga-tsp/src/tsp_ga.py`) comparando sin/con elitismo.
  - [x] Realizar análisis de *fine tuning* de parámetros (`bayg29`: 9,75% $\rightarrow$ 0,75% gap).
  - [x] Ejecutar múltiples semillas (1 a 12) simulando paralelo (óptimo exacto 1,610 con 2 semillas en 0,92 s) y redactar paper de 3 páginas ([`11/ga-tsp/report/paper.pdf`](11/ga-tsp/report/paper.pdf)).

- [x] **Actividad 27 (Diap. 42) — GA con DEAP para VRP (`vrp.py`) + Extensión CVRP** · 👤 **Compañero A** (`A3`) · ⚖️ `2 pts` · [`11/ga-vrp-deap/`](11/ga-vrp-deap/)
  - [x] Reproducir `vrp.py` (`11/ga-vrp-deap/src/vrp_deap.py`) con codificación por separadores en `bayg29` ($m=3$, depósito 12).
  - [x] Realizar *fine tuning* (mejora del 9,3% en ruta máxima media y 10,8% en distancia total).
  - [x] *(Opcional / Slide 42 VRP variant)* Extender el código DEAP a **CVRP con demandas y capacidad** mediante Prins Optimal Split (`11/ga-vrp-deap/src/cvrp_deap.py`) sobre instancias CVRPLIB (`neo.lcc.uma.es`), marcado como *Optional Activity* en [`11/ga-vrp-deap/report/paper.pdf`](11/ga-vrp-deap/report/paper.pdf).

- [x] **Actividad 28 (Diap. 51) — GA sin DEAP para CVRP + Extensión DEAP TOP (Drive Slide 51)** · 👤 **Compañero A** (`A3`) · ⚖️ `2,5 + 2,5 pts`
  - [x] Reproducir `solve-vrp-25.py` sin DEAP (`11/ga-cvrp-custom/src/cvrp_ga.py`), hacer *fine tuning*, probar *crossover rate* y nuevos operadores de cruce (2-Point Repair vs. Order-Split OX vs. Route-Exchange), y redactar paper ([`11/ga-cvrp-custom/report/paper.pdf`](11/ga-cvrp-custom/report/paper.pdf)).
  - [x] *(Extensión Opcional / Drive Diap. 51)* **"Using DEAP, write a 3-page paper on any TOP, CDP, PFSP, POP, or ARP variant"**: implementado **GA DEAP Elitista + Memético para TOP** ([`11/ga-top-deap/`](11/ga-top-deap/), gap medio 7,45% vs. 20,37% de PJS) con artículo propio de 3 páginas ([`11/ga-top-deap/report/paper.pdf`](11/ga-top-deap/report/paper.pdf)).

---

## Tareas comunes y coordinación (`A + B`)

- [x] **Plantilla común:** plantilla LaTeX estilo MDPI *Algorithms* (Prof. Angel A. Juan) unificada en [`shared/paper/icso_paper.sty`](shared/paper/icso_paper.sty).
- [x] **Reutilización de código SOLID:** núcleo común en [`shared/`](shared/) compartido por los 14 proyectos del Compañero A (`pytest`: 8/8 passing, `ruff`: 0 errores).
- [ ] **[PENDING]** **Feedback y autoevaluación (Act. 25, obligatorio):** ambos redactan su propio feedback y nota (0–10) justificada.
- [ ] **[PENDING]** **Revisión cruzada:** antes de entregar, cada uno revisa las actividades del otro para defenderlas en el examen oral.
- [ ] **[PENDING]** **Montaje y entrega final:** compilar el informe final (+ código) y subirlo a PoliformaT antes del **31/12/2026**.

---

## Documentos sin homeworks (52 presentaciones)

Ninguna de las otras 52 presentaciones de `slides-md/` contiene diapositivas de Homework/Lab: `00 UPV Course Overview`, `01c`, `02c`, `03b`, `05a..05e`, `06b..06f`, `07a..07f`, `08a..08h`, `09a..09e`, `10a..10f`, `11a..11g`, `12a..12d`, `14a`, `14b`.
