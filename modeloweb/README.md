# modeloweb — probar el modelo Ridge B

Esta carpeta contiene el modelo final exportado y una página web estática para probarlo.

## Archivos

| Archivo | Contenido |
|---|---|
| `index.html` | Página web: pronóstico desde el último dato y backtest histórico por fecha |
| `datos_modelo.js` | Coeficientes, scaler, features y predicciones embebidas (la carga la página) |
| `modelo_ridge_b.joblib` | Modelo entrenado (`StandardScaler + Ridge`) para usar en Python |
| `modelo_ridge_b.json` | Coeficientes, medias, escalas y metadatos del modelo |
| `predicciones.json` | Backtest walk-forward por fecha |
| `ejemplo_uso.py` | Ejemplo mínimo de carga del `.joblib` |
| `exportar_modelo.py` | Script que regenera todos los archivos anteriores |

## Abrir la página

**Opción 1:** doble clic en `index.html`. La página carga `datos_modelo.js` como script
local, así que funciona sin servidor en la mayoría de navegadores.

**Opción 2:** si el navegador bloquea la carga local, ejecutar desde esta carpeta:

```powershell
python -m http.server 8000
```

y abrir `http://localhost:8000`.

La página muestra:

- **Pronóstico desde el último dato** (`2026-11-18`): TC actual, retorno previsto, TC a
  20 sesiones, fecha objetivo aproximada y rango orientativo.
- **Evaluación 2026:** Ridge B vs persistencia con walk-forward (203 orígenes).
- **Backtest histórico:** se elige una fecha y se compara la predicción walk-forward con
  el valor real, cuando existe. Incluye un botón para saltar a una fecha de 2026.
- **Modelo y descarga:** métricas de validación y enlaces al `.joblib` y al `.json`.

## Evaluación 2026

| Métrica | Ridge B | Persistencia |
|---|---:|---:|
| MAE | **₡4,62** | ₡5,81 |
| RMSE | **₡6,10** | ₡7,96 |
| MAPE | **1,00 %** | 1,25 % |
| Sesgo | −2,37 | −4,38 |

- 203 orígenes (2026-01-02 → 2026-10-21), ≈10 periodos independientes de 20 días.
- Ridge B mejora el MAE de persistencia en ~₡1,19 (~20 %).
- DM-HAC p≈0,08: la mejora es consistente, pero no concluyente al 5 %.
- Esta es la **evaluación final de 2026**. No reajustar el modelo con este resultado.

## Usar el modelo en Python

```python
import joblib
import numpy as np

bundle = joblib.load("modelo_ridge_b.joblib")
pred_ret = bundle["model"].predict([bundle["last_features"]])[0]
tc_previsto = bundle["last_tc"] * np.exp(pred_ret / 100)
print(tc_previsto)
```

Ver `ejemplo_uso.py` para el ejemplo completo.

## Regenerar

Desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe modeloweb\exportar_modelo.py
```

Requiere `data/clean/dataset_modelado_diario_v2.csv`. El script:

1. entrena el modelo final con todos los datos cuyo objetivo a 20 sesiones ya se realizó
   antes del último dato,
2. exporta el `.joblib` y el `.json`,
3. recalcula el backtest histórico walk-forward por fecha,
4. reescribe `predicciones.json` y `datos_modelo.js`.

## Advertencias

- Son **20 sesiones hábiles**, no 20 días calendario (≈ 28 días).
- El último dato del CSV es **2026-11-18**. Para pronosticar una fecha posterior hay que
  actualizar el CSV con `Preprocesamiento_v2.ipynb` y volver a exportar el modelo.
- El rango del 80 % es **orientativo** (residuos de entrenamiento, no calibrado).
- La prueba **2025–2026 ya se evaluó** (2026 en esta página). No reajustar el modelo con
  esos resultados.
- El backtest histórico usa modelos reentrenados en cada bloque (walk-forward); el
  pronóstico actual usa el modelo final. No son el mismo modelo aplicado hacia atrás.
