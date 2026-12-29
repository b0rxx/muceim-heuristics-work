# Spec & TODO — `12/ga-portfolio` (Actividad 25)

- **Responsable:** Erik Chao (B) (`B1 — Mochila / Carteras / GA I`)
- **Tema / Diapositiva:** `12 Genetic Algorithms I` — Diapositiva 53 (modelo en la 47, código `POP_GA_DEAP.py` en las 48–51, resultados en la 52)
- **Slides de referencia:** [12 Genetic Algorithms I.md](../../slides-md/12%20Genetic%20Algorithms%20I.md)
- **Carga estimada:** `1,5 pts`
- **Entregables:** Reproducir `POP_GA_DEAP.py` con capturas y explicaciones, buscar aplicaciones de la optimización de carteras en distintos campos, **feedback del curso y autoevaluación (obligatorio)**; artículo de 3 páginas en PDF + código Python en fichero aparte.

---

## 1. Objetivo (Spec)

Reproducir el GA con DEAP de las diapositivas para el problema de optimización de carteras con retorno objetivo (minimizar el riesgo `x'Cx` sujeto a `r'x >= R`, `sum x <= 1`, `0 <= x <= 1`; restricciones blandas con penalización fija de 100 por restricción violada; reinicio de la población cada 10 generaciones con *Hall of Fame* de 2 individuos y parámetros de cruce/mutación re-sorteados). Ejecutarlo en los dos ficheros `rpop_data_1.txt` y `rpop_data_2.txt` con 30 semillas y compararlo con el óptimo exacto del QP (backend OSQP de la Actividad 1). Añadir una sección de aplicaciones de la optimización de carteras y el apartado obligatorio de feedback.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo; `numpy`, `matplotlib`, `deap`, `osqp`, `highspy`. Datos: `data/rpop_data_1.txt` y `data/rpop_data_2.txt` (copiados de la carpeta del curso, versionados; formato `#` comentarios, retorno objetivo, retornos, matriz de covarianzas).

### Estructura

```text
12/ga-portfolio/
├── todo.md
├── main.py              # Reproducción (semilla 0), 30 semillas x 2 variantes del GA x 2 datasets, comparación con el QP exacto
├── data/                # rpop_data_1.txt (LINGO, retorno objetivo 1.15), rpop_data_2.txt (JuMP, 0.05)
├── src/                 # pop_ga_deap.py (reproducción fiel + adaptador Solver)
├── results/             # ga_vs_qp.csv, ga_runs.csv, console_run.txt
├── figures/             # convergence.png, weights_ga_vs_qp.png, console_pop.png
└── report/              # paper.tex + paper.pdf (3 páginas)
```

---

## 3. Diseño técnico y reutilización (`B1`)

- **`pop_ga_deap.py`:** reproducción fiel de `POP_GA_DEAP.py` en funciones (`evaluate_portfolio`, `build_toolbox`, `run_pop_ga`). Arreglos: (1) el `indpb` re-sorteado en cada reinicio nunca llegaba al operador `mutate` (se registró una sola vez): ahora se vuelve a registrar (`rebind_gene_rate`; `False` reproduce el comportamiento de las diapositivas); (2) semillas explícitas de `random` y `np.random` (DEAP usa el generador global); (3) clases `PopFitness`/`PopIndividual` para no chocar con las de otros ejercicios DEAP; (4) `plt.show()` sustituido por estadísticas devueltas. `PopGASolver` cumple el protocolo `Solver`.
- **`shared/algorithms/portfolio/parser.py` (ampliado):** `load_rpop_problem` y `RpopProblem` (instancia, retorno objetivo y óptimo de referencia leído de los comentarios del fichero).
- **Óptimo exacto:** `MarkowitzFrontierSolver(OSQPBackend()).solve_target` (Actividad 1), con comprobación cruzada con HiGHS.
- **Ejecución:** las 30 semillas corren en procesos paralelos (cada ejecución fija sus propias semillas globales); el tiempo de `main.py` es de unos 2,5 minutos.

---

## 4. Checklist de implementación (TODO)

### Reproducción
- [x] `POP_GA_DEAP.py` con restricciones blandas, penalización, reinicios y *Hall of Fame*.
- [x] Captura de consola real (`figures/console_pop.png`) y curvas de convergencia.

### Experimentos
- [x] Óptimo exacto con OSQP (y HiGHS) de ambos datasets, contrastado con el óptimo de LINGO / JuMP de los ficheros.
- [x] 30 semillas por dataset: GA de las diapositivas vs. GA con el arreglo del reinicio; *gap* %, tiempo y convergencia (`results/ga_vs_qp.csv`).
- [x] Pesos del GA frente a los del QP (`figures/weights_ga_vs_qp.png`).

### Entregable (Artículo 3 páginas)
- [x] Paper con el modelo, explicación del código, resultados GA vs. QP y sección de aplicaciones de la optimización de carteras.
- [x] Tests en `tests/test_exercises_b.py` y `tests/test_shared_b.py`.
- [ ] **OBLIGATORIO (`Mandatory!!`):** feedback personal del curso y nota de autoevaluación (0–10) justificada en la sección `Course Feedback and Self-Assessment` del paper (Erik Chao (B); pendiente de redactar).

---

## 5. Referencias

- Markowitz, H. (1952). Portfolio selection. *The Journal of Finance*, 7(1), 77–91.
- Fortin, F.-A.; De Rainville, F.-M.; Gardner, M.-A.; Parizeau, M.; Gagné, C. (2012). DEAP: Evolutionary algorithms made easy. *JMLR*, 13, 2171–2175.
- Stellato, B.; Banjac, G.; Goulart, P.; Bemporad, A.; Boyd, S. (2020). OSQP: An operator splitting solver for quadratic programs. *Math. Prog. Comp.*, 12(4), 637–672.
- Kizys, R.; Juan, A.A.; Sawik, B.; Calvet, L. (2019). A biased-randomized iterated local search algorithm for rich portfolio optimization. *Applied Sciences*, 9(17), 3509.
- Saiz, M.; Lopez-Lopez, D.; Calvet, L.; Juan, A.A. (2025). A genetic algorithm simheuristic for solving the stochastic project portfolio selection problem with portfolio reliability constraints. *Int. Trans. Oper. Res.*
- Nieto, A.; Serra, M.; Juan, A.A.; Bayliss, C. (2023). A GA-simheuristic for the stochastic and multi-period portfolio optimisation problem with liabilities. *Journal of Simulation*, 17(5), 632–645.
- Juan, A.A. (2023). *Genetic Algorithms I* (diapositivas del curso).
