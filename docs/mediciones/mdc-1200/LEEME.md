<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->
# MDC-1200: ráfaga de identificación al empezar a transmitir (2026-12-25)

[English](README.md) · **Español**

> Solo a título informativo: un montaje casero con un HackRF, no un laboratorio acreditado ([por qué](../LEEME.md)).

Firmware `c4922592-eu`. VFO FM, 434,375 MHz, 12,5 kHz, potencia L−, PTT de 3 s por el enlace de depuración.
Modos > FM: MDC PTT ID "At start", MDC unit ID 1234. Capturado con el HackRF por el aire (2 Msps, 100 kHz por debajo).

| Comprobación | Resultado |
|---|---|
| Decodificador propio en el PC (`mdcpy.py`, tonos por correlación a 48 kHz) | sincronismo 07 09 2A 44 6F sin errores, preámbulo 56 bits 0101…, op 01, arg 80 (inicio de TX), unidad 1234 |
| CRC-16 | enviado 7D57, calculado 7D57 |
| Bits de paridad | 0 erróneos de 56 |
| Decodificador del firmware (`core/mdc/mdc1200.c`, a 8 kHz, `mdcfw.c`) | op 01 arg 80 unidad 1234, 0 CRC malos |
| Tonos | 1200,0 Hz y 1805,8 Hz |
| Duración | 173 ms (208 bits a 1200 bit/s) |
| Inicio | unos 100 ms tras subir la portadora, como dice la especificación |
| Desviación | pico 786 Hz, rms 416 Hz (canal de 12,5 kHz) |

La desviación es baja: la especificación avisa de que el nivel en 12,5 kHz es un primer valor sin probar. Se decodifica
sin errores con señal fuerte; falta probarla con otra radio que decodifique MDC y con señal débil.

`mdc.raw`: discriminador a 48 kHz, s16, 10 cuentas por Hz, sacado de la captura I/Q del HackRF con `disc_full.py` (I/Q de 2 Msps, 100 kHz por debajo).
Tras la prueba se dejó MDC como estaba: apagado e ID 0.
