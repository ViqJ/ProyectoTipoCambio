# Fase 3 — Resultados

Este directorio contiene el avance de la Fase 3 del proyecto de predicción del tipo de
cambio CRC/USD (indicador BCCR 318) a 20 días hábiles.

## Archivos

| Archivo | Contenido |
|---|---|
| `resultados.ipynb` | Cuaderno principal: auditoría, datos corregidos, matriz A–F, modelos, patrones temporales, intervalos y síntesis para la presentación |
| `resultados.html` | Exportación HTML del cuaderno ejecutado (útil para leer o imprimir sin Jupyter) |
| `resumen_ejecutivo.md` | Resumen generado automáticamente por el cuaderno con las cifras finales |
| `guion_presentacion.md` | Guion de 10 minutos para la presentación del 20/11/2026 |
| `tablas/` | Tablas en CSV (grupos, modelos, ablación, intervalos, particiones, sensibilidad) |
| `figuras/` | Figuras en PNG (serie, grupos, ablación, modelos, cobertura–ancho, trayectoria) |

## Cómo ejecutar

Desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace `
  --ExecutePreprocessor.timeout=2400 "Fases\Resultados\resultados.ipynb"
```

El cuaderno reconstruye `data/clean/dataset_modelado_diario_v2.csv` desde
`data/raw/bccr` y `data/raw/fred`. No modifica los datos crudos.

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

1. El conjunto de **prueba 2025–2026 está sellado** y no se usa para seleccionar modelos.
2. La validación 2023–2024 contiene ~500 orígenes solapados, pero solo ~24 periodos
   independientes de 20 sesiones. Las diferencias de MAE deben leerse con esa limitación.
3. La comparación con la banda actual ±13–14 % usa el supuesto del procedimiento previo;
   debe confirmarse con el área financiera si ese porcentaje corresponde a 20 días.
4. Los cuadernos `Preprocesamiento_revisado*.ipynb` fueron retirados por estar corruptos
   (serialización inválida). El `Preprocesamiento.ipynb` original se conserva.
