# data/clean — Datos limpios

Esta carpeta contiene los datos procesados y listos para modelar/analizar. El contenido
en `data/raw/` es inalterable; todo el trabajo vive aquí.

## Convención
- Un dataset por **frecuencia** (diario, mensual, trimestral) y un dataset **ancho por
  código** para modelar el tipo de cambio.
- Columnas estandarizadas (long format):
  `fecha | fuente | codigo_fuente | nombre_indicador | frecuencia | valor | unidad`
- Antes de pasar a `clean/` cada serie debe:
  1. validar tipos (fecha = date, valor = float),
  2. eliminar duplicados por fecha,
  3. marcar/eliminar no-datos y series discontinuas (p. ej. MONEX termina en 2015),
  4. documentar quiebres de metodología (MBP5→MBP6, cambios de base del IPC/comercio),
  5. dejar trazabilidad con `data/raw/<fuente>/manifest.json` (columna `sha256` / archivo origen).

## Archivos actuales

| Archivo | Descripción |
|---|---|
| `dataset_modelado_diario.csv` | Dataset original de Fase 2 (2.681 filas, 33 features). Se conserva para reproducir y auditar el procedimiento previo. |
| `preprocesamiento_manifest.json` | Manifiesto del dataset original. |
| `dataset_modelado_diario_v2.csv` | Dataset corregido de Fase 3: calendario de sesiones MIF, rezagos de publicación, variables de mercado/macro/internacionales y objetivos a 20 sesiones. |
| `preprocesamiento_manifest_v2.json` | Manifiesto del dataset v2: ventana, grupos de variables, particiones, supuestos de publicación, checksum. |

El dataset v2 se regenera desde `data/raw/` ejecutando
`Fases/Resultados/resultados.ipynb`. No se modifica `data/raw/`.

## Advertencias

- Las fechas exactas de publicación del BCCR están pendientes de verificación; el v2 usa
  rezagos conservadores documentados en su manifiesto.
- El dataset v2 usa el calendario de sesiones MIF (serie 22492), no lunes–viernes genérico.
- La prueba 2025–2026 queda **sellada**; no se usa para seleccionar modelos.
