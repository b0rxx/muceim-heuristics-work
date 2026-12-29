# Spec & TODO — `01a/portfolio-qp` (Actividad 1)

- **Responsable:** Erik Chao (B) (`B1 — Mochila / Carteras / GA I`)
- **Tema / Diapositiva:** `01a Optimization Modeling 101` — Diapositiva 69
- **Slides de referencia:** [01a Optimization Modeling 101.md](../../slides-md/01a%20Optimization%20Modeling%20101.md)
- **Carga estimada:** `3 pts`
- **Entregables:** Artículo tutorial de 3 páginas en PDF sobre el problema básico de optimización de carteras (Markowitz), su modelo QP, resolución de `port1`–`port5` con un solver (OSQP / HiGHS), tiempos de cómputo y gráfica de la frontera eficiente sin restricciones frente a la de `portf1`–`portf5` + código en fichero aparte.

---

## 1. Objetivo (Spec)

Explicar el problema de optimización de carteras de Markowitz (minimizar varianza sujeta a un retorno mínimo, inversión total y posiciones largas) como **programa cuadrático convexo**, resolver las 5 instancias de la OR-Library de Beasley (`port1`–`port5`: Hang Seng 31, DAX 85, FTSE 89, S&P 98, Nikkei 225 activos), justificar el solver elegido, reportar tiempos y comparar la frontera eficiente calculada con los puntos de `portf1`–`portf5`.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo.
- **Librerías:** `numpy`, `scipy`, `matplotlib`, `osqp` (solver principal, ADMM) y `highspy` (HiGHS, verificación independiente), ya en `requirements.txt`.
- **Datos:** `data/portfolio/port{1..5}.txt` (instancia) y `portf{1..5}.txt` (frontera de referencia, 2000 puntos `retorno varianza`); git-ignorados.

### Estructura

```text
01a/portfolio-qp/
├── todo.md
├── main.py              # Resuelve port1-port5 con OSQP y HiGHS, tiempos, desviación vs portf, figuras
├── results/             # frontier_summary.csv, frontier_<instancia>.csv, console_run.txt
├── figures/             # frontiers_all.png, solver_times.png
└── report/              # paper.tex + paper.pdf (3 páginas)
shared/algorithms/portfolio/   # models.py, parser.py, qp.py, benchmark.py, plotting.py (reutilizable en Act. 25)
```

---

## 3. Diseño técnico y reutilización (`B1`)

- **Modelo:** `min xᵀΣx` s.a. `μᵀx ≥ R` (igualdad en los puntos de la frontera), `1ᵀx = 1`, `x ≥ 0`; `Σ_ij = ρ_ij·s_i·s_j`.
- **Backends inyectables (`QPBackend`):** `OSQPBackend` (eps 1e-9, polishing, *warm start* entre puntos) y `HiGHSBackend` (QP de conjunto activo); ambos ofrecen `solve(instance, target_return, equality)` (un único retorno objetivo, reutilizable en Act. 25) y `solve_tradeoff(instance, w)` (min `xᵀΣx − w·μᵀx`).
- **`MarkowitzFrontierSolver(backend, n_points)`:** barre el peso `w` de forma geométrica desde la cartera de mínima varianza hasta el vértice de máximo retorno (calculado analíticamente por KKT). Se usa la forma ponderada porque con la restricción de igualdad de retorno OSQP (ADMM) no converge cerca del vértice de máximo retorno (documentado en el paper).
- **Comparación con `portf`:** interpolación de la varianza de referencia en nuestros retornos (rango común) → desviación absoluta/relativa media y máxima.

---

## 4. Checklist de implementación (TODO)

### Datos y modelado
- [x] `shared/algorithms/portfolio/models.py` y `parser.py` (instancia, frontera de referencia, suite estándar).
- [x] Fixture offline `tests/fixtures/portfolio/port_tiny.txt`.

### Algoritmo
- [x] `qp.py`: backends OSQP y HiGHS + `MarkowitzFrontierSolver` con validación de factibilidad.
- [x] `benchmark.py`: desviación de la frontera frente a `portf`.

### Experimentos y visualización
- [x] `main.py`: 5 instancias × 2 backends × 100 puntos × 5 repeticiones → `results/frontier_summary.csv`, `results/frontier_<instancia>.csv`.
- [x] Figuras `frontiers_all.png` y `solver_times.png`.

### Entregable (Artículo 3 páginas)
- [x] Paper tutorial de 3 páginas: modelo QP, justificación del solver, pseudocódigo, tabla, figuras, conclusiones.
- [x] Tests en `tests/test_shared_b.py` y `tests/test_exercises_b.py`.

---

## 5. Referencias

- Beasley, J.E. (2013). *Portfolio optimisation: models and solution approaches*. INFORMS TutORials in Operations Research, 201–221.
- Markowitz, H. (1952). *Portfolio selection*. The Journal of Finance, 7(1), 77–91.
- Stellato, B. et al. (2020). *OSQP: an operator splitting solver for quadratic programs*. Math. Prog. Comp., 12(4), 637–672.
- OR-Library, `portinfo.html` (Beasley, 1990).
