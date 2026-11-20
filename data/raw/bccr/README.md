# Fuente: Banco Central de Costa Rica (BCCR) — datos crudos

Documento generado el `2026-09-07` a partir de `manifest.json`.

**Resumen:** 34 series (15 diarias, 11 mensuales, 8 trimestrales), 100,275 observaciones en total, consultadas el `2026-09-07`.

> **Actualización 2026-11-19:** las series se volvieron a descargar con el token del BCCR.
> `manifest.json` y los CSV están actualizados; el snapshot anterior se conserva en
> `data/raw/bccr_snapshot_2026-09-07/`. Las tablas de cobertura de este documento
> corresponden al snapshot 2026-09-07; para la cobertura vigente, consultar
> `manifest.json` y la tabla de auditoría de `Fases/Resultados/resultados.ipynb`.

## 1. Qué es esta fuente

Banco Central de Costa Rica. API pública **SDDE** (Sistema de Datos y Estadísticas) para series económicas. Es la institución que fija el régimen cambiario (flotación administrada con subastas MIF) y publica el tipo de cambio de referencia, por lo que es la fuente primaria para modelar el tipo de cambio CRC/USD.

## 2. Cómo se consultó (reproducible)

Cada serie se descargó con **1 petición HTTP GET por indicador** con su rango histórico completo (la API devuelve todo el histórico en una sola llamada, verificado con el TC compra: 15.956 puntos de 1983 a 2026 en una sola respuesta).

```text
Base URL:
  https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API

Endpoints usados:
  GET /indicadoresEconomicos/{codigo}/series
      ?fechaInicio=aaaa/mm/dd&fechaFin=aaaa/mm/dd&idioma=es
  GET /indicadoresEconomicos/{codigo}/metadata?idioma=es     (opcional)
  GET /indicadoresEconomicos/descargar?idioma=es             (catálogo completo, Excel)

Headers HTTP:
  Authorization: Bearer <TOKEN>      (token NO se guarda ni imprime)
  Accept: application/json
  User-Agent: Mozilla/5.0 ...        (el gateway responde 403 sin un UA de navegador)

Respuesta (series):
  {"estado":true,"datos":[{"codigoIndicador":317,"nombreIndicador":"...",
    "series":[{"fecha":"1983-01-01","valorDatoPorPeriodo":"..."}, ...]}]}
```

### Ejemplo replicable

PowerShell (Windows):

```powershell
$h = @{ Authorization = "Bearer $env:tokenBCCR"; Accept = 'application/json'; User-Agent = 'Mozilla/5.0' }
$base = 'https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API'
Invoke-RestMethod -Headers $h "$base/indicadoresEconomicos/317/series?fechaInicio=2024/01/01&fechaFin=2024/12/31&idioma=es"
```

O reproducir todo con el script del repo (Python, usa el entorno virtual `.venv`):

```bash
# token en la variable de entorno tokenBCCR
./.venv/Scripts/python.exe scripts/download_bccr.py          # todas las series
./.venv/Scripts/python.exe scripts/download_bccr.py 317 33   # solo códigos
```

La **bitácora** `bitacora_consultas.jsonl` registra cada petición HTTP real (url, estado, puntos, marca de tiempo) sin incluir el token.

## 3. Archivos

| Ruta | Contenido |
|---|---|
| `catalogo/indicadores-economicos_<fecha>.xlsx` | Catálogo completo de indicadores del BCCR (snapshot) |
| `series/<codigo>__<etiqueta>.csv` | Serie normalizada (columnas `fecha`,`valor`) |
| `series/raw/<codigo>.json` | Respuesta cruda combinada de la API (observaciones) |
| `manifest.json` | Resumen por serie: código, nombre, periodicidad, cobertura, checksum sha256 |
| `bitacora_consultas.jsonl` | Registro de cada petición HTTP realizada |

Fecha de consulta: `2026-09-07`. Variables: `fechaMin`/`fechaMax` indican la cobertura real de cada serie (no es obligatorio que lleguen a la fecha de consulta: hay rezagos de publicación).

## 4. Series descargadas y por qué sirven para predecir el tipo de cambio

> Convención de valores: cantidades en millones de US$ o millones de colones (según fila), tasas en % anual, tipos de cambio en colones por US$.

### Diarias

