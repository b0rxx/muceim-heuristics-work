# Spec & TODO — `08/simheuristics` (Actividad 20)

- **Responsable:** Erik Chao (B) (`B2 — Scheduling / Simulación / Simheurísticas`)
- **Tema / Diapositiva:** `08 Simheuristics Theory & Practice` — Diapositiva 67
- **Slides de referencia:** [08 Simheuristics Theory & Practice.md](../../slides-md/08%20Simheuristics%20Theory%20&%20Practice.md)
- **Carga estimada:** `4 pts`
- **Entregables:** Resumen y nota (0–10) de dos artículos de simheurísticas + implementación propia de uno de ellos, comparación con sus resultados y artículo de 3 páginas.

---

## 1. Objetivo (Spec)

- Resúmenes puntuados: Juan et al. (2022, *Simheuristics: an introductory tutorial*, WSC) → **8,5/10**; Castaneda et al. (2022, *A fuzzy simheuristic for the PFSP under stochastic and fuzzy uncertainty*, Mathematics, diap. 60) → **7/10**.
- Reproducción del escenario estocástico de Castaneda et al. (columnas 1–4 de su Tabla 2): 30 instancias de Taillard, tiempos log-normales con media `p` y varianza `0,5·p`, minimizar el makespan esperado; BR-ILS frente a la simheurística. Además, el análisis de supervivencia de ta002 (sección 7).
- Los escenarios difusos no se reproducen: el artículo no especifica cómo se asignan los «tipos» de trabajo y máquina.

---

## 2. Entorno y stack técnico

- `.venv` de la raíz; `numpy`, `numba`, `scipy`, `matplotlib`. Instancias Taillard vía `TaillardPFSPFetcher` (se añadieron las de 200 y 500 trabajos necesarias).

### Estructura

```text
08/simheuristics/
├── todo.md
├── main.py            # 30 instancias x 3 semillas (BR-ILS y Sim-ILS, mismo presupuesto 0,01·n·m s), ~7 min en 8 procesos
├── results/           # runs.csv, table2_reproduction.csv, survival_ta002.csv, console_run.txt
├── figures/           # improvement.png, survival_ta002.png
└── report/            # paper.tex + paper.pdf (3 páginas)
shared/algorithms/pfsp/simheuristic.py  # LognormalTimes, simulate_makespans (Numba, CRN por semilla), SimILS
```

---

## 3. Diseño técnico y reutilización (`B2`)

- Reutiliza el ILS-ESP de la Act. 14 (`shared/algorithms/pfsp/ils.py`).
- `SimILS`: soluciones aceptadas con makespan determinista ≤ 1,01·mejor → simulación corta (100 réplicas, misma semilla = números aleatorios comunes); élite de 3; simulación larga (1000) al final.
- Evaluación final independiente de 10 000 réplicas (misma semilla para ambos algoritmos) para evitar el sesgo optimista de seleccionar y estimar con las mismas muestras.

---

## 4. Checklist de implementación (TODO)

- [x] Dos resúmenes puntuados (con crítica: 3 valores de «BKS» de Castaneda están por debajo de cotas inferiores demostradas).
- [x] Simheurística propia y comparación: reducción media del makespan esperado 0,28 % (artículo 0,20 %), mejor en 78/90 ejecuciones.
- [x] Análisis de supervivencia de ta002: P(Cmax > 1356/1371,2/1386) = 0,71/0,46/0,23 (artículo 0,75/0,50/0,25).
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).
- [x] Tests en `tests/test_shared_b2.py` y `tests/test_exercises_b2.py`.
- [ ] **[PENDING]** *(Opcional)* Presentar el trabajo en clase.

---

## 5. Referencias

- Juan, A.A. et al. (2022). *Simheuristics: an introductory tutorial*. WSC 2022, 1325–1339.
- Castaneda, J. et al. (2022). *A fuzzy simheuristic for the PFSP under stochastic and fuzzy uncertainty*. Mathematics, 10(10), 1760.
- Juan, A.A. et al. (2015). *A review of simheuristics*. Operations Research Perspectives, 2, 62–72.
- Brunner, O. (2026). *Taillard and VFR benchmarks best known solutions*, v9. Zenodo 18514248.
