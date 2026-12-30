# AGENTS.md — Guía de Arquitectura y Convenciones del Repositorio

Este archivo define las reglas obligatorias de organización, Clean Code / SOLID, entorno, testing, papers y flujo Git para cualquier persona o agente de IA que trabaje en este repositorio (**Borja Albert Gramaje (A)** y **Erik Chao (B)**, asignatura *Metaheuristic Optimization — MUCEIM · UPV*).

> **Antes de tocar código**, lee [`exercises.md`](exercises.md) para ver el reparto exacto de las 29 actividades (Drive 2026–27) y comprobar qué tareas están `DONE` y cuáles `PENDING`.

---

## 1. Reparto de propiedad (evitar colisiones)

- **Borja Albert Gramaje (A, `@b0rxx`) — Bloques `A1`, `A2`, `A3` (completados):**
  - Carpetas: `01b/greedy-tsp`, `02b/cws-vrp`, `03a/bra-analysis`, `03a/bra-tsp`, `03c/bra-selected-app`, `04/grasp-tsp`, `04/pjs-top`, `05/ils-tsp`, `05/ts-tsp`, `06/grasp-ils-bra`, `11/ga-tsp`, `11/ga-vrp-deap`, `11/ga-cvrp-custom`, `11/ga-top-deap`, `presentations/ao-uflp-iov` (autoría exclusiva).
  - `presentations/learnh-vrp-dyn` es de los dos: Borja Albert Gramaje y Erik Chao.
  - **Regla:** no modificar ni romper los ejercicios de Borja Albert Gramaje (A) ni sus contratos existentes en `shared/`.
- **Erik Chao (B) — Bloques `B1`, `B2`, `B3` (completados, salvo el feedback personal de la Act. 25):**
  - `B1`: `01a` (Portfolio QP), `02a` (Random Search & Greedy Knapsack), `12` (GA I: One-Max, Knapsack, Portfolio).
  - `B2`: `05` Act. 14 (PFSP / NEH), `07` (Simulation Modeling 101: MCS, Input Modeling, Excel, DES), `08` (Simheuristics).
  - `B3`: `01d` (X-Heuristics), `03a` Act. 8 (Revisión bibliográfica BRA), `09` (Learnheuristics), `10` (DEH), `11` (Agile Optimization).

---

## 2. Dónde debe ir cada archivo (estructura obligatoria)

```text
work-papers/
├── AGENTS.md                     # Esta guía (leer siempre al iniciar sesión)
├── README.md                     # Portada + checklist visual DONE / PENDING
├── exercises.md                  # Checklist detallado sub-tarea a sub-tarea (29 actividades)
├── requirements.txt              # Dependencias ÚNICAS del .venv raíz
├── pyproject.toml                # Configuración de pytest y ruff
├── shared/
│   ├── core/                     # Contratos SOLID, BiasedSampler, SolveResult, IO/CSV, plotting base
│   ├── data/                     # Fetchers SOLID (TSPLIB, CVRPLIB, Chao TOP, OR-Library, Pisinger, Taillard) + CLI fetch.py
│   ├── algorithms/               # Una carpeta por problema/técnica (modelos, parser, plotting y algoritmos juntos)
│   │   ├── tsp/                  #   models.py, parser.py, plotting.py, local_search.py
│   │   ├── vrp/                  #   models.py, parser.py, plotting.py, savings.py
│   │   ├── top/                  #   models.py, parser.py, plotting.py, pjs.py, local_search.py
│   │   ├── ga/                   #   elitism.py (utilidades DEAP / GA)
│   │   └── <nuevo_dominio>/      #   [Erik Chao (B)] p. ej. knapsack/, portfolio/, pfsp/, simulation/
│   └── paper/
│       └── icso_paper.sty        # Plantilla LaTeX única estilo MDPI Algorithms (3 páginas)
├── data/                         # [GIT-IGNORED] Datasets descargados con: .venv/bin/python -m shared.data.fetch --all
├── presentations/                # Presentaciones completas realizadas para clase (p. ej. learnh-vrp-dyn/)
├── tests/                        # Tests unitarios pytest + mini-fixtures offline en tests/fixtures/ (~36 KB)
└── <codigo>/<nombre-ejercicio>/  # Una carpeta autocontenida por actividad
    ├── todo.md                   # Spec y checklist de la actividad
    ├── main.py                   # Runner reproducible (fija semilla, guarda CSV y figuras 300 DPI)
    ├── src/                      # Solo lógica específica de esa actividad (si se reutiliza -> shared/algorithms/)
    ├── results/                  # Tablas de resultados (*.csv)
    ├── figures/                  # Gráficas 300 DPI (*.png) generadas con shared.core.plotting
    └── report/
        ├── paper.tex             # Fuente LaTeX importando ../../../shared/paper/icso_paper
        └── paper.pdf             # PDF compilado (exactamente 3 páginas, 0 Overfull \hbox)
```

