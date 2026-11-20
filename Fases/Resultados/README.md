# Fase 3 — Resultados

Este directorio contiene el avance de la Fase 3 del proyecto de predicción del tipo de
cambio CRC/USD (indicador BCCR 318) a 20 días hábiles.

## Archivos

| Archivo | Contenido |
|---|---|
| `resultados.ipynb` | Cuaderno completo: auditoría, datos corregidos, matriz A–F, modelos, patrones temporales, intervalos y síntesis |
| `resultados.html` | Exportación HTML del cuaderno completo |
| `resultados_simplificado.ipynb` | Versión reducida para Colab: solo carga el CSV y compara los grupos A–F con Ridge |
| `resultados_simplificado.html` | Exportación HTML de la versión simplificada |
| `probar_modelo.ipynb` | Predictor: pones una fecha y devuelve el TC estimado a 20 sesiones |
| `probar_modelo.html` | Exportación HTML del predictor |
| `resumen_ejecutivo.md` | Resumen con las cifras finales |
| `guion_presentacion.md` | Guion de 10 minutos para la presentación del 20/11/2026 |
| `guion_simplificado.md` | Guion en diálogo (dos personas) para explicar el cuaderno simplificado |
| `tablas/` | Tablas en CSV (grupos, modelos, ablación, intervalos, particiones, sensibilidad) |
| `figuras/` | Figuras en PNG (serie, grupos, ablación, modelos, cobertura–ancho, trayectoria) |

## Versión simplificada para Colab

Subir solo estos dos archivos:

1. `resultados_simplificado.ipynb`
2. `data/clean/dataset_modelado_diario_v2.csv`

En Colab: subir el CSV a `/content/` (o a la misma carpeta del notebook en Drive) y
ejecutar `Runtime > Run all`. No se requieren instalaciones adicionales: Colab ya trae
`pandas`, `numpy`, `scikit-learn` y `matplotlib`. El cuaderno genera
`salidas_simplificado/` con la tabla y las dos figuras.

Incluye una celda **opcional** de evaluación final en prueba (`RUN_FINAL_TEST = False`,
desactivada por defecto). Se activa solo cuando el modelo esté congelado y se ejecuta una
vez; si se usa para cambiar el modelo, la prueba deja de ser limpia.

## Probar una fecha

Abrir `probar_modelo.ipynb`, cambiar `FECHA` y ejecutar. Usa el modelo final **Ridge B**
(TC + calendario) entrenado solo con datos anteriores a esa fecha.

- Si la fecha está dentro del dataset, muestra el valor real a 20 sesiones y el error.
- Si es el último dato, muestra un pronóstico.
- Son **20 sesiones hábiles**, no 20 días calendario.
- El rango del 80 % es **orientativo** (residuos de entrenamiento, no calibrado).
- Si la fecha es posterior al último dato, primero hay que actualizar el CSV con
  `Preprocesamiento_v2.ipynb`; si no, el cuaderno usa la última sesión disponible y avisa.

También hay una página web estática en `modeloweb/index.html` con el pronóstico desde el
último dato, la **evaluación 2026**, el backtest histórico por fecha y los enlaces para
descargar el modelo (`.joblib` y `.json`).

El cuaderno `probar_modelo.ipynb` incluye una sección de fechas de 2026 y una evaluación
agregada: Ridge B MAE **4,62** vs persistencia **5,81** (203 orígenes; DM-HAC p≈0,08).

## Preprocesamiento v2

El CSV se genera con `Fases/Preprocesamiento/Preprocesamiento_v2.ipynb` (y su versión
`Preprocesamiento_v2.html`). Ese cuaderno reconstruye el panel desde `data/raw/bccr` y
`data/raw/fred`, guarda `data/clean/dataset_modelado_diario_v2.csv` y verifica el
checksum. La corrida actual reproduce el checksum:

```
d37209fe8ee61771fc38782c67fe01dcc695283022f32abba50589c3dd5f58f9
```

**En Colab con Drive:** subir `data/raw/bccr/` y `data/raw/fred/` a
`MyDrive/ProyectoTipoCambio/`, montar Drive y ejecutar el cuaderno. Busca esa ruta
automáticamente; si la carpeta tiene otro nombre, ajustar `MANUAL_ROOT` en la primera
celda. El CSV se guarda en `MyDrive/.../data/clean/` y `holidays` se instala solo si
falta.

## Cómo ejecutar el cuaderno completo

Desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace `
  --ExecutePreprocessor.timeout=2400 "Fases\Resultados\resultados.ipynb"
```

El cuaderno completo reconstruye `data/clean/dataset_modelado_diario_v2.csv` desde
`data/raw/bccr` y `data/raw/fred`. No modifica los datos crudos. Para el flujo de Colab,
usar la versión simplificada y subir solo el CSV.

## Datos

- **BCCR:** snapshot actualizado el 2026-11-19 (serie 318 hasta 2026-11-19; sesiones MIF
  hasta 2026-11-18). El snapshot anterior (2026-09-07) se conserva en
  `data/raw/bccr_snapshot_2026-09-07/`.
- **FRED:** Fed funds, UST10, WTI, índice del dólar y CPI de EE. UU., con rezago
  conservador.
- **Calendario:** sesiones MIF derivadas de la serie 22492 (ventas de intermediarios),
  no lunes–viernes genérico.
- **Publicación:** rezagos conservadores documentados en el manifiesto v2. Las fechas
  exactas del BCCR quedan pendientes de verificación con metadatos oficiales.

## Advertencias metodológicas

1. El conjunto de **prueba 2025–2026 no se usó para seleccionar modelos**. La evaluación
   específica de 2026 está en `probar_modelo.ipynb` y en `modeloweb/index.html`.
2. La validación 2023–2024 contiene ~500 orígenes solapados, pero solo ~24 periodos
   independientes de 20 sesiones. Las diferencias de MAE deben leerse con esa limitación.
3. La comparación con la banda actual ±13–14 % usa el supuesto del procedimiento previo;
   debe confirmarse con el área financiera si ese porcentaje corresponde a 20 días.
4. Los cuadernos `Preprocesamiento_revisado*.ipynb` fueron retirados por estar corruptos
   (serialización inválida). El `Preprocesamiento.ipynb` original se conserva; la versión
   vigente es `Fases/Preprocesamiento/Preprocesamiento_v2.ipynb`.
