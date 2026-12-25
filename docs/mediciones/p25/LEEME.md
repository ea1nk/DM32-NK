<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# Transmisor P25 C4FM frente a TIA-102.CAAB-D

[English](README.md) · **Español**

> [!IMPORTANT]
> Solo a título informativo: un montaje casero con un HackRF One sin calibrar, no un laboratorio acreditado. Mira
> [el índice de mediciones](../LEEME.md).

DM-32UV, imagen normal (`c63cf904`), VFO 434,375 MHz, potencia mínima (L−), 4 s de voz con el micrófono en silencio.
HackRF One a 1 m por antena, sintonizado 100 kHz por debajo, `-l 0 -g 10` (pico del ADC 79 de 127, nada recortado).
Referencia: una portadora FM sin modular de la misma radio y montaje. Medido con el script del
[informe de todos los modos](../tx-todos-los-modos/INFORME.md): un filtro de raíz de coseno alzado (0,2) sobre el
discriminador, que no es el receptor de medida de TIA-102.CAAA.

![Espectro P25 sobre la portadora de referencia, y los cuatro niveles de símbolo](p25.png)

| Parámetro (TIA-102.CAAB-D) | Límite, portátil | Medido | |
|---|---|---|---|
| Desviación, símbolos ±3 (3.2.16) | 1620-1980 Hz | ±1824 Hz | dentro |
| Desviación, símbolos ±1 | nominal ±600 Hz | −612 / +607 Hz | la nominal |
| Fidelidad de modulación, error rms (3.2.16) | clase A ≤ 5 %, clase B ≤ 10 % | 6,4 % | clase B |
| Desplazamiento de portadora (3.2.2, 406-512 MHz) | ±2 ppm (±868 Hz) | +105 Hz respecto al HackRF | dentro, con el error propio del HackRF |
| Ancho ocupado, 99 % | (canal de 12,5 kHz) | 7,26 kHz | |
| Canal adyacente ±12,5 kHz (3.2.8) | ≥ 67 dB en 6 kHz | en el suelo del montaje (−44 dB ese día) | no se puede confirmar con este montaje |
| Desviación con los patrones de prueba (3.2.15) | 2544-3111 / 848-1037 Hz | no medido | el firmware no tiene esos patrones |
| Precisión de la velocidad de símbolo (3.2.17) | ≤ 10 ppm | no medido | |

- **El error, un 6,4 %, queda por encima de la clase A.** El mismo método da un 2,7-2,8 % en NXDN48 y dPMR, que salen
  por el filtro de transmisión propio de esta línea. P25 sigue saliendo con el pulso del chip de la radio, el mismo que
  DMR (un 7,0 % ese día).
- **Las líneas finas a unos ±7, ±10 y ±12 kHz** no están en la referencia: con el micrófono en silencio las tramas se
  repiten, y una señal periódica da líneas. No son un fallo de la radio.
- **Decodificado por un receptor P25 independiente** (onAir, el mismo día): unidad 2141144 al grupo 1, NAC 293, voz
  IMBE reproducida, y una llamada de 16,5 s seguida entera (531 tramas de voz). Con el micrófono en silencio solo marcaba
  unos 3 s, tramas de silencio que no cuenta como voz; una captura con el HackRF de una pasada de 8 s muestra la
  portadora durante 7,98 s y una sincronía de trama cada 180 ms de principio a fin, 43 de 44, así que la radio envía la
  pasada entera. Aún sin probar con un equipo P25 comercial.