| Código | Serie | Unidad | Cobertura | Puntos | Por qué importa |
|---|---|---|---|---|---|
| 317 | Tipo cambio compra | colones por US$ | 1983-01-01 → 2026-09-07 | 15,956 | Tipo de cambio de compra del dólar (referencia MIF). Es la variable objetivo o su insumo directo. |
| 318 | Tipo cambio venta | colones por US$ | 1983-01-01 → 2026-09-07 | 15,956 | Tipo de cambio de venta del dólar. Spread compra/venta refleja presiones del mercado cambiario. |
| 333 | Euro | referencia EUR (BCCR) | 1999-01-05 → 2026-09-07 | 7,697 | Tipo de cambio de referencia del euro: captura movimientos de divisas distintas del USD que afectan flujos. |
| 423 | Tasa básica pasiva (TBP) | % | 1990-01-01 → 2026-09-07 | 13,399 | Costo del dinero en colones; diferencial con tasas en USD define el incentivo a dolarizar o desdolarizar (carry). |
| 3324 | Mercado organizado negociación moneda extranjera (MONEX) | millones de US$ | 2006-11-24 → 2015-03-25 | 3,044 | Volumen negociado en el mercado de divisas: mide oferta/demanda real y actividad del mercado cambiario. **Nota:** Serie discontinua: MONEX operó hasta 2015 (fue sustituido por el MIF). Último dato 2015-03. |
| 3541 | Tasa de política monetaria (TPM) | % | 2010-01-01 → 2026-09-07 | 6,094 | Postura del BCCR. Cambios de TPM anticipan movimientos del tipo de cambio vía diferencial de tasas. |
| 5970 | Reservas internacionales netas del banco central | millones de US$ | 2006-01-01 → 2026-09-03 | 7,551 | RIN: colchón con que el BCCR interviene el mercado. Caídas sostenidas anticipan depreciación. |
| 22268 | Intervención al tipo de cambio de compra (límite inferior) | colones por US$ | 2010-01-04 → 2015-01-30 | 1,281 | Límite inferior de la banda de intervención del BCCR: umbral en que el banco compra dólares. **Nota:** Banda de intervención del BCCR vigente hasta enero 2015. Desde entonces el BCCR interviene con subastas (ver 25579/25580). |
| 22269 | Intervención al tipo de cambio de venta (límite superior) | colones por US$ | 2010-01-04 → 2015-01-30 | 1,282 | Límite superior de la banda: umbral en que el BCCR vende dólares y techo esperado del TC. **Nota:** Idem banda superior. |
| 22490 | Compras de moneda extranjera de los intermediarios cambiarios | millones de US$ | 2008-05-16 → 2026-09-04 | 4,610 | Compras diarias de divisas por los intermediarios: lado de la oferta (exportadores, remesas, turismo). |
| 22492 | Ventas de moneda extranjera de los intermediarios cambiarios | millones de US$ | 2008-05-16 → 2026-09-04 | 4,614 | Ventas diarias de divisas: lado de la demanda (importadores, gobierno). Neto compra-venta presiona el TC. |
| 22860 | Costo promedio de liquidez sesión | % | 2015-01-02 → 2026-09-07 | 2,929 | Tasa efectiva del Mercado Integrado de Liquidez (MIL). Ancla de tasas de muy corto plazo en colones. |
| 25579 | Subastas inyección (MIL) | millones de colones | 2015-01-02 → 2026-09-04 | 2,930 | Inyección de liquidez del BCCR: indica cuánta moneda nacional se provee, presión sobre el TC. |
| 25580 | Subastas contracción (MIL) | millones de colones | 2015-01-02 → 2026-09-04 | 2,930 | Contracción de liquidez (esterilización) del BCCR: señal de manejo monetario y del exceso de colones/dólares. |
| 90693 | Pasivos del BCCR en moneda extranjera con residentes | millones de US$ | 2006-10-31 → 2026-09-03 | 5,776 | Captaciones del BCCR en dólares (esterilización). Nivel alto = exceso de dólares que el banco absorbe. |

### Mensuales

| Código | Serie | Unidad | Cobertura | Puntos | Por qué importa |
|---|---|---|---|---|---|
| 33 | Exportaciones FOB | millones de US$ | 2012-01-31 → 2026-07-31 | 175 | Exportaciones de bienes: principal fuente estructural de oferta de dólares. |
| 159 | Importaciones CIF | millones de US$ | 2012-01-31 → 2026-07-31 | 175 | Importaciones: principal fuente de demanda de dólares. Diferencia con exportaciones anticipa presión cambiaria. |
| 313 | Reservas brutas del Banco Central | millones de US$ | 1991-01-31 → 2026-08-31 | 428 | Nivel bruto de reservas: capacidad de pago externo y de intervención del BCCR. |
| 1362 | Emisión monetaria | millones de colones | 1990-01-31 → 2026-08-31 | 440 | Dinero emitido por el BCCR. Crecimiento por encima de la demanda de dinero presiona depreciación. |
| 1445 | Medio circulante (M1) | millones de colones | 1990-01-31 → 2026-08-31 | 440 | Efectivo + depósitos a la vista en colones: medida de demanda de dinero nacional. |
| 1450 | Liquidez total (M3) | millones de colones | 1990-01-31 → 2026-08-31 | 440 | Liquidez total del sistema. Combinada con M2 permite ver la dolarización del ahorro. |
| 1452 | Liquidez moneda nacional (M2) | millones de colones | 1990-01-31 → 2026-08-31 | 440 | Agregado monetario amplio en colones: exceso de liquidez local presiona el mercado cambiario. |
| 1481 | Cuasidinero moneda extranjera | millones de US$ | 1997-12-31 → 2026-08-31 | 345 | Depósitos en dólares del sector privado: refleja preferencia por dólares (dolarización de cartera). |
| 40933 | Importaciones de combustibles (categoría económica) | millones de US$ | 2000-01-31 → 2026-07-31 | 319 | Factura petrolera: golpe directo a la demanda de dólares y a la inflación importada. |
| 84990 | Expectativas de inflación a 12 meses | % | 2016-01-31 → 2026-08-31 | 128 | Expectativas del mercado: anclan el diferencial de tasas reales y por tanto el TC esperado. |
| 98404 | Índice de Precios al Consumidor (IPC) general | índice | 2009-01-31 → 2026-08-31 | 212 | Inflación local vs. externa (PPA): diferencial de inflación es determinante clásico del tipo de cambio. |

