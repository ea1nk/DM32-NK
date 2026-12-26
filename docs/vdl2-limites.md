<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# VDL2 en el DM-32UV: por qué aún no decodifica

[English](vdl2-limits.md) · **Español**

**Herramientas de señal > VDL2** es una **beta**: el receptor está escrito y revisado con las normas, pero en esta radio
todavía no decodifica tramas reales de forma fiable. Aquí se explica por qué, con lo que se midió.

## En resumen

- El decodificador está bien: en el PC decodifica señales generadas según ETSI EN 301 841-2 y el ICAO Doc 9776, y una
  grabación pública de tráfico real confirmó su código Reed-Solomon.
- En la radio se encuentran las ráfagas (se lee su cabecera), pero **todas las tramas fallan el CRC**.
- **La causa es la vía de recepción de la radio, no el decodificador.** El DM-32UV no tiene salida I/Q: los modos de datos
  se leen del **discriminador FM** del chip de RF. VDL2 es D8PSK, y una cuarta parte o más de sus símbolos salen mal por
  esa vía.
- Como esta radio no tiene otra vía, de momento no se puede arreglar en el firmware.

## Hallazgo definitivo (26 de diciembre de 2026)

Una campaña de ráfagas controladas enviadas con el HackRF, 8 sin ningún salto de 180° y 8 con saltos de 180° aislados,
comparando cada salto con el enviado, zanja la causa (herramientas en `tools/fork/vdl2_forense/`):

![Trazas muestra a muestra alrededor de transiciones de 135° y 180°, captura frente a la ideal](vdl2-trazas-180-135.png)

| Saltos | Error de símbolo |
|---|---|
| 180° | **93 %** |
| Los demás, en ráfagas sin saltos de 180° | 8,6 %; **0,3 % con un ecualizador lineal** |
| 180° con ese ecualizador | 97 % |

- En un discriminador FM ideal, una transición de 180° es un pico estrecho de frecuencia, de unos 7,5 pasos por símbolo
  (unos 9,8 kHz), mientras la envolvente pasa cerca de cero. La salida de la radio no pasa de unos 4 pasos por símbolo
  (unos 5,6 kHz), la altura de una transición de 135°, y con cualquier signo.
- Integrado, un salto de 180° se lee como uno de 135° (mediana 3,31 en los dos): **el medio giro llega al audio como un
  ±135° de signo al azar**. El demodulador del chip de RF comprime o trunca el pico, o pierde fase donde la envolvente
  cruza cerca de cero; ninguna muestra llega al fondo de escala del ADC.
- Frente a la ideal pasada por la respuesta lineal ajustada de la radio, el 98 % de las transiciones de 180° conserva un
  residuo que un camino lineal no explica (el 19 % en una simulación lineal, con cualquier signo), en contra del signo del salto el 98 % de las
  veces y de unas dos muestras. No es un clic aditivo de FM. En ese lote no deja una cola dominante en la tasa de error de
  los vecinos (13-14 % junto a un salto de 180°, 15 % en el resto), a ese nivel de señal.
- La parte de ancho de banda y fase existe pero es lineal: un ecualizador de 21 coeficientes baja los demás saltos del
  8,6 % al 0,3 % de error, y en la simulación lineal baja los de 180° del 27,5 % al 0,4 %. En la radio siguen al 97 %: el
  colapso no es lineal y nada lo recupera.
- Tampoco lo recuperan el recorte, los filtros de mediana ni una ventana central, y los borrados de Reed-Solomon no
  pueden: un salto de 180° no se distingue de uno de 135°.
- En VDL2 real, los saltos de 180° dan por sí solos un 11,5 % de error de símbolo y el resto un 6 %: el 20-30 % medido
  el 25 de diciembre.

**La vía de audio y discriminador FM queda cerrada para VDL2 en esta radio.** Solo la reabriría un punto de FI o I/Q real,
o un SDR externo.

## Limitaciones conocidas

