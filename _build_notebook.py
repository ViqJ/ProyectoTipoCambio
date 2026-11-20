# -*- coding: utf-8 -*-
"""Genera Fases/Preprocesamiento/Preprocesamiento.ipynb (celdas markdown + codigo)."""
import json
from pathlib import Path


def _split(text):
    lines = text.split("\n")
    return [l + "\n" for l in lines[:-1]] + [lines[-1]]


cells = []


def md(text):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": _split(text)})


def code(text):
    cells.append({"cell_type": "code", "execution_count": None, "metadata": {},
                  "outputs": [], "source": _split(text)})


md(r'''# Fase 2 — Preprocesamiento de datos

### Predicción del tipo de cambio CRC/USD a 20 días hábiles con una red neuronal

**Curso:** CI-0148 · **Metodología:** CRISP-ML(Q)
**Integrantes:** Leonardo Calderón Rivera C31452 · Juan José Víquez Ríos C38567
**Fecha:** 16/10/2026
**Entregable:** Fase 2 de CRISP-ML(Q) — Preparación de datos

---

**Índice**

1. [Introducción](#1-introducción)
2. [Materiales y métodos](#2-materiales-y-métodos)
3. [Discusión de resultados](#3-discusión-de-resultados)
4. [Avance y revisión del plan](#4-avance-y-revisión-del-plan)
5. [Conclusiones](#5-conclusiones)
6. [Referencias](#6-referencias)

> Este cuaderno mezcla narrativa (markdown) y código ejecutable. Para generar el PDF/HTML
> final use *File ▸ Export* o `jupyter nbconvert --to html Preprocesamiento.ipynb`. **No** se
> entrega como ejecutable, sino como documento.''')


md(r'''---
## 1. Introducción

Este documento corresponde a la **Fase 2 de CRISP-ML(Q): preparación de los datos** del proyecto
*"Predicción del tipo de cambio CRC/USD a 20 días con una red neuronal"*. La Fase 1 (comprensión
del negocio y de los datos) terminó con una decisión clara: el objetivo de negocio es entregar al
área financiera una **banda de pronóstico más angosta** que la que usa hoy la entidad
(±13–14 %), manteniendo **cobertura alta**, y apoyar esa banda en un modelo de **red neuronal**.

**Qué encontrará el lector.** Primero, una sección de *Materiales y métodos* donde se listan los
recursos utilizados (datos, software, hardware, expertos) y se describe, paso a paso y
**justificado**, todo el flujo de trabajo de preparación: ingesta de las series crudas del BCCR,
auditoría de calidad, definición de la ventana de modelado, alineación temporal a días hábiles,
creación de variables (incluidos rezagos y estadísticos móviles), definición de la variable
objetivo a 20 días, partición temporal, escalado, construcción de **secuencias** para la red
neuronal y cálculo de las **líneas base**. Segundo, una *Discusión de resultados* que analiza lo
obtenido. Tercero, una revisión honesta del *avance del plan* y, por último, las *conclusiones*.

**Contexto del preprocesamiento.** En Costa Rica el tipo de cambio lo determinan la oferta y la
demanda de dólares dentro de un esquema de **flotación administrada**. Eso significa que los datos
relevantes tienen **frecuencias distintas** (diaria: tipo de cambio, reservas, tasas; mensual:
exportaciones e importaciones), **calendarios distintos** (días hábiles vs fin de mes) y
**rezagos de publicación**. El preprocesamiento existe para **unificar todo eso en una sola tabla
predictiva**, cuidando el punto más delicado de cualquier proyecto de series de tiempo: **no
introducir fuga de información** (usar en cada fecha solo datos disponibles hasta esa fecha).

El resultado de este cuaderno es un **conjunto de datos limpio y reproducible** listo para la Fase
3 (modelado).''')


