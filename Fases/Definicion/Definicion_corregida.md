# Predicción del tipo de cambio CRC/USD a 20 días con una red neuronal

**Curso:** CI-0148
**Fecha:** 16/10/2026
**Integrantes:** Leonardo Calderón Rivera C31452, Juan José Víquez Ríos C38567
**Entregable:** Fase 1 de CRISP-ML(Q) — Comprensión del negocio y de los datos (versión corregida)

> **Nota de esta versión.** Este documento es una **corrección** de la Fase 1 original. Se
> atendieron las observaciones del profesor en tres frentes: (i) se completó el índice y la
> revisión de literatura; (ii) se **cambiaron las métricas de éxito**, que eran de inferencia
> estadística dentro de muestra ($R^2$ ajustado y prueba $F$), por **métricas fuera de muestra**
> (MAE/MAPE frente a líneas base, y **cobertura y ancho de la banda** de pronóstico); (iii) se
> detallaron la descripción estadística de los datos (por régimen y para la ventana de modelado),
> el estudio de factibilidad (recursos, requerimientos, supuestos, restricciones y costo-beneficio)
> y el plan de trabajo (con fechas y carta Gantt). Además, se **actualizó el modelo a una red
> neuronal**, en línea con la decisión tomada por el equipo tras la primera entrega.

---

## Índice

