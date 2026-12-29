# Spec & TODO — `07/mcs-spreadsheet` (Actividad 18)

- **Responsable:** Erik Chao (B) (`B2 — Scheduling / Simulación / Simheurísticas`)
- **Tema / Diapositiva:** `07 Simulation Modeling 101` — Diapositiva 34 (modelo de las diapositivas 32–33)
- **Slides de referencia:** [07 Simulation Modeling 101.md](../../slides-md/07%20Simulation%20Modeling%20101.md)
- **Carga estimada:** `1,5 pts`
- **Entregables:** Reconstrucción de la hoja de cálculo del pedido óptimo de libros y explicación de su lógica y fórmulas en un informe corto (formato de artículo de 3 páginas).

---

## 1. Objetivo (Spec)

Reconstruir celda a celda en Excel el modelo Monte Carlo de la librería (coste 7,50 €, precio 10 €, reembolso 2,50 €, demanda discreta 100–300, 1000 réplicas), explicar cada fórmula y validarlo: contra una implementación Python con los mismos números aleatorios, contra el beneficio esperado exacto y comprobando la cobertura del intervalo de confianza. Además, responder a la pregunta del modelo (cantidad de pedido óptima) con números aleatorios comunes.

---

## 2. Entorno y stack técnico

- **Excel 16** (instalación en español) controlado por COM desde PowerShell; **Python** `.venv` con `numpy`, `openpyxl`, `matplotlib`.

### Estructura

```text
07/mcs-spreadsheet/
├── todo.md
├── main.py                         # Validación Excel vs Python, cobertura del IC, CRN y cantidad óptima
├── src/build_bookstore_model.ps1   # Construye el .xlsx (hojas Model y Compare), lo guarda en cálculo manual y exporta capturas
├── results/                        # bookstore_mcs.xlsx, checks.csv, order_quantities.csv, console_run.txt, PDFs exportados
├── figures/                        # excel_model_formulas.png, excel_model_values.png, excel_compare.png, profit_distribution.png, order_quantity.png
└── report/                         # paper.tex + paper.pdf (3 páginas)
shared/algorithms/simulation/mcs.py # DiscreteDistribution (inversa como BUSCARV) y NewsvendorModel (beneficio exacto, ratio crítico)
```

---

## 3. Diseño técnico y reutilización (`B2`)

- La hoja *Model* replica la diapositiva: `ALEATORIO()`, `BUSCARV` sobre probabilidades acumuladas, ingresos/coste/reembolso/beneficio, resumen e IC al 95 %.
- La hoja *Compare* evalúa Q = 100…300 sobre las mismas 1000 demandas (números aleatorios comunes, diap. 31) y el beneficio exacto con `SUMAPRODUCTO`.
- El libro se guarda en **cálculo manual** para que los valores guardados coincidan con las capturas (F9 genera réplicas nuevas). Si se vuelve a ejecutar el script, cambian los números y hay que regenerar `main.py` y el paper.

---

## 4. Checklist de implementación (TODO)

- [x] Hoja de cálculo reconstruida con fórmulas reales y capturas (vista de fórmulas y de valores).
- [x] Explicación de todas las fórmulas en el informe.
- [x] Validación: Python reproduce cada réplica de Excel (diferencia 0); media 197,38 € con IC [177,03; 217,72] que contiene el exacto 200 €.
- [x] Cobertura del IC en 2000 hojas independientes: 95,3 % (Q = 200).
- [x] Cantidad óptima: Q = 150 (262,50 €), coherente con el ratio crítico 1/3; CRN reduce la desviación de la comparación de 11,78 a 5,96.
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).
- [x] Tests en `tests/test_shared_b2.py` y `tests/test_exercises_b2.py`.
- [ ] **[PENDING]** *(Opcional — vídeo YouTube)* Truco de Excel del vídeo para múltiples réplicas (pendiente por decisión expresa, como el resto de opcionales con vídeo).

---

## 5. Referencias

- Raychaudhuri, S. (2008). *Introduction to Monte Carlo simulation*. WSC 2008, 91–100.
- Silver, E.A.; Pyke, D.F.; Peterson, R. (1998). *Inventory Management and Production Planning and Scheduling*, 3rd ed. Wiley.
- Law, A.M. (2015). *Simulation Modeling and Analysis*, 5th ed. McGraw-Hill.
