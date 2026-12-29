# Spec & TODO — `01d/x-heuristics-review` (Actividad 3)

- **Responsable:** Erik Chao (B) (`B3 — Bibliografía / Learnheuristics / DEH / Agile`)
- **Tema / Diapositiva:** `01d Modern X-Heuristics` — Diapositiva 16
- **Slides de referencia:** [01d Modern X-Heuristics.md](../../slides-md/01d%20Modern%20X-Heuristics.md)
- **Carga estimada:** `1,5 pts`
- **Entregables:** Artículo tutorial de 3 páginas sobre el concepto de X-Heuristics y sus aplicaciones en distintos sectores.

---

## 1. Objetivo (Spec)

Explicar la familia de las *x-heuristics* (BRAs y optimización ágil, metaheurísticas y matheurísticas, DEH, simheurísticas, simheurísticas difusas, *learnheuristics* y *sim-learnheuristics*) a partir de Juan et al. (2023, *Annals of OR*) y de la tesis de Martín Solano (2025, UPV), con una guía de decisión por característica del problema, aplicaciones por sector y una ilustración numérica.

---

## 2. Entorno y stack técnico

- Fuentes: `Selected Papers/Juan 2023 - A review of the role of heuristics in stochastic optimisation.pdf` y `Selected Papers/Martin 2025 - Applications of X-Heuristics in Complex COPs.pdf`.
- `main.py`: recalcula los *gaps* de las Tablas 1 y 2 de Juan et al. (2023) a partir de los valores publicados (`numpy`, `matplotlib`).

### Estructura

```text
01d/x-heuristics-review/
├── todo.md
├── main.py          # gaps OBD / OBD-S / OBS y heurística / BRA / metaheurística vs BKS
├── results/         # table1_gaps.csv, table2_gaps.csv, console_run.txt
├── figures/         # cross_problem_gaps.png
└── report/          # paper.tex + paper.pdf (3 páginas)
```

---

## 4. Checklist de implementación (TODO)

- [x] Taxonomía (tabla por característica del problema) y explicación de cada componente.
- [x] Aplicaciones por sector (transporte, producción, *smart cities*, telecomunicaciones, finanzas, energía, salud, defensa) y capítulos de la tesis.
- [x] Ilustración numérica recalculada: mejora media de la simheurística 6,86 % sobre el plan determinista simulado; *gaps* 4,17 / 1,82 / 0,71 % (heurística / BRA / metaheurística).
- [x] Conexión con las implementaciones del bloque (Act. 14, 19, 20, 21, 22a, 22b).
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).

---

## 5. Referencias

- Juan, A.A. et al. (2023). *A review of the role of heuristics in stochastic optimisation: from metaheuristics to learnheuristics*. Annals of OR, 320(2), 831–861.
- Martín Solano, X.A. (2025). *Applications of X-Heuristics in Complex Combinatorial Optimization Problems*. Tesis doctoral, UPV.
- Grasas, A. et al. (2017). *Biased randomization of heuristics using skewed probability distributions*. CAIE, 110, 216–228.
