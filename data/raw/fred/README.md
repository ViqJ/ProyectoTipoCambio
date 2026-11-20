# FRED — datos crudos

Series internacionales descargadas el **2026-11-19** desde el endpoint público de FRED
(`https://fred.stlouisfed.org/graph/fredgraph.csv?id=<codigo>&cosd=2014-01-01`).

| Código | Serie | Frecuencia | Uso en el proyecto |
|---|---|---|---|
| `DFF` | Federal Funds Effective Rate | diaria | Tasa de política de EE. UU.; diferencial con TPM |
| `DGS10` | 10-Year Treasury Constant Maturity | diaria | Tasa larga; diferencial con TBP |
| `DCOILWTICO` | WTI Crude Oil Spot | diaria | Costo energético; presión sobre importaciones |
| `DTWEXBGS` | Nominal Broad U.S. Dollar Index | diaria | Fuerza global del dólar |
| `CPIAUCSL` | US CPI All Urban Consumers | mensual | Inflación externa; diferencial real |

## Tratamiento temporal

- Series diarias: se alinean al calendario de sesiones MIF y se rezagan **1 día**
  (`DTWEXBGS`, 5 días) para ser conservadores con la publicación.
- `CPIAUCSL`: se calcula la variación interanual y se hace disponible **45 días** después
  del cierre del mes.
- Los checksums y URLs están en `manifest.json`.
- Los datos se usan solo en el grupo **E** (variables internacionales) y **F** (todo).

> FRED es un repositorio oficial de la Reserva Federal de St. Louis. Las fechas de
> publicación exactas deben verificarse si se usan en producción; aquí se aplican rezagos
> conservadores.
