# Guion de presentación — Fase 3 (10 minutos)

> Este guion acompaña a `resultados.ipynb`. Los números exactos están en
> `resumen_ejecutivo.md` y en las tablas de `tablas/`. Si un número no coincide,
> manda la tabla generada por el cuaderno.

## 0. Mensaje en una frase

**A 20 días el tipo de cambio es casi un random walk: ningún modelo complejo supera de
forma clara a la persistencia en el punto. La ganancia real está en cambiar de una banda
±13–14 % a intervalos calibrados de 3–5 % de ancho, distinguiendo el valor terminal de la
trayectoria completa.**

## 1. Problema (1 min)

- Predecir el tipo de cambio de **venta** CRC/USD (indicador BCCR **318**) a **20 días
  hábiles**.
- El procedimiento actual entrega una banda de **±13–14 %**. La pregunta es si se puede
  **reducir el ancho** manteniendo **cobertura calibrada**.
- Objetivo secundario: descubrir si hay patrones recurrentes (día 15, fin de mes,
  feriados, estacionalidad) que aporten capacidad predictiva, **sin programarlos a mano**.
- No se busca demostrar que una red neuronal funciona.

## 2. Auditoría: lo que estaba mal (2 min)

| Hallazgo | Qué implicaba |
|---|---|
| Las cifras preliminares (MAE 4,35 / MAPE 0,907 %) coinciden con **prueba**, no con validación | Se rompió el protocolo de test sellado; el número era optimista |
| Exportaciones/importaciones se adelantaban al día 1 del mes siguiente | Fuga de 30–45 días dentro del horizonte de 20 días |
| Grilla lunes–viernes con feriados | Sesiones ficticias; flujos replicados en días sin mercado |
| Objetivo en niveles, no en retornos | Riesgo de regresión espuria |
| Sin intervalos calibrados por horizonte | La banda no tenía justificación estadística |

**Cómo se corrigió:** calendario de sesiones MIF (serie 22492), rezagos de publicación
explícitos, flujos 0 en días sin sesión, objetivo en retorno logarítmico, purga de 20
orígenes en cada corte, y test 2025–2026 sellado.

> Si preguntan por la fuga mensual: se probó el mismo modelo con y sin el adelanto. El
> adelanto **no mejora** el modelo en esta muestra; el sesgo principal vino de evaluar
> sobre prueba, no de la fuga mensual. Aun así, la fuga era real y había que corregirla.

## 3. Qué se hizo (1 min)

- Dataset v2 con ~2.700 sesiones (2016–2026) y variables de TC, calendario, mercado,
  macro nacional e internacional.
- Matriz de experimentos **A–F**: TC solo; + calendario; + mercado; + macro; +
  internacional; todo.
- Evaluación **walk-forward** con ventana expansiva y reajuste cada 20 sesiones.
- Modelos: persistencia, media móvil, media estacional, ARIMA, Ridge, ElasticNet,
  LightGBM, Prophet y MLP. LSTM/GRU queda pendiente y condicionado.
- Intervalos: conformal split, conformal móvil, cuantílico LightGBM y banda empírica.

## 4. Resultado 1: qué información aporta (2 min)

- El mejor bloque es **B: historia del TC + calendario**.
- Agregar mercado (C), macro (D), internacional (E) o todo (F) **empeora** el error en
  validación. No porque esas variables sean irrelevantes, sino porque con ~2.500
  observaciones y 20 días de horizonte añaden ruido/overfitting.
- La ablación muestra que la mejora viene de la **estacionalidad mensual**.
  - Día de la semana: sin mejora clara.
  - Día 15 / fin de mes: sin mejora clara por separado.
  - Feriados: sin mejora clara por separado.
- **Mensaje:** no hay evidencia de un patrón fuerte de “día 15” o “fin de mes”; sí de
  estacionalidad anual agregada. Es una hipótesis económica (turismo, exportaciones,
  pagos fiscales, aguinaldo), no una relación causal demostrada.

## 5. Resultado 2: modelos (2 min)

- Mejores modelos puntuales: **ElasticNet/Ridge con calendario mensual** (MAE ≈ 5,31–5,32).
- Persistencia: referencia muy fuerte. La diferencia de Ridge/ElasticNet **no es
  estadísticamente significativa** (DM-HAC p ≈ 0,18).
- La media estacional simple de 5 años queda casi igual en MAE (≈ 5,34) y **sí** mejora
  de forma significativa (p ≈ 0,01): la señal es estacionalidad agregada, no una no
  linealidad compleja.
- MLP, ARIMA y Prophet no mejoran. LightGBM queda en un punto intermedio.
- **Mensaje:** a 20 días, la mejora en el punto es pequeña; el valor está en los
  intervalos.

## 6. Resultado 3: intervalos (2 min)

- Distinguir dos objetos:
  - **Intervalo terminal:** dónde estará el TC en `t+20`.
  - **Banda de trayectoria:** mínimo y máximo de todo el recorrido `t+1 … t+20`.
- La banda actual ±13,5 % tiene **27 % de ancho** y cobertura ~100 %.
- **Valor terminal:** la banda empírica del 80 % logra **81,9 % de cobertura con 3,46 %
  de ancho**. El conformal móvil del **ensemble 50/50** da **88,8 % con 3,95 %** (el mejor
  interval score); el de Ridge da 85,4 % con 4,17 %; el nominal 70 % del Ridge da 79,2 %
  con 3,38 % (el más cercano a una cobertura objetivo del 80 %).
- **Trayectoria completa:** el percentil 80 del radio solo cubre **64,7 %** en validación;
  el percentil 90 fijo logra **80,9 % con 4,59 % de ancho**; la banda móvil 80 % cubre
  **88,6 % con 6,36 %**. Es un evento conjunto más exigente que el terminal.
- El cuantílico LightGBM **subcubre** (52,6 %); se reporta como resultado negativo.
- **Mensaje:** se puede reducir el ancho varias veces manteniendo cobertura calibrada.
  El intervalo terminal no es la banda de trayectoria.

## 7. Límites y siguientes pasos (1 min)

- Solo ~24 periodos independientes de 20 días en validación: potencia limitada.
- Fechas exactas de publicación del BCCR pendientes de verificación.
- Test 2025–2026 sellado; no se usó para seleccionar.
- LSTM/GRU no ejecutado: no hay evidencia que lo justifique todavía.
- Siguientes pasos: verificar metadatos de publicación, ampliar indicadores
  (MONEX/MIF, intervenciones, liquidez), evaluar regímenes, intervalos por régimen y
  evaluación final única en test.

## Frases de cierre

- “No encontramos evidencia para preferir una red neuronal; encontramos evidencia para
  preferir un modelo simple con una banda calibrada.”
- “El resultado más valioso no es un MAE más bajo, sino un intervalo más angosto con
  cobertura verificable.”
- “El test sigue sellado: la evaluación final se hará una sola vez, con el método
  pre-registrado.”
