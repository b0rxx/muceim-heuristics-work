# Spec & TODO — `11/agile-optimization` (Actividad 22b / Act. 29)

- **Responsable:** Erik Chao (B) (`B3 — Bibliografía / Learnheuristics / DEH / Agile`)
- **Tema / Diapositiva:** `11 Agile Optimization` (Drive 2026–27) — Diapositiva 16
- **Slides de referencia:** [11 Agile Optimization.md](../../slides-md/11%20Agile%20Optimization.md)
- **Entregables:** Resumen y nota (0–10) de un artículo de Agile Optimization + código Python que reproduce sus experimentos + artículo de 3 páginas.

---

## 1. Objetivo (Spec)

- Artículo: Neroni, Panadero, Ghorbani, Ammouriova & Juan (2025), *An agile optimization algorithm for the multi-source TOP* (EJIE, `Selected Papers/`) → **7/10**.
- Reproducción de su Tabla 1 (28 instancias formadas uniendo dos instancias Chao): Heur, RTMeta, IntMeta, SepHeur y SepMeta.

---

## 2. Entorno y stack técnico

- `.venv` de la raíz; instancias Chao vía `ChaoTOPFetcher` en `data/top/` (idénticas a la copia del curso).
- Reutiliza el *Parallel Juan Savings* de Borja Albert Gramaje (A) (`shared/algorithms/top/pjs.py`) sin modificarlo.

### Estructura

```text
11/agile-optimization/
├── todo.md
├── main.py          # 28 instancias (8 procesos, ~1 min)
├── results/         # runs.csv, table1_reproduction.csv, relative_gains.csv, console_run.txt
├── figures/         # methods.png, relative_gain.png
└── report/          # paper.tex + paper.pdf (3 páginas)
shared/algorithms/mstop/  # models.py (MSTOPInstance, subproblemas TOP, validación), agile.py (fusión de instancias, round robin, Heur/RTMeta/IntMeta, Sep*)
```

---

## 3. Diseño técnico y hallazgo

- Distancia marginal interpretada como `t_si / min_{s'≠s} t_s'i`; round robin con tantos clientes por turno como vehículos; savings α = 0,7; RTMeta 5 s con geométrica(0,3); IntMeta = 5 mejores asignaciones × 50 *savings* sesgados.
- **Hallazgo:** la referencia «por separado» del artículo usa el `T_max` relajado de la instancia fusionada; con él, nuestro SepHeur coincide exactamente con el publicado en 13/28 instancias (con los `T_max` originales, p. ej. 20 vs 440 en g45_4_c).

---

## 4. Checklist de implementación (TODO)

- [x] Resumen puntuado.
- [x] Reproducción: Heur / RTMeta / IntMeta = 897,0 / 1003,5 / 1051,8 (artículo 990,6 / 1043,9 / 1090,3); IntMeta ≥ RTMeta ≥ Heur en las 28; conjunto vs separado +19,5 % (artículo +19,9 %).
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).
- [ ] Segundo grupo de 28 instancias (tres instancias unidas).

---

## 5. Referencias

- Neroni, M. et al. (2025). *An agile optimization algorithm for the multi-source team orienteering problem*. EJIE.
- Chao, I.M.; Golden, B.L.; Wasil, E.A. (1996). *The team orienteering problem*. EJOR, 88(3), 464–474.
