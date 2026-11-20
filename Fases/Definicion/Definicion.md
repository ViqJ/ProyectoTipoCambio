Predicción del tipo de cambio CRC/USD a 20 días con aprendizaje automático

Curso: CI-0148 | Fecha: 8/9/2026
Integrantes: Leonardo Calderón Rivera C31452, Juan José Víquez Ríos C38567
Entregable: Fase 1 de CRISP-ML(Q) — Comprensión del negocio y de los datos
1. Introducción
Este documento corresponde a la primera fase de un proyecto de aprendizaje automático que queremos hacer con la metodología CRISP-ML(Q). En esta fase lo que se hace es entender el problema, entender quién lo tiene y revisar si los datos que conseguimos alcanzan para resolverlo. No hay todavía ningún modelo construido; aquí dejamos claro qué queremos predecir, con qué datos contamos y por qué creemos que el proyecto es viable.
El documento está organizado así: primero explicamos el contexto (una entidad financiera que necesita conocer el tipo de cambio de los próximos 20 días), después definimos el objetivo de negocio y el objetivo de aprendizaje automático con sus criterios de éxito, luego describimos e inventariamos los datos que ya descargamos del Banco Central de Costa Rica (BCCR), hacemos un estudio de factibilidad, listamos los riesgos con su plan de calidad, y por último planteamos los objetivos y el plan de trabajo por fases.
Contexto general del estudio: es un problema del área financiera, específicamente de tipo de cambio. Costa Rica tiene un tipo de cambio que el BCCR deja moverse dentro de un esquema de flotación administrada: el banco interviene cuando hace falta, pero el precio lo forman la oferta y la demanda de dólares en el mercado (MIF, Mercado Integrado de Liquidez y el mercado mayorista de monedas). Por eso el tipo de cambio depende de cuántos dólares entran al país (exportaciones, turismo, remesas, inversión extranjera) y cuántos salen (importaciones, pago de deuda), además de las tasas de interés en colones y en dólares.
2. Revisión de literatura
De acuerdo a lo mencionado por la financiera el tipo de cambio CRC DOL se puede ver afectado entre otras variables por:
Oferta y demanda de divisas: si entran más dólares de los que salen, el colón tiende a fortalecerse (el tipo de cambio baja o sube menos); si faltan dólares, el tipo de cambio sube. Entonces variables como exportaciones, importaciones, remesas o reservas internacionales son relevantes.
Como referencia principal usamos un documento de investigación publicado por el BCCR en su repositorio de investigaciones sobre pronóstico del tipo de cambio en Costa Rica, que nos sirvió para conocer qué variables y qué tipo de modelos se han probado localmente. La referencia completa la dejamos en la sección de referencias, aunque todavía nos falta completar los datos de autor y año del documento exacto.
3. Comprensión del negocio y de los datos
3.1 Objetivo de negocio
La parte interesada es una entidad financiera. Hoy, para tomar decisiones (por ejemplo, precios, coberturas o decisiones de tesorería), la entidad necesita saber en qué rango se va a mover el tipo de cambio (dólar) durante los próximos 20 días.
Lo que hacen actualmente de acuerdo a Base de Calculo de Empresa, es bastante sencillo: toman el tipo de cambio de venta de los últimos días, lo miran en varias ventanas de tiempo (por ejemplo 521, 252, 120 y 30 días) y con eso calculan un mínimo y un máximo para los próximos 20 días. Cuando validaron ese método con un caso real, el resultado fue una banda muy amplia.
Métrica / Parámetro
Valor
 
Mínimo pronosticado
395,12
Valor real
457,17
Máximo pronosticado
518,47
Error del mínimo
-14 %
Error del máximo
+13 %

El problema es que esa banda de ±13 % o ±14 % es tan amplia que casi no sirve para tomar decisiones. El objetivo de negocio es entregar un pronóstico del tipo de cambio más útil: que tenga un error menor y, si se da una banda (mínimo–máximo), que sea más angosta que la actual, sin que deje de contener al valor real.
3.2 Objetivo de aprendizaje automático
Tradujimos el problema de negocio a un problema de aprendizaje automático:
Aspecto
Definición
 
Tipo de tarea
Regresión (pronóstico de serie de tiempo)
Entrada
Historial del tipo de cambio de venta y de 6 indicadores económicos del BCCR
Salida
Pronóstico del tipo de cambio de venta para los próximos 20 días hábiles, con su valor esperado y un intervalo mínimo–máximo
Unidad de predicción
Cada día hábil futuro (horizonte de 20 días hábiles, que es aproximadamente un mes)
Variable objetivo
Tipo de cambio de venta del dólar publicado por el BCCR (indicador 318)

