# Spec & TODO — `07/input-modeling` (Actividad 17)

- **Responsable:** Erik Chao (B) (`B2 — Scheduling / Simulación / Simheurísticas`)
- **Tema / Diapositiva:** `07 Simulation Modeling 101` — Diapositiva 27
- **Slides de referencia:** [07 Simulation Modeling 101.md](../../slides-md/07%20Simulation%20Modeling%20101.md)
- **Carga estimada:** `2 pts`
- **Entregables:** Resumen de Biller & Nelson (2002) y Law (2011) + 50 observaciones de 3 distribuciones generadas en Excel, ajustadas en Python, con informe y capturas.

---

## 1. Objetivo (Spec)

Resumir los dos tutoriales de *input modeling* de la WSC, generar en Excel 50 observaciones de una normal(50, 10), una exponencial (media 4) y una lognormal(2, 0,5), ajustarlas en Python con varias familias candidatas y discutir los resultados con capturas.

---

## 2. Entorno y stack técnico

- **Entorno Python compartido:** `.venv` de la raíz; `numpy`, `scipy`, `openpyxl` (nuevo en `requirements.txt`), `numba`, `Pillow`.
- **Excel:** Microsoft Excel 16 (instalación en español) controlado por COM desde PowerShell. Artículos: `https://www.informs-sim.org/wsc02papers/005.pdf`, `https://www.informs-sim.org/wsc11papers/125.pdf`.

### Estructura

```text
07/input-modeling/
├── todo.md
├── main.py                       # Ajuste MLE de 6 candidatos + comprobación de dos ejemplos de las lecturas
├── src/generate_observations.ps1 # Excel: fórmulas RAND() + copia "pegar valores" (¡cada ejecución es un sorteo nuevo!)
├── src/export_screenshots.ps1    # Excel: exporta las dos hojas a PDF (abre el .xlsx en solo lectura)
├── results/                      # observations.xlsx (sorteo congelado), fits.csv, excel_vs_python_stats.csv, reading_checks.csv
├── figures/                      # excel_generator.png, excel_data.png, fits.png, qq_best.png, console_fitting.png
└── report/                       # paper.tex + paper.pdf (3 páginas)
shared/algorithms/simulation/     # fitting.py, statistics.py, queues.py, plotting.py, screenshots.py
```

---

## 3. Diseño técnico y reutilización (`B2`)

- `fitting.py`: `CandidateDistribution` inyectables (normal, lognormal, exponencial, gamma, Weibull, uniforme), MLE con `scipy`, AIC, KS y AD; *p*-valores por *bootstrap* paramétrico (1000 muestras, se reajusta en cada una).
- `queues.py`: recursión de Lindley compilada con Numba para el ejemplo de Law (M/M/1 con ρ = 0,99).
- `screenshots.py`: PDF exportado por Excel → PNG recortado; consola renderizada como imagen (mismo estilo que B1).
- **Importante:** `observations.xlsx` es el sorteo definitivo; no volver a ejecutar `generate_observations.ps1` salvo que se quiera rehacer todo el análisis.

---

## 4. Checklist de implementación (TODO)

### Lectura y resumen
- [x] Resumen y comentario de Biller & Nelson (2002) y Law (2011).

### Experimento
- [x] 50 observaciones × 3 distribuciones generadas en Excel (fórmulas de transformada inversa) y congeladas como valores.
- [x] Lectura con `openpyxl`; estadísticos de Excel = Python (4 decimales).
- [x] Ajuste de 6 candidatos con AIC, KS, AD y *p*-valores *bootstrap* → `results/fits.csv`.
- [x] Capturas de Excel y figuras de ajuste y Q-Q.

### Comprobación de las lecturas
- [x] Contrato de fiabilidad: exponencial −967 $ (coincide); uniforme(0,4) −250 $ (el artículo dice −3500 $: error).
- [x] Cola de Law: Wq analítico 98,01; simulado 98,02 [87,93; 108,11]; tiempos constantes 0.

### Entregable
- [x] Paper de 3 páginas (0 Overfull, revisado visualmente).
- [x] Tests en `tests/test_shared_b2.py` y `tests/test_exercises_b2.py`.

---

## 5. Referencias

- Biller, B.; Nelson, B.L. (2002). *Answers to the top ten input modeling questions*. WSC 2002, 35–40.
- Law, A.M. (2011). *How to select simulation input probability distributions*. WSC 2011, 1389–1402.
- White, K.P.; Ingalls, R.G. (2015). *Introduction to simulation*. WSC 2015, 1741–1755.
