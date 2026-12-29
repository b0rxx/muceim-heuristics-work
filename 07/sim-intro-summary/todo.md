# Spec & TODO — `07/sim-intro-summary` (Actividad 16)

- **Responsable:** Erik Chao (B) (`B2 — Scheduling / Simulación / Simheurísticas`)
- **Tema / Diapositiva:** `07 Simulation Modeling 101` — Diapositiva 15
- **Slides de referencia:** [07 Simulation Modeling 101.md](../../slides-md/07%20Simulation%20Modeling%20101.md)
- **Carga estimada:** `1 pt`
- **Entregables:** Resumen breve de Raychaudhuri (2008) y White & Ingalls (2015), en formato de artículo de 3 páginas, con reproducción en Python de los ejemplos numéricos de ambos artículos.

---

## 1. Objetivo (Spec)

Leer y resumir los dos tutoriales de la WSC que abren el tema 07 (Monte Carlo y simulación de eventos discretos), comentarlos críticamente y comprobar la lectura reproduciendo sus ejemplos: ajuste normal/lognormal de 30 pesos con estadístico de Anderson–Darling, *bootstrap* de 20 datos bimodales e intervalo de confianza de 30 réplicas de 100 tiradas de dos dados.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz; `numpy`, `scipy`, `matplotlib`.
- **Datos:** los publicados en las tablas de los artículos (Tabla 1 y 2 de Raychaudhuri; Tabla 8 de White & Ingalls), escritos en `main.py`. Artículos: `https://www.informs-sim.org/wsc08papers/012.pdf`, `https://www.informs-sim.org/wsc15papers/183.pdf`.

### Estructura

```text
07/sim-intro-summary/
├── todo.md
├── main.py              # Reproduce los tres ejemplos y compara con los valores publicados
├── results/             # worked_examples.csv, dice_ci_convergence.csv, console_run.txt
├── figures/             # weights_fit.png, dice_ci.png
└── report/              # paper.tex + paper.pdf (3 páginas)
shared/algorithms/simulation/  # statistics.py (IC, AD, KS, describe) y fitting.py (reutilizados en Act. 17-20)
```

---

## 3. Diseño técnico y reutilización (`B2`)

- `statistics.py`: `ConfidenceInterval` inmutable y `mean_ci` (cuantil `t` o `z`), `anderson_darling` y `kolmogorov_smirnov` desde su definición, `describe` (estadísticos de la sección 6.1 de Raychaudhuri).
- `fitting.py` (preparado para la Act. 17): candidatos inyectables `CandidateDistribution`, ajuste MLE, AIC, KS, AD y *p*-valores por *bootstrap* paramétrico.
- Semilla fija `2026` para el *bootstrap* y las réplicas propias de los dados.

---

## 4. Checklist de implementación (TODO)

### Lectura y resumen
- [x] Leer Raychaudhuri (2008) y White & Ingalls (2015) completos.
- [x] Resumen estructurado y comentario crítico de cada uno.

### Reproducción
- [x] Ajuste de pesos: media 149,16, σ 25,97, lognormal 4,99/0,18, AD 0,1763/0,1871 (reproducidos exactamente).
- [x] *Bootstrap* (1000 remuestras): desviación 7,51 y error estándar 0,24 como en el artículo.
- [x] IC de los dados [6,8847; 7,0493] reproducido; se muestra que usa el cuantil normal (con `t`: [6,8811; 7,0529]).
- [x] Figuras `weights_fit.png` y `dice_ci.png`.

### Entregable
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).
- [x] Tests en `tests/test_shared_b2.py` y `tests/test_exercises_b2.py`.

---

## 5. Referencias

- Raychaudhuri, S. (2008). *Introduction to Monte Carlo simulation*. WSC 2008, 91–100.
- White, K.P.; Ingalls, R.G. (2015). *Introduction to simulation*. WSC 2015, 1741–1755.
- Law, A.M. (2015). *Simulation Modeling and Analysis*, 5th ed. McGraw-Hill.
- Juan, A.A. et al. (2015). *A review of simheuristics*. Operations Research Perspectives, 2, 62–72.