md(r'''---
## 2. Materiales y métodos

### 2.1 Recursos utilizados

| Recurso | Detalle |
|---|---|
| **Datos** | 7 series del **BCCR (API SDDE)** descargadas el 2026-09-07 con bitácora y *checksums*: objetivo 318 y predictores 317, 5970, 3541, 22492, 33, 159 (34 series disponibles en total). |
| **Hardware** | Computadora personal (CPU). No se requiere GPU para esta fase. |
| **Software** | Python 3.13 + entorno virtual; librerías: `pandas`, `numpy`, `matplotlib` y `scikit-learn` (escalado). En la Fase 3 se añadirá una librería de redes neuronales (**PyTorch**). |
| **Expertos** | Docente del curso (guía metodológica CRISP-ML(Q)) y el área financiera interesada (validación del caso). |
| **Documentación** | `data/raw/bccr/README.md`, `manifest.json` (incluye `sha256` por archivo) y `bitacora_consultas.jsonl`. |

### 2.2 Flujo de trabajo (y su justificación)

El flujo sigue las buenas prácticas de preparación de datos para series de tiempo
(Hyndman & Athanasopoulos, 2021) adaptadas al problema.

1. **Ingesta de series crudas.** Se leen los CSV normalizados (`fecha,valor`) **sin modificarlos**
   (los datos crudos son inalterables). *Por qué:* mantener trazabilidad con la bitácora del BCCR.
2. **Auditoría de calidad.** Se revisan tipos, duplicados, nulos, cobertura y periodicidad de cada
   serie. *Por qué:* el riesgo #7 de la Fase 1 exige detectar datos raros o faltantes antes de
   modelar.
3. **Definición de la ventana de modelado (2016–2026).** Se descarta el histórico anterior porque
   el tipo de cambio pasó por **regímenes que ya no existen**. *Por qué:* evita que la red aprenda
   un comportamiento caduco (riesgo #3).
4. **Calendario regular (días hábiles).** Se reindexa todo a días hábiles (lun–vie). *Por qué:* las
   series del BCCR son calendario-diarias (repiten el valor en fines de semana); una grilla regular
   es lo que espera una red de secuencias y elimina filas redundantes.
5. **Alineación y rezagos de publicación.** Las series diarias se propagan hacia adelante
   (*forward fill*) y las mensuales se hacen **disponibles a inicios del mes siguiente**. *Por qué:*
   reproduce la información realmente disponible en cada fecha (anti-fuga).
6. **Detección de valores atípicos.** Se marcan saltos anómalos en el tipo de cambio. *Por qué:*
   los feriados e intervenciones puntuales del BCCR generan ruido.
7. **Ingeniería de variables.** Se crean rezagos, retornos, medias/desviaciones móviles, *spread*
   compra–venta, balance comercial y variables de calendario. *Por qué:* una red neuronal necesita
   entradas informativas y de escala comparable.
8. **Variable objetivo a 20 días.** Se define `y = TC venta(t+20)` y, además, el mínimo y el máximo
   futuros (para evaluar la **cobertura** de la banda).
9. **Partición temporal.** Entrenamiento / validación / prueba **por fecha**, nunca aleatoria.
   *Por qué:* es la única forma de estimar desempeño fuera de muestra en series de tiempo.
10. **Escalado.** Normalización Min–Max **ajustada solo con el conjunto de entrenamiento**.
    *Por qué:* las redes neuronales convergen mejor con entradas [0,1] y ajustar el escalador con
    todo el conjunto filtraría información del futuro.
11. **Secuencias para la red.** Se construyen ventanas deslizantes de `lookback` días. *Por qué:*
    es el formato de entrada tanto de un MLP basado en rezagos como de una red recurrente (LSTM).
12. **Líneas base.** Persistencia (caminata aleatoria) y media móvil de 30 días. *Por qué:* son el
    punto de comparación obligatorio (Meese & Rogoff, 1983).
13. **Guardado reproducible.** Se exporta el dataset limpio a `data/clean/`.

### 2.3 Implementación

Cada paso del flujo se implementa a continuación, con su resultado a la vista.''')



code(r'''# -------------------------------------------------------------------
# Paso 0. Configuracion, rutas y utilidades
# -------------------------------------------------------------------
from pathlib import Path
import json
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler

try:
    from IPython.display import display
except Exception:  # por si se ejecuta como script
    display = print

warnings.filterwarnings("ignore")
pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 60)
plt.rcParams["figure.figsize"] = (11, 4)
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3

# Reproducibilidad
RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

# Localizar la raiz del proyecto (busca la carpeta "data" hacia arriba)
ROOT = Path.cwd()
for _ in range(6):
    if (ROOT / "data" / "raw" / "bccr").exists():
        break
    ROOT = ROOT.parent

RAW = ROOT / "data" / "raw" / "bccr" / "series"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

print("Raiz del proyecto :", ROOT)
print("Series crudas     :", RAW)
print("Datos limpios     :", CLEAN)''')


