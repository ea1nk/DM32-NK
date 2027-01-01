<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026-2027 EA1NK -->

# ID MDC-1200: nivel y espectro en el aire

[English](mdc1200-measurements.md) · **Español**

En los canales de 12,5 kHz, el ID MDC-1200 salía con la mitad de la desviación debida: el firmware bajaba el nivel a la
mitad y el modulador volvía a hacerlo. Desde el 1 de enero de 2027 se usa el mismo nivel en los dos anchos
(`integration/current/mdc-tx-level.patch`). Medido en un DM-32UV, antes y después.

| Canal | ID al inicio | ID al soltar el PTT |
|---|---|---|
| 12,5 kHz, antes | 685 Hz | 676 Hz |
| **12,5 kHz, ahora** | **1356 Hz** | **1374 Hz** |
| 12,5 kHz, ahora, con CTCSS de 88,5 Hz (suma de los dos) | 1558 Hz | 1565 Hz |
| 25 kHz (no cambia) | 2707 Hz | 2736 Hz |

Desviación de pico (percentil 99). Un decodificador aparte, en el ordenador, leyó todos los ID con el CRC correcto.

- **El CTCSS no recorta el ID.** Con el tono puesto, el ID solo mantiene su nivel: 1312 y 1322 Hz, frente a 1314 y
  1326 Hz sin él. El tono añade unos 300 Hz.
- **La suma queda holgadamente dentro de ±2,5 kHz**, la desviación máxima de un canal de 12,5 kHz.
- **La recepción no cambia.** Lo que mejora es hasta dónde se decodifica el ID: sale 6 dB más alto.

![Desviación durante el ID, con y sin CTCSS](capturas/mdc1200/desviacion.png)

## Espectro

![Espectro del ID MDC-1200 en un canal de 12,5 kHz](capturas/mdc1200/espectro.png)

El 99 % de la potencia del ID con CTCSS cabe en 4,6 kHz. En los canales adyacentes (8,75 kHz de ancho, a ±12,5 kHz) hay
la misma potencia durante el ID que con la portadora y el CTCSS solos, unos 47 dB por debajo de la del canal. **Ese es
el suelo del HackRF, no una cifra de la radio**: el ID no añade nada visible por encima, pero con este montaje no se
puede saber si la radio cumple un límite de 60 dB. Las jorobas pequeñas a ±13,5 kHz también son del receptor.

## Cómo se midió

DM-32UV a la potencia mínima (L-), 433,475 MHz, transmisiones de 3 s activadas por el enlace de depuración, y un HackRF
One con antena a unos metros (8 bits, 2 MS/s, sintonizado 100 kHz por debajo). Las filas «ahora» de 12,5 kHz son de
una compilación con el parche; las de «antes» y 25 kHz, de la inmediatamente anterior. Las figuras salen de
[`mdc_fig.py`](capturas/mdc1200/mdc_fig.py). Solo a título informativo: no es una homologación.
