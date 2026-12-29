# Agile Optimization para el UFLP en Redes Internet of Vehicles (IoV)

**Autor de la presentación y la replicación:** Borja Albert Gramaje

Martins, Tarchi, Juan y Fusco (*Networks*). *Agile Optimization for a Real-Time Facility Location Problem in Internet of Vehicles Networks* — copia en [`paper.pdf`](paper.pdf).

Esta carpeta replica la propuesta completa del paper siguiendo la misma estructura modular que `presentations/learnh-vrp-dyn`:

- **Fase 1 (hecha):** Formulación del UFLP clásico y su adaptación a IoV (`UFLP-IoV`) con consumo energético ON/OFF ($E_i$), *overhead* de enlace ($E_i^{oh}$) y calidad de servicio ($Q_{ij}$) mediante funciones logísticas de *throughput* y retardo.
- **Fase 2 (hecha):** Heurística constructiva basada en ahorros al cerrar instalaciones (*savings-based closing*), versión *Biased-Randomized* (distribución geométrica $\text{Geom}(\beta)$) y aceleración con Numba.
- **Fase 3 (hecha):** Framework *Agile Optimization* (AO: 1 hilo determinista $\beta = 1$ + 128 hilos BR con $\beta \in [0.4, 0.8]$ = 129 hilos), solver exacto MILP con SciPy HiGHS, y replicación completa de los experimentos (Figuras 3, 4, 5, 6 y Tabla 2).

## El paper en un esquema

| Pieza | Qué es en el paper |
|---|---|
| Problema base | **UFLP** (*Uncapacitated Facility Location Problem*): grafo $G = (F, C, E)$, minimizar coste fijo de apertura $\sum f_i y_i$ más coste variable de asignación $\sum c_{ij} x_{ij}$ |
| Adaptación IoV | $F$ = Roadside Units (RSUs) fijas en la ciudad; $C$ = vehículos circulando; $f_i = E_i$ (energía ON/OFF); $c_{ij} = \gamma Q_{ij} + E_i^{oh}$ (QoS + *overhead* de enlace) |
| Calidad de servicio ($Q_{ij}$) | Suma ponderada $Q_{ij} = w_1 g_1(S_{ij}) + w_2 g_2(t_{ij}) \in [0, 1]$ con funciones logísticas sobre *throughput* ($S_{ij}$) y retardo ($t_{ij}$), penalizando a $1$ si se violan $S_j^{\min}$ o $t_j^{\max}$ |
| Heurística constructiva | **Cierre por ahorros** (De Armas et al., 2017): parte con todas las instalaciones abiertas, calcula el ahorro neto de cerrar cada una y cierra iterativamente las de ahorro positivo reasignando solo clientes afectados |
| Aleatorización sesgada (BR) | Selección en la lista ordenada de ahorros mediante distribución geométrica $\text{Geom}(\beta)$ con $\beta \in [0.4, 0.8]$ (1 solo parámetro, generación $O(1)$) |
| Optimización Ágil (AO) | Ejecución paralela de **129 hilos** (1 determinista $\beta = 1$ + 128 BR independientes): devuelve la mejor solución en el mismo *wall-clock time* que una ejecución única ($< 1\text{ s}$) |
| Validación | Escenario IoV (50 coches, 16 RSUs, $\gamma \in \{10, 30, 50\}$) frente a MILP exacto + 18 instancias grandes MED (500 a 3000 nodos) frente a la Tabla 2 del paper |

```mermaid
flowchart LR
  A["UFLP clásico<br/>Ecs. (1)-(5)"] --> B["Modelo UFLP-IoV<br/>QoS logístico + Energía"]
  B --> C["Heurística de ahorros<br/>cierre top-down"]
  C --> D["Biased-Randomization<br/>Geom(beta)"]
  D --> E["Agile Optimization<br/>129 hilos paralelos"]
  E --> F["Validación IoV (MILP)<br/>y Benchmark MED (500-3000)"]
```

## Datos