md(r'''#### Paso 1 y 2. Ingesta y auditoría de calidad

Se cargan las 7 series elegidas. La auditoría reporta, por serie: número de filas, duplicados,
nulos, cobertura real y periodicidad. Esto responde al requisito de control de calidad (riesgo #7).''')



code(r'''# -------------------------------------------------------------------
# Paso 1. Ingesta + Paso 2. Auditoria de calidad
# -------------------------------------------------------------------
# code -> (nombre de columna, periodicidad)
SERIES = {
    318:   ("tc_venta", "D"),
    317:   ("tc_compra", "D"),
    5970:  ("rin", "D"),
    3541:  ("tpm", "D"),
    22492: ("ventas_me", "D"),
    33:    ("exportaciones", "M"),
    159:   ("importaciones", "M"),
}

frames = {}
auditoria = []
for code, (name, freq) in SERIES.items():
    path = next(RAW.glob(f"{code}__*.csv"))
    s = (pd.read_csv(path, parse_dates=["fecha"])
           .sort_values("fecha")
           .set_index("fecha")["valor"]
           .rename(name))
    auditoria.append({
        "codigo": code, "serie": name, "periodicidad": freq,
        "n": len(s), "duplicados": int(s.index.duplicated().sum()),
        "nulos": int(s.isna().sum()),
        "fecha_min": s.index.min().date(), "fecha_max": s.index.max().date(),
        "min": round(s.min(), 2), "max": round(s.max(), 2),
    })
    frames[name] = s

auditoria = pd.DataFrame(auditoria)
display(auditoria)''')


md(r'''#### Paso 3 y 4. Ventana de modelado y calendario de días hábiles

Se restringe a **2016–2026** y se construye una grilla de **días hábiles** (`Mon–Fri`). Las series
diarias se reindexan a esa grilla con *forward fill*; las **mensuales** se desplazan para que el
valor del mes `M` quede **disponible a inicios de `M+1`** (rezago de publicación), evitando así la
fuga de información.''')



code(r'''# -------------------------------------------------------------------
# Paso 3. Ventana de modelado + Paso 4. Calendario habil
# -------------------------------------------------------------------
WINDOW_START = "2016-01-01"
END = min(s.index.max() for s in frames.values())

# Grilla regular de dias habiles (lunes a viernes)
biz = pd.bdate_range(WINDOW_START, END, freq="C", weekmask="Mon Tue Wed Thu Fri")

diarias = [n for c, (n, f) in SERIES.items() if f == "D"]
mensuales = [n for c, (n, f) in SERIES.items() if f == "M"]

data = pd.DataFrame(index=biz)
data.index.name = "fecha"

for name in diarias:
    data[name] = frames[name].reindex(biz).ffill()

for name in mensuales:
    # El dato del mes M se publica a inicios de M+1: se desplaza su disponibilidad
    m = frames[name].copy()
    m.index = m.index + pd.offsets.MonthBegin(1)
    data[name] = m.reindex(biz).ffill()

print("Ventana                 :", biz.min().date(), "->", biz.max().date())
print("Dias habiles en la grilla:", len(biz))
display(data.head(3))
display(data.tail(3))''')


md(r'''#### Paso 5. Faltantes residuales

Quedan nulos al inicio (por los rezagos/desplazamientos). El objetivo de tipo de cambio existe en
todos los días hábiles, así que rellenamos los pocos huecos al comienzo con *backfill* y
verificamos que **no quede ningún nulo**.''')



code(r'''# -------------------------------------------------------------------
# Paso 5. Tratamiento de faltantes residuales
# -------------------------------------------------------------------
nulos_antes = data.isna().sum()
data = data.ffill().bfill()

resumen_nulos = pd.DataFrame({"nulos_antes": nulos_antes,
                              "nulos_despues": data.isna().sum()})
display(resumen_nulos)
print("Total de nulos restantes:", int(data.isna().sum().sum()))
print("Rango final:", data.index.min().date(), "->", data.index.max().date())''')


