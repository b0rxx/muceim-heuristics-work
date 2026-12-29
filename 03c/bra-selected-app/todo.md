# Spec & TODO — `03c/bra-selected-app` (Actividad 9)

- **Responsable:** Borja Albert Gramaje (A) (`A2 — VRP / TOP / BRA`)
- **Tema / Diapositiva:** `03c BRAs Selected Applications` — Diapositiva 28
- **Slides de referencia:** [03c BRAs Selected Applications.md](../../slides-md/03c%20BRAs%20Selected%20Applications.md)
- **Carga estimada:** `3 pts`
- **Entregables:** Artículo de 3 páginas en PDF con implementación propia en Python de un BRA basado en uno de los artículos de `03c`.

---

## 1. Objetivo (Spec)

Elegir uno de los artículos de aplicaciones de BRAs presentados en [03c BRAs Selected Applications.md](../../slides-md/03c%20BRAs%20Selected%20Applications.md) (idealmente de rutas/logística para aprovechar las estructuras de `A2`, p. ej. CVRP / 2D-VRP / arc routing / redistribution), diseñar e implementar una versión propia en Python del BRA y redactar un artículo de 3 páginas comparando la heurística determinista frente a la versión BRA.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz del repo (`Python 3.11.14`).
- **Librerías (ya en `.venv`):** `numpy`, `matplotlib`, `scipy`, `numba` (si se necesita aceleración).

### Estructura propuesta

```text
03c/bra-selected-app/
├── todo.md
├── main.py              # Ejecución de experimentos determinista vs. BRA
├── src/                 # Modelo del problema seleccionado + heurística constructiva + BRA
├── data/                # Instancias del artículo o benchmark equivalente
├── results/             # Tablas comparativas (determinista, BRA, referencia del paper, tiempos)
├── figures/             # Gráficas de mejora, sensibilidad de beta y rutas/soluciones
└── report/              # Artículo de 3 páginas en PDF
```

---

## 3. Checklist de implementación (TODO)

### Selección y análisis del artículo
- [x] Revisar los artículos listados en [03c BRAs Selected Applications.md](../../slides-md/03c%20BRAs%20Selected%20Applications.md) y elegir uno alineado con rutas/logística (que tenga instancias accesibles).
- [x] Documentar el modelo matemático / restricciones del problema y la heurística constructiva base del artículo.

### Implementación
- [x] Implementar el cargador de instancias y la heurística constructiva determinista.
- [x] Implementar la extensión BRA multi-start con distribución geométrica y verificación de factibilidad.
- [x] Reutilizar módulos de `02b/cws-vrp` donde aplique.

### Experimentos y visualización
- [x] Ejecutar comparativa determinista vs. BRA (varias semillas y valores de $\beta$) midiendo calidad y tiempos.
- [x] Comparar resultados con los reportados en el artículo original (o benchmark estándar).
- [x] Generar tablas y figuras de calidad/tiempos en `figures/` y `results/`.

### Entregable (Artículo 3 páginas)
- [x] Redactar artículo de 3 páginas: contexto y problema, algoritmo BRA implementado, experimentos computacionales, comparativa y conclusiones.

---

## 4. Referencias

- Carpeta compartida de artículos y web de ciencia abierta de ICSO (ver diapositiva 28 de `03c`): https://icso.webs.upv.es/index.php/ciencia-abierta/
