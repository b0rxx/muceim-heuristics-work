# Spec & TODO — `11/ga-top-deap` (Actividad 28 — Extensión Opcional / Drive Diap. 51)

- **Responsable:** Borja Albert Gramaje (A) (`A3 — GA Rutas`)
- **Tema / Diapositiva:** `13 Genetic Algorithms II` — Diapositiva 51 (*"Using DEAP, write a 3-page paper on any TOP, CDP, PFSP, POP, or ARP variant"*)
- **Slides de referencia:** [13 Genetic Algorithms II.md](../../slides-md/13%20Genetic%20Algorithms%20II.md)
- **Entregables:** Algoritmo Genético con DEAP (versión pura y versión memética con búsqueda local TOP) + artículo de 3 páginas en PDF.

---

## Checklist de implementación (TODO)

- [x] Implementar `src/top_deap.py` (`DEAPTOPSolver`) reutilizando `shared/ga/elitism.py`, `shared/top/models.py` y `shared/top/local_search.py`.
- [x] Ejecutar *fine-tuning* sobre `p3.2.l` (3 semillas por configuración) y guardar `results/tuning_top_deap.csv`.
- [x] Ejecutar benchmark sobre 11 instancias Chao et al. (`p1`, `p2`, `p3`) comparando PJS determinista, GA-DEAP puro, Memetic GA-DEAP y BKS (`results/benchmark_top_deap.csv`).
- [x] Generar figuras de convergencia, comparativa y rutas (`figures/`).
- [x] Redactar y compilar artículo de 3 páginas (`report/paper.tex` / `report/paper.pdf`) indicando claramente que corresponde a la extensión opcional de la Diapositiva 51.
