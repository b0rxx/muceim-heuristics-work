# Spec & TODO — `02a/knapsack-rs-greedy` (Actividad 4)

- **Responsable:** Erik Chao (B) (`B1 — Mochila / Carteras / GA I`)
- **Tema / Diapositiva:** `02a Random Search` — Diapositiva 47
- **Slides de referencia:** [02a Random Search.md](../../slides-md/02a%20Random%20Search.md)
- **Carga estimada:** `2,5 pts`
- **Entregables:** Artículo de 3 páginas en PDF que describe búsqueda aleatoria y heurística *greedy* para el problema de la mochila 0-1, aplicadas a las 10 instancias de baja dimensión de Pisinger y comparadas con las soluciones óptimas + código Python en fichero aparte.

---

## 1. Objetivo (Spec)

Implementar una búsqueda aleatoria y una heurística *greedy* para las instancias clásicas de baja dimensión de Pisinger (`f1`–`f10`, `4 ≤ n ≤ 23`), compararlas con los óptimos conocidos (gap, tasa de acierto, tiempo) y redactar un artículo de 3 páginas.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo; solo `numpy` y `matplotlib`.
- **Datos:** `data/knapsack/low-dimensional/<nombre>` (línea 1 `n capacidad`, luego `valor peso`) y `data/knapsack/low-dimensional-optimum/<nombre>` (valor óptimo); git-ignorados. Fixture offline: `tests/fixtures/knapsack/`.

### Estructura

```text
02a/knapsack-rs-greedy/
├── todo.md
├── main.py              # Greedy (4 variantes) y random search (100/1000/10000 muestras x 30 semillas) en f1-f10
├── results/             # knapsack_results.csv, rs_convergence.csv, console_run.txt
├── figures/             # gap_per_instance.png, rs_convergence.png
└── report/              # paper.tex + paper.pdf (3 páginas)
shared/algorithms/knapsack/   # models.py, parser.py, greedy.py, random_search.py, plotting.py (reutilizable en Act. 24)
```

---

## 3. Diseño técnico y reutilización (`B1`)

- **Modelos:** `KnapsackInstance` (con `gap_pct` y `reaches_optimum`), `KnapsackSolution` (bits, valor, peso, `validate`).
- **Greedy:** `GreedySolver(ordering)` con estrategias inyectables `RatioOrdering` (principal), `ValueOrdering`, `LightestOrdering`; `BestOfGreedyAndSingleItemSolver` (mejor entre *greedy* por ratio y mejor ítem individual: aproximación ½).
- **Random search:** `RandomSearchSolver(n_samples, repair)` con vectores binarios uniformes y reparación inyectable: `DropRandomRepair` (por defecto, sin sesgo, baseline puro) y `DropWorstRatioRepair` (ablación con conocimiento del problema). Historial *best-so-far* en los puntos de mejora.
- **Métricas:** gap del mejor y de la media, tasa de acierto del óptimo (fracción de semillas), tiempo, tamaño del espacio `2^n`.
- **Reutilización:** el módulo `shared/algorithms/knapsack/` se reutilizará en la Act. 24 (GA para la mochila frente a estas heurísticas).

---

## 4. Checklist de implementación (TODO)

### Datos y modelado
- [x] `shared/algorithms/knapsack/models.py` y `parser.py` (instancia Pisinger + óptimo, suite f1–f10 en orden numérico).
- [x] Fixture offline `tests/fixtures/knapsack/f1_l-d_kp_10_269` (+ `.opt`).

### Algoritmos
- [x] `greedy.py`: ordenaciones inyectables y variante ½-aproximación.
- [x] `random_search.py`: búsqueda aleatoria con reparación inyectable e historial.

### Experimentos y visualización
- [x] `main.py`: 4 variantes greedy + RS (3 presupuestos x 30 semillas + ablación) → `results/knapsack_results.csv`, `results/rs_convergence.csv`.
- [x] Figuras `gap_per_instance.png` y `rs_convergence.png`.

### Entregable (Artículo 3 páginas)
- [x] Paper de 3 páginas: formulación 0-1 KP, conceptos, pseudocódigo, comparación con óptimos, conclusiones.
- [x] Tests en `tests/test_shared_b.py` y `tests/test_exercises_b.py`.

---

## 5. Referencias

- Kellerer, H.; Pferschy, U.; Pisinger, D. (2004). *Knapsack Problems*. Springer.
- Pisinger, D. (2005). *Where are the hard knapsack problems?* Computers & Operations Research, 32(9), 2271–2284.
- Dantzig, G.B. (1957). *Discrete-variable extremum problems*. Operations Research, 5(2), 266–288.
- Bergstra, J.; Bengio, Y. (2012). *Random search for hyper-parameter optimization*. JMLR, 13, 281–305.
