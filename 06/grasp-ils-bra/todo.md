# Spec & TODO — `06/grasp-ils-bra` (Actividad 15)

- **Responsable:** Borja Albert Gramaje (A) (`A2 — VRP / TOP / BRA`)
- **Tema / Diapositiva:** `06 Recent Applications of BRAs` — Diapositiva 40
- **Slides de referencia:** [06 Recent Applications of BRAs.md](../../slides-md/06%20Recent%20Applications%20of%20BRAs.md)
- **Carga estimada:** `3,5 pts`
- **Entregables:** Algoritmo en Python combinando un marco **GRASP o ILS** con **BRAs** resolviendo uno de los problemas de los artículos de `06`, comparando resultados con el artículo original (+ opcional: presentación en clase).

---

## 1. Objetivo (Spec)

Diseñar e implementar un algoritmo híbrido **BR-ILS** (o **BR-GRASP**) en Python para resolver uno de los problemas de los artículos recientes de [06 Recent Applications of BRAs.md](../../slides-md/06%20Recent%20Applications%20of%20BRAs.md) — idealmente un problema de rutas/logística (p. ej. **Multi-Source TOP**, **TOARP**, **VRP con backhauls** o **Multi-period VRP**) para reutilizar la infraestructura de `02b/cws-vrp` y `04/pjs-top` — y comparar cuantitativamente los resultados obtenidos frente a los publicados en el artículo.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib`, `scipy`, `numba`.
- **Reutilización:** estructuras de rutas y ahorros de `02b/cws-vrp` / `04/pjs-top` + esquema ILS/GRASP de `04/grasp-tsp` y `05/ils-tsp`.

### Estructura propuesta

```text
06/grasp-ils-bra/
├── todo.md
├── main.py              # Benchmark completo: Heurística base vs. BRA vs. BR-ILS / BR-GRASP
├── src/
│   ├── problem.py       # Modelo e instancias del artículo elegido
│   ├── br_constructive.py # Heurística constructiva con aleatorización sesgada (geométrica)
│   └── br_ils.py        # Marco ILS/GRASP (destrucción-reconstrucción BR + búsqueda local + aceptación)
├── data/                # Instancias del artículo elegido
├── results/             # Tabla comparativa: Heurística, BRA, BR-ILS propio vs. Paper original
├── figures/             # Gráficos de convergencia, gaps y tiempos
└── report/              # Informe comparativo detallado
```

---

## 3. Diseño técnico

- **Marco híbrido BR-ILS (recomendado):**
  1. **Solución inicial:** heurística constructiva determinista (o mejor de $k$ arranques BRA).
  2. **Perturbación (Destroy & Repair con BR):** eliminar un porcentaje $p \in [0.15, 0.35]$ de clientes/rutas y reconstruir usando la heurística constructiva aleatorizada sesgada ($\beta$).
  3. **Búsqueda local:** operadores intra-ruta (2-opt) e inter-ruta (relocate / swap) + memoria caché de rutas si aplica.
  4. **Aceptación:** criterio mejor estricto o *Simulated Annealing* / *credit-based acceptance*.
- **Ablación limpia:** comparar (1) Heurística determinista, (2) BRA multi-start puro, (3) BR-ILS/BR-GRASP completo, y (4) resultados del artículo original.

---

## 4. Checklist de implementación (TODO)

### Selección del problema y artículo
- [x] Revisar los artículos de `06` (diapositivas 38–39 y sub-slides `06d Multi-Source TOP`, `06e A BRILS for the TOARP`, etc.) y seleccionar uno con instancias y tabla de resultados replicables.
- [x] Documentar el modelo, restricciones y tabla de resultados de referencia del artículo.

### Implementación
- [x] Implementar `src/problem.py` (lector de instancias + evaluador y validador de restricciones).
- [x] Implementar `src/br_constructive.py` (heurística constructiva determinista y versión BRA).
- [x] Implementar `src/br_ils.py` combinando marco ILS (o GRASP) + BR + búsqueda local.

### Experimentos y comparativa
- [x] Ejecutar ablación (Heurística vs. BRA vs. BR-ILS) con varias semillas y límite de tiempo comparable al artículo.
- [x] Comparar `% gap` y tiempos frente a los resultados reportados en el artículo en `results/comparison.csv`.
- [x] Generar figuras de convergencia y comparativa en `figures/`.

### Entregable
- [x] Redactar explicación detallada del algoritmo y análisis comparativo frente al artículo.
- [ ] **[PENDING]** *(Opcional)* Preparar presentación breve para clase.
