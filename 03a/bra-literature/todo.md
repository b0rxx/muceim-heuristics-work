# Spec & TODO — `03a/bra-literature` (Actividad 8)

- **Responsable:** Erik Chao (B) (`B3 — Bibliografía / Learnheuristics / DEH / Agile`)
- **Tema / Diapositiva:** `03a Biased-Randomized Algorithms` — Diapositiva 63
- **Slides de referencia:** [03a Biased-Randomized Algorithms.md](../../slides-md/03a%20Biased-Randomized%20Algorithms.md)
- **Carga estimada:** `2 pts`
- **Entregables:** Búsqueda de artículos con «biased randomization/randomisation» y tabla por área de aplicación + resumen y presentación de una diapositiva de dos artículos de las diapositivas.

---

## 1. Objetivo (Spec)

Buscar los artículos que usan el término, clasificarlos por área de aplicación y resumir, con una diapositiva cada uno, González-Martín et al. (2012, SHARP/RandSHARP para el CARP) y Juan et al. (2011, SR-GCWS-CS para el CVRP), ambos citados en las diapositivas 35–57 del deck 03a y disponibles en `Selected Papers/`.

---

## 2. Entorno y stack técnico

- **Fuente:** Scopus y Google Scholar no tienen API abierta → **OpenAlex** (API pública), consultada el 27-dic-2026; el JSON bruto (comprimido) queda en `results/openalex_raw.json.gz` para que el análisis sea reproducible sin volver a consultar (`--refresh` para repetir la consulta).
- **Diapositivas:** LaTeX `article` en página 16:9 (MiKTeX no tenía `beamer` y su repositorio no respondía).

### Estructura

```text
03a/bra-literature/
├── todo.md
├── main.py                 # Consulta OpenAlex (paginación con pausas), filtro exacto por regex, clasificación por áreas
├── results/                # openalex_raw.json.gz, papers.csv (119), areas.csv, years.csv, console_run.txt
├── figures/                # papers_per_year.png, slide_gonzalez2012.png, slide_juan2011.png
└── report/                 # paper.tex + paper.pdf (3 páginas), slide_gonzalez2012.tex/.pdf, slide_juan2011.tex/.pdf
```

---

## 3. Diseño técnico

- Consulta amplia (variantes del término AND contexto heurístico) → 1174 registros; filtro local `biased[\s-]*randomi[sz](ation|ed|ing)` en título + resumen → **119 artículos**.
- Áreas por reglas de palabras clave (orden fijo, coincidencia al inicio de palabra); categorías separadas para usos con otro significado (BRIO en geometría computacional, inferencia causal).
- Limitaciones declaradas en el paper: OpenAlex no tiene resumen de todos los registros; 2026 incompleto; clasificación automática con algún error residual.

---

## 4. Checklist de implementación (TODO)

- [x] Búsqueda reproducible y tabla por áreas (rutas de vehículos 50/119, scheduling 12, localización 8, TOP/drones 8, ...).
- [x] Serie temporal por área (`papers_per_year.png`).
- [x] Resumen comentado + diapositiva de González-Martín et al. (2012).
- [x] Resumen comentado + diapositiva de Juan et al. (2011).
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).

---

## 5. Referencias

- Grasas, A. et al. (2017). *Biased randomization of heuristics using skewed probability distributions*. CAIE, 110, 216–228.
- González-Martín, S. et al. (2012). *Development and assessment of the SHARP and RandSHARP algorithms for the arc routing problem*. AI Communications, 25, 173–189.
- Juan, A.A. et al. (2011). *On the use of Monte Carlo simulation, cache and splitting techniques to improve the Clarke and Wright savings heuristics*. JORS, 62(6), 1085–1097.
