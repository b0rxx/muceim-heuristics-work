# Spec & TODO — `05/pfsp-neh` (Actividad 14)

- **Responsable:** Erik Chao (B) (`B2 — Scheduling / Simulación / Simheurísticas`)
- **Tema / Diapositiva:** `05 ILS, TS and NEH Heuristic PFSP` — Diapositiva 63
- **Slides de referencia:** [05 ILS, TS and NEH Heuristic PFSP.md](../../slides-md/05%20ILS,%20TS%20and%20NEH%20Heuristic%20PFSP.md)
- **Carga estimada:** `3,5 pts`
- **Entregables:** Artículo de 3 páginas que resuelve uno de los artículos PFSP de `Selected Papers` (Juan et al. 2014, ILS-ESP) + opcionales: aleatorización sesgada y aceleración con Numba.

---

## 1. Objetivo (Spec)

Reproducir el ILS-ESP de Juan et al. (2014) para el PFSP (Fm|prmu|Cmax) y los experimentos BEST10/AVG10 de sus Tablas 1–2 frente a IG-D4T04 y RandIG-D4T04 en las instancias de Taillard, con `t_max = 0,01·n·m` s y 10 réplicas. Opcional 1: valor de la aleatorización sesgada (ablación con NEH determinista y experimento de agentes paralelos de la sección 6.1). Opcional 2: Numba frente a Python puro.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz; `numpy`, `numba`, `matplotlib`.
- **Datos:** Taillard (1993) vía `TaillardPFSPFetcher` en `data/pfsp/` (git-ignorado). BKS: Brunner, Zenodo v9 (feb-2026) → `shared/algorithms/pfsp/taillard_bks.csv` (120 instancias, LB/UB/óptimo). Fixture: `tests/fixtures/pfsp/tai20_5_0.fsp`.

### Estructura

```text
05/pfsp-neh/
├── todo.md
├── main.py            # 3600 ejecuciones en 8 procesos (~56 min); --summarize-only reutiliza results/runs.csv
├── results/           # runs.csv, taillard_sets.csv, agents_50x20.csv, neh_speed.csv, console_run.txt
├── figures/           # gap_by_set.png, agents_50x20.png
└── report/            # paper.tex + paper.pdf (3 páginas)
shared/algorithms/pfsp/  # models, parser, kernels (Numba + aceleraciones de Taillard), neh, ils, plotting
```

---

## 3. Diseño técnico y reutilización (`B2`)

- `kernels.py`: makespan, `best_insertion` O(km) (cabezas, colas y f de Taillard), NEH, búsqueda local por inserción, *enhanced swap* y destrucción–construcción, compilados con `@njit(cache=True)`; los cuerpos Python siguen disponibles (`py_func`) para la comparación.
- `neh.py`: `NEHSolver(sampler)` → NEH con `DeterministicSampler`, RandNEH con `TriangularSampler` (nuevo en `shared/core/randomization.py`, sin parámetros).
- `ils.py`: `IteratedLocalSearchSolver` con constructor, búsqueda local, perturbación y aceptación inyectados; `ils_esp()`, `ils_esp_neh()` (ablación), `iterated_greedy(randomized=...)`. Aceptación Demon (crédito = última mejora; nunca dos empeoramientos seguidos; se aceptan empates) y SA de temperatura constante `T·Σp/(10nm)`.
- Reutilizado en la Act. 19 (DES) y la Act. 20 (simheurística).

---

## 4. Checklist de implementación (TODO)

- [x] Dominio `shared/algorithms/pfsp/` con validación (`PFSPSolution.validate`) y tests (`tests/test_shared_b2.py`).
- [x] NEH reproduce el valor de la literatura (ta001 = 1286) y las ARPD por conjunto (p. ej. 6,70 % en 50×20).
- [x] Benchmark de 9 conjuntos (90 instancias) × 10 réplicas: ILS-ESP 0,23 %/0,35 %, IG 0,22 %/0,32 %, RandIG 0,20 %/0,31 % (BEST10/AVG10).
- [x] Opcional 1: agentes paralelos en 50×20 (30 semillas) y ablación ILS-ESP(NEH): 0,353 % vs 0,386 % con 30 agentes.
- [x] Opcional 2: Numba 122–329× más rápido que Python en NEH.
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).
- [ ] Conjuntos 200×10, 200×20 y 500×20 (no ejecutados: multiplicarían por 6 el tiempo de cómputo).

---

## 5. Referencias

- Juan, A.A. et al. (2014). *Using iterated local search for solving the flow-shop problem*. ITOR, 21(1), 103–126.
- Ruiz, R.; Stützle, T. (2007). *A simple and effective iterated greedy algorithm for the PFSP*. EJOR, 177(3), 2033–2049.
- Taillard, E. (1990). *Some efficient heuristic methods for the flow shop sequencing problem*. EJOR, 47(1), 65–74.
- Taillard, E. (1993). *Benchmarks for basic scheduling problems*. EJOR, 64(2), 278–285.
- Brunner, O. (2026). *Taillard and VFR benchmarks best known solutions*, v9. Zenodo 18514248.