1. **Escenario IoV (Sección 6.2 / Figura 4):** 50 vehículos distribuidos uniformemente en $[0, 1]^2$ y 16 RSUs en malla regular $4 \times 4$, evaluado con los parámetros de la Tabla 1 ($\bar{S} = 10\text{ Mb/s}$, $\bar{t} = 0.5\text{ s}$, $S^{\min} = 0.5\text{ Mb/s}$, $t^{\max} = 10\text{ s}$, $w_1 = w_2 = 0.5$, $E^{oh} = 0.13\text{ W}\cdot\text{s}$) para $\gamma \in \{10, 30, 50\}$.
2. **Benchmark MED (18 instancias, Sección 6 / Tabla 2):** conjuntos `500`, `1000`, `1500`, `2000`, `2500` y `3000` nodos con sufijos de coste de apertura `-10`, `-100` y `-1000` (Ahn et al., 1988; Barahona & Chudak, 2005).
   - Como el servidor original de UflLib (MPI-INF) devuelve actualmente `403 Forbidden`, `src/utils/med_instances.py` genera de forma determinista y reproducible las 18 instancias en `data/<nombre>.txt` siguiendo la especificación exacta de Barahona & Chudak (puntos uniformes en $[0, 10000]^2$, distancias euclídeas y coste fijo $f_i = 10000\sqrt{n} / \text{sufijo}$).
   - Además, el cargador soporta directamente ficheros en formato estándar UflLib si se colocan en `data/`.

## Estructura

| Ruta | Para qué sirve |
|---|---|
| `main.py` | Runner completo: escenario IoV (Fig. 4), barrido de $\beta$ (Fig. 3), 18 instancias MED (Tabla 2, Figs. 5 y 6); valida soluciones, guarda CSV y figuras 300 DPI |
| `src/uflp_objects.py` | Dataclasses inmutables `UFLPInstance` y `UFLPSolution` con validación estricta `.validate(inst)` de las ecuaciones (1)–(5) |
| `src/iov/model.py` | Modelado UFLP-IoV (Sección 4, Tabla 1): funciones logísticas $g_1, g_2$, matriz $Q_{ij}$, energía $E_i, E_i^{oh}$ y generador del escenario urbano |
| `src/uflp/br_savings.py` | Implementación de referencia en Python/NumPy de Pseudocode 1 (heurística de ahorros + BR) con actualización incremental de ahorros |
| `src/uflp/br_savings_numba.py` | Misma lógica acelerada con Numba (`@njit`): tiempos de milisegundos incluso en 3000 nodos |
| `src/uflp/agile_opt.py` | Framework *Agile Optimization* (Sec. 5.3, Fig. 2): 1 hilo determinista + 128 hilos BR con medición de *wall-clock time* (hilo más lento) |
| `src/uflp/ao_enhanced.py` | **Mejoras propias:** búsqueda local rápida Add/Drop/1-Swap en Numba (`AO+LS`) y paralelismo real multi-hilo sin GIL (`prange`) |
| `run_improvements.py` | Runner comparativo de las mejoras (`Greedy` vs `Paper AO` vs `AO Paralelo Real` vs `AO+LS Paralelo Real`) |
| `src/uflp/exact_milp.py` | Solver exacto MILP basado en `scipy.optimize.milp` (HiGHS) para certificar optimalidad en el escenario IoV |
| `src/utils/biased_random.py` | `geometric_index`: posición aleatoria sesgada según $\text{Geom}(\beta)$ |
| `src/utils/med_instances.py` | Generador/parser de las 18 instancias MED y diccionario `PAPER_TABLE2` con los valores publicados en el paper |
| `src/utils/output.py` | Exportación CSV y generación de las Figuras 3, 4, 5 y 6 a 300 DPI |
| `data/` | Ficheros de coordenadas de las 18 instancias MED generadas de forma reproducible |
| `results/iov_scenario.csv` | Resultados del escenario IoV ($\gamma \in \{10, 30, 50\}$): AO vs MILP óptimo |
| `results/med_benchmark.csv` | Resultados detallados en las 18 instancias MED (Greedy vs AO 129 hilos) |
| `results/comparison_paper.csv` | Comparativa directa junto a los valores de la Tabla 2 del paper (Gurobi, Heurística y AO) |
| `figures/iov/` | Figura 4 para $\gamma = 10, 30, 50$ (AO vs Óptimo MILP lado a lado) |
| `figures/plots/` | Figura 3 (sensibilidad de $\beta$), Figura 5 (convergencia por hilos) y Figura 6 (tasa de mejora vs Greedy) |

