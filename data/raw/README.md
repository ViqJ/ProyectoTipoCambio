# data/raw — Datos crudos por fuente

Convención de esta carpeta: **una subcarpeta por institución/fuente**. Cada subcarpeta
contiene su propia documentación (`README.md`) con **cómo se consultó**: URL/HTTP usado,
fecha y hora, autenticación, y por qué cada dato importa.

| Fuente | Carpeta | Qué se descargó | Doc |
|---|---|---|---|
| Banco Central de Costa Rica (BCCR) | `bccr/` | 34 series (15 diarias, 11 mensuales, 8 trimestrales) + catálogo | `bccr/README.md` |
| Instituto Costarricense de Turismo (ICT) | `ict/` | — (pendiente, acceso manual) | `ict/README.md` |
| Ministerio de Hacienda (CR) | `hacienda/` | — (pendiente, sitio bloquea bots) | `hacienda/README.md` |

Reglas:
- `raw/` = inalterable: se guarda lo que devolvió la fuente (o el CSV normalizado mínimo,
  sin cambiar valores). Cualquier transformación vive en `../clean/`.
- Los archivos con datos llevan junto a ellos su `manifest.json`/`bitacora` cuando aplica.
- El **token** de la API BCCR nunca se guarda en el repo; se lee de la variable de entorno.

Fechas de consulta: BCCR `2026-09-07` (ver `bccr/README.md`).