En palabras sencillas: queremos que con los datos que ya tenemos, el modelo "aprenda" cómo se ha comportado el tipo de cambio y nos diga hacia dónde va en el próximo mes, mejor de lo que lo hace hoy la entidad.
3.3 Criterios de éxito
Necesitamos poder medir si el proyecto funcionó. Definimos dos niveles:
Criterio de negocio: reducir el error de decisión de la entidad. En concreto, que la banda pronosticada sea claramente más angosta que la actual (±13 % / ±14 %) y que el valor real quede dentro de la banda la mayoría de las veces (proponemos al menos el 80 % de los casos en la validación).
Criterio de aprendizaje automático (Métrica y Línea Base)
Para evaluar el desempeño del modelo de regresión lineal múltiple, utilizaremos como línea base principal el proceso actual de la entidad financiera (su modelo analítico en Excel), el cual calcula bandas a 20 días basadas en métricas históricas fijas.
Métrica seleccionada: R² ajustado (Coeficiente de determinación ajustado) complementado con la Varianza de los Residuos (σ²).
Justificación de la métrica: En regresión lineal múltiple, el R² ajustado mide qué proporción de la variabilidad del tipo de cambio logra explicar el modelo, penalizando la inclusión de variables que no aporten valor real. Además, analizar la varianza de los residuos nos permite evaluar la dispersión de los errores para construir bandas de predicción más estrechas.
Línea base (Modelo en Excel de la entidad): El modelo actual en Excel genera un margen de error muy amplio (±13 % / ±14 %) y, al no ser un modelo estadístico multivariado optimizado, posee un desempeño equivalente a una explicación de varianza muy baja con alta dispersión en sus errores.
Valor umbral justificado:
R² ajustado > 0,75: El modelo de aprendizaje automático debe explicar al menos el 75 % de la variabilidad del tipo de cambio a 20 días hábiles.
Reducción de la varianza del error: La varianza de los residuos del modelo debe ser significativamente menor que la dispersión del modelo en Excel de la entidad, permitiendo estrechar la banda pronosticada al menos a la mitad (un rango máximo de ±5 % / ±6 %) manteniendo al menos un 80 % de cobertura sobre el valor real.
Significancia global: El estadístico F del modelo debe ser estadísticamente significativo (p < 0,05), demostrando que el conjunto de predictores económicos (TPM, RIN, etc.) supera el cálculo empírico en Excel.
3.4 Inventario y descripción de los datos
Origen y proceso de recolección
Los datos provienen del Banco Central de Costa Rica (BCCR), de su API pública de indicadores económicos (SDDE). Los descargamos directamente con un script propio el 7 de setiembre de 2026, una sola petición por indicador con todo el histórico disponible. Cada descarga quedó registrada en una bitácora (URL consultada, fecha y hora, número de datos) y cada archivo tiene su checksum para poder verificar que no se alteró. Todo eso está documentado en la carpeta data/raw/bccr/ del repositorio del proyecto.
En total descargamos 34 series del BCCR (15 diarias, 11 mensuales y 8 trimestrales, aproximadamente 100 mil observaciones). Para este proyecto no usamos todas porque serían demasiadas variables para un primer modelo; elegimos 6 predictores que creemos que son los más directos, más la variable objetivo.
Variables elegidas
Código
Serie
Periodicidad
Período
Nº de datos
Para qué la usamos
 
318
Tipo de cambio de venta (objetivo)
Diaria
1983–2026
15.956
Es lo que queremos pronosticar
317
Tipo de cambio de compra
Diaria
1983–2026
15.956
El margen compra/venta muestra presión del mercado
5970
Reservas internacionales netas (RIN)
Diaria
2006–2026
7.551
Colchón de dólares con que el BCCR puede intervenir
3541
Tasa de política monetaria (TPM)
Diaria
2010–2026
6.094
Señal de tasas de interés en colones
22492
Ventas de moneda extranjera de los intermediarios
Diaria
2008–2026
4.614
Lado de la demanda diaria de dólares
33
Exportaciones FOB
Mensual
2012–2026
175
Oferta de dólares por comercio
159
Importaciones CIF
Mensual
2012–2026
175
Demanda de dólares por comercio

Nota: las exportaciones e importaciones son mensuales, así que en el modelo entrarían con rezago (el último valor publicado), como contexto macro que cambia despacio.
Descripción estadística preliminar
Hicimos un resumen básico de la variable objetivo y de los predictores con valores claros:
Serie
Mínimo
Máximo
Promedio
 
TC venta (¢/US$)
42,60
698,44
363,45
TC compra (¢/US$)
42,10
691,76
359,03
RIN (millones de US$)
2.312,60
20.972,92
7.602,95
TPM (%)
0,75
9,00
4,32
Exportaciones FOB (millones de US$)
652,93
2.152,73
1.114,50
Importaciones CIF (millones de US$)
995,05
2.452,94
1.511,16

