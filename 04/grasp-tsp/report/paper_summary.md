# Resumen de artículo GRASP — Actividad 10 (`04/grasp-tsp`)

## Artículo revisado

**Ferone, D., Gruler, A., Festa, P., & Juan, A. A. (2019).** *Enhancing and extending the classical GRASP framework with biased randomisation and simulation.* Journal of the Operational Research Society, 70(8), 1362–1375.

- **Puntuación asignada:** **9 / 10**

## Resumen

El artículo revisa el marco clásico de **GRASP** (*Greedy Randomized Adaptive Search Procedures*), compuesto por una fase constructiva aleatorizada mediante lista restringida de candidatos (RCL) y una fase de búsqueda local, y propone dos extensiones naturales para problemas combinatorios realistas:

1. **Sustitución de la RCL uniforme por Biased Randomization (BR-GRASP):** En lugar de seleccionar uniformemente dentro de un subconjunto truncado por $\alpha$, BR-GRASP asigna probabilidades geométricas decrecientes a toda la lista ordenada de candidatos. Esto evita descartar prematuramente movimientos buenos situados justo fuera del umbral y elimina la necesidad de truncar artificialmente el vecindario.
2. **Extensión a entornos estocásticos (Sim-GRASP):** Integrando simulación de Monte Carlo dentro del bucle de búsqueda local y evaluación, el marco se generaliza a problemas con costes o demandas inciertas.

Los autores validan BR-GRASP en problemas clásicos de rutas y localización demostrando mejoras consistentes en calidad de solución y estabilidad respecto a GRASP estándar con el mismo presupuesto computacional.

## Justificación de la nota (9/10)

Artículo muy claro, bien estructurado y directamente aplicable a la implementación de clase (en nuestros propios experimentos en `results/grasp_tsplib.csv`, **BR-GRASP con 2-opt** alcanza el **óptimo exacto 0,00% de gap** en `bayg29` = 1610 y `berlin52` = 7542, superando a GRASP clásico con `stochasticTwoOpt` y a GRASP-RCL). Solo resta 1 punto porque la evaluación empírica de la parte de simulación podría ampliar el análisis de sensibilidad sobre el número de réplicas de Monte Carlo.
