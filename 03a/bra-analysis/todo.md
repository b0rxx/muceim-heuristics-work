# Spec & TODO — `03a/bra-analysis` (Actividad 6)

- **Responsable:** Borja Albert Gramaje (A) (`A2 — VRP / TOP / BRA`)
- **Tema / Diapositiva:** `03a Biased-Randomized Algorithms` — Diapositiva 20
- **Slides de referencia:** [03a Biased-Randomized Algorithms.md](../../slides-md/03a%20Biased-Randomized%20Algorithms.md)
- **Carga estimada:** `2 pts`
- **Entregables:** Análisis comentado de al menos un artículo de BRA (y/o presentación) + código Python demostrando cómo la aleatorización sesgada (BR) mejora una heurística constructiva.

---

## 1. Objetivo (Spec)

1. Seleccionar al menos uno de los artículos sobre *Biased-Randomized Algorithms* citados en las diapositivas 1–19 de `03a` (p. ej. Grasas et al. 2017 o Ferone et al. 2019) y preparar un análisis comentado estructurado.
2. Desarrollar un script Python claro y reproducible que ilustre cómo transformar una heurística constructiva determinista (p. ej. **CWS para CVRP** reutilizada de `02b/cws-vrp`) en un **BRA multi-start** mediante una distribución geométrica sesgada con parámetro $\beta \in (0, 1)$, mostrando la mejora sobre la versión determinista.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib`.
- **Reutilización:** importa las estructuras de `02b/cws-vrp` (CVRP + CWS) para aplicar BR sobre la lista de ahorros.

### Estructura propuesta

```text
03a/bra-analysis/
├── todo.md
├── main.py              # Comparativa Determinista vs. BRA multi-start (varios valores de beta)
├── src/
│   └── br_cws.py        # CWS con selección sesgada por distribución geométrica
├── results/             # CSV con coste determinista, mejor BRA, media, desviación y mejora %
├── figures/             # Boxplots / histograma de soluciones BRA vs. línea base determinista
└── report/              # Análisis comentado del artículo + explicación del experimento BR
```

---

## 3. Diseño técnico

- **Selección sesgada (geométrica):** dado un parámetro $\beta \in (0, 1)$ y una lista ordenada de candidatos de longitud $k$, seleccionar el índice mediante fórmula cerrada $idx = \lfloor \frac{\ln(U)}{\ln(1 - \beta)} \rfloor \bmod k$ con $U \sim \mathcal{U}(0,1)$ (evitando recomputar pesos en $O(k)$ en cada paso).
- **Experimento demostrativo:** comparar $\beta = 1.0$ (determinista), $\beta \in \{0.1, 0.2, 0.3, 0.5\}$ (sesgado) y selección uniforme (aleatorio puro) en $N = 500$ iteraciones sobre instancias CVRP.

---

## 4. Checklist de implementación (TODO)

### Análisis del artículo
- [x] Elegir un artículo de las diapositivas de `03a` (recomendado: Grasas et al. 2017 o Ferone et al. 2019).
- [x] Redactar análisis comentado: problema abordado, heurística base, esquema BR empleado, resultados principales, fortalezas y limitaciones.

### Código ilustrativo de BR
- [x] Implementar `src/br_cws.py` reutilizando la base CWS de `02b/cws-vrp` con selección geométrica parametrizada por $\beta$.
- [x] Ejecutar comparativa determinista vs. BR vs. aleatorio puro en `main.py` con semilla reproducible.
- [x] Guardar métricas en `results/` y generar gráfico de distribución de costes y curva de convergencia en `figures/`.

### Entregable
- [x] Redactar sección del informe con el análisis comentado del artículo y los resultados del código ilustrativo.

---

## 5. Referencias

- Grasas, A., Juan, A. A., Faulin, J., De Armas, J., & Ramalhinho, H. (2017). *Biased randomization of heuristics using skewed probability distributions: A survey and some applications*. Computers & Industrial Engineering, 110, 216–228.
- Ferone, D., Gruler, A., Festa, P., & Juan, A. A. (2019). *Enhancing and extending the classical GRASP framework with biased randomisation and simulation*. JORS, 70(8), 1362–1375.
