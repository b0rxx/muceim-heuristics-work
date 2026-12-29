# Spec & TODO — `11/ga-tsp` (Actividad 26)

- **Responsable:** Borja Albert Gramaje (A) (`A3 — GA Rutas`)
- **Tema / Diapositiva:** `11 Genetic Algorithms II` (en Drive: `13 Genetic Algorithms II`) — Diapositiva 27
- **Slides de referencia:** [13 Genetic Algorithms II.md](../../slides-md/13%20Genetic%20Algorithms%20II.md)
- **Carga estimada:** `2,5 pts`
- **Entregables:** Reproducción del GA para TSP (DEAP + elitismo) con capturas y explicaciones + análisis de *fine tuning* + experimento multi-semilla (figura tiempo vs. nº de ejecuciones vs. resultados) en informe corto / artículo.

---

## 1. Objetivo (Spec)

1. Reproducir el algoritmo genético para el **TSP** con **DEAP** (permutaciones, cruce ordenado `cxOrdered`, mutación `mutShuffleIndexes`, selección por torneo y variante con elitismo `eaSimpleWithElitism`) mostrado en las diapositivas 1–26 de `13 Genetic Algorithms II.md`.
2. Realizar un análisis de *fine tuning* de hiperparámetros (`POPULATION_SIZE`, `P_CROSSOVER`, `P_MUTATION`, `HALL_OF_FAME_SIZE`, `TOURNAMENT_SIZE`, `MAX_GENERATIONS`) demostrando cómo supera a la configuración base.
3. Ejecutar múltiples corridas independientes con distintas semillas (simulando ejecución en paralelo) y producir una figura de **tiempo vs. número de ejecuciones vs. calidad de resultados**.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías:** `numpy`, `matplotlib` (ya en `.venv`) + **`deap`** (instalar una sola vez en el `.venv` compartido con `uv pip install deap` al iniciar el bloque `A3`).
- **Reutilización:** instancias TSPLIB95 (`bayg29` / `berlin52`) y evaluador de `01b/greedy-tsp`.

### Estructura propuesta

```text
11/ga-tsp/
├── todo.md
├── main.py              # Reproducción base + elitismo + fine tuning + experimento multi-semilla
├── src/
│   ├── elitism.py       # eaSimpleWithElitism() (reutilizable en 11/ga-vrp-deap)
│   └── tsp_ga.py        # Setup DEAP (creator, toolbox, estadísticas, hall of fame)
├── results/             # CSV de fine tuning y ejecuciones multi-semilla
├── figures/             # Convergencia (min/avg vs gen), tour óptimo y tiempo vs runs vs resultado
└── report/              # Informe con capturas, tablas de fine tuning y análisis
```

---

## 3. Diseño técnico

- **Representación:** permutación de índices `[0, ..., n-1]`.
- **Operadores DEAP:** `tools.cxOrdered`, `tools.mutShuffleIndexes(indpb=...)`, `tools.selTournament(tournsize=...)`, `tools.HallOfFame(HALL_OF_FAME_SIZE)`.
- **Elitismo:** implementar `src/elitism.py` (`eaSimpleWithElitism`) preservando los `len(halloffame)` mejores individuos cada generación para compartirlo con `11/ga-vrp-deap`.
- **Experimento multi-semilla:** ejecutar $R \in \{1, 2, 5, 10, 20, 30\}$ semillas independientes (con `concurrent.futures.ProcessPoolExecutor` o medición de tiempo secuencial vs. *wall-clock* paralelo) y graficar cómo evoluciona el mejor coste y el tiempo total.

---

## 4. Checklist de implementación (TODO)

### Entorno y reproducción
- [x] Instalar `deap` en el `.venv` compartido de la raíz y añadirlo a un `requirements.txt` raíz del repo.
- [x] Implementar `src/elitism.py` (`eaSimpleWithElitism`) y `src/tsp_ga.py`.
- [x] Reproducir la ejecución base (sin elitismo) y con elitismo de las diapositivas, guardando gráficas/capturas de convergencia y tour.

### Fine tuning y experimento multi-semilla
- [x] Diseñar cuadrícula de *fine tuning* (tamaño de población, `cxpb`, `mutpb`, `indpb`, `tournsize`, elitismo) y registrar resultados en `results/tuning.csv`.
- [x] Comparar versión base vs. versión ajustada (calidad media, mejor coste, estabilidad y generaciones hasta convergencia).
- [x] Ejecutar experimento con múltiples semillas y generar la figura **tiempo vs. nº de ejecuciones vs. resultados** en `figures/`.

### Entregable
- [x] Redactar informe con explicaciones paso a paso del código, capturas, tablas de *fine tuning*, figura multi-semilla y conclusiones.
