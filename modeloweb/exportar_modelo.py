# -*- coding: utf-8 -*-
"""Exporta el modelo final Ridge B para la página web y para Python.

Genera en modeloweb/:
  - modelo_ridge_b.joblib   modelo entrenado (scikit-learn)
  - modelo_ridge_b.json     coeficientes + metadatos
  - predicciones.json       backtest walk-forward por fecha
  - datos_modelo.js         los mismos datos embebidos para la página estática
  - ejemplo_uso.py          ejemplo mínimo de carga en Python

Uso:
  python modeloweb/exportar_modelo.py
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA_PATH = ROOT / "data" / "clean" / "dataset_modelado_diario_v2.csv"

# ---------------------------------------------------------------------
# 1. Datos y features del grupo B
# ---------------------------------------------------------------------
df = pd.read_csv(DATA_PATH, parse_dates=["fecha"]).set_index("fecha").sort_index()
print("Datos:", DATA_PATH, df.shape)

TC_FEATURES = (
    ["ret1", "ret5", "ret20"]
    + [f"tc_lag{l}" for l in [1, 2, 3, 5, 10, 20, 60]]
    + [f"tc_ma{w}" for w in [5, 10, 20, 30, 60]]
    + [f"tc_std{w}" for w in [5, 10, 20, 30, 60]]
    + [f"tc_dist_ma{w}" for w in [5, 10, 20, 30, 60]]
    + ["vol20"]
)
CAL_DOW = ["dow", "sin_dow", "cos_dow"] + [f"dow_{d}" for d in range(1, 5)]
CAL_MONTH = ["month", "sin_doy", "cos_doy", "is_dec_jan"] + [f"month_{m}" for m in range(2, 13)]
CAL_DAY = [
    "day", "doy", "days_to_15", "days_from_15", "td_since_month_start",
    "td_to_month_end", "is_month_start", "is_month_end", "is_15",
]
CAL_HOL = ["days_to_holiday", "days_since_holiday", "is_pre_holiday", "is_post_holiday"]
CAL_ALL = CAL_DOW + CAL_MONTH + CAL_DAY + CAL_HOL
FEATURES = [c for c in (TC_FEATURES + CAL_ALL) if c in df.columns]

H = 20
TARGET = "y_ret"
idx = df.index
pos = pd.Series(np.arange(len(idx)), index=idx)
target_date = pd.Series(
    [idx[i + H] if i + H < len(idx) else pd.NaT for i in range(len(idx))],
    index=idx,
)

def train_indices_for(refit_date):
    """Orígenes con features completas y target realizado antes de refit_date."""
    sub = df[FEATURES + [TARGET]].dropna()
    q = pos.loc[sub.index].values
    td = pd.Series(
        [idx[j + H] if j + H < len(idx) else pd.NaT for j in q],
        index=sub.index,
    )
    ok = (td < pd.Timestamp(refit_date)) & (sub.index < pd.Timestamp(refit_date))
    return sub.index[ok]

def ridge_model():
    return make_pipeline(StandardScaler(), Ridge(alpha=10.0))

def metrics(pred_ret, origins):
    y = df.loc[origins, "y_terminal"].values
    tc0 = df.loc[origins, "tc_venta"].values
    pred = tc0 * np.exp(np.asarray(pred_ret) / 100)
    e = y - pred
    return {
        "n": int(len(origins)),
        "MAE": float(np.mean(np.abs(e))),
        "RMSE": float(np.sqrt(np.mean(e ** 2))),
        "MAPE_pct": float(np.mean(np.abs(e / y)) * 100),
        "sesgo": float(np.mean(e)),
    }

def walk_forward(features, origins, refit_every=40):
    preds = pd.Series(index=origins, dtype=float)
    for start in range(0, len(origins), refit_every):
        r = origins[start]
        block = origins[start:start + refit_every]
        tr = train_indices_for(r)
        model = ridge_model()
        model.fit(df.loc[tr, features], df.loc[tr, TARGET])
        preds.loc[block] = model.predict(df.loc[block, features])
    return preds

# ---------------------------------------------------------------------
# 2. Métricas de validación (las mismas del cuaderno simplificado)
# ---------------------------------------------------------------------
VAL_START, VAL_END = pd.Timestamp("2023-01-02"), pd.Timestamp("2024-12-31")
mask = (df.index >= VAL_START) & (df.index <= VAL_END) & df[TARGET].notna()
val_origins = df.index[mask]
val_origins = pd.DatetimeIndex([d for d in val_origins if target_date[d] <= VAL_END])
val_pred = walk_forward(FEATURES, val_origins, 40)
metricas = metrics(val_pred, val_origins)
print("Validación:", metricas)

# Evaluación 2026 (walk-forward; el modelo se reentrena con el pasado).
mask_2026 = (
    (df.index >= pd.Timestamp("2026-01-01"))
    & (df.index <= pd.Timestamp("2026-12-31"))
    & df[TARGET].notna()
)
origins_2026 = df.index[mask_2026]
origins_2026 = pd.DatetimeIndex([
    d for d in origins_2026
    if target_date[d] <= pd.Timestamp("2026-12-31")
])
pred_2026 = walk_forward(FEATURES, origins_2026, 40)
metricas_2026 = metrics(pred_2026, origins_2026)
metricas_2026_persist = metrics(pd.Series(0.0, index=origins_2026), origins_2026)
print("2026 Ridge B:", metricas_2026)
print("2026 persistencia:", metricas_2026_persist)

# ---------------------------------------------------------------------
# 3. Modelo final: todos los datos con target realizado antes del último dato
# ---------------------------------------------------------------------
last_date = df.index[-1]
last_tc = float(df.loc[last_date, "tc_venta"])
last_features = df.loc[last_date, FEATURES].astype(float).values
if not np.isfinite(last_features).all():
    raise ValueError("La última sesión tiene features incompletas; actualizar el CSV.")

tr_final = train_indices_for(last_date)
model_final = ridge_model()
model_final.fit(df.loc[tr_final, FEATURES], df.loc[tr_final, TARGET])
pred_ret_final = float(model_final.predict(pd.DataFrame([last_features], columns=FEATURES))[0])
tc_previsto = last_tc * np.exp(pred_ret_final / 100)

# Fecha objetivo: 20 sesiones hábiles aproximadas (el dataset termina antes).
target_final = pd.bdate_range(last_date + pd.Timedelta(days=1), periods=H)[-1]

# Rango orientativo del 80 % con residuos de entrenamiento.
train_pred = model_final.predict(df.loc[tr_final, FEATURES])
resid = df.loc[tr_final, TARGET].values - train_pred
q10, q90 = np.quantile(resid, [0.10, 0.90])
rango_lo = last_tc * np.exp((pred_ret_final + q10) / 100)
rango_hi = last_tc * np.exp((pred_ret_final + q90) / 100)

scaler = model_final.named_steps["standardscaler"]
ridge = model_final.named_steps["ridge"]

model_json = {
    "modelo": "Ridge(alpha=10) + StandardScaler",
    "grupo": "B: TC + calendario",
    "features": FEATURES,
    "mean": [float(v) for v in scaler.mean_],
    "scale": [float(v) for v in scaler.scale_],
    "coef": [float(v) for v in ridge.coef_],
    "intercept": float(ridge.intercept_),
    "last_date": str(last_date.date()),
    "last_tc": last_tc,
    "last_features": [float(v) for v in last_features],
    "retorno_previsto_pct": pred_ret_final,
    "tc_previsto": float(tc_previsto),
    "target_date": str(target_final.date()),
    "rango_80_aprox": [float(rango_lo), float(rango_hi)],
    "horizonte_sesiones": H,
    "metricas_validacion": metricas,
    "metricas_2026": {
        "n": int(len(origins_2026)),
        "inicio": str(origins_2026.min().date()),
        "fin": str(origins_2026.max().date()),
        "ridge_b": metricas_2026,
        "persistencia": metricas_2026_persist,
    },
    "n_entrenamiento": int(len(tr_final)),
    "test_sellado": "2025-01-02 en adelante",
    "nota": "20 sesiones hábiles; pronóstico desde el último dato disponible.",
}

with open(HERE / "modelo_ridge_b.json", "w", encoding="utf-8") as f:
    json.dump(model_json, f, ensure_ascii=False, indent=2)

joblib.dump({
    "model": model_final,
    "features": FEATURES,
    "last_date": str(last_date.date()),
    "last_tc": last_tc,
    "last_features": [float(v) for v in last_features],
    "horizonte_sesiones": H,
    "metricas_validacion": metricas,
    "metricas_2026": {
        "n": int(len(origins_2026)),
        "inicio": str(origins_2026.min().date()),
        "fin": str(origins_2026.max().date()),
        "ridge_b": metricas_2026,
        "persistencia": metricas_2026_persist,
    },
}, HERE / "modelo_ridge_b.joblib")

print("Modelo final entrenado con", len(tr_final), "orígenes")
print("Último dato:", last_date.date(), "TC:", last_tc)
print("Retorno previsto:", round(pred_ret_final, 3), "% | TC previsto:", round(tc_previsto, 2))

# ---------------------------------------------------------------------
# 4. Backtest histórico walk-forward por fecha
# ---------------------------------------------------------------------
hist_origins = df[FEATURES + [TARGET]].dropna().index
hist_origins = hist_origins[hist_origins >= pd.Timestamp("2017-01-01")]

filas = []
for start in range(0, len(hist_origins), 20):
    r = hist_origins[start]
    block = hist_origins[start:start + 20]
    tr = train_indices_for(r)
    if len(tr) < 200:
        continue
    m = ridge_model()
    m.fit(df.loc[tr, FEATURES], df.loc[tr, TARGET])
    preds = m.predict(df.loc[block, FEATURES])
    for d, pr in zip(block, preds):
        tc0 = float(df.loc[d, "tc_venta"])
        pred_tc = tc0 * np.exp(float(pr) / 100)
        pos_i = int(pos.loc[d])
        tgt = idx[pos_i + H] if pos_i + H < len(idx) else None
        real = df.loc[d, "y_terminal"]
        real = float(real) if pd.notna(real) else None
        error = (real - pred_tc) if real is not None else None
        error_pct = (abs(error) / real * 100) if real else None
        filas.append({
            "fecha": str(d.date()),
            "tc_actual": round(tc0, 2),
            "retorno_pct": round(float(pr), 3),
            "tc_previsto": round(pred_tc, 2),
            "fecha_objetivo": str(tgt.date()) if tgt is not None else None,
            "tc_real": round(real, 2) if real is not None else None,
            "error": round(error, 2) if error is not None else None,
            "error_pct": round(error_pct, 2) if error_pct is not None else None,
            # La prueba se define por la fecha del OBJETIVO, no por el origen.
            # Un origen de dic-2024 puede tener su t+20 en ene-2025.
            "test": bool(tgt is not None and tgt >= pd.Timestamp("2025-01-02")),
        })

with open(HERE / "predicciones.json", "w", encoding="utf-8") as f:
    json.dump(filas, f, ensure_ascii=False, indent=1)

# Archivo JS con los datos embebidos: permite abrir index.html desde file://
with open(HERE / "datos_modelo.js", "w", encoding="utf-8") as f:
    f.write("window.MODELO = ")
    json.dump(model_json, f, ensure_ascii=False)
    f.write(";\nwindow.PREDICCIONES = ")
    json.dump(filas, f, ensure_ascii=False)
    f.write(";\n")

print("Predicciones históricas:", len(filas))
print("Archivos escritos en:", HERE)
