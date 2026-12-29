# Spec & TODO — `05/ils-tsp` (Actividad 12)

- **Responsable:** Borja Albert Gramaje (A) (`A1 — TSP`)
- **Tema / Diapositiva:** `05 ILS, TS and NEH Heuristic PFSP` — Diapositiva 21
- **Slides de referencia:** [05 ILS, TS and NEH Heuristic PFSP.md](../../slides-md/05%20ILS,%20TS%20and%20NEH%20Heuristic%20PFSP.md)
- **Carga estimada:** `2,5 pts`
- **Entregables:** Resumen puntuado (0–10) de un artículo sobre ILS + programa Python propio de ILS para TSP + explicación de la lógica "oculta" de `stochasticTwoOpt()` (+ opcionales: mejoras y experimentos TSPLIB95).

---

## 1. Objetivo (Spec)

1. Leer un artículo sobre **Iterated Local Search (ILS)** (diapositiva 20, p. ej. Lourenço 2001, Lourenço et al. 2010, Juan et al. 2014 o Grasas et al. 2016), resumirlo y puntuarlo de 0 a 10.
2. Implementar en Python un algoritmo **ILS** propio para el **TSP** (solución inicial -> búsqueda local -> bucle de perturbación *double-bridge* + búsqueda local + criterio de aceptación).
3. Explicar con detalle (y diagrama/ejemplo) la lógica "oculta" de la función `stochasticTwoOpt()` (por qué evita cortar aristas adyacentes, cómo gestiona el *wrap-around* del ciclo y cómo invierte el subsegmento).

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib`, `numba` (opcional).
- **Reutilización:** parser TSPLIB95 + `tour_cost` de `01b/greedy-tsp` y `stochasticTwoOpt()` / 2-opt de `04/grasp-tsp`.

### Estructura propuesta

```text
05/ils-tsp/
├── todo.md
├── main.py              # Runner de ILS-TSP (berlin52 + convergencia vs iteraciones)
├── src/
│   └── ils_tsp.py       # Perturbación double-bridge + búsqueda local + criterio aceptación
├── results/             # CSV de convergencia (gap % vs iteraciones) y benchmark TSPLIB95
├── figures/             # Curva % gap vs iteraciones (estilo diapositiva 19) + tour final
└── report/              # Resumen puntuado + explicación detallada de stochasticTwoOpt() + resultados
```

---

## 3. Diseño técnico

- **Perturbación (*Double-Bridge Move*):** dividir el tour en 4 segmentos $(A, B, C, D)$ mediante 4 cortes aleatorios y reconectar como $(A, D, C, B)$, movimiento de 4-opt no alcanzable por 2-opt que escapa eficazmente de óptimos locales.
- **Búsqueda local:** reutilizar `stochasticTwoOpt()` (con `max_no_improv`) o 2-opt completo.
- **Criterio de aceptación:** mejor estricto (*Better*) y opcionalmente aceptación tipo Simulated Annealing / *Record-to-Record*.

---

## 4. Checklist de implementación (TODO)

### Lectura y análisis teórico
- [x] Leer un artículo de ILS (diapositiva 20), escribir resumen breve y asignar puntuación (0–10).
- [x] Redactar explicación clara de la lógica "oculta" de `stochasticTwoOpt()` (selección de índices no adyacentes, casos borde $i=0$ / $j=n-1$, inversión del segmento y efecto en el coste).

### Implementación
- [x] Implementar `src/ils_tsp.py` con perturbación *double-bridge*, búsqueda local reutilizada de `04/grasp-tsp` y registro de convergencia.
- [x] Validar sobre `berlin52` (BKS = 7542) y generar gráfica de `% gap vs. n_iters`.

### Opcionales
- [x] *(Opcional)* Mejorar el ILS (p. ej. 2-opt completo, aceptación probabilística o fuerza de perturbación adaptativa) y documentar en informe corto.
- [x] *(Opcional)* Ejecutar experimentos en otras instancias de TSPLIB95 (`eil51`, `st70`, `kroA100`, `ch150`).

### Entregable
- [x] Compilar resumen puntuado, explicación de `stochasticTwoOpt()`, resultados y figuras.

---

## 5. Referencias

- Lourenço, H. R., Martin, O. C., & Stützle, T. (2010). *Iterated local search: Framework and applications*. Handbook of Metaheuristics, 363–397.
- Juan, A. A., Pascual, I., Guimarans, D., & Barrios, B. (2015). *Combining biased randomization with iterated local search for solving the multidepot VRP*. ITOR, 22(4), 647–667.