Observaciones sobre los datos:
Datos faltantes: dentro de los períodos indicados no encontramos valores faltantes. Las series diarias solo tienen datos en días hábiles (no hay sábados, domingos ni feriados), lo cual es normal en este tipo de datos.
Valores extremos: el tipo de cambio pasó por regímenes distintos (en el pasado hubo bandas muy rígidas y valores muy bajos), por eso el mínimo histórico es tan bajo. Para el modelo pensamos usar principalmente los últimos 10 años (2016–2026), que representan el régimen actual, y evitar así que el modelo aprenda de una época que ya no existe.
Posibles sesgos: algunas series cambian de metodología o de base (por ejemplo, la balanza de pagos pasó de una norma a otra, y el comercio exterior cambió de base en 2012). Por eso elegimos un período más reciente y dejamos anotado en la documentación qué series tienen estos "quiebres", para no mezclar sin cuidado.
3.5 Estudio de factibilidad
Disponibilidad y calidad de los datos. Sí hay suficientes datos: más de 15 mil observaciones diarias del tipo de cambio y más de 4 mil de las variables de mercado, con una ventana de 10 años para entrenar. Son datos oficiales y públicos del BCCR, de buena calidad y representativos del fenómeno (son los datos reales del mercado). No creemos que necesitemos datos sintéticos.
Aplicabilidad. El aprendizaje automático sí puede ayudar: el proceso actual usa una sola variable (el tipo de cambio de venta) y produce bandas muy amplias. Con más variables y un modelo que calibre el intervalo podríamos mejorar. Aun así, somos conscientes de que primero hay que ganarle a las líneas base triviales; si no se les gana, no valdría la pena complicar el modelo.
Limitaciones legales y éticas. Los datos son públicos y no contienen información personal de nadie (no hay clientes, no hay datos de personas), así que no se requiere consentimiento ni anonimización. No vemos riesgo de discriminación porque el modelo trabaja con un indicador macroeconómico agregado. El uso es interno de la entidad para apoyar decisiones; no se usa para algo como crédito a personas.
Robustez y escalabilidad. Los datos pueden tener ruido (días raros, feriados, intervenciones puntuales del BCCR) y habrá que cuidar eso en la limpieza. El volumen es pequeño (miles de filas), así que la escala no es un problema ni de datos ni de cómputo.
Explicabilidad. Para la entidad es importante entender por qué el modelo dice lo que dice. Por eso preferimos modelos simples e interpretables (por ejemplo regresión o un árbol/random forest pequeño) antes que redes neuronales complejas, al menos en esta etapa.
Disponibilidad de recursos. Tenemos los datos ya descargados, una computadora normal, Python con su entorno virtual y las librerías básicas. No hace falta nada especial.
Reproducibilidad. Guardamos el código en un repositorio con el entorno virtual, los scripts de descarga documentados, la bitácora de consultas y el checksum de cada archivo. Para el modelado fijaremos semillas aleatorias para que los resultados se puedan repetir.
Mantenibilidad y monitoreo. Una vez que exista el modelo, habría que reentrenarlo con cierta frecuencia (por ejemplo mensual o trimestral) y vigilar que el error no crezca con el tiempo, porque el tipo de cambio cambia de comportamiento (por ejemplo, si el BCCR cambia su forma de intervenir). No se planea mantenerlo.
3.6 Riesgos, contingencias y aseguramiento de calidad (Q)
Siguiendo CRISP-ML(Q), pensamos en qué puede salir mal y cómo lo vamos a controlar. La columna "Q" indica la acción preventiva y cómo vamos a comprobar que el riesgo está controlado. La fase se refiere a la etapa de CRISP-ML(Q) donde aparece el riesgo.
#
Riesgo
Fase
Impacto
Probabilidad
Aseguramiento de calidad (Q)
Contingencia
 
1
Objetivo mal definido o mal entendido con la entidad
1
Alto
Media
Confirmar con la entidad, por escrito, el objetivo, la unidad de predicción y el criterio de éxito antes de seguir
Repetir la fase 1 y redefinir el objetivo
2
Fuga de información (usar datos futuros para predecir el pasado)
2
Alto
Media
Separar entrenamiento/prueba por tiempo (nunca aleatorio) y usar solo datos disponibles en cada fecha
Rehacer el particionado y volver a entrenar
3
Quiebres de metodología en las series (ej. comercio exterior, balanza de pagos)
2
Medio
Media
Documentar los quiebres y usar la ventana 2016–2026; revisar gráficamente cada serie
Cambiar de ventana o excluir la serie problemática
4
Sobreajuste (el modelo memoriza y falla con datos nuevos)
3
Alto
Media
Validación con datos fuera de muestra (walk-forward) y comparación contra líneas base
Simplificar el modelo o agregar regularización
5
No lograr ganarle a las líneas base triviales
3–4
Alto
Media
Criterio de éxito definido desde el inicio (R2)
Revisar variables o aceptar un modelo simple si es suficiente
6
Degradación del modelo con el tiempo (el mercado cambia)
6
Medio
Media
Monitorear el R2 en producción y reentrenar periódicamente
Reentrenar con datos recientes y re-evaluar
7
Datos con valores raros o faltantes no detectados
2
Medio
Baja
Control de calidad: resúmenes, gráficas y conteo de faltantes de cada serie
Limpiar o imputar y documentar el cambio

