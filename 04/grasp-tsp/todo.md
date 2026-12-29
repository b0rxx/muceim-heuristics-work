# Spec & TODO — `04/grasp-tsp` (Actividad 10)

- **Responsable:** Borja Albert Gramaje (A) (`A1 — TSP`)
- **Tema / Diapositiva:** `04 GRASP and PJS Heuristic TOP` — Diapositiva 22
- **Slides de referencia:** [04 GRASP and PJS Heuristic TOP.md](../../slides-md/04%20GRASP%20and%20PJS%20Heuristic%20TOP.md)
- **Carga estimada:** `2,5 pts`
- **Entregables:** Resumen puntuado (0–10) de un artículo sobre GRASP + programa Python propio de GRASP para TSP (+ opcionales: explicación de `stochasticTwoOpt()`, mejoras y experimentos TSPLIB95).

---

## 1. Objetivo (Spec)

1. Leer un artículo sobre **GRASP** (de las referencias de la diapositiva 21, p. ej. Festa 2002, Festa & Resende 2009 o Ferone et al. 2019), escribir un breve resumen y asignarle una puntuación de 0 a 10.
2. Implementar en Python un algoritmo **GRASP** (fase constructiva con RCL parametrizada por $\alpha$ + fase de búsqueda local con 2-opt / `stochasticTwoOpt`) para resolver el **TSP**.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib`, `numba` (opcional para búsqueda local rápida).
- **Reutilización:** parser TSPLIB95 y `tour_cost` de `01b/greedy-tsp`; la búsqueda local 2-opt / `stochasticTwoOpt` se reutilizará directamente en `05/ils-tsp`.

### Estructura propuesta

```text
04/grasp-tsp/
├── todo.md
├── main.py              # Runner de GRASP-TSP (berlin52 + otras instancias TSPLIB95)
├── src/
│   ├── local_search.py  # stochasticTwoOpt() + 2-opt determinista (reutilizable en 05/ils-tsp)
│   └── grasp_tsp.py     # Fase constructiva RCL (alpha) + bucle GRASP + variante BR-GRASP
├── results/             # CSV de resultados (coste, BKS, % gap, iteraciones, tiempo)
├── figures/             # Convergencia GRASP, comparativa de alpha y tours
└── report/              # Resumen puntuado del artículo + informe de experimentos
```

---

## 3. Diseño técnico

- **Fase constructiva (RCL):** en cada paso, calcular las distancias a las ciudades no visitadas ($c_{\min}, c_{\max}$), formar la *Restricted Candidate List* con los candidatos $c \le c_{\min} + \alpha (c_{\max} - c_{\min})$, y elegir uno al azar.
- **Fase de búsqueda local:** aplicar `stochasticTwoOpt()` (inversión de segmento $[i, j]$) durante `max_no_improv` intentos o 2-opt completo (primera/mejor mejora).
- **Criterio de parada:** número máximo de iteraciones GRASP o tiempo límite.

---

## 4. Checklist de implementación (TODO)

### Lectura
- [x] Leer un artículo de GRASP (diapositiva 21), redactar un resumen breve y asignar puntuación (0–10) justificada.

### Implementación
- [x] Implementar `src/local_search.py` con `stochasticTwoOpt()` y 2-opt completo.
- [x] Implementar `src/grasp_tsp.py` (construcción con RCL + búsqueda local + registro de historial de convergencia).
- [x] Probar sobre `berlin52` (BKS = 7542) verificando factibilidad y gap.

### Opcionales (alta sinergia con `05/ils-tsp`)
- [x] *(Opcional)* Explicar la lógica "oculta" de `stochasticTwoOpt()` (se requiere obligatoriamente en `05/ils-tsp`, así que conviene dejarla lista aquí).
- [x] *(Opcional)* Ajustar parámetros (`alpha`, `max_no_improv`, variante BR-GRASP) y documentar mejoras en informe corto.
- [x] *(Opcional)* Ejecutar experimentos en 4–5 instancias adicionales de TSPLIB95 (`eil51`, `st70`, `kroA100`, `ch150`).

### Entregable
- [x] Integrar resumen puntuado, explicación del código, resultados y gráficas en el informe.

---

## 5. Referencias

- Festa, P. (2002). *Greedy Randomized Adaptive Search Procedures*. AIRO News, 7–11.
- Festa, P., & Resende, M. G. (2009). *An annotated bibliography of GRASP — Part I & II*. ITOR, 16(1–2).
- Ferone, D., Gruler, A., Festa, P., & Juan, A. A. (2019). *Enhancing and extending the classical GRASP framework with biased randomisation and simulation*. JORS, 70(8), 1362–1375.
