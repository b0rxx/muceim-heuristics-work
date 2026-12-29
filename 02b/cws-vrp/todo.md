# Spec & TODO — `02b/cws-vrp` (Actividad 5)

- **Responsable:** Borja Albert Gramaje (A) (`A2 — VRP / TOP / BRA`)
- **Tema / Diapositiva:** `02b VRP and CWS Heuristic` — Diapositiva 25
- **Slides de referencia:** [02b VRP and CWS Heuristic.md](../../slides-md/02b%20VRP%20and%20CWS%20Heuristic.md)
- **Carga estimada:** `3 pts`
- **Entregables:** Artículo de 3 páginas en PDF describiendo la heurística de ahorros (Clarke & Wright) e implementándola para CVRP + código como apéndice.

---

## 1. Objetivo (Spec)

Implementar la heurística paralela de ahorros de **Clarke & Wright (CWS)** para el **Capacitated Vehicle Routing Problem (CVRP)**, probarla en varias instancias clásicas de referencia (Augerat / Christofides) y comparar los resultados obtenidos con la tabla del artículo JORS mostrado en clase.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías:** `numpy`, `matplotlib` (ya en `.venv`); opcional `networkx` (o graficado directo con `matplotlib` para evitar dependencias extra).

### Estructura propuesta

```text
02b/cws-vrp/
├── todo.md
├── main.py              # Runner sobre instancias CVRP + comparación con tabla JORS
├── src/
│   ├── models.py        # Clases Node, Edge, Route, Solution (base reutilizable para A2)
│   ├── parser.py        # Lector de instancias CVRP (.txt / .vrp)
│   ├── cws.py           # Algoritmo paralelo de ahorros de Clarke & Wright
│   └── plotting.py      # Visualización de rutas por vehículo (estilo slides 22–24)
├── data/                # Instancias CVRP (A-n32-k5, A-n80-k10, etc. de la tabla JORS)
├── results/             # Tabla comparativa (coste CWS, coste JORS, BKS, % gap, tiempo)
├── figures/             # Gráficos de rutas por instancia
└── report/              # Artículo de 3 páginas + apéndice de código
```

---

## 3. Diseño técnico y reutilización (`A2`)

Este ejercicio define las **estructuras base de rutas** (`Node`, `Edge`, `Route`, `Solution` y lista de ahorros ordenada) que reutilizarás en `03a/bra-analysis`, `03c/bra-selected-app`, `04/pjs-top` y `06/grasp-ils-bra`:
- **Ahorros:** $s_{ij} = c_{0i} + c_{0j} - c_{ij}$ para todo par de clientes $i \neq j$.
- **Construcción paralela:**
  1. Crear una ruta ida-y-vuelta `(0 -> i -> 0)` por cliente.
  2. Ordenar la lista de ahorros en orden descendente.
  3. Fusionar rutas `R_i` y `R_j` si `i` es extremo de `R_i`, `j` es extremo de `R_j`, `R_i != R_j`, y `demand(R_i) + demand(R_j) <= Q` (invirtiendo una ruta si hace falta conectar extremos).
- **Verificación de factibilidad:** cada cliente visitado 1 vez, todas las rutas empiezan/terminan en el depósito `0`, y ninguna supera la capacidad `Q`.

---

## 4. Checklist de implementación (TODO)

### Datos y modelado
- [x] Revisar la tabla del artículo JORS en [02b VRP and CWS Heuristic.md](../../slides-md/02b%20VRP%20and%20CWS%20Heuristic.md) y recopilar las instancias CVRP correspondientes en `data/`.
- [x] Implementar `src/models.py` (`Node`, `Edge`, `Route`, `Solution`) y `src/parser.py`.

### Algoritmo
- [x] Implementar la heurística paralela de Clarke & Wright en `src/cws.py`.
- [x] Añadir función de verificación de factibilidad de la solución (capacidades, cobertura de clientes, costes).

### Experimentos y visualización
- [x] Ejecutar CWS sobre todas las instancias seleccionadas registrando coste, nº de rutas y tiempo de cómputo.
- [x] Comparar resultados con la tabla del artículo JORS y guardar en `results/jors_comparison.csv`.
- [x] Generar mapas de rutas coloreados por vehículo en `figures/`.

### Entregable (Artículo 3 páginas)
- [x] Redactar artículo de 3 páginas: formulación CVRP, explicación de CWS, experimentos y tabla comparativa con JORS, figuras y conclusiones.
- [x] Incluir el código Python limpio como apéndice.

---

## 5. Referencias

- Clarke, G., & Wright, J. W. (1964). *Scheduling of vehicles from a central depot to a number of delivery points*. Operations Research, 12(4), 568–581.
- Tabla de referencia JORS (ver slides `02b VRP and CWS Heuristic.md`).