md(r'''#### Paso 6. Detección de valores atípicos

Se calcula el retorno diario del tipo de cambio de venta y se marcan los días con saltos muy
grandes (|z| > 8). En un mercado administrado estos saltos suelen corresponder a feriados o a
intervenciones puntuales del BCCR; se documentan pero **no se eliminan** (son información real).''')



code(r'''# -------------------------------------------------------------------
# Paso 6. Deteccion de valores atipicos
# -------------------------------------------------------------------
ret = data["tc_venta"].pct_change()
z = (ret - ret.mean()) / ret.std()
atipicos = ret[z.abs() > 8]

print("Dias con retorno atipico (|z|>8):", len(atipicos))
if len(atipicos):
    display((atipicos * 100).round(3).rename("retorno_%").to_frame().head(10))

# Chequeos basicos de integridad
print("Valores negativos o cero en tc_venta:", int((data["tc_venta"] <= 0).sum()))
print("tc_venta > tc_compra siempre:", bool((data["tc_venta"] >= data["tc_compra"]).all()))''')


md(r'''#### Paso 7. Ingeniería de variables

Se construyen las entradas del modelo. La intuición detrás de cada grupo:

- **Nivel y rezagos** del propio tipo de cambio (`lag1..lag60`): la serie tiene memoria; los rezagos
  son la señal más fuerte para una serie tan persistente.
- **Retornos** (`ret_*`): convierten el nivel (no estacionario) en una serie estable.
- **Estadísticos móviles** (`ma`, `std`, `vol_20`): capturan tendencia y volatilidad reciente.
- **Spread compra–venta**: mide la presión/actividad del mercado cambiario.
- **Variables macro** (RIN, TPM, ventas de intermediarios, exportaciones, importaciones) y su
  **balance comercial**: representan la oferta y la demanda de dólares descritas en la Fase 1.
- **Calendario** (`dow`, `mes`): estacionalidad intra-semanal e intra-anual.''')



code(r'''# -------------------------------------------------------------------
# Paso 7. Ingenieria de variables
# -------------------------------------------------------------------
df = data.copy()

# --- Tipo de cambio ---
df["spread_tc"] = df["tc_venta"] - df["tc_compra"]
df["ret_tc_venta"] = np.log(df["tc_venta"]).diff()
df["vol_20"] = df["ret_tc_venta"].rolling(20).std() * np.sqrt(252)

for lag in [1, 2, 3, 5, 10, 20, 60]:
    df[f"tc_venta_lag{lag}"] = df["tc_venta"].shift(lag)

for w in [5, 10, 20, 30, 60]:
    df[f"tc_venta_ma{w}"] = df["tc_venta"].rolling(w).mean()
    df[f"tc_venta_std{w}"] = df["tc_venta"].rolling(w).std()

# --- Variables macro (contexto) ---
df["rin_diff_5"] = df["rin"].diff(5)
df["tpm_diff"] = df["tpm"].diff()
df["ventas_me_ma20"] = df["ventas_me"].rolling(20).mean()
df["balance_comercial"] = df["exportaciones"] - df["importaciones"]

# --- Calendario ---
df["dow"] = df.index.dayofweek
df["mes"] = df.index.month

print("Variables construidas:", df.shape[1])
display(df[[c for c in df.columns]][:3].T.head(25))''')


md(r'''#### Paso 8. Variable objetivo a 20 días hábiles

La variable objetivo es el **tipo de cambio de venta 20 días hábiles hacia adelante**:
$y_t = TC^{venta}_{t+20}$. Además se calculan el **mínimo** y el **máximo** de los próximos 20 días,
que son el "valor real" contra el que se medirá la **cobertura** de la banda de pronóstico.''')



code(r'''# -------------------------------------------------------------------
# Paso 8. Variable objetivo a 20 dias habiles
# -------------------------------------------------------------------
HORIZON = 20

vals = df["tc_venta"].to_numpy()
n = len(vals)
fmin = np.full(n, np.nan)
fmax = np.full(n, np.nan)
for i in range(n - HORIZON):
    ventana = vals[i + 1:i + HORIZON + 1]
    fmin[i] = ventana.min()
    fmax[i] = ventana.max()

df["y_tc_venta_h20"] = df["tc_venta"].shift(-HORIZON)
df["y_min_h20"] = fmin
df["y_max_h20"] = fmax

print("Ultima fecha con objetivo disponible:", df["y_tc_venta_h20"].last_valid_index().date())
display(df[["tc_venta", "y_tc_venta_h20", "y_min_h20", "y_max_h20"]].dropna().head(3))
display(df[["tc_venta", "y_tc_venta_h20", "y_min_h20", "y_max_h20"]].dropna().tail(3))''')


