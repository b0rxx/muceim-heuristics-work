# Spec & TODO — `12/ga-onemax` (Actividad 23)

- **Responsable:** Erik Chao (B) (`B1 — Mochila / Carteras / GA I`)
- **Tema / Diapositiva:** `12 Genetic Algorithms I` — Diapositiva 36
- **Slides de referencia:** [12 Genetic Algorithms I.md](../../slides-md/12%20Genetic%20Algorithms%20I.md)
- **Carga estimada:** `2 pts`
- **Entregables:** Reproducir el GA para One-Max de las diapositivas (con capturas y explicaciones), realizar un análisis de *fine tuning* de parámetros, reportar los mejores valores y explicar cómo el algoritmo ajustado supera a la versión básica; artículo de 3 páginas en PDF + código Python en fichero aparte.

---

## 1. Objetivo (Spec)

Reproducir `One-Max_GA.py` (GA propio con ruleta) y la versión DEAP (`eaSimple` + `Statistics` + `HallOfFame`), ajustar tamaño de población, probabilidades de cruce y mutación, tamaño de torneo y operador de selección (diapositivas 30–34) y comparar la configuración ajustada con la básica en 30 semillas (mejor fitness, tasa de éxito, generaciones/evaluaciones hasta el óptimo, tiempo).

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo; `deap`, `numpy`, `matplotlib`. Sin datos externos.

### Estructura

```text
12/ga-onemax/
├── todo.md
├── main.py              # Reproducción (20 bits), barridos de ajuste (100 bits), línea base vs. ajustado
├── src/                 # onemax_ga.py (GA de las slides), onemax_deap.py (DEAP), onemax_tuning.py (barridos + refinamiento)
├── results/             # tuning_<parametro>.csv, tuning_refinement.csv, baseline_vs_tuned.csv, console_run.txt
├── figures/             # reproduction_convergence.png, tuning_sweeps.png, convergence_baseline_vs_tuned.png, console_onemax.png
└── report/              # paper.tex + paper.pdf (3 páginas)
```

---

## 3. Diseño técnico y reutilización (`B1`)

- **`onemax_ga.py`:** reproducción fiel de `One-Max_GA.py` (ruleta, cruce de un punto siempre, mutación bit a bit). Generador `random.Random(seed)` explícito; único arreglo: la ruleta falla si todos los pesos son 0.
- **`onemax_deap.py`:** `creator`/`toolbox` como en la slide 28; `OneMaxConfig` inmutable; selección inyectada mediante un registro (`tournament`, `roulette`); `OneMaxRun.validate`.
- **`onemax_tuning.py`:** barridos de un factor cada vez (slides 30–34), combinación de óptimos y una pasada de refinamiento por descenso coordinado. Criterio: tasa de éxito, luego evaluaciones hasta el óptimo, luego mejor fitness medio.
- **Evaluación final:** semillas distintas (100–129) de las usadas para ajustar (0–29).

---

## 4. Checklist de implementación (TODO)

### Reproducción
- [x] GA propio de las slides (20 bits) y versión DEAP con `HallOfFame` y `Logbook`.

### Fine tuning
- [x] Barridos: población, cruce, mutación (`mutpb` e `indpb`), tamaño de torneo, torneo vs. ruleta.
- [x] Configuración combinada + refinamiento y comparación frente a la línea base.

### Experimentos y visualización
- [x] `main.py` → `results/*.csv` y figuras (incluida la captura de consola real).

### Entregable (Artículo 3 páginas)
- [x] Paper de 3 páginas con componentes del GA, estructura DEAP, pseudocódigo, tabla de ajuste y conclusiones.
- [x] Tests en `tests/test_exercises_b.py`.

---

## 5. Referencias

- Goldberg, D.E. (1989). *Genetic Algorithms in Search, Optimization, and Machine Learning*. Addison-Wesley.
- Fortin, F.-A.; De Rainville, F.-M.; Gardner, M.-A.; Parizeau, M.; Gagné, C. (2012). *DEAP: Evolutionary algorithms made easy*. JMLR, 13, 2171–2175.
- Juan, A.A. (2023). *Genetic Algorithms I* (diapositivas del curso).