4. Objetivos
Objetivo general
Desarrollar un modelo de aprendizaje automático que pronostique el tipo de cambio de venta del dólar (CRC/USD) para los próximos 20 días hábiles, con un error menor que las líneas base simples (persistencia y promedio de 30 días) y con una banda de pronóstico más angosta que la que usa actualmente la entidad (±13–14 %).
Objetivos específicos
Preparar y documentar un conjunto de datos con al menos 10 años del tipo de cambio de venta y de 6 indicadores económicos del BCCR (fase 1 y 2).
Definir y medir las líneas base triviales para tener con qué comparar.
Construir y comparar al menos dos modelos de pronóstico simples e interpretables (por ejemplo regresión y random forest).
Evaluar los modelos con validación por tiempo (walk-forward) y verificar que cumplen el criterio de éxito (R2).
Documentar todo el proceso para que sea reproducible y dejar el plan de monitoreo.
5. Plan de trabajo
Organizamos el plan según las fases de CRISP-ML(Q). El proceso no es lineal: puede haber regresos (por ejemplo, si la calidad de los datos no pasa el control, se vuelve a la fase de datos). Las fechas dependen de la carta al estudiante y las dejamos marcadas con corchetes para completarlas.
Estimación del esfuerzo según la metodología: las fases de datos (1 y 2) ocupan cerca de la mitad del tiempo; modelado y evaluación (3 y 4), cerca de una cuarta parte; y despliegue y gestión (5 y 6), cerca de una quinta parte.
Fase CRISP-ML(Q)
Actividades principales
Semanas (según carta)
Entregable
 
1. Comprensión del negocio y de los datos
Entender el problema, definir objetivo y criterios, inventariar datos, factibilidad, riesgos
[S1–S2]
Este documento
2. Datos
Limpieza, alineación de fechas, rezagos, partición por tiempo, línea base medida
[S3–S5]
Datos listos + script de preparación
3. Modelado
Probar modelos simples (regresión, random forest), ajustar
[S5–S6]
Modelos candidatos
4. Evaluación
Evaluar con walk-forward, comparar con línea base y con el proceso actual
[S7]
Resultados y elección del modelo
5. Despliegue
Documentar y dejar el modelo listo para usarse (aunque no se ejecute en el curso)
[S8]
Informe y artefactos
6. Monitoreo y mantenimiento
Describir cómo se detectaría la degradación y cómo se reentrenaría
[S9]
Plan de monitoreo

Posibles regresos a fases anteriores: si en la fase 2 encontramos datos con quiebres no previstos, volvemos a la fase 1 para ajustar las variables; si en la fase 4 el modelo no le gana a la línea base, volvemos a la fase 3 (o a la 2, si el problema son los datos).
6. Conclusiones
En esta primera fase logramos entender bien el problema: una entidad financiera necesita un pronóstico del tipo de cambio de venta a 20 días que sea más preciso que el que usa hoy (una banda muy amplia de ±13–14 %). Logramos traducirlo a un problema de regresión con una variable objetivo clara (el indicador 318 del BCCR) y con criterios de éxito medibles, incluyendo líneas base que ya medimos (R2).
También confirmamos que los datos alcanzan y sobran para empezar: son datos públicos y oficiales del BCCR, ya descargados y documentados, con más de 10 años de historia útil para las 7 series que elegimos. Identificamos los principales riesgos (fuga de información, quiebres de metodología, sobreajuste, no ganarle a la línea base) y cómo los vamos a controlar.
Consideramos que el proyecto es factible: hay datos de calidad, el problema se puede resolver con aprendizaje automático simple e interpretable, no hay problemas legales ni éticos, y los recursos necesarios son mínimos. El siguiente paso es pasar a la fase de preparación de datos (fase 2 de CRISP-ML(Q)).
Referencias
Banco Central de Costa Rica. (2026). API de indicadores económicos (SDDE) https://apim.bccr.fi.cr/SDDE/api/Bccr.Ge.SDDE.Publico.Indicadores.API. Datos descargados el 7 de septiembre de 2026.
Garita Garita, J., & Ulate Sancho, C. (2025). Forecasting Nominal Exchange Rate using Deep Neural Networks. Banco Central de Costa Rica. https://repositorioinvestigaciones.bccr.fi.cr
Base de cálculo de empresa Base riesgo TC 06.2026.xlsx. (2026). Documento interno.