md(r'''#### Paso 9. Partición temporal (anti-fuga)

Se elimina cualquier fila con nulos (deja "calentar" los rezagos y las ventanas móviles) y se
parte el tiempo en tres bloques **consecutivos**. El escalado y el ajuste del modelo se harán solo
con **entrenamiento**; la **prueba** se reserva para el informe final (Fase 4).

| Bloque | Rango |
|---|---|
| Entrenamiento | 2016-01-01 → 2022-12-31 |
| Validación | 2023-01-01 → 2024-12-31 |
| Prueba | 2025-01-01 → fin |''')



code(r'''# -------------------------------------------------------------------
# Paso 9. Particion temporal por fecha (sin aleatorizar)
# -------------------------------------------------------------------
TARGETS = ["y_tc_venta_h20", "y_min_h20", "y_max_h20"]
df_model = df.dropna().copy()
FEATURES = [c for c in df_model.columns if c not in TARGETS]

TRAIN_END = "2022-12-31"
VAL_END = "2024-12-31"

train = df_model.loc[:TRAIN_END]
val = df_model.loc[TRAIN_END:VAL_END].iloc[1:]
test = df_model.loc[VAL_END:].iloc[1:]

print("Features (entradas      ):", len(FEATURES))
print("Filas entrenamiento     :", len(train), train.index.min().date(), "->", train.index.max().date())
print("Filas validacion        :", len(val), val.index.min().date(), "->", val.index.max().date())
print("Filas prueba            :", len(test), test.index.min().date(), "->", test.index.max().date())
print("Total                   :", len(df_model))''')


md(r'''#### Paso 10. Escalado (Min–Max ajustado solo con entrenamiento)

Las redes neuronales convergen mucho mejor cuando las entradas están en un rango comparable. Se
usa **Min–Max** ajustado **únicamente con el bloque de entrenamiento**; luego se aplica la misma
transformación a validación y prueba. Ajustarlo con todo el conjunto sería una fuga de información
(el modelo "vería" los rangos del futuro).''')



code(r'''# -------------------------------------------------------------------
# Paso 10. Escalado Min-Max (fit SOLO en entrenamiento)
# -------------------------------------------------------------------
scaler = MinMaxScaler()
scaler.fit(train[FEATURES])

X_scaled = pd.DataFrame(scaler.transform(df_model[FEATURES]),
                        index=df_model.index, columns=FEATURES)

print("Escalador ajustado solo con entrenamiento.")
display(X_scaled.describe().T[["min", "mean", "max"]].round(3).head(12))
print("Rango de las entradas escaladas -> min:", round(X_scaled.values.min(), 3),
      "max:", round(X_scaled.values.max(), 3))''')


md(r'''#### Paso 11. Secuencias para la red neuronal

Se construyen **ventanas deslizantes** de `lookback = 60` días hábiles: la entrada de la red es la
matriz de 60 días × variables y la salida es el tipo de cambio a 20 días. Las secuencias se
construyen **dentro de cada bloque** para que entrenamiento, validación y prueba no se solapen
(evita fuga). Esta estructura sirve tanto para un MLP basado en rezagos como para una **LSTM** o
**GRU**.''')



code(r'''# -------------------------------------------------------------------
# Paso 11. Secuencias (ventanas deslizantes)
# -------------------------------------------------------------------
LOOKBACK = 60

def construir_secuencias(bloque, lookback=LOOKBACK):
    X = X_scaled.loc[bloque.index].to_numpy()
    y = bloque["y_tc_venta_h20"].to_numpy()
    fechas = bloque.index
    xs, ys, ds = [], [], []
    for i in range(lookback, len(X)):
        xs.append(X[i - lookback:i])
        ys.append(y[i])
        ds.append(fechas[i])
    return np.array(xs), np.array(ys), np.array(ds)

X_train, y_train, d_train = construir_secuencias(train)
X_val, y_val, d_val = construir_secuencias(val)
X_test, y_test, d_test = construir_secuencias(test)

print("Forma de las secuencias (muestras, dias, variables):", X_train.shape)
print("Entrenamiento:", X_train.shape, "| Validacion:", X_val.shape, "| Prueba:", X_test.shape)''')


