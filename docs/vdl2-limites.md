<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# VDL2 en el DM-32UV: por qué aún no decodifica

[English](vdl2-limits.md) · **Español**

**Herramientas de señal > VDL2** es una **beta**: el receptor está escrito y revisado con las normas, pero en esta radio
todavía no decodifica tramas reales de forma fiable. Aquí se explica por qué, con lo que se midió.

## En resumen

- El decodificador está bien: en el PC decodifica señales generadas según ETSI EN 301 841-2 y el ICAO Doc 9776, y una
  grabación pública de tráfico real confirmó su código Reed-Solomon.
- En la radio se encuentran las ráfagas (se lee su cabecera), pero **casi todas las tramas fallan el CRC**.
- **La causa es la vía de recepción de la radio, no el decodificador.** El DM-32UV no tiene salida I/Q: los modos de datos
  se leen del **discriminador FM** del chip de RF. VDL2 es D8PSK, y sus **saltos de fase de 180° se pierden** en un
  discriminador FM.
- Como esta radio no tiene otra vía, de momento no se puede arreglar en el firmware.

## Limitaciones conocidas

| Limitación | Qué pasa |
|---|---|
| **Saltos de fase de 180°** | D8PSK envía 3 bits por símbolo como un salto de fase de 0°, ±45°, ±90°, ±135° o 180°. El discriminador FM da el salto como un pulso de frecuencia. Los saltos de hasta ±135° salen limpios; los de **180°** pasan por amplitud cero y el discriminador pierde parte del salto: salen entre 2,4 y 4,2 unidades, mezclados con los de ±135° (3 unidades) |
| **Errores de símbolo** | Aun con el mejor umbral quedan unos **10 símbolos mal de 142** (un 7 %) en cada ráfaga |
| **La corrección de errores no da para tanto** | El código Reed-Solomon de VDL2 (ICAO Anexo 10 Vol. III 6.4.3.1.2) corrige pocos octetos por bloque. Probado en el PC con las capturas de la radio: recuperó 2 de 32 ráfagas fallidas (de 3 a 5 buenas de 35), las dos cortas. No compensa meterlo en la radio |
| **Ningún ecualizador ayuda** | El error no es una forma de filtro que se pueda deshacer: se pierde información cuando la señal pasa por cero |
| **Nivel de audio** | Con la ganancia de audio por defecto las muestras se recortan; unos 5 dB menos quitan el recorte, pero las tramas siguen fallando. No es la causa |
| **Frecuencia y filtro** | No influyen: el perfil de datos ya abre el filtro del chip de RF, en cualquier frecuencia y ancho de canal |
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

## Qué podría cambiarlo

- Un margen mayor del demodulador FM del chip de RF (FD6818), si existe un registro para ello; no hay ninguno documentado.
- Una vía I/Q del chip de RF, si alguna vez se encuentra en esta placa.
- Capturas de alguien que viva cerca de un aeropuerto, para ver si las señales reales fuertes se portan mejor que las del
  banco.

**Para quien quiera probar:** la compilación de diagnóstico es `python3 tools/build_current.py --vdl2-capture`; las
capturas se leen con [`tools/fork/vdl2_capture.py`](../tools/fork/vdl2_capture.py). Las capturas de tráfico real son
bienvenidas.

## Normas

ETSI EN 301 841-1 y -2 (VDL Modo 2), ICAO Anexo 10 Vol. III (6.4.3.1.2, el código Reed-Solomon), ICAO Doc 9776 (manual
de VDL Modo 2).
