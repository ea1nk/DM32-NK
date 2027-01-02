<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# Transmisor P25 C4FM frente a TIA-102.CAAB-D

[English](README.md) · **Español**

> [!IMPORTANT]
> Solo a título informativo: un montaje casero con un HackRF One sin calibrar, no un laboratorio acreditado. Mira
> [el índice de mediciones](../LEEME.md).

DM-32UV, imagen normal, VFO 434,375 MHz, potencia mínima (L−), 4 s con el micrófono en silencio. HackRF One a 1 m por
antena, sintonizado 100 kHz por debajo, `-l 0 -g 10` y `-g 16` (nada recortado). Referencia: una portadora FM sin modular
de la misma radio y montaje.

Se comparan dos transmisores: `c63cf904`, donde P25 salía por el camino 4FSK del chip de la radio con el pulso de DMR, y
`bd74c3b1`, donde sale por el camino de muestras propio de esta línea con el pulso C4FM de la norma (coseno alzado 0,2 y
el corrector de sinc, TIA-102.BAAA 9.3-9.4).

> [!NOTE]
> **Corrección, 2 de enero de 2027.** El transmisor C4FM medido abajo (`bd74c3b1`) tenía un fallo que esta página no vio.
> Los picos de la señal, por encima de unos 2,9 kHz, se perdían dentro del chip de la radio: salían mal hasta cuatro
> símbolos de cada sincronismo de trama y unos 3 bits de cada trama de voz. La cifra de error lo oculta, porque un símbolo
> equivocado cae cerca de otro nivel y cuenta como ese; y el receptor independiente usado aquí lo toleraba. Un receptor
> con un sincronismo más estricto, el de este mismo firmware entre ellos, puede no abrir. Se corrige dando sitio a los
> picos (muestras más pequeñas y un ajuste de modulación mayor). Capturado de nuevo en 433,475 MHz y decodificado con el
> código de recepción del propio firmware: todos los sincronismos encontrados, 0 bits erróneos en 171 tramas de voz,
> niveles de ±1784 a ±1865 Hz y de ±584 a ±644 Hz. Con un mismo script, el error rms respecto al nivel exterior pasó del
> 5,1 % a entre el 2,5 y el 4,4 % (tres capturas). Las radios con la otra sección de RF (RF-B), que no puedo medir,
> vuelven al camino 4FSK del chip. La tabla de abajo es la de diciembre.

**Cómo se mide el error.** Un transmisor C4FM realza los agudos a propósito (el corrector de sinc) para que un receptor
P25, que integra cada símbolo, reciba un coseno alzado limpio. Los niveles y el error de abajo salen de ese receptor: el
discriminador integrado durante un símbolo, el mejor instante de muestreo y cuatro niveles por agrupamiento. Una señal
C4FM ideal por la misma cadena da un 0,9 %: el suelo del propio método.

![P25 con el pulso C4FM: espectro sobre la portadora de referencia (el panel de niveles usa un filtro de DMR, no el receptor C4FM)](p25-c4fm.png)

| Parámetro (TIA-102.CAAB-D) | Límite, portátil | Medido | |
|---|---|---|---|
| Desviación, símbolos ±3 (3.2.16) | 1620-1980 Hz | pulso DMR ±1656 Hz; **C4FM ±1826 Hz** | C4FM dentro, cerca de la nominal |
| Desviación, símbolos ±1 | nominal ±600 Hz | pulso DMR ±560 Hz; **C4FM ±606 Hz** | |
| Fidelidad de modulación, error rms (3.2.16) | clase A ≤ 5 %, clase B ≤ 10 % | pulso DMR 8,1 %; **C4FM 5,8-6,0 %** | clase B, el pulso C4FM cerca de la A |
| Desplazamiento de portadora (3.2.2, 406-512 MHz) | ±2 ppm (±868 Hz) | de +88 a +105 Hz respecto al HackRF | dentro, con el error propio del HackRF |
| Ancho ocupado, 99 % | (canal de 12,5 kHz) | pulso DMR 7,26 kHz; C4FM 7,90 kHz | el corrector lo ensancha, como el pulso de la norma |
| Canal adyacente ±12,5 kHz (3.2.8) | ≥ 67 dB en 6 kHz | en el suelo del montaje (−44 dB ese día) | no se puede confirmar con este montaje |
| Desviación con los patrones de prueba (3.2.15) | 2544-3111 / 848-1037 Hz | no medido | el firmware no tiene esos patrones |
| Precisión de la velocidad de símbolo (3.2.17) | ≤ 10 ppm | no medido | |

- **El pulso C4FM bajó el error en una cuarta parte** y dejó la desviación donde la pide la norma. Lo que queda
  (5,8-6,0 %, igual con 6 dB más de ganancia en el HackRF, así que no es ruido del instrumento) lo pone la radio: lo más
  probable, el camino de muestras a 8 kHz, cerca de los 2,9 kHz de ancho del C4FM. Compensar su respuesta en la tabla del
  pulso es el siguiente paso hacia la clase A.
- Una primera cifra de 6,4 % para el pulso de DMR salió de un filtro de raíz de coseno alzado (el de DMR) sobre el
  discriminador; con el receptor P25 de arriba es un 8,1 %.
- **Las líneas finas a unos ±7, ±10 y ±12 kHz** no están en la referencia: con el micrófono en silencio las tramas se
  repiten, y una señal periódica da líneas. No son un fallo de la radio.
- **Decodificado por un receptor P25 independiente** (onAir): con el pulso DMR, unidad 2141144 al grupo 1, NAC 293, voz
  IMBE reproducida y una llamada de 16,5 s seguida entera (531 tramas de voz); con el pulso C4FM, una llamada de 13,5 s
  con voz, 666 tramas, 8 dB de margen. Con el micrófono en silencio solo marcaba
  unos 3 s, tramas de silencio que no cuenta como voz; una captura con el HackRF de una pasada de 8 s muestra la
  portadora durante 7,98 s y una sincronía de trama cada 180 ms de principio a fin, 43 de 44, así que la radio envía la
  pasada entera. Aún sin probar con un equipo P25 comercial.
