# Spec & TODO — `01b/greedy-tsp` (Actividad 2)

- **Responsable:** Borja Albert Gramaje (A) (`A1 — TSP`)
- **Tema / Diapositiva:** `01b Metaheuristic Optimization` — Diapositiva 26
- **Slides de referencia:** [01b Metaheuristic Optimization.md](../../slides-md/01b%20Metaheuristic%20Optimization.md)
- **Carga estimada:** `2 pts`
- **Entregables:** Artículo tutorial de 3 páginas en PDF + código Python en fichero aparte (`main.py` / `src/`).

---

## 1. Objetivo (Spec)

Implementar una heurística constructiva voraz (*greedy*) para el **Traveling Salesman Problem (TSP)** simétrico euclídeo, evaluarla sobre instancias estándar de **TSPLIB95**, reportar tiempos de cómputo y gap respecto a los valores óptimos conocidos (BKS), y generar visualizaciones claras de los tours obtenidos para un artículo tutorial de 3 páginas.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`, ejecutar con `../../.venv/bin/python`).
- **Librerías (ya instaladas en `.venv`):** `numpy`, `matplotlib`, `scipy` (opcional para matriz de distancias).
- **Sin dependencias externas adicionales necesarias.**

### Estructura propuesta

```text
01b/greedy-tsp/
├── todo.md
├── main.py              # CLI / runner de experimentos y generación de figuras
├── src/
│   ├── tsplib.py        # Parser ligero de instancias .tsp (EUC_2D) + diccionario de BKS
│   ├── greedy_tsp.py    # Nearest Neighbor (desde ciudad fija y multi-start desde todas las ciudades)
│   └── plotting.py      # Visualización de tours + gráfica de tiempos y gaps
├── data/                # Instancias TSPLIB95 (ej. berlin52, eil51, st70, kroA100, ch150, d198)
├── results/             # CSV/JSON con resultados (coste, BKS, % gap, tiempo ms)
├── figures/             # Figuras PNG/PDF (300 DPI) para el artículo
└── report/              # Borrador Markdown / LaTeX del artículo de 3 páginas
```

---

## 3. Diseño técnico y reutilización (`A1`)

Este ejercicio define la **base común de TSP** que reutilizarás en `03a/bra-tsp`, `04/grasp-tsp`, `05/ils-tsp`, `05/ts-tsp` y `11/ga-tsp`:
- **Parser TSPLIB95 (`EUC_2D`):** lectura de `NODE_COORD_SECTION`, cálculo de matriz de distancias euclídeas precomputada (`numpy.ndarray`).
- **Evaluador de tour (`tour_cost`):** suma cerrada del ciclo en $O(n)$ sobre matriz de distancias.
- **Heurística Greedy (Nearest Neighbor):**
  - Versión básica desde nodo inicial $s = 0$.
  - Variante *multi-start* evaluando todos los nodos iniciales $s \in \{0, \dots, n-1\}$ (permite comparar coste/tiempo de 1 arranque vs. $n$ arranques en el tutorial).
- **Métricas:** coste del tour, BKS, `% gap = 100 * (cost - BKS) / BKS`, tiempo de cómputo (`time.perf_counter()`).

---

## 4. Checklist de implementación (TODO)

### Datos y base común
- [x] Descargar/preparar 5–6 instancias clásicas de TSPLIB95 (`eil51`, `berlin52`, `st70`, `kroA100`, `ch150`, `pr226` o similar) en `data/` con sus BKS verificados.
- [x] Implementar `src/tsplib.py` (parser `.tsp` `EUC_2D` + matriz de distancias + `tour_cost`).

### Algoritmo
- [x] Implementar `src/greedy_tsp.py` con Nearest Neighbor determinista (desde ciudad inicial fija y multi-start).
- [x] Verificar validez de los tours generados (todos los nodos visitados exactamente una vez, ciclo cerrado).

### Experimentos y visualización
- [x] Ejecutar benchmark en `main.py` midiendo tiempos de cómputo (promediados sobre múltiples ejecuciones para precisión) y `% gap` frente a BKS.
- [x] Guardar tabla de resultados en `results/summary.csv`.
- [x] Generar figuras en `figures/` (tours óptimos/greedy para `berlin52` y `kroA100`, y comparativa de tiempos/gaps por tamaño $n$).

### Entregable (Artículo 3 páginas)
- [x] Redactar artículo tutorial de 3 páginas: introducción al TSP, formulación/intuición de la heurística *greedy*, experimentos con TSPLIB95, tablas de tiempos/gaps, figuras de rutas y conclusiones.
- [x] Exportar PDF y empaquetar código limpio para entrega separada.

---

## 5. Referencias

- Jünger, M., Reinelt, G., & Rinaldi, G. (1995). *The traveling salesman problem*. Handbooks in Operations Research and Management Science, 7, 225–330.
- Alanzi, E., & Menai, M. E. B. (2025). *Solving the traveling salesman problem with machine learning: a review of recent advances and challenges*. Artificial Intelligence Review, 58(9), 267.
- TSPLIB95: https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/
