import pandas as pd, numpy as np, os

base = os.path.join("data", "raw", "bccr", "series")
files = {
    "318 Tipo cambio venta": "318__tipo_cambio_venta.csv",
    "317 Tipo cambio compra": "317__tipo_cambio_compra.csv",
    "5970 RIN": "5970__reservas_internacionales_netas.csv",
    "3541 TPM": "3541__tasa_politica_monetaria.csv",
    "22492 Ventas ME intermediarios": "22492__ventas_me_intermediarios.csv",
    "33 Exportaciones FOB": "33__exportaciones_fob.csv",
    "159 Importaciones CIF": "159__importaciones_cif.csv",
}

def stats(s, label):
    s = s.dropna()
    return {
        "serie": label, "n": len(s),
        "min": round(s.min(), 2), "p25": round(s.quantile(.25), 2),
        "mediana": round(s.median(), 2), "media": round(s.mean(), 2),
        "p75": round(s.quantile(.75), 2), "max": round(s.max(), 2),
        "desv": round(s.std(), 2),
    }

rows_all, rows_win = [], []
for label, f in files.items():
    df = pd.read_csv(os.path.join(base, f), parse_dates=["fecha"]).set_index("fecha")["valor"].sort_index()
    rows_all.append(stats(df, label))
    win = df.loc["2016-01-01":"2026-12-31"]
    rows_win.append(stats(win, label))

print("=== TODO EL HISTORICO ===")
print(pd.DataFrame(rows_all).to_string(index=False))
print()
print("=== VENTANA 2016-2026 ===")
print(pd.DataFrame(rows_win).to_string(index=False))

# cobertura / faltantes / periodicidad del objetivo
tc = pd.read_csv(os.path.join(base, "318__tipo_cambio_venta.csv"), parse_dates=["fecha"]).set_index("fecha")["valor"].sort_index()
tc16 = tc.loc["2016-01-01":]
rango = pd.date_range(tc16.index.min(), tc16.index.max(), freq="D")
habiles = tc16.index[tc16.index.dayofweek < 5]
print("\nTC venta 2016-: filas=%d, rango calendario=%d, faltantes calendario=%d" % (len(tc16), len(rango), len(rango) - len(tc16)))
print("dias habiles (lun-vie) en rango:", len(pd.bdate_range(tc16.index.min(), tc16.index.max())))
print("primer dia 2016:", tc16.index.min().date(), "ultimo:", tc16.index.max().date())
print("valores del fin de semana repetidos:", (tc16.asfreq('D').ffill().diff().fillna(0)==0).mean().round(3))
print("n meses distintos:", tc16.index.to_period('M').nunique())
