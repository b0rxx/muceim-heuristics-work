# Spec & TODO — `03a/bra-tsp` (Actividad 7)

- **Responsable:** Borja Albert Gramaje (A) (`A1 — TSP`)
- **Tema / Diapositiva:** `03a Biased-Randomized Algorithms` — Diapositiva 33
- **Slides de referencia:** [03a Biased-Randomized Algorithms.md](../../slides-md/03a%20Biased-Randomized%20Algorithms.md)
- **Carga estimada:** `2 pts`
- **Entregables:** Código Python mejorado de BRA para el TSP + informe corto con análisis de $\alpha$, generación geométrica y convergencia.

---

## 1. Objetivo (Spec)

Mejorar el algoritmo **BRA para el TSP** (versión aleatorizada sesgada de Nearest Neighbor) abordando los cuatro puntos pedidos en la diapositiva 33:
1. Empezar cada ejecución desde una ciudad inicial distinta (aleatoria o rotativa).
2. Estudiar el mejor rango del parámetro $\alpha$ (o $\beta$) de la distribución geométrica.
3. Mejorar la generación geométrica (fórmula analítica en $O(1)$ frente al cálculo explícito de vector de probabilidades en $O(k)$).
4. Analizar la convergencia del mejor coste encontrado frente al número de iteraciones.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib`, opcional `numba` para acelerar miles de iteraciones.
- **Reutilización:** usa el parser TSPLIB95 y `tour_cost` de `01b/greedy-tsp`.

### Estructura propuesta

```text
03a/bra-tsp/
├── todo.md
├── main.py              # Barrido de alpha, benchmark O(1) vs O(k), curvas de convergencia
├── src/
│   └── bra_tsp.py       # BRA-TSP con inicio variable + muestreo geométrico analítico O(1)
├── results/             # CSV de barrido de alpha, benchmark de velocidad y convergencia
├── figures/             # Gráficas: coste vs alpha, convergencia vs iteraciones, speedup geométrico
└── report/              # Informe corto de resultados y conclusiones
```

---

## 3. Diseño técnico

- **Generación geométrica mejorada:** sustituir `probs = [(1-alpha)*(alpha**i) ...]; random.choices(...)` ($O(k)$ por paso) por el método de la transformada inversa $idx = \lfloor \frac{\ln(1 - U)}{\ln(\alpha)} \rfloor \bmod k$ (o $\lfloor \frac{\ln(U)}{\ln(1 - \beta)} \rfloor \bmod k$) en $O(1)$, verificando que produce la misma distribución truncada y midiendo el *speedup*.
- **Ciudad inicial variable:** en cada iteración multi-start elegir `start = rng.integers(0, n)` o recorrer cíclicamente `iter % n`.
- **Barrido de $\alpha$:** evaluar $\alpha \in \{0.05, 0.1, 0.2, \dots, 0.95\}$ con múltiples semillas por valor para obtener media, mediana y mejor coste.

---

## 4. Checklist de implementación (TODO)

### Algoritmo y mejoras
- [x] Implementar `src/bra_tsp.py` reutilizando TSPLIB95 (`berlin52` y otras instancias de `01b/greedy-tsp`).
- [x] Implementar inicio desde ciudad distinta en cada iteración.
- [x] Implementar generación geométrica analítica $O(1)$ y compararla en tiempo con la versión $O(k)$ de las diapositivas.

### Experimentos y visualización
- [x] Ejecutar barrido del parámetro $\alpha$ (múltiples semillas) y generar gráfica de sensibilidad (`figures/alpha_sensitivity.png`).
- [x] Analizar convergencia del mejor coste vs. iteraciones (escala lineal y logarítmica) (`figures/convergence.png`).
- [x] *(Opcional)* Comparar *greedy* vs. BRA en 5–6 instancias TSPLIB95 frente a BKS y extraer conclusiones.
- [x] *(Opcional)* Transformar una heurística constructiva en BRA para otro problema de optimización.

### Entregable
- [x] Redactar informe corto documentando las 4 mejoras, tablas, figuras y conclusiones.
