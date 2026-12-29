<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# Mediciones con un HackRF

[English](README.md) · **Español**

> [!IMPORTANT]
> **Solo a título informativo.** Estas medidas las hizo el autor con un HackRF One, por el aire, en un montaje
> casero. **No se han hecho en un laboratorio acreditado**, el instrumento no está calibrado y **no son una
> homologación** ni una declaración de conformidad con ninguna norma. Muestran cómo se comprobó el transmisor y qué se
> encontró, para que cualquiera pueda repetirlas y juzgar.

## Montaje

| | |
|---|---|
| Radio | DM-32UV, potencia mínima (**L−**), con su antena, transmitiendo 3-4 s por el enlace de depuración USB |
| Frecuencias | 433,475 y 434,375 MHz (banda de aficionado de 70 cm) |
| Receptor | HackRF One a entre 1 y 3 m, por antena; sintonizado 100 kHz por debajo de la portadora, 2 MS/s, I/Q de 8 bits |
| Referencia | una portadora FM sin modular de la misma radio y con el mismo montaje: cada modo se compara con ella, para no contar como de la radio las líneas y el suelo del propio HackRF |
| Herramientas | [`tools/fork/hackrf_measure.py`](../../tools/fork/hackrf_measure.py) y los scripts de cada carpeta |

Las etiquetas de firmware como `dbd1a49a-eu` son las compilaciones de trabajo que se midieron.

## Informes

| Informe | Qué | Normas de referencia |
|---|---|---|
| [Transmisión de todos los modos](tx-todos-los-modos/INFORME.md) | Niveles de símbolo y error FSK, ancho ocupado, canal adyacente, desplazamiento de portadora, tiempos DMR, armónicos comparados con un Yaesu FT1D homologado en el mismo sitio. Qué se encontró y qué se corrigió | EN 300 113, ETSI TS 102 361-1 (DMR), TS 102 490 (dPMR), NXDN TS 1-A, JARL STD 6.0 (D-STAR), especificación de M17 |
| [Transitorios del amplificador](tx-todos-los-modos/RAMPA-AMPLIFICADOR.md) | Los transitorios al encender y apagar el amplificador, y la rampa de FM que los bajó de −29 a −40 dBc | EN 300 113 7.9, TS 102 361-1 10.2.3 |
| [Filtro de transmisión dPMR](../dpmr-filtro-tx.md) | dPMR con el filtro de coseno alzado en raíz de la norma: antes y después | ETSI TS 102 490 12.2.2 |
| [P25](p25/LEEME.md) | El transmisor P25 C4FM: niveles de símbolo, fidelidad de modulación, desplazamiento de portadora | TIA-102.CAAB-D |
| [MDC-1200](mdc-1200/LEEME.md) | La ráfaga de ID PTT, decodificada con un decodificador independiente y con el del firmware | el formato publicado de MDC-1200 |
| [POCSAG](../pocsag-tx.md) | Avisos enviados a 512, 1200 y 2400 bit/s: desviación, espectros, decodificación con multimon-ng; un aviso enviado a la radio recibido y contestado. Qué se encontró y qué se corrigió | ITU-R M.584-2, EN 300 113 7.4 |

Los límites de canal adyacente de EN 300 113 son para equipos profesionales (PMR). Un equipo de radioaficionado no está
obligado por ellos, pero son la referencia de un transmisor bien hecho.
