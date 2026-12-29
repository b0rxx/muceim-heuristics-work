# Spec & TODO — `04/pjs-top` (Actividad 11)

- **Responsable:** Borja Albert Gramaje (A) (`A2 — VRP / TOP / BRA`)
- **Tema / Diapositiva:** `04 GRASP and PJS Heuristic TOP` — Diapositiva 34
- **Slides de referencia:** [04 GRASP and PJS Heuristic TOP.md](../../slides-md/04%20GRASP%20and%20PJS%20Heuristic%20TOP.md)
- **Carga estimada:** `3 pts`
- **Entregables:** Implementación propia en Python de la heurística **PJS** (*Parallel Juan Savings*) para el **Team Orienteering Problem (TOP)** + pruebas en distintas instancias + análisis de datos de resultados (+ opcionales: GRASP-PJS y BR-PJS).

---

## 1. Objetivo (Spec)

Implementar en Python la heurística **PJS** (*Parallel Juan Savings*) para maximizar la recompensa recolectada en el **Team Orienteering Problem (TOP)** respetando el tiempo/distancia máxima $T_{\max}$ por vehículo y el tamaño de flota $m$, probarla sobre el benchmark estándar de Chao et al. (1996) (`p1.2.a`–`p7.4.t`), y realizar un análisis de datos completo (sensibilidad del parámetro $\alpha$, distribución de recompensas, gaps frente a BKS y tiempos).

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib`, `scipy`.
- **Reutilización:** extiende las clases `Node`, `Edge`, `Route`, `Solution` de `02b/cws-vrp` (añadiendo depósito origen `0`, depósito destino `n-1`, recompensa por nodo y restricción $T_{\max}$).

### Estructura propuesta

```text
04/pjs-top/
├── todo.md
├── main.py              # Benchmark sobre instancias TOP + barrido de alpha
├── src/
│   ├── top_parser.py    # Lector de instancias TOP (Chao et al., formato p*.txt)
│   ├── pjs.py           # Heurística PJS (ahorros ponderados con alpha) + variante BR-PJS
│   └── plotting.py      # Gráficas de rutas TOP y análisis de sensibilidad de alpha
├── data/                # Instancias TOP (Chao et al., conjuntos p1–p7)
├── results/             # CSV con recompensa, BKS, % gap, tiempo y mejor alpha por instancia
├── figures/             # Boxplots/curvas de alpha y visualización de rutas seleccionadas
└── report/              # Análisis de datos de los experimentos
```

---

## 3. Diseño técnico

- **Fórmula de ahorros PJS (Panadero et al. 2020/2021):**
  $$s_{ij} = \alpha \cdot (d_{i,\text{end}} + d_{\text{start}, j} - d_{ij}) + (1 - \alpha) \cdot (r_i + r_j)$$
  donde $\alpha \in [0, 1]$ balancea ahorro de distancia vs. recompensa acumulada.
- **Construcción paralela:**
  1. Inicializar una ruta `start -> i -> end` por cada nodo factible ($d_{\text{start}, i} + d_{i, \text{end}} \le T_{\max}$).
  2. Ordenar lista de ahorros descendente y fusionar rutas respetando $T_{\max}$ y extremos válidos.
  3. Ordenar las rutas resultantes por recompensa descendente y quedarse con las `fleet_size` mejores.
- **Análisis de datos:** probar $\alpha \in \{0.0, 0.1, \dots, 1.0\}$ sobre un conjunto variado de instancias (p. ej. 20–30 instancias de `p1`–`p7`) y comparar con los valores BKS.

---

## 4. Checklist de implementación (TODO)

### Datos y parser
- [x] Obtener un conjunto representativo de instancias TOP de Chao et al. (p. ej. `p1`–`p4` o `p7`) en `data/` junto con sus BKS.
- [x] Implementar `src/top_parser.py` y adaptar el modelo de rutas de `02b/cws-vrp`.

### Algoritmo
- [x] Implementar `src/pjs.py` con la heurística PJS parametrizada por $\alpha$ y validador de factibilidad ($T_{\max}$, tamaño de flota, unicidad de visitas).
- [x] Verificar resultados con $\alpha = 0.7$ (referencia diapositiva 33) y barrer $\alpha \in [0, 1]$.

### Análisis de datos y opcionales
- [x] Ejecutar experimentos en múltiples instancias, guardar `results/pjs_results.csv` y generar estadísticas descriptivas + gráficos (`figures/`).
- [x] *(Opcional)* Combinar GRASP con PJS y analizar la mejora.
- [x] *(Opcional)* Encapsular PJS en un BRA multi-start (BR-PJS) y comparar la mejora frente a PJS determinista.

### Entregable
- [x] Redactar informe de análisis de datos con tablas, gráficos de rutas, sensibilidad de $\alpha$ y conclusiones.

---

## 5. Referencias

- Panadero, J., Currie, C., Juan, A. A., & Bayliss, C. (2020). *Maximizing Reward from a Team of Surveillance Drones under Uncertainty Conditions: a simheuristic approach*. EJIE, 14(4), 485–516.
- Panadero, J., Ammouriova, M., Juan, A. A., et al. (2021). *Combining parallel computing and biased randomization for solving the team orienteering problem in real-time*. Applied Sciences, 11(24), 12092.
- Li, Y., Peyman, M., Panadero, J., Juan, A. A., & Xhafa, F. (2022). *IoT Analytics and Agile Optimization for Solving Dynamic Team Orienteering Problems with Mandatory Visits*. Mathematics, 10(6), 982.