1. [Introducción](#1-introducción)
2. [Revisión de literatura](#2-revisión-de-literatura)
3. [Comprensión del negocio y de los datos](#3-comprensión-del-negocio-y-de-los-datos)
   - 3.1 [Objetivo de negocio](#31-objetivo-de-negocio)
   - 3.2 [Objetivo de aprendizaje automático](#32-objetivo-de-aprendizaje-automático)
   - 3.3 [Criterios de éxito (métricas fuera de muestra)](#33-criterios-de-éxito-métricas-fuera-de-muestra)
   - 3.4 [Inventario y descripción de los datos](#34-inventario-y-descripción-de-los-datos)
   - 3.5 [Estudio de factibilidad](#35-estudio-de-factibilidad)
   - 3.6 [Riesgos, contingencias y aseguramiento de calidad (Q)](#36-riesgos-contingencias-y-aseguramiento-de-calidad-q)
4. [Objetivos](#4-objetivos)
5. [Plan de trabajo](#5-plan-de-trabajo)
6. [Conclusiones](#6-conclusiones)
7. [Referencias](#7-referencias)

---

## 1. Introducción

Este documento corresponde a la **primera fase (comprensión del negocio y de los datos) de un
proyecto de aprendizaje automático** desarrollado con la metodología **CRISP-ML(Q)**. En esta
fase no se construye todavía ningún modelo: lo que hacemos es entender el problema, identificar
a quién le sirve, revisar qué se ha hecho antes en la literatura y comprobar si los datos que ya
descargamos alcanzan para resolverlo.

El documento está organizado así. Primero explicamos el **contexto** (una entidad financiera que
necesita conocer el tipo de cambio de los próximos 20 días hábiles). Después hacemos una
**revisión de literatura** que ubica el problema y justifica la elección de un modelo de **red
neuronal**. Luego definimos el **objetivo de negocio** y lo traducimos a un **objetivo de
aprendizaje automático** con **criterios de éxito medibles y fuera de muestra**. A continuación
**inventariamos y describimos los datos** descargados del Banco Central de Costa Rica (BCCR),
hacemos un **estudio de factibilidad** detallado (recursos, requerimientos, supuestos,
restricciones y costo-beneficio) y un análisis de **riesgos con su plan de calidad**. Por último
planteamos los **objetivos** y el **plan de trabajo por fases**, con fechas y carta Gantt.

**Contexto general del estudio.** Es un problema del área financiera, específicamente de tipo de
cambio. Costa Rica tiene un tipo de cambio que el BCCR deja moverse dentro de un esquema de
**flotación administrada**: el banco interviene cuando hace falta (mediante subastas del Mercado
Integrado de Liquidez, MIL), pero el precio lo forman la oferta y la demanda de dólares en el
mercado (MIF y mercado mayorista de monedas). Por eso el tipo de cambio depende de cuántos
dólares entran al país (exportaciones, turismo, remesas, inversión extranjera) y cuántos salen
(importaciones, pago de deuda), además del diferencial entre las tasas de interés en colones y en
dólares.

---

## 2. Revisión de literatura

### 2.1 El problema del pronóstico del tipo de cambio

El pronóstico del tipo de cambio es uno de los problemas más estudiados en economía y finanzas.
Un resultado clásico y clave para nuestro proyecto es el de **Meese y Rogoff (1983)**: al comparar
modelos estructurales de tipo de cambio contra una **caminata aleatoria** (usar el valor de hoy
como predicción de mañana), concluyeron que, fuera de muestra y a horizontes cortos, **es muy
difícil superar a la caminata aleatoria al pronosticar el nivel** del tipo de cambio. Este
resultado se ha confirmado repetidamente y tiene una implicación directa para nuestro trabajo:
**no debemos prometer un mejor pronóstico del nivel a 20 días**, porque es el objetivo más difícil
y probablemente inalcanzable. Lo alcanzable y valioso es construir una **banda de pronóstico más
angosta que la actual, manteniendo buena cobertura**, junto con una estimación del valor esperado
competitiva frente a las líneas base triviales.

### 2.2 Qué se ha hecho en Costa Rica

Para el caso costarricense, el trabajo de referencia es el de **Garita Garita y Ulate Sancho
(2025)**, publicado en el repositorio de investigaciones del BCCR, *Forecasting Nominal Exchange
Rate using Deep Neural Networks*. Los autores muestran que las **redes neuronales profundas**
(p. ej. recurrentes y LSTM) pueden ser competitivas frente a modelos lineales y a la caminata
aleatoria, sobre todo cuando se cuenta con muchas variables y una ventana larga de historia. Este
trabajo nos sirvió para (i) conocer qué variables y qué tipos de modelos se han probado localmente
y (ii) justificar la elección de una red neuronal como modelo principal.

### 2.3 Redes neuronales para series de tiempo

Las **redes neuronales recurrentes** y, en particular, las **LSTM** (*Long Short-Term Memory*,
Hochreiter & Schmidhuber, 1997), se diseñaron para secuencias: recuerdan información pasada y
olvidan lo irrelevante, lo que las hace apropiadas para series de tiempo con dependencias de varios
días. Una alternativa más simple es un **perceptrón multicapa (MLP)** alimentado con **ventanas de
rezagos** (*sliding windows*) y variables exógenas, que suele ser suficiente cuando el número de
observaciones es moderado (miles de filas) y se quiere un modelo interpretable y fácil de
reentrenar. En este proyecto compararemos arquitecturas de red neuronal de este tipo.

### 2.4 Metodología, validación y métricas

Seguimos el proceso **CRISP-ML(Q)** (Studer et al., 2021), que añade aseguramiento de calidad a
las fases clásicas de CRISP-DM. Para la evaluación de pronósticos, la literatura (Hyndman &
Athanasopoulos, 2021) recomienda métricas de **error absoluto fuera de muestra** (MAE, MAPE,
RMSE) y la comparación contra **líneas base**; para la comparación formal de dos pronósticos, el
**test de Diebold-Mariano (1995)** permite decidir si la diferencia de precisión es
estadísticamente significativa. Como el negocio pide una **banda** (mínimo-máximo), también
adoptamos las métricas de **cobertura** (qué proporción de valores reales cae dentro de la banda)
y **ancho relativo** de la banda.

---

## 3. Comprensión del negocio y de los datos

### 3.1 Objetivo de negocio

La parte interesada es una **entidad financiera**. Hoy, para tomar decisiones (precios, coberturas
o decisiones de tesorería), la entidad necesita saber **en qué rango se va a mover el tipo de
cambio del dólar durante los próximos 20 días hábiles** (aproximadamente un mes).

El procedimiento actual, descrito en el documento interno *Base de cálculo de empresa — Base
riesgo TC 06.2026* (2026), es sencillo: toma el tipo de cambio de **venta** de los últimos días,
lo mira en varias ventanas de tiempo (521, 252, 120 y 30 días) y con eso calcula un **mínimo y un
máximo** para los próximos 20 días. Validado con un caso real, el resultado fue una **banda muy
amplia**:

| Métrica / Parámetro | Valor |
|---|---|
| Mínimo pronosticado | 395,12 |
| Valor real | 457,17 |
| Máximo pronosticado | 518,47 |
| Error del mínimo | −14 % |
| Error del máximo | +13 % |

El problema es que una banda de ±13 % / ±14 % es tan ancha que casi no aporta para tomar
decisiones. El **objetivo de negocio** es entregar un pronóstico del tipo de cambio **más útil**:
con un valor esperado competitivo frente a las líneas base y, si se da una banda (mínimo–máximo),
que sea **claramente más angosta** que la actual, **sin dejar de contener el valor real** la
mayoría de las veces.

### 3.2 Objetivo de aprendizaje automático

Tradujimos el problema de negocio a un problema de aprendizaje automático:

| Aspecto | Definición |
|---|---|
| Tipo de tarea | Regresión (pronóstico de serie de tiempo) |
| Familia de modelo | **Red neuronal** (MLP con ventanas de rezagos y variantes recurrentes LSTM/GRU) |
| Entrada | Historial del tipo de cambio de venta y de 6 indicadores económicos del BCCR |
| Salida | Pronóstico del tipo de cambio de venta para los próximos 20 días hábiles: valor esperado y un intervalo mínimo–máximo |
| Unidad de predicción | Cada día hábil futuro (horizonte de 20 días hábiles) |
| Variable objetivo | Tipo de cambio de venta del dólar publicado por el BCCR (indicador 318) |

> **Por qué una red neuronal.** Una red neuronal puede capturar relaciones **no lineales** entre
> el tipo de cambio y los indicadores (tasas, reservas, flujos de divisas) y patrones de varios
> rezagos a la vez, algo que un modelo lineal no hace. Es coherente con la referencia local
> (Garita & Ulate, 2025) que usa redes profundas para el mismo problema. Mantendremos, sin
> embargo, modelos simples como **líneas base** y como **referencia de interpretabilidad**.

En palabras sencillas: queremos que, con los datos que ya tenemos, la red neuronal **aprenda cómo
se ha comportado el tipo de cambio** y produzca una banda útil para el próximo mes, mejor de lo
que lo hace hoy la entidad.

### 3.3 Criterios de éxito (métricas fuera de muestra)

La Fase 1 original usaba **$R^2$ ajustado** y la **prueba $F$**. Esas métricas son de **inferencia
estadística dentro de muestra** y **no miden desempeño predictivo**; por eso se reemplazan por
**métricas fuera de muestra** y por métricas propias de una banda de pronóstico. El modelo se
evaluará con **validación por tiempo (walk-forward)**, nunca con partición aleatoria.

**Definimos dos niveles de éxito.**

**A. Criterio de negocio (la banda).**

| Métrica | Definición | Meta |
|---|---|---|
| **Cobertura** | % de veces que el valor real queda dentro de la banda mín–máx pronosticada | **≥ 80 %** |
| **Ancho relativo** | Semi-amplitud de la banda respecto al valor esperado | **≤ ±6 %** (contra ±13–14 % actual) |

Es decir, se busca una banda **al menos ~la mitad de ancha** que la actual, manteniendo cobertura
alta.

**B. Criterio de aprendizaje automático (el valor esperado).**

Se compara el pronóstico del modelo contra **líneas base**:

- **Línea base 1 — persistencia (caminata aleatoria):** el tipo de cambio de los próximos 20 días
  hábiles es el tipo de cambio de hoy.
- **Línea base 2 — promedio móvil de 30 días.**
- **Línea base 3 — proceso actual de la entidad** (bandas históricas calculadas en Excel).

| Métrica | Definición | Meta |
|---|---|---|
| **MAE** | Error absoluto medio (fuera de muestra) | **menor o igual** al de las líneas base |
| **MAPE** | Error porcentual absoluto medio | **menor o igual** al de las líneas base |
| **RMSE** | Raíz del error cuadrático medio | Reportado como complemento |
| **Test de Diebold-Mariano** | Compara la precisión de dos pronósticos | p < 0,05 si se declara "mejor" |

**Criterio de calidad y reproducibilidad.** Semillas aleatorias fijas, partición temporal
explícita y flujo de datos reproducible (bitácora y *checksums* del BCCR). La meta de ancho de
banda (±6 %) y de cobertura (≥80 %) se verifica en la **ventana de prueba** nunca usada en
entrenamiento.

> **Nota honesta sobre el nivel.** Dado el resultado de Meese y Rogoff (1983), nuestro **criterio
> principal es la banda** (cobertura ≥80 % con ancho ≤±6 %). Superar a la persistencia en el nivel
> a 20 días es deseable pero **no es un requisito** para considerar el proyecto exitoso; si la red
> no le gana a la persistencia, igual se reporta el resultado y se discute.

### 3.4 Inventario y descripción de los datos

#### Origen y proceso de recolección

Los datos provienen del **Banco Central de Costa Rica (BCCR)**, de su **API pública de
indicadores económicos (SDDE)**. Se descargaron con un script propio el **7 de setiembre de
2026**, con **una sola petición por indicador** con todo el histórico disponible. Cada descarga
quedó registrada en una **bitácora** (`bitacora_consultas.jsonl`: URL, fecha y hora, número de
datos) y cada archivo tiene su **checksum SHA-256** (`manifest.json`) para poder verificar que no
se alteró. Todo está documentado en `data/raw/bccr/`.

En total se descargaron **34 series** del BCCR (15 diarias, 11 mensuales y 8 trimestrales,
~100 275 observaciones). Para este primer modelo eligió un subconjunto de **7 series**
(variable objetivo + 6 predictores) por parsimonia y disponibilidad.

#### Variables elegidas

| Código | Serie | Periodicidad | Período | Nº de datos | Uso |
|---|---|---|---|---|---|
| **318** | Tipo de cambio de venta (objetivo) | Diaria | 1983–2026 | 15 956 | Lo que queremos pronosticar |
| 317 | Tipo de cambio de compra | Diaria | 1983–2026 | 15 956 | El margen compra/venta refleja presión del mercado |
| 5970 | Reservas internacionales netas (RIN) | Diaria | 2006–2026 | 7 551 | Colchón de dólares con que el BCCR puede intervenir |
| 3541 | Tasa de política monetaria (TPM) | Diaria | 2010–2026 | 6 094 | Señal de tasas de interés en colones |
| 22492 | Ventas de moneda extranjera de intermediarios | Diaria | 2008–2026 | 4 614 | Lado de la demanda diaria de dólares |
| 33 | Exportaciones FOB | Mensual | 2012–2026 | 175 | Oferta de dólares por comercio |
| 159 | Importaciones CIF | Mensual | 2012–2026 | 175 | Demanda de dólares por comercio |

> Las exportaciones e importaciones son mensuales y se publican con rezago; en el modelo entrarán
> como contexto macro (**último valor publicado**, propagado hacia adelante), no como señal diaria.

#### Descripción estadística

**Ventana de modelado (2016–2026).** Para evitar regímenes que ya no existen, el modelado usará
principalmente los últimos 10 años. Estas son las estadísticas de esa ventana (datos descargados
del BCCR, corte 2026-09-07):

| Serie | n | Mín | p25 | Mediana | Media | p75 | Máx | Desv. |
|---|---|---|---|---|---|---|---|---|
| TC venta (¢/US$) | 3 903 | 450,40 | 531,20 | 569,81 | 566,12 | 601,48 | 698,44 | 50,36 |
| TC compra (¢/US$) | 3 903 | 444,65 | 524,45 | 563,21 | 558,79 | 594,86 | 691,76 | 50,24 |
| RIN (millones de US$) | 3 899 | 6 026,85 | 7 366,92 | 7 942,67 | 9 903,80 | 13 069,02 | 20 972,92 | 3 793,04 |
| TPM (%) | 3 903 | 0,75 | 1,75 | 4,00 | 3,77 | 5,00 | 9,00 | 2,18 |
| Ventas ME intermediarios (mill. US$) | 2 677 | 0,00 | 65 368 | 77 326 | 84 595 | 98 459 | 276 519 | 27 189 |
| Exportaciones FOB (mill. US$) | 127 | 708,74 | 926,45 | 1 142,80 | 1 254,37 | 1 543,00 | 2 152,73 | 396,60 |
| Importaciones CIF (mill. US$) | 127 | 995,05 | 1 276,97 | 1 506,70 | 1 607,40 | 1 948,60 | 2 452,94 | 363,37 |

**Comparación con el histórico completo (1983–2026).** El tipo de cambio de venta pasó por
**regímenes muy distintos**: en el histórico completo el mínimo es 42,60 ¢/US$ y la media 363,45;
en la ventana reciente el mínimo sube a 450,40 y la media a 566,12. Esto confirma que **mezclar
todo el histórico introduciría regímenes que ya no existen** (bandas rígidas, valores muy bajos) y
por eso el modelado se concentra en 2016–2026.

| Serie | Mín (1983–2026) | Media (1983–2026) | Máx (1983–2026) | Media (2016–2026) |
|---|---|---|---|---|
| TC venta (¢/US$) | 42,60 | 363,45 | 698,44 | 566,12 |
| TC compra (¢/US$) | 42,10 | 359,03 | 691,76 | 558,79 |
| RIN (mill. US$) | 2 312,60 | 7 602,95 | 20 972,92 | 9 903,80 |
| TPM (%) | 0,75 | 4,32 | 9,00 | 3,77 |
| Exportaciones FOB (mill. US$) | 652,93 | 1 114,50 | 2 152,73 | 1 254,37 |
| Importaciones CIF (mill. US$) | 995,05 | 1 511,16 | 2 452,94 | 1 607,40 |

#### Observaciones sobre los datos (calidad)

- **Faltantes.** Dentro de los períodos indicados no hay valores faltantes en las columnas. Las
  series diarias del BCCR son **calendario-diarias**: publican un valor para **todos** los días
  (el fin de semana repite el último valor hábil). Por eso, en la fase de preprocesamiento las
  reindexaremos a **días hábiles** (lunes a viernes) para que el calendario sea regular.
- **Valores extremos.** El tipo de cambio pasó por regímenes distintos (en el pasado hubo bandas
  rígidas y valores muy bajos), y eso explica el mínimo histórico bajo. Se mitiga usando la
  ventana **2016–2026**.
- **Quiebres de metodología y base.** Algunas series cambian de metodología o de base (la balanza
  de pagos pasó de MBP5 a MBP6; el comercio exterior cambió de base en 2012). Las series elegidas
  (33, 159) arrancan justamente en 2012, así que **no mezclan bases**.
- **Cobertura desigual.** La serie 22492 (ventas de intermediarios) tiene menos observaciones
  (~2 677 en la ventana) porque es **hábil-diaria**; RIN tiene 4 días faltantes. En preprocesamiento
  se propagará el último valor hábil (*forward fill*) y se documentará cada decisión.

### 3.5 Estudio de factibilidad

Siguiendo las observaciones del profesor, el estudio de factibilidad incluye ahora **recursos
listados**, **requerimientos, supuestos y restricciones**, y un **análisis costo-beneficio**.

#### a) Disponibilidad y calidad de los datos

Sí hay suficientes datos: más de 15 000 observaciones diarias del tipo de cambio y más de 4 000 de
las variables de mercado, con una **ventana útil de 10 años** (2016–2026) para entrenar. Son datos
**oficiales y públicos** del BCCR, de buena calidad y representativos del fenómeno (son los datos
reales del mercado). No se requieren datos sintéticos.

#### b) Aplicabilidad

El aprendizaje automático **sí puede ayudar**: el proceso actual usa una sola variable (el tipo de
cambio de venta) y produce bandas muy amplias. Con más variables y una red neuronal que calibre el
intervalo se puede obtener una banda más angosta con buena cobertura. Somos conscientes de que
**primero hay que ganarle a las líneas base triviales**; si no se les gana, no valdría la pena
complicar el modelo.

#### c) Limitaciones legales y éticas

Los datos son **públicos** y **no contienen información personal** (no hay clientes, no hay datos
de personas), así que **no se requiere consentimiento ni anonimización**. No hay riesgo de
discriminación porque el modelo trabaja con un **indicador macroeconómico agregado**. El uso es
**interno** de la entidad para apoyar decisiones; no se usa para otorgar crédito a personas.

#### d) Robustez y escalabilidad

Los datos pueden tener ruido (días raros, feriados, intervenciones puntuales del BCCR) y habrá que
cuidar eso en la limpieza. El volumen es **pequeño** (miles de filas), así que la escala **no es un
problema** ni de datos ni de cómputo, y una red neuronal modesta se entrena en minutos.

#### e) Explicabilidad

Para la entidad es importante entender por qué el modelo dice lo que dice. Las redes neuronales son
menos interpretables que una regresión, por lo que **complementaremos** con: (i) una **línea base
lineal** y (ii) técnicas de **importancia de variables** (permutación y, si es viable, valores
SHAP) para explicar qué indicadores pesan más en la predicción.

#### f) Recursos (listado)

| Recurso | Detalle | Estado |
|---|---|---|
| Hardware | Computadora personal (CPU); no se requiere GPU | ✔ disponible |
| Software | Python 3.13 + entorno virtual; librerías: pandas, numpy, matplotlib, scikit-learn y una librería de redes neuronales (p. ej. PyTorch) | Parcial: por instalar |
| Datos | 34 series del BCCR ya descargadas y documentadas (`data/raw/bccr/`) | ✔ disponible |
| Documentación | Bitácora de consultas y `manifest.json` con checksums | ✔ disponible |
| Expertos | Profesor del curso (guía metodológica) y la entidad financiera (validación del caso) | ✔ disponible |
| Tiempo | ~9 semanas según la carta al estudiante | ✔ disponible |

#### g) Requerimientos, supuestos y restricciones

**Requerimientos.**
- Los datos deben permanecer **inalterables** en `data/raw/`; todo el trabajo se hace en
  `data/clean/`.
- El pronóstico debe referirse a **días hábiles** y a un horizonte fijo de **20 días hábiles**.
- Debe existir una **banda (mín–máx)** además del valor esperado.
- El flujo debe ser **reproducible** (semillas fijas, scripts versionados).

**Supuestos.**
- El régimen cambiario actual (flotación administrada con subastas) se **mantiene** en el horizonte.
- Las series del BCCR se publican con **rezagos conocidos** y disponibles a la fecha de predicción.
- El comportamiento de los últimos 10 años es **representativo** del futuro cercano.

**Restricciones.**
- **No hay fuga de información:** en cada fecha de predicción solo se usan datos disponibles hasta
  esa fecha (partición temporal, nunca aleatoria).
- Horizonte corto (20 días hábiles): pronosticar el nivel es difícil (Meese & Rogoff, 1983).
- Volumen de datos moderado: limita redes muy profundas; conviene regularizar.

#### h) Costo-beneficio

**Costos.** Horas de trabajo del equipo (~9 semanas, tiempo de curso), cómputo (computadora
personal, sin costo adicional) y datos (gratuitos, API pública). No hay costos de licencias ni de
almacenamiento relevantes.

**Beneficios.** Reemplazar una banda de ±13–14 % por una de **≤±6 %** con cobertura **≥80 %**
mejoraría las decisiones de tesorería, cobertura y *pricing*. Aun una mejora moderada en el ancho
de la banda tiene **valor directo** para la entidad, y el proyecto deja además un **flujo
reproducible** y una **base de comparación** (líneas base medidas) para futuras iteraciones.

**Conclusión costo-beneficio.** El costo es bajo (recursos ya disponibles) y el beneficio
potencial es claro; el proyecto es **factible y conveniente**.

#### i) Reproducibilidad y mantenibilidad

- **Reproducibilidad:** código en repositorio, entorno virtual, scripts de descarga documentados,
  bitácora de consultas y checksums. En el modelado se fijarán **semillas aleatorias**.
- **Mantenibilidad y monitoreo:** una vez exista el modelo, se **reentrenará con frecuencia**
  (mensual o trimestral) y se **vigilará** que el error y el ancho de banda no crezcan con el tiempo
  (por ejemplo, si el BCCR cambia su forma de intervenir). **Esta fase (6) sí se considera parte
  del proyecto** y se planifica.

### 3.6 Riesgos, contingencias y aseguramiento de calidad (Q)

Siguiendo CRISP-ML(Q), pensamos en qué puede salir mal y cómo lo vamos a controlar. La columna "Q"
indica la acción preventiva y cómo comprobamos que el riesgo está controlado; la "Fase" es la etapa
de CRISP-ML(Q) donde aparece.

| # | Riesgo | Fase | Impacto | Prob. | Aseguramiento de calidad (Q) | Contingencia |
|---|---|---|---|---|---|---|
| 1 | Objetivo mal definido o mal entendido con la entidad | 1 | Alto | Media | Confirmar por escrito el objetivo, la unidad de predicción y el criterio de éxito antes de seguir | Repetir la fase 1 y redefinir el objetivo |
| 2 | **Fuga de información** (usar datos futuros) | 2 | Alto | Media | Partición **por tiempo** (nunca aleatoria); escalado ajustado solo con el conjunto de entrenamiento; validación walk-forward | Rehacer el particionado y reentrenar |
| 3 | Quiebres de metodología/base en las series | 2 | Medio | Media | Documentar los quiebres y usar la ventana 2016–2026; revisar gráficamente cada serie | Cambiar de ventana o excluir la serie |
| 4 | **Sobreajuste** (la red memoriza) | 3 | Alto | Media | Early stopping, regularización (dropout / weight decay), validación fuera de muestra y comparación contra líneas base | Simplificar la red o aumentar regularización |
| 5 | No lograr ganarle a las líneas base | 3–4 | Alto | Media | Criterio de éxito definido desde el inicio; se reporta aunque no se gane | Revisar variables o aceptar una red simple si es suficiente |
| 6 | Degradación del modelo con el tiempo (el mercado cambia) | 6 | Medio | Media | Monitorear MAE/cobertura en producción y reentrenar periódicamente | Reentrenar con datos recientes y re-evaluar |
| 7 | Datos con valores raros o faltantes no detectados | 2 | Medio | Baja | Control de calidad: resúmenes, gráficas y conteo de faltantes por serie | Limpiar o imputar y documentar el cambio |
| 8 | Inestabilidad de la red (semilla, arquitectura) | 3 | Medio | Media | Fijar semillas, promediar varias corridas y reportar dispersión | Ajustar arquitectura o promediar sobre semillas |

---

## 4. Objetivos

### Objetivo general

Desarrollar un modelo de **red neuronal** que pronostique el tipo de cambio de venta del dólar
(CRC/USD) para los próximos 20 días hábiles y que entregue una **banda de pronóstico más angosta
que la que usa actualmente la entidad** (±13–14 %), con **cobertura ≥80 %** y con un **error
(MAE/MAPE) no mayor** que el de las líneas base triviales (persistencia y promedio móvil de 30
días).

### Objetivos específicos

1. Preparar y documentar un conjunto de datos con al menos 10 años del tipo de cambio de venta y
   de 6 indicadores económicos del BCCR (fases 1 y 2).
2. Definir y medir las **líneas base triviales** (persistencia, promedio de 30 días) y el proceso
   actual de la entidad, para tener con qué comparar.
3. Construir y comparar **al menos dos configuraciones de red neuronal** (p. ej. un MLP alimentado
   por ventanas de rezagos y una red recurrente LSTM/GRU).
4. Evaluar los modelos con **validación por tiempo (walk-forward)** usando **métricas fuera de
   muestra** (MAE, MAPE) y **métricas de banda** (cobertura y ancho relativo).
5. Documentar todo el proceso para que sea reproducible y dejar el **plan de monitoreo** (fase 6).

---

## 5. Plan de trabajo

El plan sigue las fases de CRISP-ML(Q). El proceso **no es lineal**: puede haber regresos (por
ejemplo, si la calidad de los datos no pasa el control, se vuelve a la fase de datos). Las fechas
se tomaron de la carta al estudiante (9 semanas).

**Estimación del esfuerzo.** Las fases de datos (1 y 2) ocupan cerca de la **mitad** del tiempo;
modelado y evaluación (3 y 4), cerca de una **cuarta parte**; y despliegue y gestión (5 y 6),
cerca de una **quinta parte**.

| Fase CRISP-ML(Q) | Actividades principales | Semanas (fechas) | Entregable |
|---|---|---|---|
| 1. Comprensión del negocio y de los datos | Entender el problema, definir objetivo y criterios, inventariar datos, factibilidad, riesgos | S1–S2 (8–21 sep 2026) | Este documento |
| 2. Datos | Limpieza, alineación de fechas, rezagos, ingeniería de variables, partición por tiempo, líneas base medidas | S3–S5 (22 sep – 12 oct 2026) | Datos listos + cuaderno de preprocesamiento |
| 3. Modelado | Construir y ajustar redes neuronales (MLP y LSTM/GRU) | S5–S6 (6–19 oct 2026) | Modelos candidatos |
| 4. Evaluación | Evaluar con walk-forward, comparar con líneas base y con el proceso actual; test de Diebold-Mariano | S7 (20–26 oct 2026) | Resultados y elección del modelo |
| 5. Despliegue | Documentar y dejar el modelo listo para usarse (aunque no se ejecute en el curso) | S8 (27 oct – 2 nov 2026) | Informe y artefactos |
| 6. Monitoreo y mantenimiento | Definir cómo se detecta la degradación y cómo se reentrena | S9 (3–9 nov 2026) | Plan de monitoreo |

**Carta Gantt.**

```mermaid
gantt
    title Plan CRISP-ML(Q) — Proyecto Tipo de Cambio CRC/USD
    dateFormat  YYYY-MM-DD
    axisFormat  %d-%b
    section Fase 1 · Negocio y datos
    Comprensión del negocio y datos :done,    f1, 2026-09-08, 2026-09-21
    section Fase 2 · Datos
    Preprocesamiento                 :active,  f2, 2026-09-22, 2026-10-12
    section Fase 3 · Modelado
    Modelado (redes neuronales)      :         f3, 2026-10-06, 2026-10-19
    section Fase 4 · Evaluación
    Evaluación walk-forward          :         f4, 2026-10-20, 2026-10-26
    section Fase 5 · Despliegue
    Despliegue y artefactos          :         f5, 2026-10-27, 2026-11-02
    section Fase 6 · Monitoreo
    Plan de monitoreo                :         f6, 2026-11-03, 2026-11-09
```

**Posibles regresos.** Si en la fase 2 aparecen quiebres no previstos, se vuelve a la fase 1 para
ajustar las variables; si en la fase 4 la red no le gana a la línea base (o el ancho de banda no
baja de ±6 % con cobertura ≥80 %), se vuelve a la fase 3 (o a la 2, si el problema son los datos).

---

## 6. Conclusiones

En esta primera fase logramos **entender bien el problema**: una entidad financiera necesita un
pronóstico del tipo de cambio de venta a 20 días que sea más **útil** que el que usa hoy (una banda
muy amplia de ±13–14 %). Lo tradujimos a un problema de **regresión de series de tiempo** con una
variable objetivo clara (el indicador 318 del BCCR) y con **criterios de éxito medibles y fuera de
muestra**, corrigiendo la versión original: en lugar de $R^2$ y prueba $F$ (de inferencia dentro de
muestra), usamos **MAE/MAPE frente a líneas base** y **cobertura y ancho de la banda**.

Confirmamos que los datos alcanzan y sobran para empezar: son datos **públicos y oficiales** del
BCCR, ya descargados y documentados, con más de 10 años de historia útil para las 7 series
elegidas, y con una descripción estadística que ahora distingue el **régimen reciente** (2016–2026)
del histórico completo. Identificamos los principales riesgos (fuga de información, quiebres de
metodología, sobreajuste, inestabilidad de la red, y no ganarle a la línea base) y cómo los
controlamos.

El proyecto es **factible y conveniente**: hay datos de calidad, el problema se puede abordar con
una **red neuronal** simple e interpretable (apoyada en técnicas de importancia de variables), no
hay problemas legales ni éticos, los recursos necesarios son mínimos y el flujo es reproducible. El
siguiente paso es la **fase de preparación de datos (fase 2 de CRISP-ML(Q))**, que se documenta en
el cuaderno de preprocesamiento.

---

## 7. Referencias

Banco Central de Costa Rica. (2026). *API de indicadores económicos (SDDE)*.
https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API. Datos descargados el 7 de
septiembre de 2026.

Diebold, F. X., & Mariano, R. S. (1995). Comparing predictive accuracy. *Journal of Business &
Economic Statistics, 13*(3), 253–263.

Garita Garita, J., & Ulate Sancho, C. (2025). *Forecasting Nominal Exchange Rate using Deep
Neural Networks*. Banco Central de Costa Rica.
https://repositorioinvestigaciones.bccr.fi.cr

Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. *Neural Computation, 9*(8),
1735–1780.

Hyndman, R. J., & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice* (3.ª ed.).
OTexts. https://otexts.com/fpp3/

Meese, R. A., & Rogoff, K. (1983). Empirical exchange rate models of the seventies: Do they fit
out of sample? *Journal of International Economics, 14*(1–2), 3–24.

Studer, S., Bui, T. B., Drescher, C., Hanuschkin, A., Winkler, L., Peters, S., & Müller, K.-R.
(2021). Towards CRISP-ML(Q): A machine learning process model with quality assurance methodology.
*Machine Learning and Knowledge Extraction, 3*(2), 392–413.

*Base de cálculo de empresa — Base riesgo TC 06.2026.xlsx*. (2026). Documento interno.