### Regla de oro para ubicar código
1. **¿Es una utilidad transversal** (interfaces, `BiasedSampler`, `SolveResult`, CSV, estilo de gráficas)? → **`shared/core/`** (reutilizar lo existente antes de crear nada).
2. **¿Es un modelo de datos, parser de instancias, plotting o algoritmo/operador reutilizable de un problema o metaheurística** (p. ej., `tsp/`, `vrp/`, `top/`, `ga/`, o nuevos como `knapsack/`, `portfolio/`, `pfsp/`, `simulation/`)? → **`shared/algorithms/<dominio>/`** (`models.py`, `parser.py`, `plotting.py` y el algoritmo p. ej. `neh.py`, `qp.py`, `greedy.py`, `mcs.py`).
3. **¿Es código específico de una sola actividad** (variante experimental, script de *fine-tuning* o runner)? → **`<codigo>/<ejercicio>/src/`** y **`<codigo>/<ejercicio>/main.py`**.
4. **¿Es una presentación de clase con su replicación asociada?** → **`presentations/<nombre>/`**.
5. **¿Es un dataset externo de benchmarks?** → **Nunca subirlo a Git (`data/` está en `.gitignore`)**; añadir o reutilizar un `DatasetFetcher` en **`shared/data/fetchers.py`** y descargarlo con `.venv/bin/python -m shared.data.fetch --domain <dominio>` (los parsers de `shared/algorithms/` además hacen *auto-fetch* si falta el fichero). Para tests unitarios offline, usar solo ficheros mínimos en `tests/fixtures/`.

---

## 3. Clean Code y SOLID (imperativo)

Todo el código Python del repositorio debe respetar estrictamente:
- **Single Responsibility (SRP):** separar parsing (`parser.py`), modelos/validación (`models.py`), algoritmos (`shared/algorithms/` o `src/`), visualización (`plotting.py`) y orquestación de experimentos (`main.py`).
- **Open/Closed & Dependency Inversion (OCP / DIP):** inyectar estrategias (`BiasedSampler`, `LocalSearchOperator`, solvers QP, operadores de cruce) por constructor en lugar de duplicar clases o usar cadenas de `if/elif`.
- **Inmutabilidad y validación:** instancias y soluciones como `@dataclass(frozen=True)` con método `.validate(instance)` verificado al final de cada solver y en `tests/`.
- **Reproducibilidad:** pasar siempre `rng: np.random.Generator` con semillas explícitas (nunca depender de estado global sin semilla).
- **Reutilización obligatoria de `shared/core/`:**
  - `shared.core.randomization`: `DeterministicSampler`, `GeometricSampler` ($O(1)$), `ExplicitGeometricSampler`, `UniformSampler`.
  - `shared.core.results`: `SolveResult`, `BenchmarkRow`.
  - `shared.core.io`: `save_rows_csv`, `ensure_dir`, `PROJECT_ROOT`.
  - `shared.core.plotting`: `configure_plot_style`, `PALETTE`, `save_figure`.

---

## 4. Entorno Python compartido (`.venv`)

- Existe un **único entorno virtual** `.venv/` en la raíz del repo (Python 3.11+). **Nunca crear `.venv` dentro de subcarpetas.**
- Si una actividad de Erik Chao (B) necesita nuevas dependencias (por ejemplo `osqp`, `highspy`, `cvxpy`, `simpy`, `openpyxl`), añadirlas a [`requirements.txt`](requirements.txt) en la raíz e instalarlas en el mismo `.venv`.
- Al ejecutar `matplotlib` en entornos sin acceso a `$HOME`, usar `MPLCONFIGDIR=/tmp/mpl`.

---

