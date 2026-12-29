# Spec & TODO — `12/ga-knapsack` (Actividad 24)

- **Responsable:** Erik Chao (B) (`B1 — Mochila / Carteras / GA I`)
- **Tema / Diapositiva:** `12 Genetic Algorithms I` — Diapositiva 45 (código en las diapositivas 39–42, resultados en la 43)
- **Slides de referencia:** [12 Genetic Algorithms I.md](../../slides-md/12%20Genetic%20Algorithms%20I.md)
- **Carga estimada:** `1,5 pts`
- **Entregables:** Reproducir `Knapsack_GA.py` (instancia del turista) con capturas y explicaciones, buscar aplicaciones del problema de la mochila en distintos campos; artículo de 3 páginas en PDF + código Python en fichero aparte.

---

## 1. Objetivo (Spec)

Reproducir el GA de las diapositivas para la mochila 0-1 (22 objetos del turista, capacidad 400 dag; fitness = valor total, 0 si es infactible; élite del 5 %, selección por torneo o ruleta, cruce de uno o dos puntos, mutación bit a bit), comprobar su óptimo con programación dinámica exacta, medir la tasa de acierto en 30 semillas, comparar los interruptores de operadores (`isRoulette`, `isOnePoint`) y comparar el GA con *greedy* y búsqueda aleatoria (Actividad 4) en las 10 instancias de Pisinger. Añadir una sección de aplicaciones de la mochila.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo; `numpy`, `matplotlib`. Datos: `data/tourist.txt` (versionado, formato `peso valor`) e instancias de Pisinger en `data/knapsack/` (raíz, git-ignored).

### Estructura

```text
12/ga-knapsack/
├── todo.md
├── main.py              # Reproducción, 30 semillas, interruptores de operadores, GA vs. línea base
├── data/tourist.txt     # 22 objetos de la diapositiva 38 (peso valor)
├── src/                 # knapsack_ga.py (reproducción fiel), knapsack_ga_solver.py (adaptador SOLID)
├── results/             # tourist_seeds.csv, operator_toggles.csv, ga_vs_baselines.csv, console_run.txt
├── figures/             # reproduction_convergence.png, toggle_convergence.png, gap_per_instance.png, console_knapsack.png
└── report/              # paper.tex + paper.pdf (3 páginas)
```

---

## 3. Diseño técnico y reutilización (`B1`)

- **`knapsack_ga.py`:** reproducción fiel de `Knapsack_GA.py`; selección y cruce son operadores inyectables (`RouletteSelection`, `TournamentSelection`, `OnePointCrossover`, `TwoPointCrossover`) y los interruptores originales solo eligen cuáles se construyen. Arreglos: ruleta con pesos todo 0, emparejamiento con número impar de padres, torneo mayor que la población, `random.Random(seed)` explícito y solución vacía si nunca hay valor positivo.
- **`knapsack_ga_solver.py`:** `KnapsackGASolver` (protocolo `Solver`) ejecuta los mismos operadores sobre `KnapsackInstance` de `shared/algorithms/knapsack/` (admite pesos reales, como `f5`) y valida cada solución.
- **`shared/algorithms/knapsack/exact.py` (nuevo):** `DynamicProgrammingSolver`, DP sobre el frente de Pareto (peso, valor); exacto también con coeficientes reales.
- **Comparación justa:** mismas semillas 0–29 y mismo presupuesto (10 000 evaluaciones = 50 × 200) que la búsqueda aleatoria de la Actividad 4.

---

## 4. Checklist de implementación (TODO)

### Reproducción
- [x] `Knapsack_GA.py` con la instancia del turista y su óptimo verificado por DP (1030 con peso 396).
- [x] Captura de consola real (`figures/console_knapsack.png`) y curva de convergencia.

### Experimentos
- [x] 30 semillas en el turista: tasa de acierto del óptimo.
- [x] Torneo vs. ruleta y uno vs. dos puntos (`results/operator_toggles.csv`).
- [x] GA vs. *greedy* y búsqueda aleatoria en `f1`–`f10` (`results/ga_vs_baselines.csv`).

### Entregable (Artículo 3 páginas)
- [x] Paper con mapeo genotipo-fenotipo, explicación del código, resultados y sección de aplicaciones de la mochila.
- [x] Tests en `tests/test_exercises_b.py` y `tests/test_shared_b.py`.

---

## 5. Referencias

- Kellerer, H.; Pferschy, U.; Pisinger, D. (2004). *Knapsack Problems*. Springer.
- Martello, S.; Toth, P. (1990). *Knapsack Problems: Algorithms and Computer Implementations*. Wiley.
- Merkle, R.C.; Hellman, M.E. (1978). Hiding information and signatures in trapdoor knapsacks. *IEEE Trans. Inf. Theory*, 24(5).
- Pisinger, D. (2005). Where are the hard knapsack problems? *Computers & Operations Research*, 32(9), 2271–2284.
- Juan, A.A. (2023). *Genetic Algorithms I* (diapositivas del curso).
