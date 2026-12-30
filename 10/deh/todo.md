# Spec & TODO — `10/deh` (Actividad 22a)

- **Responsable:** Erik Chao (B) (`B3 — Bibliografía / Learnheuristics / DEH / Agile`)
- **Tema / Diapositiva:** `10 Discrete-Event Heuristics` (Drive 2026–27) — Diapositiva 8
- **Slides de referencia:** [10 Discrete-Event Heuristics.md](../../slides-md/10%20Discrete-Event%20Heuristics.md)
- **Entregables:** Resumen y nota (0–10) de un artículo de DEH + código Python que reproduce sus experimentos + artículo de 3 páginas.

---

## 1. Objetivo (Spec)

- Artículo: Martin, Herrero, Juan & Panadero (2024), *An agile adaptive biased-randomized discrete-event heuristic for the RCPSP* (Mathematics 12(12), 1873; diap. 7) → **8/10**.
- Reproducción de sus Tablas 2 y 3 (BEST y AVG con 1000 y 5000 iteraciones) en PSPLIB j30, j60 y j120 (1560 instancias), más una ablación que el artículo no incluye.

---

## 2. Entorno y stack técnico

- `.venv` de la raíz; `numpy`, `numba`, `matplotlib`.
- **Datos:** el servidor oficial de PSPLIB devuelve 404 → espejo `ptal/kobe-scheduling` (GitHub) mediante `PSPLIBRCPSPFetcher` en `data/rcpsp/` (git-ignorado; incluye los óptimos de j30). Descarga: `python -m shared.data.fetch --domain rcpsp`.

### Estructura

```text
10/deh/
├── todo.md
├── main.py          # SL-BR-DEH en 1560 instancias x 8 semillas + ablación en j60 (~20 min en 8 procesos)
├── results/         # runs.csv, summary.csv, policies.csv, console_run.txt
├── figures/         # gap_distribution.png, beta_distribution.png
└── report/          # paper.tex + paper.pdf (3 páginas)
shared/algorithms/rcpsp/  # models (CPM, validación), parser PSPLIB, kernels Numba (DEH, SGS hacia delante/atrás, FBI), deh.py
```

---

## 3. Diseño técnico y desviaciones

- Construcción por eventos: candidatos elegibles ordenados por inicio factible más temprano (perfil de recursos por unidad de tiempo), desempate por política, elección con geométrica(β).
- FBI: una pasada de doble justificación (atrás por fin decreciente, delante por inicio creciente).
- Autoaprendizaje: β' ~ Triangular(0, β, 1) desde β = 0,5; política = la mejor hasta el momento con prob. 0,2 y una al azar en otro caso, como en el artículo; 10 de las 13 reglas (las estáticas).
- No implementado: FBI extendido ni *path relinking* final; 8 semillas en lugar de 32; 50 000 iteraciones no ejecutadas.

---

## 4. Checklist de implementación (TODO)

- [x] Resumen puntuado.
- [x] Dominio RCPSP con validación de precedencias y capacidades.
- [x] Reproducción: BEST 0,05 / 11,40 / 34,23 % (artículo 0,01 / 10,91 / 32,55 %) con 5000 iteraciones; j30 óptimo en 464/480 instancias; ~1,5 s por ejecución en j120 (Apple M2).
- [x] Ablación (j60, 8 semillas por variante): AVG 11,67 % frente a 12,06 % con β fijo = 0,3, 11,60 % con β fijo = 0,8 (`robustness.py`) y 12,60 % sin FBI.
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).
- [ ] *Path relinking* y presupuesto de 50 000 iteraciones (posible extensión).

---

## 5. Referencias

- Martin, X.A. et al. (2024). *An agile adaptive biased-randomized discrete-event heuristic for the RCPSP*. Mathematics, 12(12), 1873.
- Kolisch, R.; Sprecher, A. (1997). *PSPLIB — A project scheduling problem library*. EJOR, 96(1), 205–216.