### Trimestrales (balanza de pagos)

| Código | Serie | Unidad | Cobertura | Puntos | Por qué importa |
|---|---|---|---|---|---|
| 20 | Inversión directa (balanza de pagos, MBP5) | millones de US$ | 1999-03-31 → 2015-09-30 | 67 | IED histórica (MBP5, hasta 2015): entrada estable de capital y de dólares por inversión productiva. **Nota:** Metodología MBP5: la serie termina en 2015. Para IED vigente usar 23145 y/o 24081 (MBP6). |
| 23145 | Inversión directa en la economía declarante | millones de US$ | 2005-03-31 → 2026-03-31 | 85 | IED total que ingresa al país (nueva inversión/reinversión): oferta de dólares de largo plazo. **Nota:** IED total que ingresa a la economía (MBP6 / enfoque por sector). |
| 24011 | Viajes (balanza de pagos MBP6) | millones de US$ | 2005-03-31 → 2026-03-31 | 85 | Turismo/viajes en cuenta corriente (una de las dos columnas ingresos-pagos; CR es receptora neta de divisas por turismo). **Nota:** Ingresos (crédito) por viajes/turismo. **Es la serie útil**: divisas que entran por turismo. El par (24011/24024) se identificó por magnitud (CR es receptora neta). |
| 24024 | Viajes (balanza de pagos MBP6) | millones de US$ | 2005-03-31 → 2026-03-31 | 85 | Contraparte del rubro Viajes (ingresos vs pagos por turismo). El par 24011/24024 cubre las dos direcciones del flujo. **Nota:** Egresos (débito) por viajes al exterior (gasto de residentes). Contraparte del par. |
| 24053 | Remesas de trabajadores (balanza de pagos MBP6) | millones de US$ | 2005-03-31 → 2026-03-31 | 85 | Remesas recibidas/enviadas (cuenta corriente): flujo de dólares estable y contracíclico. **Nota:** Remesas de trabajadores **recibidas** (ingreso). Par identificado por magnitud. |
| 24057 | Remesas de trabajadores (balanza de pagos MBP6) | millones de US$ | 2005-03-31 → 2026-03-31 | 85 | Contraparte del rubro remesas (ingresos vs egresos). El par 24053/24057 cubre ambas direcciones. **Nota:** Remesas de trabajadores **enviadas** (egreso). Contraparte del par. |
| 24081 | Inversión directa, contracción neta de pasivos | millones de US$ | 2005-03-31 → 2026-03-31 | 85 | IED en la cuenta financiera (MBP6): captura el ingreso neto de inversión extranjera directa. **Nota:** IED en cuenta financiera MBP6 (contracción neta de pasivos = ingreso neto de IED). |
| 91115 | Importación de combustibles | millones de US$ | 1999-03-31 → 2025-09-30 | 107 | Versión trimestral de la factura petrolera dentro del comercio exterior. |

## 5. Lo que NO se pudo obtener del BCCR por esta vía (y alternativas)

- **IMAE** (indicadores 913/914/915/4919): figuran en el catálogo pero el endpoint `/series` no devuelve datos (0 puntos). Está disponible en el sitio del BCCR (cuadro estadístico del IMAE) o en su publicación mensual; no se descargó aquí.
- **Tipo de cambio en ventanilla por institución** (códigos ~3142/3205 agregados): el agregado casi no tiene datos (un mes en 2006). Las series por banco individual (cuadro 544) existen pero no se incluyeron.
- **Llegadas de turistas**: no es dato del BCCR (es del Instituto Costarricense de Turismo, ICT). En el BCCR el proxy de turismo es el rubro *Viajes* de la balanza de pagos (24011/24024, trimestral).
- **Precio internacional del petróleo**: el BCCR no lo publica; publica la importación de combustibles (40933 mensual / 91115 trimestral). El precio lo dan US EIA/FRED (ver `docs/fuentes/`).

## 6. Calidad y advertencias

- Los pares de balanza de pagos (Viajes 24011/24024, Remesas 24053/24057) se rotularon ingreso/egreso comparando magnitudes; verificar si se usan en un modelo.
- Metodologías: la balanza de pagos pasó de MBP5 a MBP6 (2012 aprox.). La serie 20 es MBP5 y termina en 2015; las 23145/24081 son MBP6. No mezclar sin tratamiento de quiebre.
- Cambios de base: IPC 98404 (base Jun-2026), export/import 33/159 inician en 2012 (cambio de base de comercio exterior).
- Series discontinuas: MONEX 3324 termina en 2015; bandas de intervención 22268/22269 en 2015.