## Cómo se ejecuta

Todos los proyectos de `work-papers/` comparten el entorno `work-papers/.venv`. Desde esta carpeta:

```bash
source ../../.venv/bin/activate
MPLCONFIGDIR=/tmp/mpl python main.py                    # experimento completo del paper (IoV + 18 MED)
MPLCONFIGDIR=/tmp/mpl python main.py 500-10 1000-10     # solo algunas instancias MED (+ IoV)
MPLCONFIGDIR=/tmp/mpl python run_improvements.py        # comparativa de mejoras (AO+LS + paralelismo real)
```

## Resultados

### 1. Escenario UFLP-IoV (50 vehículos, 16 RSUs — Figura 4)

| $\gamma$ | Coste Óptimo (HiGHS) | RSUs activas (Opt) | Tiempo MILP (ms) | Coste AO | RSUs activas (AO) | Wall-clock AO (ms) | Gap AO (%) | Speedup |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 140.53 | 12 | 25.86 | **140.53** | 12 | **0.056** | **0.00%** | **462.0×** |
| 30 | 348.60 | 12 | 14.52 | **348.60** | 12 | **0.098** | **0.00%** | **148.0×** |
| 50 | 553.22 | 15 | 14.09 | **553.22** | 15 | **0.054** | **0.00%** | **261.6×** |

- **Optimalidad exacta en milisegundos:** AO alcanza el **óptimo global exacto (0.00% de gap)** en los tres escenarios con tiempos inferiores a `0.1 ms` (entre 148× y 462× más rápido que HiGHS).
- **Efecto de $\gamma$:** Al aumentar el peso de la QoS ($\gamma = 10 \to 50$), el modelo activa más RSUs ($12 \to 15$) para acercar la cobertura a los vehículos, replicando exactamente el comportamiento de la Figura 4 del paper.

### 2. Benchmark MED a gran escala (18 instancias, 500 a 3000 nodos — Tabla 2)

