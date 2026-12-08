# Análisis comentado — Actividad 6 (`03a/bra-analysis`)

## Artículo seleccionado

**Grasas, A., Juan, A. A., Faulin, J., De Armas, J., & Ramalhinho, H. (2017).** *Biased randomization of heuristics using skewed probability distributions: A survey and some applications.* Computers & Industrial Engineering, 110, 216–228.

## Resumen y análisis comentado

1. **Idea central:** Muchas heurísticas constructivas clásicas (Clarke & Wright Savings para VRP, NEH para PFSP, Nearest Neighbor para TSP) ordenan una lista de candidatos según un criterio voraz y seleccionan siempre el primer elemento. Esto las hace extremadamente rápidas pero deterministas y atrapadas en una única solución de calidad limitada.
2. **Aporte metodológico (Biased Randomization):** En lugar de introducir aleatoriedad uniforme (que destruye la lógica de la heurística) o restringir a una lista rígida RCL (GRASP clásico), los autores proponen seleccionar el siguiente candidato mediante una **distribución de probabilidad asimétrica decreciente** — típicamente una **distribución geométrica** parametrizada por $\beta \in (0, 1)$ o una distribución triangular. Así, los mejores candidatos conservan la mayor probabilidad de ser elegidos, pero toda la lista mantiene probabilidad positiva.
3. **Propiedades clave:**
   - **Sencillez e independencia del problema:** basta sustituir la selección determinista `list[0]` por un muestreo sesgado $O(1)$ (`GeometricSampler`), sin diseñar operadores específicos complejos.
   - **Trivialmente paralelizable:** múltiples ejecuciones independientes con distintas semillas generan un abanico de buenas soluciones en milisegundos (*wall-clock time* casi idéntico al de la heurística determinista).
   - **Puente entre heurística y metaheurística:** en calidad y tiempo se sitúa en el punto óptimo intermedio $\text{BKS} < \text{MH} < \text{BRA} < \text{Heur}$ con tiempos cercanos a la heurística base, y además sirve como motor constructivo dentro de marcos GRASP, ILS o VNS (y simheurísticas).
4. **Valoración crítica:** Su principal fortaleza es la excelente relación calidad/tiempo y su mínimo número de parámetros (un único $\beta$). Como limitación, por sí sola (sin búsqueda local ni memoria) no iguala los resultados de metaheurísticas especializadas en instancias grandes, por lo que su mayor potencial emerge al hibridarla (p. ej., SR-GCWS-CS en `03c` o BR-ILS en `06`).

## Evidencia experimental en nuestro código (`03a/bra-analysis/main.py`)

En `results/br_enhancement_summary.csv` se comprueba exactamente el fenómeno descrito en el artículo sobre 4 instancias CVRP (`A-n32-k5`, `A-n60-k9`, `A-n80-k10`, `E-n51-k5`):
- **BR-CWS ($\beta \in [0.15, 0.50]$)** mejora consistentemente a CWS determinista entre **+2,77% y +5,02%** en solo 250 iteraciones.
- **Selección uniforme** destruye la lógica de ahorros y empeora las soluciones entre **-96% y -155%** respecto a CWS determinista (ver `figures/br_distribution_A-n32-k5.png` y `figures/br_distribution_A-n80-k10.png`).
