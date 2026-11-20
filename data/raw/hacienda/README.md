# Fuente: Ministerio de Hacienda de Costa Rica

**Estado: pendiente de descarga.** Esta carpeta está reservada para los datos del
Ministerio de Hacienda; hoy no contiene datos descargados.

## Qué dato nos interesa y por qué
- **Financiamiento del Gobierno Central en moneda extranjera** (emisiones de deuda
  externa, colocaciones), saldos de deuda pública y ejecución presupuestaria
  (ingresos/gastos). Frecuencia mensual (informes) y trimestral (deuda).
- Por qué es útil para el tipo de cambio CRC/USD: el **Gobierno es un participante grande
  del mercado cambiario**; cuando emite deuda en dólares y convierte a colones (o viceversa)
  genera presión de oferta/demanda de divisas en el MIF. Las necesidades de financiamiento
  externo anticipan movimientos del tipo de cambio.

## Cómo se consulta (fuente oficial, pública)
- Sitio oficial: `https://www.hacienda.go.cr`
- Secciones de interés: *Estadísticas fiscales*, *Financiamiento / Deuda pública* e
  *Informes de ejecución presupuestaria* (mensual).
- **Advertencia de acceso automatizado:** al consultar (2026-09-07) el sitio responde
  `HTTP 400` a clientes HTTP no-navegador (WAF). No se pudo automatizar la descarga desde
  este entorno; requiere navegador manual o revisar si existe un portal de datos abiertos
  con endpoints estables.
- El Ministerio **no expone** una API pública con token documentada para estas series.

## Alternativas ya descargadas del BCCR (en `../bccr/`)
- Demanda estructural de divisas por importaciones → código **159** (`series/159__importaciones_cif.csv`).
- Oferta por exportaciones → código **33** (`series/33__exportaciones_fob.csv`).
- Compras/ventas diarias de divisas de los intermediarios (incluyen al sector público) →
  **22490 / 22492**.

## Próximos pasos
1. Localizar la serie de deuda externa / financiamiento del Gobierno (manual, vía navegador).
2. Descargar a `data/raw/hacienda/` con su `README.md` + `manifest`.
3. Documentar URL exacta, fecha de consulta y periodicidad.