| Instancia | Paper Gurobi Opt | Paper Tiempo Gurobi (s) | Paper AO | Paper AO-Heur | Nuestro Greedy | Nuestro AO | Nuestro Wall-clock (s) | Nuestro AO-Greedy | % Hilos > Greedy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `500-10` | 798,577 | 15.54 | 811,769 | -0.6% | 824,318 | 817,111 | 0.027 | -0.87% | 7.8% |
| `500-100` | 326,790 | 12.69 | 332,657 | -0.5% | 340,065 | 338,135 | 0.004 | -0.57% | 27.9% |
| `500-1000` | 99,169 | 15.12 | 99,512 | -0.1% | 99,788 | 99,390 | 0.002 | -0.40% | 49.6% |
| `1000-10` | 1,434,154 | 516.45 | 1,476,219 | -1.4% | 1,483,850 | 1,473,548 | 0.019 | -0.69% | 14.7% |
| `1000-100` | 607,878 | 117.60 | 621,723 | -0.3% | 627,325 | 624,234 | 0.014 | -0.49% | 38.0% |
| `1000-1000` | 220,560 | 84.18 | 224,811 | -0.2% | 224,950 | 223,577 | 0.023 | -0.61% | 84.5% |
| `1500-10` | 2,000,801 | 12,109.82 | 2,065,163 | -0.8% | 2,088,726 | 2,075,180 | 0.077 | -0.65% | 10.1% |
| `1500-100` | 866,454 | 286.26 | 896,471 | -0.4% | 897,237 | 889,366 | 0.087 | -0.88% | 72.1% |
| `1500-1000` | 334,962 | 211.74 | 343,719 | -0.2% | 339,080 | 337,939 | 0.128 | -0.34% | 42.6% |
| `2000-10` | 2,558,118 | 2,407.97 | 2,655,188 | -1.0% | 2,645,788 | 2,619,416 | 0.165 | -1.00% | 16.3% |
| `2000-100` | 1,122,748 | 488.35 | 1,161,132 | -0.5% | 1,157,117 | 1,152,831 | 0.095 | -0.37% | 37.2% |
| `2000-1000` | 437,686 | 419.54 | 449,843 | -0.2% | 452,807 | 450,783 | 0.087 | -0.45% | 72.1% |
| `2500-10` | 3,099,907 | 240,588.51 | 3,191,427 | -1.0% | 3,267,253 | 3,199,757 | 0.200 | **-2.07%** | **94.6%** |
| `2500-100` | 1,347,516 | 1,534.58 | 1,392,504 | -0.4% | 1,402,034 | 1,398,193 | 0.262 | -0.27% | 17.8% |
| `2500-1000` | 534,405 | 758.51 | 546,985 | -0.2% | 554,132 | 552,208 | 0.247 | -0.35% | 48.1% |
| `3000-10` | 3,570,766 | 2,960.90 | 3,684,684 | -0.8% | 3,769,961 | 3,716,178 | 0.279 | -1.43% | 79.8% |
| `3000-100` | 1,602,154 | 8,873.80 | 1,649,793 | -0.2% | 1,647,663 | 1,640,934 | 0.259 | -0.41% | 23.3% |
| `3000-1000` | 643,463 | 1,692.01 | 659,298 | -0.2% | 662,771 | 660,002 | 0.276 | -0.42% | 80.6% |
| **Media** | **1,200,339** | **15,171.87 (~4.2 h)** | **1,236,828** | **-0.5%** | **1,250,400** | **1,238,266** | **0.125 s** | **-0.68%** | **46.0%** |

- **Fidelidad de escala y comportamiento:** Los costes medios (`1,238,266` vs `1,236,828` en el paper) y la mejora media sobre la heurística determinista (`-0.68%` vs `-0.5%`) reproducen con gran precisión los resultados de la Tabla 2.
- **Tiempo real confirmado:** Incluso en 3000 nodos el *wall-clock time* permanece por debajo de `0.28 s` (media `0.125 s` frente a `> 4.2 horas` de Gurobi).
- **Calibración de $\beta$ (Fig. 3):** El barrido confirma que los mejores costes se concentran en $\beta \in [0.4, 0.8]$ (`0.8` en `2500-10` y `0.6` en `3000-10`), tal como concluye la Sección 6.1.

## Lo que añadimos al paper

Al igual que en `presentations/learnh-vrp-dyn/`, además de replicar fielmente el algoritmo original de Martins et al. (incluyendo su paralelismo de 129 hilos ejecutado de forma real en CPU con `@nb.njit(parallel=True)` + `prange` sin GIL), incorporamos una **mejora algorítmica ágil** en `src/uflp/ao_enhanced.py` (evaluada con `run_improvements.py` → `results/improvements.csv` y `figures/plots/fig_improvements_ao_ls.png`):

| Aspecto | Paper original | Nuestra mejora (`AO + Elite LS`, Top-8) |
|---|---|---|
| Post-procesado | Ninguno (termina tras el cierre constructivo de Pseudocode 1) | **Búsqueda local rápida `Add / Drop / 1-Swap` en Numba aplicada en paralelo solo a las Top-8 mejores soluciones** tras la fase constructiva, preservando la rapidez ágil |

### Comparativa ágil en las 18 instancias MED (129 hilos en paralelo real)

| Estrategia | Mejora media vs Greedy | Tiempo medio (129 hilos) | Sobrecoste vs Paper AO | Instancias donde supera a Paper AO |
|---|---:|---:|---:|---:|
| **Paper AO** (solo fase constructiva) | -0.68 % | 2.082 s | — | — |
| **AO + Elite LS (Top-8)** *(nuestra propuesta)* | **-0.98 %** | **2.198 s** | **+5.6 %** | **17 / 18** |
| **AO + Full LS** (LS en los 129 hilos, referencia) | -1.04 % | 2.908 s | +39.7 % | 17 / 18 |

