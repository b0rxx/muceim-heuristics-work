# Spec & TODO — `05/ts-tsp` (Actividad 13)

- **Responsable:** Borja Albert Gramaje (A) (`A1 — TSP`)
- **Tema / Diapositiva:** `05 ILS, TS and NEH Heuristic PFSP` — Diapositiva 37
- **Slides de referencia:** [05 ILS, TS and NEH Heuristic PFSP.md](../../slides-md/05%20ILS,%20TS%20and%20NEH%20Heuristic%20PFSP.md)
- **Carga estimada:** `2,5 pts`
- **Entregables:** Programa Python propio de **Búsqueda Tabú (TS)** para TSP + experimentos computacionales en varias instancias TSPLIB95 + informe corto (+ opcional: resumen del tutorial INFORMS en YouTube).

---

## 1. Objetivo (Spec)

Implementar en Python un algoritmo de **Tabu Search (TS)** para el **TSP** con lista tabú (memoria a corto plazo sobre aristas o movimientos 2-opt/swap) y **criterio de aspiración**, validarlo en `berlin52` y ejecutar experimentos computacionales sobre varias instancias de **TSPLIB95** analizando sensibilidad del *tabu tenure* y comparando con las otras metaheurísticas de `A1` (Greedy, BRA, GRASP, ILS).

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib`, `numba` (muy útil si exploramos vecindarios 2-opt completos en instancias $n \ge 100$).
- **Reutilización:** parser TSPLIB95 y `tour_cost` de `01b/greedy-tsp`.

### Estructura propuesta

```text
05/ts-tsp/
├── todo.md
├── main.py              # Runner TS-TSP + experimentos en múltiples instancias TSPLIB95
├── src/
│   └── tabu_tsp.py      # Tabu Search con lista tabú (aristas/movimientos), tenure y aspiración
├── results/             # CSV de resultados por instancia y sensibilidad de tabu tenure
├── figures/             # Convergencia (coste actual vs mejor global) + comparativa de tenure
└── report/              # Informe corto de experimentos (+ opcional resumen INFORMS)
```

---

## 3. Diseño técnico

- **Vecindario:** movimientos 2-opt (evaluación delta en $O(1)$ por par $(i, j)$ para que cada iteración sea rápida incluso en instancias de 100–200 nodos).
- **Lista Tabú:** almacenar las aristas eliminadas o el par de nodos movidos con permanencia `tabu_tenure` (p. ej. `deque(maxlen=tenure)` o matriz de expiración `tabu_until[u][v] = iter + tenure`).
- **Criterio de aspiración:** aceptar un movimiento aunque sea tabú si mejora estrictamente la mejor solución global encontrada (`best_cost`).
- **Validación:** en `berlin52` con 5.000 iteraciones (referencia diapositiva 36), verificar convergencia hacia el óptimo (7542).

---

## 4. Checklist de implementación (TODO)

### Implementación
- [x] Implementar `src/tabu_tsp.py` con vecindario 2-opt (delta $O(1)$), lista tabú parametrizable por `tabu_tenure` y criterio de aspiración.
- [x] Verificar sobre `berlin52` (BKS = 7542) registrando evolución de `current_cost` y `best_cost`.

### Experimentos TSPLIB95
- [x] Ejecutar experimentos en 5–6 instancias de TSPLIB95 (`eil51`, `berlin52`, `st70`, `kroA100`, `ch150`, `d198`).
- [x] Analizar el efecto de distintos valores de `tabu_tenure` (p. ej. 7, 15, 25, $\sqrt{n}$) y registrar gaps y tiempos en `results/`.
- [x] Generar gráficas de convergencia (mostrando cómo TS acepta empeoramientos temporales para escapar de óptimos locales) y tabla comparativa.

### Opcional y entregable
- [x] *(Opcional)* Ver el tutorial de INFORMS sobre Tabu Search (https://youtu.be/-k859txmZgI, sin *Scatter Search*) y escribir un resumen en paper de 3 páginas (`report/informs_ts_summary.pdf`).
- [x] Redactar informe corto con diseño del TS, experimentos en TSPLIB95, figuras y conclusiones.