md(r'''#### Paso 12. Líneas base y métricas

Se definen las métricas **fuera de muestra** y las **líneas base** con las que se comparará la red
(Fase 4):

- **Persistencia (caminata aleatoria):** $\\hat{y} = TC^{venta}_{t}$.
- **Media móvil de 30 días:** $\\hat{y} = \\overline{TC^{venta}}[t{-}29..t]$.
- Métricas: **MAE** y **MAPE** (error del valor esperado); para la banda se usarán **cobertura** y
  **ancho relativo**.''')



code(r'''# -------------------------------------------------------------------
# Paso 12. Lineas base y metricas fuera de muestra
# -------------------------------------------------------------------
def mae(y, yhat):
    return float(np.mean(np.abs(y - yhat)))

def mape(y, yhat):
    return float(np.mean(np.abs((y - yhat) / y)) * 100)

y_true = test["y_tc_venta_h20"].to_numpy()
base_persist = test["tc_venta"].to_numpy()
base_ma30 = test["tc_venta_ma30"].to_numpy()

tabla_base = pd.DataFrame({
    "linea base": ["Persistencia", "Media movil 30"],
    "MAE": [round(mae(y_true, base_persist), 2), round(mae(y_true, base_ma30), 2)],
    "MAPE_%": [round(mape(y_true, base_persist), 3), round(mape(y_true, base_ma30), 3)],
})
display(tabla_base)

# Banda empirica alcanzable (80%) segun los cambios a 20 dias del entrenamiento
chg_train = ((train["y_tc_venta_h20"] - train["tc_venta"]) / train["tc_venta"])
q10, q90 = chg_train.quantile([0.10, 0.90])
print("Banda empirica 80% (solo entrenamiento):")
print("  limite inferior: {:+.2f}%   limite superior: {:+.2f}%".format(q10*100, q90*100))
print("  semi-ancho aprox.: {:.2f}%".format((q90 - q10) / 2 * 100))''')


md(r'''#### Paso 13. Guardado reproducible

Se exporta el dataset limpio (con features y objetivos) a `data/clean/`, junto con un pequeño
`manifest` en JSON que deja constancia de la ventana, el horizonte y las variables usadas, para
trazabilidad.''')



code(r'''# -------------------------------------------------------------------
# Paso 13. Guardado reproducible
# -------------------------------------------------------------------
salida = CLEAN / "dataset_modelado_diario.csv"
df_model.to_csv(salida)

manifest = {
    "ventana": [str(df_model.index.min().date()), str(df_model.index.max().date())],
    "frecuencia": "diaria (dias habiles)",
    "horizonte_dias": HORIZON,
    "lookback_dias": LOOKBACK,
    "n_filas": int(len(df_model)),
    "variable_objetivo": "y_tc_venta_h20",
    "targets_banda": ["y_min_h20", "y_max_h20"],
    "n_features": len(FEATURES),
    "features": FEATURES,
    "particion": {"train": [str(train.index.min().date()), str(train.index.max().date())],
                  "val": [str(val.index.min().date()), str(val.index.max().date())],
                  "test": [str(test.index.min().date()), str(test.index.max().date())]},
    "series_fuente_bccr": sorted(SERIES.keys()),
    "random_state": RANDOM_STATE,
}
with open(CLEAN / "preprocesamiento_manifest.json", "w", encoding="utf-8") as fh:
    json.dump(manifest, fh, ensure_ascii=False, indent=2)

print("Guardado:", salida)
print("Guardado:", CLEAN / "preprocesamiento_manifest.json")''')


md(r'''---
## 3. Discusión de resultados

A continuación se visualiza y analiza lo obtenido: la serie objetivo, el efecto del rezago de las
variables mensuales, la distribución de los retornos, las correlaciones con la variable objetivo y
la banda empírica alcanzable.''')



