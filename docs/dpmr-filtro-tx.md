<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 EA1NK -->

# dPMR: el filtro de transmisión

[English](dpmr-tx-filter.md) · **Español**

> Solo a título informativo: un montaje casero con un HackRF, no un laboratorio acreditado ([por qué](mediciones/LEEME.md)).

dPMR envía 2400 símbolos/s, conformados con un coseno alzado en raíz de factor 0,2 y con ±1050 Hz en los símbolos
exteriores (ETSI TS 102 490 12.2.2). La vía 4FSK del HR_C7000 solo filtra a 4800 símbolos/s. Hasta ahora cada símbolo
dPMR pasaba por ella dos veces, lo que da un pulso casi rectangular. Sus lóbulos laterales caían en el canal de 6,25 kHz
de al lado.

Ahora dPMR se reproduce desde la RAM de muestras de FM a 8 kHz, como hace la vía gaussiana de D-STAR, con el pulso de la
norma:

| | |
|---|---|
| Parche | [`integration/current/dpmr-tx-filter.patch`](../integration/current/dpmr-tx-filter.patch) |
| Pulso | coseno alzado en raíz 0,2, 12 símbolos de largo, 10 fases (3 símbolos son 10 muestras), ventana de Kaiser |
| Tabla | `drivers/modem/hrc7000/hrc7000_tx2400.inc`, generada con [`tools/fork/gen_tx2400.py`](../tools/fork/gen_tx2400.py) |
| Desviación | 1050 Hz en los símbolos exteriores, con la escala medida en el aire en una radio con la sección RF-A |
| Limitador FM | sube del 5 de la placa a 8 mientras transmite dPMR, para que pasen los picos del pulso (unos 2,2 kHz) |
| NXDN | sin cambios aquí: sigue con la vía del chip |

## Medidas

DM-32UV a L− en 433,475 MHz. HackRF One a 3 m con antena, capturando 100 kHz por debajo del canal y medido con
[`tools/fork/hackrf_measure.py`](../tools/fork/hackrf_measure.py). Canal adyacente: potencia en 4,375 kHz (0,7 × la
separación) centrada en ±6,25 kHz, respecto a la del propio canal.

| | Antes | 1. Filtro | 2. + desviación | 3. + limitador |
|---|---|---|---|---|
| Ancho ocupado al 99 % | 4,41 kHz | 3,27 kHz | 3,74 kHz | 3,88 kHz |
| Canal adyacente, en bruto | −40,4 / −40,3 dB | −48,9 dB | −48,4 dB | −48,3 dB |
| Canal adyacente, el de la radio (restado el suelo del receptor) | −44,6 / −42,3 dB | por debajo del suelo | por debajo del suelo | por debajo del suelo |
| Desviación en los símbolos (`dpmr_rx.py`, descontado su 2 % de exceso) | unos 1020 Hz | unos 790 Hz | unos 930 Hz (picos recortados) | unos 1070 Hz |
| Picos de desviación, percentil 99,9 | 1491 Hz | 1491 Hz | 1457 Hz | 1775 Hz |
| Decodificación | CRC bien | 50 de 50 CRC bien | 50 de 50 | 50 de 50 |

`dpmr_rx.py` lee una señal ideal de 1050 Hz como unos 1073 Hz: las cifras de arriba lo tienen descontado.

Antes, cada símbolo dos veces por el filtro de 4800:

![Antes](mediciones/dpmr-filtro/antes.png)

Después, con el pulso de la norma (receptor con la misma ganancia):

![Después](mediciones/dpmr-filtro/despues.png)

Después, con 16 dB más de ganancia en el receptor. El suelo plano y las jorobas a ±13,5 kHz son del propio HackRF: un
Yaesu FT1D las muestra también. La falda de la radio llega a ese suelo hacia ±4 kHz.

![Después, más ganancia](mediciones/dpmr-filtro/despues-ganancia.png)

Final: filtro, desviación medida y limitador subido (misma ganancia de receptor que arriba):

![Final](mediciones/dpmr-filtro/final.png)

## Límites

- Aquí el HackRF no puede mostrar un canal adyacente por debajo de unos −49 dB. EN 301 166 y EN 303 405 piden −60 dB. El
  pulso es el de la norma, pero hace falta un receptor con más margen dinámico para confirmar esa cifra.
- La primera versión enviaba 790 Hz en vez de 1050: la tabla tomaba la escala de D-STAR (2100 cuentas para 1200 Hz), y
  esta radio daba menos. El paso 2 usa la escala medida. Los niveles quedaron bien, pero el limitador FM de 12,5 kHz de la
  placa (5) recortaba los picos del pulso hacia 1,4 kHz; el paso 3 lo sube a 8 mientras transmite dPMR.
- Las radios con RF-B toman 17/21 de la escala de RF-A, la proporción que tienen las dos tablas de D-STAR. No medido en
  una radio RF-B.
- Una DM-32UV no es un equipo PMR446, sea cual sea su espectro: eso exige homologación, antena integrada y 500 mW PRA como
  máximo.
