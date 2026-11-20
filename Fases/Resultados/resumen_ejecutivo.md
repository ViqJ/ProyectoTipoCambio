# Resumen ejecutivo — Fase 3

**Fecha:** 2026-11-19  
**Datos:** BCCR hasta 2026-11-18 · validación 2023–2024 · prueba 2025–2026 sellada

## 1. Auditoría
- Las cifras preliminares de persistencia (MAE 4,35 / MAPE 0,907 %) coinciden con el
  conjunto de **prueba**, no con validación (MAE 6.07 en la versión
  corregida; 5,88 en el dataset original).
- El dataset previo alineaba exportaciones/importaciones al día 1 del mes siguiente:
  fuga de 30–45 días dentro del horizonte de 20 días.
- La grilla lunes–viernes incluía feriados y rellenaba flujos con el valor del día anterior.

## 2. Qué información aporta
- Mejor grupo: **B_TC_calendario** con **Ridge**
  (MAE 5.49).
- Agregar mercado, macro o variables internacionales **no mejora** en validación.
- La mejora del calendario se concentra en **estacionalidad mensual**; día 15, fin de
  mes y día de semana no aportan; feriados aportan algo, pero menos.

## 3. Modelos
- Mejor modelo puntual: **ElasticNet B2**, MAE 5.31,
  RMSE 7.01, MAPE 1.00 %.
- Persistencia: MAE 6.07. La diferencia de ElasticNet/Ridge es modesta
  y la prueba de Diebold–Mariano no es concluyente al 5 % (p ≈ 0,18).
- El promedio estacional de 5 años sí mejora de forma significativa (DM p ≈ 0,01):
  la señal es estacionalidad agregada, no una no linealidad compleja.
- MLP, ARIMA y Prophet no superan a los modelos simples.

## 4. Intervalos
- Mejor interval score: **Conformal móvil 80% — Ensemble 50/50**, cobertura 88.8 %,
  ancho 3.95 % del TC.
- Banda de trayectoria móvil 80 %: cobertura 88.6 %,
  ancho 6.36 %. La banda fija del 80 % solo cubre 64,7 %; el
  percentil 90 fijo logra 80.9 % con
  4.59 % de ancho.
- Actual ±13,5 %: cobertura 100.0 %,
  ancho 27.00 % (terminal) y 27.00 % (trayectoria).
- **Mensaje:** el intervalo terminal calibrado es ~6.8 veces más
  angosto que la banda actual; la banda de trayectoria móvil es ~4.2 veces
  más angosta (la banda fija del 90 % es ~5.9 veces más angosta).
  El intervalo terminal no es la banda de trayectoria.
- **Recomendación:** para producción, usar el **conformal móvil** por su adaptación a
  regímenes; la banda empírica fija queda como benchmark transparente y el cuantílico
  LightGBM como experimento (subcubre en esta muestra).

## 5. Límites y pendientes
- Solo ~24 periodos independientes de 20 días en validación: potencia estadística limitada.
- Fechas exactas de publicación del BCCR pendientes de verificación.
- Test 2025–2026 sellado; no se usó para seleccionar.
- LSTM/GRU no ejecutado: no hay evidencia que lo justifique todavía.
