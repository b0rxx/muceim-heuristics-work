# Resumen de artículo ILS y lógica de `stochasticTwoOpt()` — Actividad 12 (`05/ils-tsp`)

## 1. Artículo revisado

**Lourenço, H. R., Martin, O. C., & Stützle, T. (2010).** *Iterated Local Search: Framework and Applications.* En M. Gendreau & J.-Y. Potvin (Eds.), *Handbook of Metaheuristics* (pp. 363–397). Springer.

- **Puntuación asignada:** **9,5 / 10**

### Resumen

Capítulo de referencia que formaliza la metaheurística **Iterated Local Search (ILS)** como una caminata sesgada sobre el subespacio de **óptimos locales** en lugar del espacio completo de soluciones. Define sus cuatro componentes modulares: (1) generación de solución inicial, (2) búsqueda local (`LocalSearch`), (3) mecanismo de perturbación (`Perturbation`, p. ej. *double-bridge* 4-opt en el TSP para escapar de la cuenca de atracción del 2-opt sin reiniciar desde cero), y (4) criterio de aceptación (`AcceptanceCriterion`, balanceando intensificación con *Better* y diversificación con criterios tipo *Simulated Annealing* o reinicios). Ilustra el diseño en TSP, scheduling y asignación cuadrática, destacando la importancia de calibrar la fuerza de la perturbación para no perder estructura valiosa ni quedar ciclando en el mismo óptimo local.

---

## 2. Lógica "oculta" de `stochasticTwoOpt()`

En el TSP simétrico, una solución se representa como una permutación cíclica $\pi = (v_0, v_1, \dots, v_{n-1})$ con aristas $(v_i, v_{(i+1)\bmod n})$. Un movimiento **2-opt** consiste en cortar **dos aristas no adyacentes** y reconectar los dos fragmentos resultantes invirtiendo uno de ellos.

En la implementación vista en clase (y en `shared/tsp/local_search.py:stochastic_two_opt_step`):

1. **Elección del primer corte `c1`:** se selecciona un índice aleatorio $c_1 \in \{0, \dots, n-1\}$.
2. **Conjunto de exclusión circular (la lógica "oculta"):**
   ```python
   excluded = {c1, (c1 - 1) % n, (c1 + 1) % n}
   ```
   Se vuelve a muestrear `c2` mientras `c2 in excluded`. ¿Por qué son exactamente esos **tres** índices?
   - `c2 == c1`: produciría un segmento vacío (movimiento identidad, coste sin cambio).
   - `c2 == (c1 + 1) % n` o `c2 == (c1 - 1) % n`: correspondería a cortar dos aristas **adyacentes** que comparten un vértice, o invertir un único nodo (lo cual no altera el ciclo) o invertir los $n-1$ nodos complementarios (que en un TSP simétrico representa exactamente el mismo tour recorrido en sentido inverso).
   - El uso del operador módulo `% n` es fundamental para gestionar el **cierre cíclico** (*wrap-around*) entre el índice `0` y `n - 1`: si `c1 = 0`, el índice `n - 1` es adyacente a `0` en el ciclo y también debe excluirse; si no se usara `% n`, elegir `(0, n-1)` generaría una inversión global redundante sin cambiar ninguna arista.
3. **Normalización e inversión:** si `c2 < c1` se intercambian, y se invierte el subsegmento `tour[c1:c2]`. Esto equivale exactamente a eliminar las dos aristas $(v_{c_1-1}, v_{c_1})$ y $(v_{c_2-1}, v_{c_2})$ y sustituirlas por $(v_{c_1-1}, v_{c_2-1})$ y $(v_{c_1}, v_{c_2})$, garantizando que siempre se obtiene un tour hamiltoniano válido y distinto del original (para $n \ge 4$).
4. **Limitación práctica comprobada:** como muestran nuestros experimentos en `results/ils_tsplib.csv`, `stochasticTwoOpt(max_no_improv=50)` muestrea al azar un vecindario de tamaño $O(n^2)$ y se detiene prematuramente en instancias con $n \ge 50$ (`berlin52`: 12,94% gap; `kroA100`: 66,48% gap), mientras que sustituirlo por **2-opt determinista completo con evaluación delta $O(1)$** dentro del mismo marco ILS alcanza **0,00% de gap exacto** en `bayg29` (1610), `berlin52` (7542) y `kroA100` (21282).