| Limitación | Qué pasa |
|---|---|
| **Saltos de fase de 180°** | D8PSK envía 3 bits por símbolo como un salto de fase de 0°, ±45°, ±90°, ±135° o 180°. El discriminador FM da el salto como un pulso de frecuencia. Los saltos de hasta ±135° salen limpios; los de **180°** pasan por amplitud cero y el discriminador pierde parte del salto: salen entre 2,4 y 4,2 unidades, mezclados con los de ±135° (3 unidades) |
| **Errores de símbolo** | El 22 de diciembre, con el mejor umbral, unos 10 de 142 símbolos salían mal en una ráfaga. Comparados uno a uno con los enviados, el 25 de diciembre: **entre 35 y 55 mal de 164** (de una cuarta a una tercera parte), y en todos los tamaños de salto, no solo en el de 180° |
| **La corrección de errores no da para tanto** | El código Reed-Solomon de VDL2 (ICAO Anexo 10 Vol. III 6.4.3.1.2) corrige pocos octetos por bloque. Probado en el PC con las capturas de la radio: recuperó 2 de 32 ráfagas fallidas (de 3 a 5 buenas de 35), las dos cortas. No compensa meterlo en la radio |
| **La vía de audio** | Medida con tonos FM: plana de 100 Hz a unos 8 kHz, −4 dB a 9 kHz, −8 dB a 12 kHz, sin paso alto ni de-énfasis. Un ecualizador que deshace esa caída baja los errores de 46 a 39 de 164 de media (32 ráfagas): un poco, lejos de decodificar |
| **Nivel de audio** | Con la ganancia de audio por defecto las muestras se recortan; unos 5 dB menos quitan el recorte, pero las tramas siguen fallando. No es la causa |
| **Nivel de señal** | Los errores son mínimos a nivel medio y suben con señal fuerte (el receptor se satura): un avión cercano no lo arreglaría |
| **Los ajustes del chip de RF** | Probados el 25 de diciembre: el ancho del filtro de recepción, el AFC apagado, la ganancia tras el demodulador y la de audio. Ninguno dio una trama con el CRC bien |
| **Falsos enganches** | En una frecuencia real de la banda aérea, muchas ráfagas son ruido tomado por un sincronismo; las pocas reales llegan débiles |

**Por qué TETRA funciona por la misma vía y VDL2 no:** TETRA usa π/4-DQPSK, cuyos saltos son de ±45° y ±135°, nunca de
180°. El discriminador los maneja bien. VDL2 es el único modo de datos de esta radio con saltos de 180°.

## Cómo se midió

El 22 de diciembre de 2026, con una compilación de diagnóstico que guarda en memoria las muestras del discriminador de la
radio a 32 kHz:

1. Un HackRF envió ráfagas VDL2 generadas según la norma, en 434,375 MHz y a baja potencia, a la DM-32UV cercana.
2. La compilación de diagnóstico guardó la salida del discriminador que ve el decodificador; se leyó por el enlace de
   depuración USB.
3. En el PC se midió el salto de fase de cada símbolo frente al enviado. Los de 0° a ±135° caían en su sitio; los de 180°
   se repartían sobre los de ±135°.

Después, el 23 de diciembre, se revisó el código Reed-Solomon de VDL2 con el ICAO Anexo 10 (cuerpo, raíces, qué
comprobaciones envía un bloque corto), se confirmó con una grabación pública y se probó con las ráfagas fallidas de la
radio, con el resultado de arriba.

El 25 de diciembre una segunda ronda comparó cada símbolo con el enviado, en fracciones de muestra, y barrió la vía de
audio con tonos FM, el nivel de señal y los ajustes del chip de RF: las cifras de la tabla.

## Qué podría cambiarlo

- Una vía I/Q del chip de RF, si alguna vez se encuentra en esta placa.
- Capturas de alguien que viva cerca de un aeropuerto, para ver si las señales reales fuertes se portan mejor que las del
  banco.

**Para quien quiera probar:** la compilación de diagnóstico es `python3 tools/build_current.py --vdl2-capture`; las
capturas se leen con [`tools/fork/vdl2_capture.py`](../tools/fork/vdl2_capture.py). Las capturas de tráfico real son
bienvenidas.

## Normas

ETSI EN 301 841-1 y -2 (VDL Modo 2), ICAO Anexo 10 Vol. III (6.4.3.1.2, el código Reed-Solomon), ICAO Doc 9776 (manual
de VDL Modo 2).
