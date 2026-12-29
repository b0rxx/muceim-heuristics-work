# Spec & TODO — `07/des-simulation` (Actividad 19)

- **Responsable:** Erik Chao (B) (`B2 — Scheduling / Simulación / Simheurísticas`)
- **Tema / Diapositiva:** `07 Simulation Modeling 101` — Diapositiva 63 (artículos de las diapositivas 11–14 y 60–62)
- **Slides de referencia:** [07 Simulation Modeling 101.md](../../slides-md/07%20Simulation%20Modeling%20101.md)
- **Carga estimada:** `3,5 pts`
- **Entregables:** Ejemplo DES documentado (SimPy) con capturas y comentarios + reproducción de uno de los artículos de las diapositivas + artículo de 3 páginas.

---

## 1. Objetivo (Spec)

- **Ejemplo DES:** *flow shop* con una máquina de 2 servidores y bucle de reentrada (el trabajo debe volver al mismo servidor), modelado en SimPy y explicado con la traza de eventos y un Gantt de un ejemplo de 4 trabajos.
- **Reproducción:** Juan, Laroque, Copado, Panadero & de la Torre (2020), *A discrete-event heuristic for makespan optimization in multi-server flow-shop problems with machine re-entering* (WSC 2020, diap. 14): Tabla 1, 12 instancias de Taillard (ta004–ta015) × 4 escenarios.

---

## 2. Entorno y stack técnico

- `.venv` de la raíz; `simpy` (nuevo en `requirements.txt`), `numpy`, `matplotlib`. Artículo: `https://informs-sim.org/wsc20papers/165.pdf`.

### Estructura

```text
07/des-simulation/
├── todo.md
├── main.py                 # ejemplo de juguete + validación SimPy vs lista de eventos + 48 ejecuciones de 30 s (8 procesos)
├── src/simpy_flowshop.py   # modelo SimPy: FilterStore de fichas de servidor por máquina, un proceso por trabajo
├── results/                # deh_runs.csv, table1_reproduction.csv, validation.csv, timing.csv, console_run.txt
├── figures/                # toy_gantt.png, console_toy_trace.png, scenarios.png
└── report/                 # paper.tex + paper.pdf (3 páginas)
shared/algorithms/pfsp/des.py  # ShopLayout (servidores y ruta, variantes del artículo) y simulador con lista de eventos (heapq)
shared/algorithms/pfsp/deh.py  # DiscreteEventHeuristic: NEH multiarranque con aleatorización sesgada evaluado por DES
```

---

## 3. Diseño técnico

- Escenarios del artículo: máquina `m−2` con 2 servidores; tras la máquina `m−1` cada trabajo vuelve una vez a su servidor de `m−2` y repite `m−1`.
- La aleatorización del artículo no está especificada → triangular decreciente (sin parámetros), como en la Act. 14.
- Validación: 2399/2400 permutaciones idénticas entre SimPy y la lista de eventos; la única diferencia (ta009, 2 servidores + bucle) se debe al desempate de eventos simultáneos (qué servidor queda primero en la lista de libres), que con la regla del mismo servidor se propaga a la reentrada. Caso clásico = recursión cerrada.

---

## 4. Checklist de implementación (TODO)

- [x] Modelo SimPy documentado (algoritmo, traza, Gantt, utilizaciones).
- [x] Simulador por lista de eventos (6,7× más rápido que SimPy, `timing.csv`) validado.
- [x] Reproducción de la Tabla 1: medias 1345,8 / 1329,7 / 2341,8 / 2261,7 frente a 1392,7 / 1372,0 / 2397,3 / 2265,5 del artículo.
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).
- [x] Tests en `tests/test_shared_b2.py` y `tests/test_exercises_b2.py`.

---

## 5. Referencias

- Juan, A.A. et al. (2020). *A discrete-event heuristic for makespan optimization in multi-server flow-shop problems with machine re-entering*. WSC 2020, 1492–1502.
- White, K.P.; Ingalls, R.G. (2015). *Introduction to simulation*. WSC 2015, 1741–1755.
