#!/usr/bin/env python3
"""Genera data/raw/bccr/README.md a partir de data/raw/bccr/manifest.json.

Documentación reproducible de cómo se consultó el BCCR y utilidad de cada serie
para predecir el tipo de cambio CRC/USD. Ejecutar:
    python generate_docs_bccr.py
"""

from __future__ import annotations

import datetime as dt
import json
import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data", "raw", "bccr"))

# Notas puntuales por código (disambiguación de pares de balanza de pagos y series discontinuas).
NOTAS = {
    24011: "Ingresos (crédito) por viajes/turismo. **Es la serie útil**: divisas que entran por turismo. "
            "El par (24011/24024) se identificó por magnitud (CR es receptora neta).",
    24024: "Egresos (débito) por viajes al exterior (gasto de residentes). Contraparte del par.",
    24053: "Remesas de trabajadores **recibidas** (ingreso). Par identificado por magnitud.",
    24057: "Remesas de trabajadores **enviadas** (egreso). Contraparte del par.",
    20:    "Metodología MBP5: la serie termina en 2015. Para IED vigente usar 23145 y/o 24081 (MBP6).",
    23145: "IED total que ingresa a la economía (MBP6 / enfoque por sector).",
    24081: "IED en cuenta financiera MBP6 (contracción neta de pasivos = ingreso neto de IED).",
    3324:  "Serie discontinua: MONEX operó hasta 2015 (fue sustituido por el MIF). Último dato 2015-03.",
    22268: "Banda de intervención del BCCR vigente hasta enero 2015. Desde entonces el BCCR interviene "
            "con subastas (ver 25579/25580).",
    22269: "Idem banda superior.",
}

ORDEN_PERIODICIDAD = {"Diaria": 0, "Semanal": 1, "Mensual": 2, "Trimestral": 3, "Semestral": 4, "Anual": 5}


def nota(codigo: int, serie: dict) -> str:
    extra = NOTAS.get(codigo)
    if extra:
        return f"{serie.get('por_que', '')} **Nota:** {extra}"
    return serie.get("por_que", "")


