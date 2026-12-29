# Spec & TODO — `09/learnheuristics` (Actividad 21)

- **Responsable:** Erik Chao (B) (`B3 — Bibliografía / Learnheuristics / DEH / Agile`)
- **Tema / Diapositiva:** `09 Learnheuristics` (Drive 2026–27) — Diapositiva 21
- **Slides de referencia:** [09 Learnheuristics.md](../../slides-md/09%20Learnheuristics.md)
- **Entregables:** Resumen y nota (0–10) de un artículo de *learnheuristics* + código Python que reproduce sus experimentos + artículo de 3 páginas.

---

## 1. Objetivo (Spec)

- Artículo: Tobar-Fernández, Pérez-Peló, López-Sánchez, Sánchez-Oro & Juan (2026), *A sim-learnheuristic algorithm for the stochastic and context-aware TOP* (SIMPAT 153, `Selected Papers/`) → **7,5/10**. Se elige porque A ya replicó Arnau et al. (2018) en `presentations/learnh-vrp-dyn/`.
- Reproducción de su Tabla 3: 12 instancias (Tsiligirides/Chao), 5 contextos, tres enfoques (MH, SH, SLH) evaluados con 1000 escenarios del contexto real.

---

## 2. Entorno y stack técnico

- `.venv` de la raíz; `numpy`, `scikit-learn` (`HistGradientBoostingRegressor`), `matplotlib`. Instancias Chao vía `ChaoTOPFetcher` en `data/top/`.

### Estructura

```text
09/learnheuristics/
├── todo.md
├── main.py          # 12 instancias x 5 contextos x 3 semillas x 3 enfoques (~5 min en 8 procesos)
├── results/         # runs.csv, table3_reproduction.csv, by_context.csv, console_run.txt
├── figures/         # by_context.png
└── report/          # paper.tex + paper.pdf (3 páginas)
shared/algorithms/stochastic_top/  # context.py (covariables, contextos, ContextLearner), grasp.py (GRASP + LS jerárquica, evaluación con truncamiento)
```

---

## 3. Diseño técnico y desviaciones

- Modelo de covariables (Tabla 1) y contextos (Tabla 2) del artículo; log-normal con CV² = 0,1; reparación por truncamiento (Algoritmo 1).
- GRASP con α = 0,9964 (irace del artículo) + búsqueda local jerárquica N1/N2; N1 incluye además la inserción de un nodo no visitado.
- Aprendizaje: 10 000 contextos históricos × 20 arcos observados → regresor de *gradient boosting* con los hiperparámetros del artículo (en lugar de agrupar matrices completas con HDBSCAN).
- Presupuesto: 100 iteraciones de GRASP por enfoque (~4 s) en lugar de 5 minutos.

---

## 4. Checklist de implementación (TODO)

- [x] Resumen puntuado.
- [x] Implementación de MH, SH y SLH y del módulo de aprendizaje.
- [x] Reproducción: recompensa media 214,7 / 216,8 / 242,9 (artículo 239,4 / 294,4 / 325,1); SLH el mejor en las 12 instancias; +12,4 % sobre SH por instancia (artículo +14,3 %).
- [x] Análisis por contexto (el aprendizaje ayuda sobre todo en C1, C4 y C5; con truncamiento, los planes optimistas apenas se penalizan).
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).

---

## 5. Referencias

- Tobar-Fernández, C. et al. (2026). *A sim-learnheuristic algorithm for the stochastic and context-aware team orienteering problem*. SIMPAT, 153, 103349.
- Arnau, Q.; Juan, A.A.; Serra, I. (2018). *On the use of learnheuristics in vehicle routing optimization problems with dynamic inputs*. Algorithms, 11(12), 208.
- Chao, I.M.; Golden, B.L.; Wasil, E.A. (1996). *The team orienteering problem*. EJOR, 88(3), 464–474.