- **Compromiso ágil óptimo:** aplicar LS a los 129 hilos cuesta casi un `+40 %` de tiempo extra; aplicarlo únicamente a la **élite Top-8** recorta el sobrecoste a solo **`+5.6 %`** (`+0.116 s` de media) mientras captura **~83 % de toda la ganancia adicional de calidad** (e iguala exactamente al Full LS en **11 de 18 instancias**, como `2500-10` con `-2.55 %` vs Greedy y solo `+1.2 %` de tiempo).

## Comparativa de lenguajes: Python (NumPy) vs Python + Numba vs Julia

Para analizar el impacto real de la implementación en un algoritmo de *Agile Optimization*, implementamos exactamente la misma lógica (Pseudocode 1 con ordenación estable `MergeSort` + 129 hilos en paralelo + `AO + Elite LS Top-8`) en **Julia 1.13.5** (`julia/ao_uflp.jl` con `Threads.@threads`) y la comparamos contra **Python + NumPy** y **Python + Numba (`@njit` / `prange`)** mediante `run_lang_benchmark.py` (8 núcleos CPU, serie `-10` de 500 a 3000 nodos → `results/lang_benchmark.csv` y `figures/plots/fig_lang_benchmark.png`).

Todas las implementaciones obtienen exactamente el **mismo coste determinista** (paridad verificada automáticamente).

| Instancia | 1 thread NumPy (s) | 1 thread Numba (s) | **1 thread Julia (s)** | Speedup Julia vs NumPy | 129 threads Par Numba AO (s) | **129 threads Par Julia AO (s)** | 129 threads Par Numba Elite-8 (s) | **129 threads Par Julia Elite-8 (s)** | Julia vs Numba (AO) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `500-10` | 0.016 | 0.003 | **0.002** | 10.6× | 0.07 | **0.04** | 0.06 | **0.04** | 1.64× |
| `1000-10` | 0.043 | 0.011 | **0.006** | 6.9× | 0.24 | **0.20** | 0.26 | **0.25** | 1.21× |
| `1500-10` | 0.094 | 0.031 | **0.016** | 5.8× | 0.67 | **0.46** | 0.67 | **0.51** | 1.47× |
| `2000-10` | 0.159 | 0.082 | **0.030** | 5.3× | 1.84 | **0.87** | 1.76 | **0.94** | 2.11× |
| `2500-10` | 0.274 | 0.123 | **0.048** | 5.8× | 3.73 | **1.31** | 3.61 | **1.46** | **2.84×** |
| `3000-10` | 0.445 | 0.189 | **0.070** | 6.4× | 5.47 | **2.14** | 5.88 | **2.38** | 2.56× |
| **Media** | **0.172 s** | **0.073 s** | **0.029 s** | **6.8×** | **2.003 s** | **0.837 s** | **2.040 s** | **0.931 s** | **2.39×** |

### ¿Por qué Julia es ~2.4× más rápido que Python + Numba (y ~6.8× más rápido que NumPy)?
1. **Localidad de caché (*Column-Major* vs *Row-Major*):** en el bucle más caliente (`for k in open_list: val = C[cand_f, j]`), Julia almacena la matriz $C$ por columnas (*column-major*), de modo que acceder a distintas instalaciones para un mismo cliente `j` es contiguo en memoria (alta tasa de acierto en caché L1/L2). En NumPy/Numba (*row-major*), el acceso salta con paso $n = 3000$ (~24 KB por lectura).
2. **Ordenación *in-place* sin asignaciones temporales:** `sort!(view(candidates, 1:sz))` y `partialsort!` en Julia ordenan sin reservar arrays temporales en cada cierre de instalación.
3. **Impacto práctico en tiempo real:** con **Julia en 8 núcleos**, los **129 hilos completos** (tanto Paper AO como `AO + Elite-8`) bajan de **1 segundo de media (`0.84 s` y `0.93 s`)**, y un hilo individual en `3000-10` tarda apenas **`70 ms`**.