## 5. Normas para los Papers de 3 páginas (LaTeX / PDF)

Cada actividad que requiera artículo o informe formal debe generar `report/paper.tex` y `report/paper.pdf`:
1. **Plantilla común:** empezar siempre con:
   ```latex
   \documentclass[9.5pt]{article}
   \usepackage{../../../shared/paper/icso_paper}
   % Para papers de Erik Chao (B), añadir:
   % \seticsoauthor{Erik Chao}
   ```
   Usar `\icsoheader{<etiqueta actividad>}{<título>}{<abstract>}{<keywords>}` (4 argumentos; sin rutas locales).
2. **Idioma, estructura y estilo:** inglés académico conciso al estilo de los artículos MDPI *Algorithms* del Prof. Angel A. Juan: resumen estructurado, keywords, formulación matemática, pseudocódigo con entorno `icsoalg`, sección dedicada **`Our Implementation`** con fragmentos de código Python reales usando el entorno `icsocode`, tablas `booktabs`, figuras a 300 DPI y referencias con entorno `icsorefs`.
3. **Cero rutas de archivos en los papers:** nunca escribir rutas de carpetas ni nombres de ficheros locales (`01b/...`, `shared/...`, `src/...`, `*.py`, `*.csv`, `*.pdf`) dentro del texto, abstract o cabecera de los papers.
4. **Extensión exacta y maquetación limpia:**
   - **Exactamente 3 páginas** equilibradas (evitar una página 3 casi vacía o desbordar a página 4).
   - **0 warnings de `Overfull \hbox`**.
5. **Etiquetado obligatorio de ejercicios opcionales:** siempre que un paper incluya un apartado opcional de las diapositivas, indicarlo explícitamente en el encabezado de `\icsoheader` y con un título/subtítulo visible como `\section{Optional Activity: ...}` o `\subsection{Optional Activity 1: ...}`.
6. **Compilación y verificación:** compilar con `tectonic <ruta>/report/paper.tex` y verificar visualmente las 3 páginas del PDF resultante antes de hacer commit.

---

## 6. Convenciones de carpetas recomendadas para Erik Chao (B)

Para mantener la misma nomenclatura limpia del repositorio:
- `01a/portfolio-qp/` (Act. 1)
- `01d/x-heuristics-review/` (Act. 3)
- `02a/knapsack-rs-greedy/` (Act. 4)
- `03a/bra-literature/` (Act. 8)
- `05/pfsp-neh/` (Act. 14)
- `07/sim-intro-summary/` (Act. 16), `07/input-modeling/` (Act. 17), `07/mcs-spreadsheet/` (Act. 18), `07/des-simulation/` (Act. 19)
- `08/simheuristics/` (Act. 20)
- `09/learnheuristics/` (Act. 21)
- `10/deh/` (Act. 22a)
- `11/agile-optimization/` (Act. 22b)
- `12/ga-onemax/` (Act. 23), `12/ga-knapsack/` (Act. 24), `12/ga-portfolio/` (Act. 25)

---

## 7. Checklist obligatoria antes de hacer commit y push

1. **Tests:** añadir pruebas unitarias en `tests/` (p. ej. `tests/test_exercises_b.py` o `tests/test_shared.py`) y comprobar:
   ```bash
   .venv/bin/pytest -v
   ```
2. **Linter:** cero errores en todo el código añadido o tocado:
   ```bash
   .venv/bin/ruff check shared tests <tus-carpetas>
   ```
   *(En `pyproject.toml`, `**/main.py` y `**/robustness.py` ya ignoran `E402` para `sys.path.insert`.)*
3. **Papers:** comprobar 0 `Overfull \hbox` y 3 páginas exactas en cada PDF nuevo.
4. **Actualizar estado del progreso:** marcar `- [x]` (`DONE`) en:
   - `<codigo>/<ejercicio>/todo.md`
   - [`exercises.md`](exercises.md)
   - [`README.md`](README.md)
5. **Higiene Git:** nunca commitear `data/`, `slides/`, `slides-md/`, `*.pptx`, `.venv/`, cachés ni temporales LaTeX (ya excluidos en [`.gitignore`](.gitignore)). Trabajar preferiblemente en una rama por bloque o actividad (p. ej. `feat/b-01a-portfolio-qp`) para integrarlo en `main` sin conflictos.