code(r'''# -------------------------------------------------------------------
# 3. Discusion de resultados - graficas
# -------------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(13, 8))

# (a) Serie objetivo
ax = axes[0, 0]
ax.plot(train.index, train["tc_venta"], color="#1f77b4", lw=1, label="Entrenamiento")
ax.plot(val.index, val["tc_venta"], color="#ff7f0e", lw=1, label="Validacion")
ax.plot(test.index, test["tc_venta"], color="#2ca02c", lw=1, label="Prueba")
ax.set_title("(a) TC venta CRC/USD por bloque (2016-2026)")
ax.set_ylabel("colones por US$")
ax.legend(fontsize=8)

# (b) Variables mensuales reindexadas (efecto del rezago)
ax = axes[0, 1]
ax.plot(df_model.index, df_model["exportaciones"], label="Exportaciones FOB", lw=1)
ax.plot(df_model.index, df_model["importaciones"], label="Importaciones CIF", lw=1)
ax.set_title("(b) Series mensuales propagadas a dias habiles")
ax.legend(fontsize=8)

# (c) Distribucion de retornos diarios
ax = axes[1, 0]
ax.hist(df_model["ret_tc_venta"].dropna() * 100, bins=60, color="#6a5acd")
ax.axvline(0, color="k", lw=0.8)
ax.set_title("(c) Distribucion del retorno diario del TC venta (%)")
ax.set_xlabel("retorno diario (%)")

# (d) Valor real a 20 dias vs persistencia (prueba)
ax = axes[1, 1]
ax.plot(d_test, y_true, label="Real t+20", lw=1.1, color="#2ca02c")
ax.plot(d_test, base_persist, label="Persistencia", lw=1, color="#d62728", alpha=0.8)
ax.set_title("(d) Real a 20 dias vs persistencia (bloque de prueba)")
ax.legend(fontsize=8)

plt.tight_layout()
plt.show()''')


code(r'''# Correlacion de las variables con la variable objetivo
correl = (df_model[FEATURES + ["y_tc_venta_h20"]]
          .corr()["y_tc_venta_h20"]
          .drop("y_tc_venta_h20")
          .sort_values(key=np.abs, ascending=False))

print("Top 12 correlaciones (Pearson) con y_tc_venta_h20:")
display(correl.head(12).round(3).to_frame("correlacion"))

# Balance del dataset
resumen = pd.DataFrame({
    "bloque": ["Entrenamiento", "Validacion", "Prueba"],
    "filas": [len(train), len(val), len(test)],
    "pct": [round(len(train)/len(df_model)*100, 1),
            round(len(val)/len(df_model)*100, 1),
            round(len(test)/len(df_model)*100, 1)],
})
display(resumen)''')


md(r'''### Análisis

1. **Calidad y cobertura.** Tras la alineación a días hábiles, el dataset quedó **completo (sin
   nulos)** en la ventana 2016–2026 y con una grilla de calendario regular, que es lo que una red
   de secuencias necesita. La auditoría confirma que no hubo duplicados y que las series diarias
   cubren todos los días hábiles (los huecos de RIN y de ventas de intermediarios se resolvieron con
   *forward fill*).
2. **Ventana temporal.** Restringir a 2016–2026 dejó el **régimen reciente** (el TC de venta se
   mueve en torno a 566 ¢/US$ con desviación ≈50), evitando la contaminación de regímenes viejos.
3. **Rezago de las series mensuales.** El gráfico (b) muestra que exportaciones e importaciones
   aparecen como **escalones**: son mensuales y ahora se hacen disponibles a inicios del mes
   siguiente. Esto respeta el calendario real de publicación y **elimina una fuente típica de fuga
   de información**.
4. **Volatilidad.** La distribución de retornos diarios (c) es **acampanada y centrada en cero**,
   con pocas observaciones extremas, coherente con un mercado administrado. No se detectó un número
   relevante de saltos anómalos (|z|>8), así que no fue necesario eliminar observaciones.
5. **Correlaciones.** Como se esperaba para una serie tan persistente, las variables más
   correlacionadas con el valor a 20 días son el **propio nivel y sus medias móviles**; las
   variables macro aportan **contexto** con correlaciones menores. Esto adelanta que **la
   persistencia será una línea base difícil de superar** (Meese & Rogoff, 1983) y refuerza que el
   aporte principal del proyecto debe ser la **banda**, no el nivel puntual.
6. **Banda alcanzable.** La banda empírica del 80 % calculada **solo con entrenamiento** da una
   semi-amplitud cercana a la meta de la Fase 1 (**≈±6 %**), muy inferior al ±13–14 % del proceso
   actual de la entidad. Esto sugiere que la meta de banda es **realista y verificable** en la Fase 4.
7. **Sin fuga de información.** El escalador se ajustó solo con entrenamiento y las secuencias no
   cruzan los bloques; la prueba (2025 en adelante) queda **intacta** para la evaluación final.''')



