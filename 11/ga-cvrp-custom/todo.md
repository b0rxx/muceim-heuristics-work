# Spec & TODO — `11/ga-cvrp-custom` (Actividad 28)

- **Responsable:** Borja Albert Gramaje (A) (`A3 — GA Rutas`)
- **Tema / Diapositiva:** `11 Genetic Algorithms II` (en Drive: `13 Genetic Algorithms II`) — Diapositiva 51
- **Slides de referencia:** [13 Genetic Algorithms II.md](../../slides-md/13%20Genetic%20Algorithms%20II.md)
- **Carga estimada:** `2,5 pts`
- **Entregables:** Reproducción del GA sin DEAP para CVRP (`solve-vrp-25.py`) con capturas y explicaciones + análisis de *fine tuning* + incorporación y prueba de tasa de cruce (*crossover rate*) + prueba de nuevos operadores de cruce distintos al de dos puntos.

---

## 1. Objetivo (Spec)

1. Reproducir el algoritmo genético **sin DEAP** para el **CVRP** (`solve-vrp-25.py`, Parte VI, diapositivas 43–50 de `13 Genetic Algorithms II.md`), incluyendo su representación delimitada por ceros (depósito), reparación de infactibilidades (clientes repetidos/faltantes) y eliminación de rutas vacías (ceros consecutivos), añadiendo visualización de las rutas obtenidas.
2. Realizar un análisis de *fine tuning* probando distintos valores de parámetros y explicando el proceso de ajuste.
3. Añadir una **tasa de cruce (`crossover_rate`)** para decidir probabilísticamente si los padres seleccionados se cruzan o pasan sin cruzar.
4. Implementar y comparar **nuevos operadores de cruce** frente al cruce clásico de dos puntos (p. ej. **OX — Order Crossover**, **PMX — Partially Mapped Crossover**, o **BCRC / Route-based Crossover**).

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib` (sin DEAP, 100% Python + NumPy).
- **Reutilización:** parser e instancias CVRP + visualización de rutas de `02b/cws-vrp`.

### Estructura propuesta

```text
11/ga-cvrp-custom/
├── todo.md
├── main.py              # Reproducción + fine tuning + experimento crossover_rate y operadores de cruce
├── src/
│   ├── cvrp_ga.py       # GA puro para CVRP (representación con 0s, reparación, limpieza, penalización)
│   ├── crossovers.py    # Operadores: Two-Point + repair, Order Crossover (OX), PMX, Route-Exchange
│   └── plotting.py      # Visualización de rutas CVRP + comparativa de operadores y convergencia
├── results/             # CSV de fine tuning, crossover_rate y comparativa de operadores
├── figures/             # Rutas CVRP + curvas de convergencia por operador de cruce
└── report/              # Informe corto con capturas, explicación y análisis completo
```

---

## 3. Diseño técnico

- **Representación:** lista de enteros con `0` delimitando cada ruta (p. ej. `[0, 3, 5, 0, 2, 1, 4, 0]`).
- **Reparación y limpieza:**
  - Eliminar clientes duplicados y reinsertar clientes omitidos en posiciones válidas/óptimas.
  - Eliminar ceros consecutivos (rutas vacías) y garantizar `0` al inicio y final.
  - Evaluar coste total + penalización por exceso de capacidad $Q$ (o dividir ruta automáticamente al superar $Q$).
- **Operadores de cruce a comparar:**
  1. Cruce clásico de dos puntos + reparación (línea base de clase).
  2. Order Crossover (OX) adaptado a cromosoma de clientes + *split* por capacidad.
  3. Partially Mapped Crossover (PMX) o cruce basado en rutas (*Route-Based Crossover* / BCRC).
- **Tasa de cruce:** probar `crossover_rate` $\in \{0.6, 0.7, 0.8, 0.9, 1.0\}$.

---

## 4. Checklist de implementación (TODO)

### Reproducción
- [x] Implementar `src/cvrp_ga.py` reproduciendo `solve-vrp-25.py` (representación con `0`, reparación de infactibilidades, eliminación de rutas vacías y mutación).
- [x] Añadir visualización gráfica de las rutas CVRP obtenidas (`src/plotting.py`) y guardar capturas de la reproducción base.

### Fine tuning y extensiones obligatorias
- [x] Realizar análisis de *fine tuning* (población, generaciones, mutación, presión selectiva, penalización) y registrar en `results/tuning.csv`.
- [x] Implementar el parámetro `crossover_rate` y evaluar su impacto en calidad y convergencia.
- [x] Implementar al menos 2 nuevos operadores de cruce en `src/crossovers.py` (p. ej. OX y Route-Based / PMX) y compararlos estadísticamente (múltiples semillas) frente al cruce de dos puntos.

### Entregable
- [x] Redactar informe corto con capturas, explicación del algoritmo, proceso de *fine tuning* y comparativa de tasas y operadores de cruce.
