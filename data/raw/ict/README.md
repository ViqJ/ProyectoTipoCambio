# Fuente: Instituto Costarricense de Turismo (ICT)

**Estado: pendiente de descarga.** Esta carpeta está reservada para los datos del ICT;
hoy no contiene datos descargados.

## Qué dato nos interesa y por qué
- **Llegadas de turistas internacionales** (por vía aérea/terrestre), frecuencia **mensual**.
- Por qué es útil para predecir el tipo de cambio CRC/USD: el turismo es una de las
  principales fuentes de **divisas (dólares)** del país (ingreso por exportación de
  servicios / rubro *Viajes* de la balanza de pagos). Las llegadas mensuales son un
  indicador **más frecuente** que el dato trimestral de balanza de pagos y anticipan la
  oferta de dólares en el mercado (MIF/ventanilla).

## Cómo se consulta (fuente oficial, pública)
- Sitio oficial: `https://www.ict.go.cr`
- Sección verificada (2026-09-07): menú **Estadísticas** → *Movimientos Migratorios*,
  *Conectividad Aérea*, *Indicadores Turísticos*, *Publicaciones*.
- El ICT **no expone una API REST pública con token** como la del BCCR: la información
  se publica en el portal como documentos (xlsx/pdf) o tablas en línea. La base de las
  llegadas es la estadística migratoria de la Dirección General de Migración y Extranjería (DGME).
- Acceso automatizado sugerido: descargar los archivos del portal (navegación señalada arriba)
  o consultar el anuario estadístico de turismo del ICT. **No se automatizó aquí** porque el
  portal no ofrece una URL de archivo estable y documentada.

## Alternativa ya descargada del BCCR (en `../bccr/`)
- Rubro **Viajes, ingresos (crédito)** de la balanza de pagos MBP6 → código **24011**
  (`data/raw/bccr/series/24011__viajes_mbp6.csv`), trimestral desde 2005. Es el equivalente
  contable (divisas por turismo) al dato de llegadas del ICT.

## Próximos pasos
1. Identificar en el portal del ICT la serie mensual de llegadas (vía aérea).
2. Descargar a `data/raw/ict/llegadas_turistas/` con su `README.md` + `manifest` propio.
3. Documentar URL exacta, fecha de consulta y periodicidad.
