# -*- coding: utf-8 -*-
"""Ejemplo mínimo para usar el modelo exportado desde Python.

Ejecutar desde la carpeta modeloweb/:
    python ejemplo_uso.py

Requiere: joblib, numpy, scikit-learn.
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent

# `modelo_ridge_b.joblib` contiene el pipeline (StandardScaler + Ridge),
# la lista de features, el último TC y el vector de features del último dato.
bundle = joblib.load(HERE / "modelo_ridge_b.joblib")
model = bundle["model"]
features = bundle["features"]
last_features = bundle["last_features"]
last_tc = bundle["last_tc"]

# Predicción del retorno logarítmico a 20 sesiones (en %).
pred_ret = float(model.predict(pd.DataFrame([last_features], columns=features))[0])

# Conversión a colones.
tc_previsto = last_tc * np.exp(pred_ret / 100)

print("Último dato      :", bundle["last_date"])
print("TC actual        :", round(last_tc, 2))
print("Retorno previsto :", round(pred_ret, 3), "%")
print("TC previsto t+20 :", round(tc_previsto, 2))
print("Features usadas  :", len(features))
print("MAE validación   :", round(bundle["metricas_validacion"]["MAE"], 2))
m26 = bundle.get("metricas_2026", {}).get("ridge_b")
if m26:
    print("MAE 2026         :", round(m26["MAE"], 2))