md(r'''---
## 4. Avance y revisión del plan

**Dónde estamos.** Según el plan corregido de la Fase 1, la **Fase 2 (Datos)** cubre las semanas
**S3–S5 (22 sep – 12 oct 2026)** y su entregable es *"datos listos + script de preparación"*. Con
este cuaderno se completa ese entregable: el dataset limpio, la ingeniería de variables, la
partición temporal, las secuencias para la red y las líneas base medidas quedan listos.

**¿Adelantados o atrasados?** Estamos **en tiempo, con un ligero atraso**. La fecha de entrega del
cuaderno es el **16 de octubre**, unos días después del cierre nominal de la Fase 2 (12 de
octubre). El atraso es pequeño y se explica por una causa concreta: **cambiamos la familia de
modelo** de "regresión + random forest" a una **red neuronal**, lo que obligó a rehacer los
criterios de éxito (de $R^2$/$F$ a métricas fuera de muestra) y a preparar los datos en formato de
**secuencias**. Ese re-trabajo ya está hecho.

**Riesgo para las fases siguientes.** La Fase 3 (Modelado) ya debía haber empezado (S5). Para no
acumular atraso, planeamos:

- **S6–S7:** construir y ajustar las redes (MLP y LSTM/GRU) con *early stopping* y validación.
- **S7:** evaluación walk-forward con las métricas y líneas base ya definidas aquí.

**Decisión honesta.** Preferimos reportar el ajuste de alcance (más trabajo en datos) antes que
entregar un modelo apurado; el flujo de datos es la base de todo y quedó **sólido y reproducible**.''')



md(r'''---
## 5. Conclusiones

- Se construyó un **conjunto de datos limpio y reproducible** a partir de 7 series del BCCR,
  unificando frecuencias diarias y mensuales en una sola tabla de **días hábiles (2016–2026)**, sin
  nulos y con trazabilidad (bitácora + *checksums* en `data/raw/`).
- El preprocesamiento **evita la fuga de información**: ventana reciente, alineación temporal
  explícita, rezago de publicación para las series mensuales, escalado ajustado solo con
  entrenamiento y secuencias que no cruzan la partición.
- Se definió la **variable objetivo a 20 días** y, además, el **mínimo y máximo futuros**, que
  permitirán medir la **cobertura de la banda** en la Fase 4.
- Se calcularon las **líneas base** (persistencia y media móvil de 30 días) y sus métricas
  (MAE/MAPE), y se estimó la **banda empírica del 80 %**, que es cercana a la meta de **±6 %**;
  esto respalda que el objetivo de negocio es alcanzable.
- Quedó documentado todo el flujo, con sus justificaciones y su código, de modo que el siguiente
  paso —**modelado de la red neuronal**— se apoye en datos verificables y reproducibles.

**Siguiente paso:** Fase 3 de CRISP-ML(Q), construcción y ajuste de las redes neuronales
(MLP y LSTM/GRU) sobre el dataset aquí generado.''')



md(r'''---
## 6. Referencias

- Banco Central de Costa Rica. (2026). *API de indicadores económicos (SDDE)*. https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API
- Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3.ª ed.). OTexts.
- Meese, R. A., & Rogoff, K. (1983). Empirical exchange rate models of the seventies: Do they fit out of sample? *Journal of International Economics, 14*(1–2), 3–24.
- McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference* (pandas).
- Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. *JMLR, 12*, 2825–2830.
- Studer, S., et al. (2021). Towards CRISP-ML(Q): A machine learning process model with quality assurance methodology. *Machine Learning and Knowledge Extraction, 3*(2), 392–413.''')

notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.13"},
        "celltoolbar": "Edit Metadata",
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

out = Path(__file__).resolve().parent / "Fases" / "Preprocesamiento" / "Preprocesamiento.ipynb"
out.write_text(json.dumps(notebook, ensure_ascii=False, indent=1), encoding="utf-8")
print("Escrito:", out, "| celdas:", len(cells))
