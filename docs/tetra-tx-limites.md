<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# TETRA en el DM-32UV: por qué recibe pero no transmite

[English](tetra-tx-limits.md) · **Español**

La imagen EU recibe TETRA (redes y modo directo: señalización, voz con las tablas de ETSI, estados y mensajes de texto).
No puede transmitir TETRA, ni siquiera un mensaje corto en directo. Esta página explica por qué, si la misma radio sí
transmite P25, NXDN y dPMR.

## En resumen

- P25, NXDN, dPMR, DMR y D-STAR son **FSK de envolvente constante a 2400 o 4800 símbolos/s**. Cada uno necesita un
  modulador de frecuencia alimentado con una señal de menos de 4 kHz de ancho y una desviación de 1 a 2 kHz. La radio
  tiene dos vías así.
- TETRA es **π/4-DQPSK a 18 000 símbolos/s** en un canal de 25 kHz: una modulación de fase y amplitud, entre 3,75 y
  7,5 veces más rápida que cualquiera de esos modos.
- Como FM, TETRA necesitaría una **señal moduladora de hasta 65 kHz de ancho y picos de 26 kHz de desviación**. Las vías
  de la radio llevan **4 kHz como mucho, con unos 5 kHz de desviación**.
- Recibir funciona porque la recepción tiene una vía que la transmisión no: una **copia del discriminador a 32 kHz**. No
  hay equivalente para transmitir.

## Cómo transmiten los otros modos

El chip de banda base HR_C7000 da al procesador dos caminos hasta el modulador (`docs/spec/modem-hrc7000.md` de
RadioFoundry; los ficheros de código citados están en el árbol de firmware que construye `tools/build_current.py`):

| Vía | Qué lleva | Modos que la usan |
|---|---|---|
| El modulador 4FSK de DMR del propio chip | 4800 símbolos/s, pulso coseno alzado raíz 0,2; 2400 enviando cada símbolo dos veces | DMR, NXDN |
| La RAM de muestras de FM | muestras de 16 bits a **8 kHz** (dos mitades de 256 muestras, 32 ms cada una) | P25 C4FM (4800 símbolos/s), dPMR (2400), D-STAR GMSK (4800 bit/s) |

La segunda es la que usa este fork para P25 y dPMR: el firmware calcula la forma de onda de frecuencia (el pulso de la
norma; para P25, `hrc7000_tx4800.inc`) y el chip modula la portadora en frecuencia con ella. Funciona porque esas
señales caben:

| Modo | Símbolos/s | Desviación exterior | Señal moduladora |
|---|---|---|---|
| P25 C4FM | 4800 | 1,8 kHz | unos 2,9 kHz de ancho |
| dPMR | 2400 | 1,05 kHz | unos 1,5 kHz de ancho |
| Vía de muestras a 8 kHz | | unos 5 kHz como mucho (medido, capítulo 8.4 de la especificación del modem) | **4 kHz como mucho** (la mitad de la frecuencia de muestreo) |

Además, el modelo de transmisión del firmware solo acepta FSK de 2 o 4 niveles (`hrc7000_air_tx_fit`).

## Qué pide TETRA

EN 300 392-2 5.3 y 5.6: 36 kbit/s, π/4-DQPSK, 18 000 símbolos/s, filtro coseno alzado raíz con roll-off 0,35; la señal
ocupa unos 24,3 kHz. La fase salta ±45° o ±135° en cada símbolo y la **amplitud baja casi a cero** entre algunos
símbolos. Un transmisor para eso necesita un modulador I/Q y un amplificador lineal, que el DM-32UV no tiene: su cadena de
transmisión es un modulador de frecuencia.

La única vía que quedaría es mandar la fase de TETRA por el modulador de frecuencia, a amplitud constante (algo así hace
P25: su transmisor C4FM sirve a receptores CQPSK). `tools/fork/tetra_fm_equivalent.py` calcula lo que haría falta, con
20 000 símbolos aleatorios por el filtro de la norma:

| Magnitud | TETRA como FM | Lo que tiene la radio |
|---|---|---|
| Envolvente, mínimo frente al valor eficaz | 0,02 (se pierde a amplitud constante) | constante |
| Desviación eficaz | 7,1 kHz | unos 5 kHz de pico |
| Desviación, percentil 99 | 26,4 kHz | |
| Señal moduladora, el 99 % de su potencia por debajo de | 65 kHz | 4 kHz |

Los picos salen de la amplitud casi nula: donde la envolvente pasa cerca de cero, la fase gira muy deprisa. Recortarlos y
quitar la amplitud añadiría un error que la norma limita (error vectorial en el instante de símbolo, 6.6.1.2). Aun sin
contar eso, la vía de 8 kHz es **16 veces más estrecha** de lo que pide la señal moduladora, y la desviación se queda
corta varias veces. El modulador de DMR tampoco sirve: su velocidad de símbolo y su pulso son fijos, los de DMR.

## Por qué la recepción sí funciona

El receptor tampoco necesita I/Q: toma una **copia a 32 kHz del discriminador FM del chip de RF** (`rx_wide_start`), que
lleva los cambios de fase de TETRA lo bastante bien para decodificar π/4-DQPSK de forma diferencial. La tabla de la placa
del DM-32UV (`hrc_baseband` en `platform/hrc7000/dmr_glue.c`) declara esa toma de recepción y **ninguna vía de
transmisión desde el procesador** (`tx_start = NULL`): no hay camino de 32 kHz ni I/Q hacia el modulador.

## Qué más haría falta

Aunque hubiera una vía lo bastante ancha, transmitir TETRA necesitaría también la temporización TDMA de las ráfagas del
modo directo (slots de 14,17 ms, rampas, la sincronización del maestro) y, para voz, un codificador ACELP. Eso es trabajo
de firmware; la vía es hardware.

## Qué se puede hacer

- **Recibir**, como hace la imagen EU: redes y directo, llamadas, voz, estados y mensajes de texto.
- **Transmitir TETRA desde un PC con un SDR**, como la HackRF: los generadores de banco con los que se prueba este receptor (hechos con el código de señal
  de las pruebas de host del árbol de firmware, `tests/host/tetraTest.c` y `tetraDmoTest.c`) ya emiten una celda de red y llamadas y mensajes cortos en directo que esta radio recibe (para pruebas, en una frecuencia y con
  la potencia que permita la licencia).

## Normas

- ETSI EN 300 392-2 V3.8.1, apartados 5.3 (velocidad de modulación), 5.6 (filtro de modulación) y 6.6.1.2 (error
  vectorial).
- ETSI EN 300 396-2 y -3 (modo directo).
