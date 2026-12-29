# Spec & TODO — `11/ga-vrp-deap` (Actividad 27)

- **Responsable:** Borja Albert Gramaje (A) (`A3 — GA Rutas`)
- **Tema / Diapositiva:** `11 Genetic Algorithms II` (en Drive: `13 Genetic Algorithms II`) — Diapositiva 42
- **Slides de referencia:** [13 Genetic Algorithms II.md](../../slides-md/13%20Genetic%20Algorithms%20II.md)
- **Carga estimada:** `2 pts`
- **Entregables:** Reproducción del GA con DEAP para VRP multi-vehículo sin capacidad (`vrp.py`) con capturas y explicaciones + análisis de *fine tuning* (+ opcional: extensión a CVRP con demandas y capacidad usando instancias de `neo.lcc.uma.es`).

---

## 1. Objetivo (Spec)

1. Reproducir el código **`vrp.py` / `solve-vrp.py`** de la Parte V (diapositivas 28–41 de `13 Genetic Algorithms II.md`): resolver un **m-TSP / VRP sin capacidad** con varios vehículos mediante DEAP usando una representación de permutación extendida con índices separadores de ruta, optimizando la distancia máxima/total con `eaSimpleWithElitism`.
2. Realizar un análisis de *fine tuning* de parámetros demostrando la mejora sobre la configuración base.
3. *(Opcional)* Extender el código para minimizar la distancia total respetando demandas de clientes y capacidad máxima por vehículo (CVRP) sobre instancias reales de `neo.lcc.uma.es`.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías:** `numpy`, `matplotlib`, `deap` (instalado en `.venv` para `A3`).
- **Reutilización:** `src/elitism.py` de `11/ga-tsp` e instancias TSPLIB95 (`bayg29`) de `01b/greedy-tsp`.

### Estructura propuesta

```text
11/ga-vrp-deap/
├── todo.md
├── main.py              # Reproducción base + fine tuning (+ opcional CVRP)
├── src/
│   └── vrp_deap.py      # Clase VRP (getRoutes, getTotalDistance, getMaxDistance, plotData) + DEAP
├── results/             # CSV con resultados base vs. fine-tuned
├── figures/             # Gráficos de rutas por vehículo y curvas de convergencia (min/avg)
└── report/              # Informe corto con capturas, explicaciones y análisis de ajuste fino
```

---

## 3. Diseño técnico

- **Codificación:** permutación de longitud $n + (m - 1)$ donde los valores $\ge n$ actúan como separadores que parten el cromosoma en $m$ rutas, añadiendo el depósito fijo (p. ej. nodo 12 en `bayg29`) al principio y al final de cada subruta.
- **Función objetivo:** seguir el modelo de las diapositivas (minimizar distancia máxima de ruta / combinación con distancia total) y reportar ambas métricas (`total_distance`, `max_distance`).
- **Elitismo:** reutilizar `eaSimpleWithElitism` de `11/ga-tsp/src/elitism.py`.

---

## 4. Checklist de implementación (TODO)

### Reproducción
- [x] Implementar `src/vrp_deap.py` reproduciendo la lógica de `vrp.py` / `solve-vrp.py` (`getRoutes`, `getTotalDistance`, `getMaxDistance`, `plotData`).
- [x] Ejecutar con la configuración base de las diapositivas y guardar capturas/gráficas de la solución (rutas coloreadas) y convergencia.

### Fine tuning
- [x] Realizar análisis de *fine tuning* (`POPULATION_SIZE`, `P_CROSSOVER`, `P_MUTATION`, `HALL_OF_FAME_SIZE`, `MAX_GENERATIONS`, `tournsize`).
- [x] Guardar tabla comparativa base vs. ajustado en `results/tuning.csv` y gráficas en `figures/`.

### Opcional y entregable
- [x] *(Opcional)* Implementar extensión a CVRP con demandas y capacidad máxima usando instancias de https://neo.lcc.uma.es/vrp/vrp-instances/capacitated-vrp-instances/ (reutilizando parser de `02b/cws-vrp`).
- [x] Redactar informe corto con capturas, explicación del código y resultados del *fine tuning*.
