# Proyecto Tipo de Cambio

Recolección y preparación de datos oficiales y públicos para **predecir el tipo de cambio
CRC/USD** de Costa Rica, usando principalmente indicadores del **Banco Central de Costa Rica (BCCR)**.

## Estructura

```
.
├─ README.md
├─ .gitignore
├─ .venv/                 # entorno virtual de Python (no se sube)
├─ scripts/
│  ├─ download_bccr.py       # descarga BCCR: 1 GET por indicador, rango completo
│  ├─ generate_docs_bccr.py  # regenera data/raw/bccr/README.md desde el manifest
├─ data/
│  ├─ raw/                   # datos crudos, inalterables, por fuente
│  │  ├─ bccr/               #   34 indicadores + catálogo + manifest + bitácora
│  │  ├─ fred/               #   Fed funds, UST10, WTI, dólar, CPI EE. UU.
│  │  ├─ ict/                #   (pendiente)
│  │  └─ hacienda/           #   (pendiente)
│  └─ clean/                 # dataset v2 + manifiestos
├─ Fases/
│  ├─ Definicion/
│  ├─ Preprocesamiento/
│  └─ Resultados/            # resultados.ipynb, tablas y figuras de Fase 3
├─ modeloweb/                # modelo exportado (.joblib) + página web de prueba
└─ docs/
   └─ fuentes/               # índice de fuentes y su documentación
```

## Qué contiene `data/raw/bccr/`
- `series/<codigo>__<etiqueta>.csv` — 34 indicadores (35 archivos por la versión MBP5/MBP6), formato (`fecha`,`valor`)
- `series/raw/<codigo>.json` — respuesta cruda de la API
- `catalogo/indicadores-economicos_<fecha>.xlsx` — catálogo completo del BCCR
- `manifest.json` — por serie: nombre, periodicidad, cobertura, checksum
- `bitacora_consultas.jsonl` — registro de cada petición HTTP
- `README.md` — documentación: cómo se consultó (URL, HTTP, headers), fecha y **por qué
  cada variable sirve para predecir el tipo de cambio**

## Cómo reproducir la descarga del BCCR

Requisitos: Python 3 + token de la API SDDE del BCCR.

```powershell
# 1. token en variable de entorno (NO se guarda en el repo)
$env:tokenBCCR = "..."

# 2. descarga (usa el entorno virtual .venv)
python -m venv .venv                                  # primera vez
pip install -r requirements.txt                         # primera vez
.\.venv\Scripts\python.exe scripts\download_bccr.py           # todas las series
.\.venv\Scripts\python.exe scripts\download_bccr.py 317 33    # solo códigos

# 3. regenerar documentación a partir del manifest
.\.venv\Scripts\python.exe scripts\generate_docs_bccr.py
```

Detalle del protocolo HTTP (endpoint, headers, respuesta) en `data/raw/bccr/README.md`.

## Resultados Fase 3

El avance de la Fase 3 está en `Fases/Resultados/resultados.ipynb`. Incluye la auditoría
del procedimiento previo, el dataset corregido, la matriz de experimentos A–F, la
comparación de modelos y los intervalos calibrados. El resumen está en
`Fases/Resultados/resumen_ejecutivo.md` y el guion de la presentación en
`Fases/Resultados/guion_presentacion.md`.

Para una versión reducida (solo grupos A–F con Ridge, lista para Google Colab), usar
`Fases/Resultados/resultados_simplificado.ipynb` y subir junto con
`data/clean/dataset_modelado_diario_v2.csv`. El CSV se genera con
`Fases/Preprocesamiento/Preprocesamiento_v2.ipynb`.

Para probar el modelo final en una página web estática, abrir `modeloweb/index.html`.
El modelo exportado está en `modeloweb/modelo_ridge_b.joblib` y los coeficientes en
`modeloweb/modelo_ridge_b.json`. La evaluación de 2026 (Ridge B MAE 4,62 vs persistencia
5,81) está en `Fases/Resultados/probar_modelo.ipynb` y en la misma página web.

**Datos actualizados:** BCCR 2026-11-19 (el snapshot 2026-09-07 se conserva en
`data/raw/bccr_snapshot_2026-09-07/`).

## Fuentes
| Fuente | Estado | Dato clave |
|---|---|---|
| BCCR (API SDDE) | ✔ descargado | TC compra/venta, MIF/MONEX, RIN, M1/M2/M3, export/import, balanza de pagos |
| FRED (Fed de St. Louis) | ✔ descargado | Fed funds, UST10, WTI, índice del dólar, CPI EE. UU. |
| ICT (turismo) | pendiente | llegadas de turistas mensuales |
| Hacienda (CR) | pendiente | deuda/financiamiento en moneda extranjera |

Índice y documentación por fuente: [`docs/fuentes/README.md`](docs/fuentes/README.md).
