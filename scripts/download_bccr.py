#!/usr/bin/env python3
"""Descarga series del BCCR (API SDDE) con UNA petición HTTP por indicador.

Fuente oficial:
  https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API

Autenticación: cabecera `Authorization: Bearer <TOKEN>` (token desde env,
nunca se imprime ni se guarda). Nombres de variable aceptados, en orden:
  tokenBCCR   (PowerShell: $env:tokenBCCR)
  BCCR_API_KEY
  TOKEN_BCCR

HTTP usado por cada serie:
  GET {base}/indicadoresEconomicos/{codigo}/series
      ?fechaInicio=yyyy/mm/dd&fechaFin=yyyy/mm/dd&idioma=es
  Headers: Authorization: Bearer <token> | Accept: application/json
           User-Agent: navegador (el gateway BCCR rechaza con 403 los UA genéricos)

  Respuesta: {"estado":true,
              "datos":[{"codigoIndicador":317,"nombreIndicador":"Tipo cambio compra",
                        "series":[{"fecha":"1983-01-01","valorDatoPorPeriodo":"..."}, ...]}]}

Observación (verificada el 2026-09-07): la API acepta el rango completo del
indicador en una sola llamada (p. ej. 317, diaria 1983-01-01..2026-09-07 = 15.956
puntos en 1 request). Por eso este script hace 1 GET por indicador en lugar de
partir por año. Si alguna serie fallara por tamaño, hay un plan B que pagina por
ventanas <= MAX_RANGE_DAYS según la periodicidad.

Catálogo completo (snapshot, opcional):
  GET {base}/indicadoresEconomicos/descargar?idioma=es   (archivo Excel)

Salida:
  data/raw/bccr/catalogo/indicadores-economicos_<fecha>.xlsx
  data/raw/bccr/series/raw/<codigo>.json                 respuesta cruda (observaciones)
  data/raw/bccr/series/<codigo>__<slug>.csv              serie normalizada (fecha,valor)
  data/raw/bccr/manifest.json                            resumen por indicador + checksums
  data/raw/bccr/bitacora_consultas.jsonl                 una línea JSON por petición HTTP

Uso:
  python download_bccr.py            # descarga todo
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request

BASE_URL = "https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API"
ENV_TOKEN_NAMES = ("tokenBCCR", "BCCR_API_KEY", "TOKEN_BCCR")
TODAY = dt.date.today().isoformat()

# Plan B (solo si la API rechaza el rango completo): ventana máxima por periodicidad.
MAX_RANGE_DAYS = {
    "Diaria": 366,
    "Semanal": 366 * 5,
    "Mensual": 366 * 30,
    "Trimestral": 366 * 120,
    "Semestral": 366 * 200,
    "Anual": 366 * 200,
}
SLEEP_BETWEEN_REQUESTS_S = 1.5
RETRY_ATTEMPTS = 3

# ---------------------------------------------------------------------------
# Registro de series a bajar.
#  code: código del indicador en la API BCCR
#  label: identificador corto para nombre de archivo
#  nombre: nombre oficial según el catálogo BCCR (busqueda en catálogo 2026-09-07)
#  periodicidad / unidad: según catálogo BCCR
#  desde: inicio del rango consultado (la API devuelve desde el primer dato de la serie)
#  por_que: utilidad de la variable para modelar/predictir el tipo de cambio CRC/USD
# ---------------------------------------------------------------------------
SERIES = [
    # ---------------- Diarias: mercado cambiario y liquidez ----------------
    dict(code=317, label="tipo_cambio_compra", nombre="Tipo cambio compra", periodicidad="Diaria", unidad="colones por US$", desde="1980-01-01",
         por_que="Tipo de cambio de compra del dólar (referencia MIF). Es la variable objetivo o su insumo directo."),
    dict(code=318, label="tipo_cambio_venta", nombre="Tipo cambio venta", periodicidad="Diaria", unidad="colones por US$", desde="1980-01-01",
         por_que="Tipo de cambio de venta del dólar. Spread compra/venta refleja presiones del mercado cambiario."),
    dict(code=333, label="euro_referencia", nombre="Euro", periodicidad="Diaria", unidad="referencia EUR (BCCR)", desde="1999-01-01",
         por_que="Tipo de cambio de referencia del euro: captura movimientos de divisas distintas del USD que afectan flujos."),
    dict(code=423, label="tasa_basica_pasiva", nombre="Tasa básica pasiva (TBP)", periodicidad="Diaria", unidad="%", desde="1990-01-01",
         por_que="Costo del dinero en colones; diferencial con tasas en USD define el incentivo a dolarizar o desdolarizar (carry)."),
    dict(code=3541, label="tasa_politica_monetaria", nombre="Tasa de política monetaria (TPM)", periodicidad="Diaria", unidad="%", desde="2010-01-01",
         por_que="Postura del BCCR. Cambios de TPM anticipan movimientos del tipo de cambio vía diferencial de tasas."),
    dict(code=5970, label="reservas_internacionales_netas", nombre="Reservas internacionales netas del banco central", periodicidad="Diaria", unidad="millones de US$", desde="2006-01-01",
         por_que="RIN: colchón con que el BCCR interviene el mercado. Caídas sostenidas anticipan depreciación."),
    dict(code=3324, label="monex_monto_negociado", nombre="Mercado organizado negociación moneda extranjera (MONEX)", periodicidad="Diaria", unidad="millones de US$", desde="1994-01-01",
         por_que="Volumen negociado en el mercado de divisas: mide oferta/demanda real y actividad del mercado cambiario."),
    dict(code=90693, label="pasivos_bccr_me_residentes", nombre="Pasivos del BCCR en moneda extranjera con residentes", periodicidad="Diaria", unidad="millones de US$", desde="2006-01-01",
         por_que="Captaciones del BCCR en dólares (esterilización). Nivel alto = exceso de dólares que el banco absorbe."),
    dict(code=22490, label="compras_me_intermediarios", nombre="Compras de moneda extranjera de los intermediarios cambiarios", periodicidad="Diaria", unidad="millones de US$", desde="2004-01-01",
         por_que="Compras diarias de divisas por los intermediarios: lado de la oferta (exportadores, remesas, turismo)."),
    dict(code=22492, label="ventas_me_intermediarios", nombre="Ventas de moneda extranjera de los intermediarios cambiarios", periodicidad="Diaria", unidad="millones de US$", desde="2004-01-01",
         por_que="Ventas diarias de divisas: lado de la demanda (importadores, gobierno). Neto compra-venta presiona el TC."),
    dict(code=22860, label="costo_liquidez_sesion", nombre="Costo promedio de liquidez sesión", periodicidad="Diaria", unidad="%", desde="2015-01-01",
         por_que="Tasa efectiva del Mercado Integrado de Liquidez (MIL). Ancla de tasas de muy corto plazo en colones."),
    dict(code=25579, label="subastas_inyeccion", nombre="Subastas inyección (MIL)", periodicidad="Diaria", unidad="millones de colones", desde="2015-01-01",
         por_que="Inyección de liquidez del BCCR: indica cuánta moneda nacional se provee, presión sobre el TC."),
    dict(code=25580, label="subastas_contraccion", nombre="Subastas contracción (MIL)", periodicidad="Diaria", unidad="millones de colones", desde="2015-01-01",
         por_que="Contracción de liquidez (esterilización) del BCCR: señal de manejo monetario y del exceso de colones/dólares."),
    dict(code=22268, label="intervencion_tc_compra_limite_inferior", nombre="Intervención al tipo de cambio de compra (límite inferior)", periodicidad="Diaria", unidad="colones por US$", desde="2010-01-01",
         por_que="Límite inferior de la banda de intervención del BCCR: umbral en que el banco compra dólares."),
    dict(code=22269, label="intervencion_tc_venta_limite_superior", nombre="Intervención al tipo de cambio de venta (límite superior)", periodicidad="Diaria", unidad="colones por US$", desde="2010-01-01",
         por_que="Límite superior de la banda: umbral en que el BCCR vende dólares y techo esperado del TC."),
    # ---------------- Mensuales: actividad, precios, comercio, dinero ----------------
    dict(code=33, label="exportaciones_fob", nombre="Exportaciones FOB", periodicidad="Mensual", unidad="millones de US$", desde="1990-01-01",
         por_que="Exportaciones de bienes: principal fuente estructural de oferta de dólares."),
    dict(code=159, label="importaciones_cif", nombre="Importaciones CIF", periodicidad="Mensual", unidad="millones de US$", desde="1990-01-01",
         por_que="Importaciones: principal fuente de demanda de dólares. Diferencia con exportaciones anticipa presión cambiaria."),
    dict(code=40933, label="importaciones_combustibles", nombre="Importaciones de combustibles (categoría económica)", periodicidad="Mensual", unidad="millones de US$", desde="1996-01-01",
         por_que="Factura petrolera: golpe directo a la demanda de dólares y a la inflación importada."),
    dict(code=98404, label="ipc", nombre="Índice de Precios al Consumidor (IPC) general", periodicidad="Mensual", unidad="índice", desde="2009-01-01",
         por_que="Inflación local vs. externa (PPA): diferencial de inflación es determinante clásico del tipo de cambio."),
    dict(code=84990, label="expectativas_inflacion", nombre="Expectativas de inflación a 12 meses", periodicidad="Mensual", unidad="%", desde="2016-01-01",
         por_que="Expectativas del mercado: anclan el diferencial de tasas reales y por tanto el TC esperado."),
    dict(code=1362, label="emision_monetaria", nombre="Emisión monetaria", periodicidad="Mensual", unidad="millones de colones", desde="1990-01-01",
         por_que="Dinero emitido por el BCCR. Crecimiento por encima de la demanda de dinero presiona depreciación."),
    dict(code=1445, label="medio_circulante_m1", nombre="Medio circulante (M1)", periodicidad="Mensual", unidad="millones de colones", desde="1990-01-01",
         por_que="Efectivo + depósitos a la vista en colones: medida de demanda de dinero nacional."),
    dict(code=1452, label="liquidez_moneda_nacional_m2", nombre="Liquidez moneda nacional (M2)", periodicidad="Mensual", unidad="millones de colones", desde="1990-01-01",
         por_que="Agregado monetario amplio en colones: exceso de liquidez local presiona el mercado cambiario."),
    dict(code=1450, label="liquidez_total_m3", nombre="Liquidez total (M3)", periodicidad="Mensual", unidad="millones de colones", desde="1990-01-01",
         por_que="Liquidez total del sistema. Combinada con M2 permite ver la dolarización del ahorro."),
    dict(code=1481, label="cuasidinero_me", nombre="Cuasidinero moneda extranjera", periodicidad="Mensual", unidad="millones de US$", desde="1990-01-01",
         por_que="Depósitos en dólares del sector privado: refleja preferencia por dólares (dolarización de cartera)."),
    dict(code=313, label="reservas_brutas", nombre="Reservas brutas del Banco Central", periodicidad="Mensual", unidad="millones de US$", desde="1990-01-01",
         por_que="Nivel bruto de reservas: capacidad de pago externo y de intervención del BCCR."),
    # ---------------- Trimestrales: balanza de pagos ----------------
    dict(code=20, label="inversion_directa_bp_mbp5", nombre="Inversión directa (balanza de pagos, MBP5)", periodicidad="Trimestral", unidad="millones de US$", desde="1999-01-01",
         por_que="IED histórica (MBP5, hasta 2015): entrada estable de capital y de dólares por inversión productiva."),
    dict(code=23145, label="ied_economia_declarante", nombre="Inversión directa en la economía declarante", periodicidad="Trimestral", unidad="millones de US$", desde="2005-01-01",
         por_que="IED total que ingresa al país (nueva inversión/reinversión): oferta de dólares de largo plazo."),
    dict(code=24081, label="ied_contraccion_neta_pasivos", nombre="Inversión directa, contracción neta de pasivos", periodicidad="Trimestral", unidad="millones de US$", desde="2005-01-01",
         por_que="IED en la cuenta financiera (MBP6): captura el ingreso neto de inversión extranjera directa."),
    dict(code=24011, label="viajes_mbp6", nombre="Viajes (balanza de pagos MBP6)", periodicidad="Trimestral", unidad="millones de US$", desde="2005-01-01",
         por_que="Turismo/viajes en cuenta corriente (una de las dos columnas ingresos-pagos; CR es receptora neta de divisas por turismo)."),
    dict(code=24024, label="viajes_mbp6", nombre="Viajes (balanza de pagos MBP6)", periodicidad="Trimestral", unidad="millones de US$", desde="2005-01-01",
         por_que="Contraparte del rubro Viajes (ingresos vs pagos por turismo). El par 24011/24024 cubre las dos direcciones del flujo."),
    dict(code=24053, label="remesas_trabajadores_mbp6", nombre="Remesas de trabajadores (balanza de pagos MBP6)", periodicidad="Trimestral", unidad="millones de US$", desde="2005-01-01",
         por_que="Remesas recibidas/enviadas (cuenta corriente): flujo de dólares estable y contracíclico."),
    dict(code=24057, label="remesas_trabajadores_mbp6", nombre="Remesas de trabajadores (balanza de pagos MBP6)", periodicidad="Trimestral", unidad="millones de US$", desde="2005-01-01",
         por_que="Contraparte del rubro remesas (ingresos vs egresos). El par 24053/24057 cubre ambas direcciones."),
    dict(code=91115, label="importacion_combustibles_trim", nombre="Importación de combustibles", periodicidad="Trimestral", unidad="millones de US$", desde="1999-01-01",
         por_que="Versión trimestral de la factura petrolera dentro del comercio exterior."),
]


def get_token() -> str:
    for name in ENV_TOKEN_NAMES:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    print(
        "ERROR: no se encontró el token del BCCR. Defina la variable de entorno "
        "tokenBCCR (PowerShell: $env:tokenBCCR = '...') o BCCR_API_KEY.",
        file=sys.stderr,
    )
    sys.exit(2)


def http_headers(token: str) -> dict:
    # El gateway del BCCR responde 403 a User-Agents genéricos (p. ej. Python-urllib);
    # se usa un User-Agent de navegador. El token viaja solo en Authorization.
    return {
        "Authorization": "Bearer " + token,
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    }


def http_get(url: str, token: str, timeout: int = 180) -> tuple[int, bytes]:
    """GET devolviendo (status, body). Reintenta ante 429 (Retry-After/backoff) y ante
    errores de red transitorios (URLError: DNS, conexión, timeout)."""
    request = urllib.request.Request(url, headers=http_headers(token))
    for attempt in range(RETRY_ATTEMPTS):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            if error.code == 429:
                retry_after = error.headers.get("Retry-After") if error.headers else None
                wait = int(retry_after) if retry_after and retry_after.isdigit() else 20 * (attempt + 1)
                print(f"    429 -> espera {wait}s (petición: {url})", file=sys.stderr)
                time.sleep(wait)
                continue
            return error.code, error.read()
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            wait = 5 * (attempt + 1)
            print(f"    error de red -> reintento en {wait}s (petición: {url})", file=sys.stderr)
            time.sleep(wait)
            continue
    return 408, b""


def iso_to_bccr(iso_date: str) -> str:
    return iso_date.replace("-", "/")


def parse_value(raw) -> float | None:
    if isinstance(raw, (int, float)):
        return float(raw)
    text = str(raw).strip()
    if not text:
        return None
    if "," in text:
        text = text.replace(".", "").replace(",", ".")
    try:
        value = float(text)
    except ValueError:
        return None
    return value if value >= 0 else None


def chunk_range(fecha_inicio: str, fecha_fin: str, max_days: int):
    start = dt.date.fromisoformat(fecha_inicio)
    end = dt.date.fromisoformat(fecha_fin)
    step = dt.timedelta(days=max_days - 1)
    cursor = start
    while cursor <= end:
        window_end = min(cursor + step, end)
        yield cursor.isoformat(), window_end.isoformat()
        cursor = window_end + dt.timedelta(days=1)


def fetch_series_one_shot(code: int, token: str, desde: str, hasta: str, bitacora) -> tuple[list[dict], str]:
    """Un GET con todo el rango. Si la API lo rechaza (400), pagina por periodicidad (plan B)."""
    url = (
        f"{BASE_URL}/indicadoresEconomicos/{code}/series"
        f"?fechaInicio={iso_to_bccr(desde)}&fechaFin={iso_to_bccr(hasta)}&idioma=es"
    )
    status, body = http_get(url, token)
    if status == 200:
        payload = json.loads(body.decode("utf-8"))
        observations: list[dict] = []
        nombre = ""
        if payload.get("estado") and isinstance(payload.get("datos"), list):
            for item in payload["datos"]:
                if str(item.get("codigoIndicador")) == str(code):
                    nombre = item.get("nombreIndicador") or ""
                    series = item.get("series")
                    if isinstance(series, list):
                        observations.extend(series)
        bitacora.append({
            "ts": dt.datetime.now(dt.timezone.utc).isoformat(),
            "codigo": code,
            "url": url,
            "http_status": status,
            "bytes": len(body),
            "puntos": len(observations),
            "plan": "un_solo_get",
        })
        return observations, nombre

    # Plan B: la API no aceptó el rango completo; pagina por ventanas de periodicidad.
    if status != 200:
        print(f"    plan B para {code}: HTTP {status} en rango completo", file=sys.stderr)
    # periodicidad conocida por registro; buscar en SERIES
    periodicidad = next((s["periodicidad"] for s in SERIES if s["code"] == code), "Diaria")
    max_days = MAX_RANGE_DAYS.get(periodicidad, 366)
    observations = []
    nombre = ""
    for win_inicio, win_fin in chunk_range(desde, hasta, max_days):
        url = (
            f"{BASE_URL}/indicadoresEconomicos/{code}/series"
            f"?fechaInicio={iso_to_bccr(win_inicio)}&fechaFin={iso_to_bccr(win_fin)}&idioma=es"
        )
        status, body = http_get(url, token)
        puntos = 0
        if status == 200:
            payload = json.loads(body.decode("utf-8"))
            if payload.get("estado") and isinstance(payload.get("datos"), list):
                for item in payload["datos"]:
                    if str(item.get("codigoIndicador")) == str(code):
                        nombre = item.get("nombreIndicador") or ""
                        series = item.get("series")
                        if isinstance(series, list):
                            puntos = len(series)
                            observations.extend(series)
        bitacora.append({
            "ts": dt.datetime.now(dt.timezone.utc).isoformat(),
            "codigo": code,
            "url": url,
            "http_status": status,
            "bytes": len(body),
            "puntos": puntos,
            "plan": "paginado",
        })
        time.sleep(SLEEP_BETWEEN_REQUESTS_S + random.uniform(0, 0.5))
    return observations, nombre


def write_csv(path: str, observations: list[dict]) -> dict:
    """fecha,valor deduplicado (por fecha gana el último) y ordenado. Devuelve estadísticas."""
    rows: dict[str, float] = {}
    for point in observations:
        fecha = point.get("fecha", "")
        valor = parse_value(point.get("valorDatoPorPeriodo"))
        if isinstance(fecha, str) and fecha and valor is not None:
            rows[fecha] = valor
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["fecha", "valor"])
        for fecha in sorted(rows):
            writer.writerow([fecha, f"{rows[fecha]:.8f}".rstrip("0").rstrip(".")])
    fechas = sorted(rows)
    return {
        "filas": len(rows),
        "fechaMin": fechas[0] if fechas else None,
        "fechaMax": fechas[-1] if fechas else None,
    }


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_") or "sin_nombre"


def main() -> None:
    # Filtro opcional: solo descargar estos códigos (ej.: python download_bccr.py 24011,24024 23145)
    solo = []
    for raw in sys.argv[1:]:
        for parte in raw.split(","):
            parte = parte.strip()
            if parte.isdigit():
                solo.append(int(parte))
    series = [s for s in SERIES if not solo or s["code"] in solo]
    if solo:
        faltantes = [c for c in solo if c not in {s["code"] for s in SERIES}]
        if faltantes:
            print(f"AVISO: códigos no registrados: {faltantes}", file=sys.stderr)

    root = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "raw", "bccr"))
    os.makedirs(os.path.join(root, "series", "raw"), exist_ok=True)

    token = get_token()
    print(f"Destino   : {root}")
    print(f"Fecha     : {TODAY}")
    print(f"Indicadores: {len(series)} -> 1 GET por indicador (rango completo)")
    print("=" * 72)

    bitacora_path = os.path.join(root, "bitacora_consultas.jsonl")
    bitacora = []
    if os.path.exists(bitacora_path):
        with open(bitacora_path, encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if line:
                    try:
                        bitacora.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
    manifest_series = []

    for serie in series:
        code = serie["code"]
        print(f"\n[{code}] {serie['nombre']} ({serie['periodicidad']}) desde {serie['desde']}")
        observations, nombre_oficial = fetch_series_one_shot(code, token, serie["desde"], TODAY, bitacora)
        if not observations:
            print("    sin datos en el rango")
            continue
        name = nombre_oficial or serie["nombre"]
        raw_path = os.path.join(root, "series", "raw", f"{code}.json")
        csv_path = os.path.join(root, "series", f"{code}__{slug(serie['label'])}.csv")
        with open(raw_path, "w", encoding="utf-8") as handle:
            json.dump(
                {
                    "codigo": code,
                    "nombre": name,
                    "retrievedAt": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "source": "BCCR SDDE API",
                    "urlTemplate": (
                        f"{BASE_URL}/indicadoresEconomicos/{code}/series"
                        "?fechaInicio=yyyy/mm/dd&fechaFin=yyyy/mm/dd&idioma=es"
                    ),
                    "observaciones": observations,
                },
                handle,
                ensure_ascii=False,
            )
        stats = write_csv(csv_path, observations)
        with open(raw_path, "rb") as handle:
            sha = hashlib.sha256(handle.read()).hexdigest()
        print(f"    {name} | {stats['filas']} pts | {stats['fechaMin']}..{stats['fechaMax']}")
        manifest_series.append({
            **serie,
            "nombre": name,
            "filasCsv": stats["filas"],
            "fechaMin": stats["fechaMin"],
            "fechaMax": stats["fechaMax"],
            "archivoRaw": f"series/raw/{code}.json",
            "archivoCsv": f"series/{code}__{slug(serie['label'])}.csv",
            "sha256Raw": sha,
        })
        time.sleep(SLEEP_BETWEEN_REQUESTS_S + random.uniform(0, 0.5))

    with open(bitacora_path, "w", encoding="utf-8") as handle:
        for line in bitacora:
            handle.write(json.dumps(line, ensure_ascii=False) + "\n")

    # Reconstruye el manifest desde disco: cubre todas las series ya descargadas
    # (no solo las de esta corrida), de modo que re-ejecutar con filtro no lo borre.
    manifest_series = []
    series_dir = os.path.join(root, "series")
    registro_por_codigo = {s["code"]: s for s in SERIES}
    for csv_name in sorted(os.listdir(series_dir)):
        if not csv_name.endswith(".csv"):
            continue
        csv_path = os.path.join(series_dir, csv_name)
        code = int(csv_name.split("__")[0])
        filas = 0
        fecha_min = fecha_max = None
        with open(csv_path, encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            for row in reader:
                if filas == 0:
                    fecha_min = row["fecha"]
                fecha_max = row["fecha"]
                filas += 1
        if filas == 0:
            continue  # CSV vacío (solo cabecera): no se documenta
        raw_path = os.path.join(root, "series", "raw", f"{code}.json")
        sha = ""
        if os.path.exists(raw_path):
            with open(raw_path, "rb") as handle:
                sha = hashlib.sha256(handle.read()).hexdigest()
        reg = registro_por_codigo.get(code, {})
        manifest_series.append({
            "codigo": code,
            "nombre": reg.get("nombre") or csv_name.split("__")[1].replace("_", " "),
            "periodicidad": reg.get("periodicidad"),
            "unidad": reg.get("unidad"),
            "por_que": reg.get("por_que"),
            "desde": reg.get("desde"),
            "filasCsv": filas,
            "fechaMin": fecha_min,
            "fechaMax": fecha_max,
            "archivoRaw": f"series/raw/{code}.json",
            "archivoCsv": csv_name,
            "sha256Raw": sha,
        })

    manifest = {
        "fuente": "Banco Central de Costa Rica - API pública SDDE",
        "fechaConsulta": TODAY,
        "baseUrl": BASE_URL,
        "auth": "Authorization: Bearer <token> (variable de entorno tokenBCCR). El token no se almacena en estos archivos.",
        "http": "GET con Accept: application/json y User-Agent de navegador (el gateway 403 sin él).",
        "estrategia": "1 peticion HTTP por indicador con el rango completo desde=desdeHasta=hoy "
                      "(la API devuelve el historico completo en una sola llamada).",
        "series": manifest_series,
    }
    with open(os.path.join(root, "manifest.json"), "w", encoding="utf-8") as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
    print("\nListo.")
    print(f"Bitácora : {bitacora_path}  ({len(bitacora)} peticiones HTTP en bitácora)")


if __name__ == "__main__":
    main()