def main() -> None:
    with open(os.path.join(ROOT, "manifest.json"), encoding="utf-8") as handle:
        manifest = json.load(handle)
    series = sorted(
        manifest["series"],
        key=lambda s: (ORDEN_PERIODICIDAD.get(s.get("periodicidad"), 9), s["codigo"]),
    )

    fecha_consulta = manifest.get("fechaConsulta", "?")
    fecha_generacion = dt.date.today().isoformat()
    n = len(series)
    n_diarias = sum(1 for s in series if s.get("periodicidad") == "Diaria")
    n_mensuales = sum(1 for s in series if s.get("periodicidad") == "Mensual")
    n_trimestrales = sum(1 for s in series if s.get("periodicidad") == "Trimestral")
    tot_puntos = sum(s["filasCsv"] for s in series)

    lineas = []
    a = lineas.append
    a("# Fuente: Banco Central de Costa Rica (BCCR) — datos crudos")
    a("")
    a(f"Documento generado el `{fecha_generacion}` a partir de `manifest.json`.")
    a("")
    a(f"**Resumen:** {n} series ({n_diarias} diarias, {n_mensuales} mensuales, {n_trimestrales} "
      f"trimestrales), {tot_puntos:,} observaciones en total, consultadas el `{fecha_consulta}`.")
    a("")
    a("## 1. Qué es esta fuente")
    a("")
    a("Banco Central de Costa Rica. API pública **SDDE** (Sistema de Datos y Estadísticas) para series "
      "económicas. Es la institución que fija el régimen cambiario (flotación administrada con "
      "subastas MIF) y publica el tipo de cambio de referencia, por lo que es la fuente primaria "
      "para modelar el tipo de cambio CRC/USD.")
    a("")
    a("## 2. Cómo se consultó (reproducible)")
    a("")
    a("Cada serie se descargó con **1 petición HTTP GET por indicador** con su rango histórico completo "
      "(la API devuelve todo el histórico en una sola llamada, verificado con el TC compra: 15.956 puntos "
      "de 1983 a 2026 en una sola respuesta).")
    a("")
    a("```text")
    a("Base URL:")
    a("  https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API")
    a("")
    a("Endpoints usados:")
    a("  GET /indicadoresEconomicos/{codigo}/series")
    a("      ?fechaInicio=aaaa/mm/dd&fechaFin=aaaa/mm/dd&idioma=es")
    a("  GET /indicadoresEconomicos/{codigo}/metadata?idioma=es     (opcional)")
    a("  GET /indicadoresEconomicos/descargar?idioma=es             (catálogo completo, Excel)")
    a("")
    a("Headers HTTP:")
    a("  Authorization: Bearer <TOKEN>      (token NO se guarda ni imprime)")
    a("  Accept: application/json")
    a("  User-Agent: Mozilla/5.0 ...        (el gateway responde 403 sin un UA de navegador)")
    a("")
    a("Respuesta (series):")
    a('  {"estado":true,"datos":[{"codigoIndicador":317,"nombreIndicador":"...",')
    a('    "series":[{"fecha":"1983-01-01","valorDatoPorPeriodo":"..."}, ...]}]}')
    a("```")
    a("")
    a("### Ejemplo replicable")
    a("")
    a("PowerShell (Windows):")
    a("")
    a("```powershell")
    a("$h = @{ Authorization = \"Bearer $env:tokenBCCR\"; Accept = 'application/json'; User-Agent = 'Mozilla/5.0' }")
    a("$base = 'https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API'")
    a("Invoke-RestMethod -Headers $h \"$base/indicadoresEconomicos/317/series?fechaInicio=2024/01/01&fechaFin=2024/12/31&idioma=es\"")
    a("```")
    a("")
    a("O reproducir todo con el script del repo (Python, usa el entorno virtual `.venv`):")
    a("")
    a("```bash")
    a("# token en la variable de entorno tokenBCCR")
    a("./.venv/Scripts/python.exe scripts/download_bccr.py          # todas las series")
    a("./.venv/Scripts/python.exe scripts/download_bccr.py 317 33   # solo códigos")
    a("```")
    a("")
    a("La **bitácora** `bitacora_consultas.jsonl` registra cada petición HTTP real "
      "(url, estado, puntos, marca de tiempo) sin incluir el token.")
    a("")
    a("## 3. Archivos")
    a("")
    a("| Ruta | Contenido |")
    a("|---|---|")
    a("| `catalogo/indicadores-economicos_<fecha>.xlsx` | Catálogo completo de indicadores del BCCR (snapshot) |")
    a("| `series/<codigo>__<etiqueta>.csv` | Serie normalizada (columnas `fecha`,`valor`) |")
    a("| `series/raw/<codigo>.json` | Respuesta cruda combinada de la API (observaciones) |")
    a("| `manifest.json` | Resumen por serie: código, nombre, periodicidad, cobertura, checksum sha256 |")
    a("| `bitacora_consultas.jsonl` | Registro de cada petición HTTP realizada |")
    a("")
    a(f"Fecha de consulta: `{fecha_consulta}`. Variables: `fechaMin`/`fechaMax` indican la cobertura real "
      "de cada serie (no es obligatorio que lleguen a la fecha de consulta: hay rezagos de publicación).")
    a("")
    a("## 4. Series descargadas y por qué sirven para predecir el tipo de cambio")
    a("")
    a("> Convención de valores: cantidades en millones de US$ o millones de colones (según fila), tasas en % "
      "anual, tipos de cambio en colones por US$.")
    a("")

    # Tabla por periodicidad
    a("### Diarias")
    a("")
    a("| Código | Serie | Unidad | Cobertura | Puntos | Por qué importa |")
    a("|---|---|---|---|---|---|")
    for s in series:
        if s.get("periodicidad") != "Diaria":
            continue
        cov = f"{s['fechaMin']} → {s['fechaMax']}"
        a(f"| {s['codigo']} | {s['nombre']} | {s.get('unidad') or '—'} | {cov} | {s['filasCsv']:,} | {nota(s['codigo'], s)} |")
    a("")
    a("### Mensuales")
    a("")
    a("| Código | Serie | Unidad | Cobertura | Puntos | Por qué importa |")
    a("|---|---|---|---|---|---|")
    for s in series:
        if s.get("periodicidad") != "Mensual":
            continue
        cov = f"{s['fechaMin']} → {s['fechaMax']}"
        a(f"| {s['codigo']} | {s['nombre']} | {s.get('unidad') or '—'} | {cov} | {s['filasCsv']:,} | {nota(s['codigo'], s)} |")
    a("")
    a("### Trimestrales (balanza de pagos)")
    a("")
    a("| Código | Serie | Unidad | Cobertura | Puntos | Por qué importa |")
    a("|---|---|---|---|---|---|")
    for s in series:
        if s.get("periodicidad") != "Trimestral":
            continue
        cov = f"{s['fechaMin']} → {s['fechaMax']}"
        a(f"| {s['codigo']} | {s['nombre']} | {s.get('unidad') or '—'} | {cov} | {s['filasCsv']:,} | {nota(s['codigo'], s)} |")
    a("")
    a("## 5. Lo que NO se pudo obtener del BCCR por esta vía (y alternativas)")
    a("")
    a("- **IMAE** (indicadores 913/914/915/4919): figuran en el catálogo pero el endpoint `/series` no "
      "devuelve datos (0 puntos). Está disponible en el sitio del BCCR (cuadro estadístico del IMAE) o en "
      "su publicación mensual; no se descargó aquí.")
    a("- **Tipo de cambio en ventanilla por institución** (códigos ~3142/3205 agregados): el agregado casi no "
      "tiene datos (un mes en 2006). Las series por banco individual (cuadro 544) existen pero no se incluyeron.")
    a("- **Llegadas de turistas**: no es dato del BCCR (es del Instituto Costarricense de Turismo, ICT). "
      "En el BCCR el proxy de turismo es el rubro *Viajes* de la balanza de pagos (24011/24024, trimestral).")
    a("- **Precio internacional del petróleo**: el BCCR no lo publica; publica la importación de combustibles "
      "(40933 mensual / 91115 trimestral). El precio lo dan US EIA/FRED (ver `docs/fuentes/`).")
    a("")
    a("## 6. Calidad y advertencias")
    a("")
    a("- Los pares de balanza de pagos (Viajes 24011/24024, Remesas 24053/24057) se rotularon ingreso/egreso "
      "comparando magnitudes; verificar si se usan en un modelo.")
    a("- Metodologías: la balanza de pagos pasó de MBP5 a MBP6 (2012 aprox.). La serie 20 es MBP5 y termina en "
      "2015; las 23145/24081 son MBP6. No mezclar sin tratamiento de quiebre.")
    a("- Cambios de base: IPC 98404 (base Jun-2026), export/import 33/159 inician en 2012 (cambio de base de "
      "comercio exterior).")
    a("- Series discontinuas: MONEX 3324 termina en 2015; bandas de intervención 22268/22269 en 2015.")
    a("")
    a("_Datos públicos del BCCR. El token de la API no se almacena en este repositorio._")

    destino = os.path.join(ROOT, "README.md")
    with open(destino, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lineas) + "\n")
    print(f"Generado: {destino}  ({len(series)} series documentadas)")


if __name__ == "__main__":
    main()
