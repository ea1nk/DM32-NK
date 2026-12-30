<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# Avisos POCSAG desde la radio

**Español** · (sin versión en inglés todavía)

La radio recibía ya avisos POCSAG, FLEX y ERMES en **Herramientas de señal > POCSAG**. Ahora también **envía avisos POCSAG**
(ITU-R M.584-2, anexo 1) desde un canal FM, y los avisos **a tu propio número (RIC)** llegan además a **Mensajes**, donde
se contestan como los de Yaesu o NXDN.

> Estado: **probado en el aire el 29 de diciembre de 2026** en un DM-32UV (sección de RF A) a 434,375 MHz y mínima potencia:
> las tres velocidades se decodifican en el PC (HackRF y multimon-ng), un aviso enviado desde la HackRF a Mi RIC llega
> a Mensajes y se contesta desde ahí, y la desviación queda en ±4,5 kHz tras corregir el driver (abajo). Cuesta 3,9 KB
> de flash y 256 B de RAM (la comprobación de pilas pasa). Falta leerlo con un busca real y medir el canal adyacente con
> un analizador mejor que la HackRF.

## Ajustes

**Ajustes > Modos > POCSAG**:

| Fila | Qué es |
|---|---|
| **Mi RIC** | Tu número de busca, de 0 a 2097151. Con 0 ningún aviso es tuyo. Un aviso a este número sale en la lista de POCSAG como todos y **además en Mensajes**, con aviso sonoro y vibración |
| **Enviar al RIC** | El número al que va un aviso nuevo, para empezar; se puede cambiar al escribirlo. También es a quien va una **respuesta** desde Mensajes: un aviso POCSAG no dice quién lo manda |
| **Velocidad** | 512, 1200 o 2400 bit/s. DAPNET y la mayoría de los buscas usan 1200 |
| **Función** | A (numérica: cifras, espacio, guion, paréntesis y U) a D (texto de 7 bits). Los buscas de texto esperan D |

Se guardan en el codeplug (clave 0x0011).

## Enviar

En un canal FM que transmita: **Mensajes > Nuevo aviso POCSAG**, el RIC de destino (teclado numérico), una respuesta
rápida o **Escribir...** (hasta 80 caracteres; lo que no es ASCII de 7 bits sale como «?»). Al enviar, la radio:

1. para el receptor de datos que estuviera escuchando (la pantalla POCSAG, por ejemplo);
2. pone el chip de RF en su modo digital, como para dPMR o D-STAR;
3. manda el aviso por la RAM de muestras FM del HR_C7000: preámbulo de 576 inversiones, palabra de sincronismo, la
   dirección en la trama que le toca a su número (los tres bits bajos), el texto, palabras de reposo hasta cerrar el lote
   y una de reposo al final; NRZ de dos niveles, un 0 en la frecuencia alta;
4. vuelve al canal FM tal como estaba y, si el receptor de buscas estaba abierto, lo vuelve a arrancar.

Un aviso tarda unos 0,9 s a 1200 bit/s (un lote), más si el texto ocupa más de un lote. La radio dice **«Aviso enviado»**
o **«Aviso no enviado»** (canal ocupado, escaneo, TX inhibido, no es FM, no hay proveedor de aire para la velocidad).

Recibir sigue igual: con la pantalla POCSAG abierta se decodifican todos los avisos; los que van a **Mi RIC** se
duplican en Mensajes (uno solo aunque la red lo repita en el minuto siguiente). La recepción solo funciona con esa
pantalla abierta, como antes.

## Medido en la radio (29 de diciembre de 2026)

Banco: DM-32UV con la imagen EU, VFO FM 434,375 MHz, potencia **L-**; HackRF sintonizada 100 kHz por debajo
(`hackrf_transfer -r … -f 434275000 -s 2000000 -a 0 -l 16 -g 16`), medida con `tools/fork/hackrf_measure.py` y
decodificada con `multimon-ng -a POCSAG512|1200|2400` sobre el discriminador. El aviso: «On my way» al RIC 2000121,
función D. La HackRF no baja de unos −44 dB en la ventana de 17,5 kHz, así que esa cifra es el suelo del instrumento.

| Velocidad | Mesetas (±) | Pico (p99) | Ancho ocupado 99 % | Adyacente a 12,5 kHz | Adyacente a 25 kHz | multimon-ng |
|---|---|---|---|---|---|---|
| 512 bit/s | 4,4-4,6 kHz | 4,8 kHz | 9,6 kHz | −40 dB | −44 dB (suelo) | dirección, función y texto bien |
| 1200 bit/s | 4,4-4,6 kHz | 4,9 kHz | 10,4 kHz | −39 dB | −44 dB (suelo) | bien |
| 2400 bit/s | 4,3-4,7 kHz | 5,1 kHz | 12,8 kHz | −35 dB | −44 dB (suelo) | bien |

| | |
|---|---|
| ![Los cuatro espectros: 1200 antes, 512, 1200 y 2400 finales](capturas/pocsag-tx/espectros.png) | |
| ![Espectro a 1200 bit/s](capturas/pocsag-tx/espectro-1200.png) | ![Espectro a 2400 bit/s](capturas/pocsag-tx/espectro-2400.png) |
| ![El discriminador en las tres velocidades](capturas/pocsag-tx/discriminador.png) | ![Espectro a 1200 bit/s antes de la corrección](capturas/pocsag-tx/espectro-1200-antes.png) |

Lo que se encontró y se cambió:

- **La desviación salía a ±2,3-2,7 kHz** (la mitad), igual en las tres velocidades. No era el ancho de banda del
  FD6818: escribir su registro 0x43 a 25 kHz en plena ráfaga no cambió nada. Era el ajuste de la modulación de dos
  puntos: la vía de la RAM de muestras usaba los bytes de modulación de D-STAR (escalados a 1200 Hz) y con ellos la
  cadena satura hacia 2,7 kHz. Ahora POCSAG escala los bytes de modulación a 3000 Hz (`NRZ_BIAS_HZ`) y las muestras
  valen 1200/3000 de antes, en la zona lineal medida con dPMR; la escala se bajó además un 4 % (`NRZ_COUNTS_PER_HZ_Q8`
  596 → 570) porque 596 daba 4,7 kHz, el mismo exceso que las tablas 4FSK.
- **A 2400 bit/s el escalón sin suavizar sonaba hasta 6 kHz** por la interpolación del chip, con el adyacente a 12,5 kHz
  en −25 dB. Ahora cada flanco es una rampa de dos muestras (la mitad del salto y el resto): 5,1 kHz de pico y −35 dB.
- **Continua:** no se ve inclinación en las tiradas más largas (los nulos de relleno al final del texto); el filtro de
  continua del FD6818 no afecta a estas velocidades.
- **Recepción y respuesta** ([el aviso recibido](capturas/pocsag-tx/recibido.png), [abierto en Mensajes](capturas/pocsag-tx/mensaje.png)):
  un aviso generado con el codificador de este repositorio (`pocsag_tx.h`) y enviado por la HackRF a mínima ganancia
  al RIC 2000120 a 1200 bit/s aparece en la pantalla POCSAG («1 received, 0 damaged»), en el aviso emergente y en
  Mensajes como «From POCSAG → 2000120 (POCSAG)». «Responder "OK"» desde ahí manda el aviso al RIC por defecto y se
  decodifica en el PC. Tras enviar, la pantalla POCSAG sigue recibiendo. A 512 y a 2400 bit/s igual: los dos avisos
  llegan enteros («2 received, 0 damaged», [captura](capturas/pocsag-tx/recibido-512-2400.png)).

Frente a las normas:

- **ITU-R M.584-2, anexo 1:** FSK directa, ±4,5 kHz, el 0 en la frecuencia alta, 512/1200/2400 bit/s, preámbulo de 576
  inversiones, palabras BCH(31,21) con paridad. Cumple en formato (lo lee multimon-ng y el receptor de la radio) y en
  desviación (±4,4-4,7 kHz).
- **ETSI EN 300 113 (emisión en móvil terrestre):** pide canal adyacente ≤ −60 dBc. Con separación de 25 kHz, la de los
  canales de buscas con ±4,5 kHz, la medida da −44 dB, que es el suelo de la HackRF: la radio está por debajo, pero
  cuánto no se puede decir con este instrumento. Con separación de 12,5 kHz la señal no cabe (−35 a −40 dB, 9,6 a 12,8
  kHz ocupados): un aviso POCSAG a ±4,5 kHz es una emisión de canal de 25 kHz, y así hay que elegir la frecuencia.

Queda por hacer: leerlo con un busca real a 1200 bit/s (y por DAPNET solo con autorización de su responsable), y la
medida del adyacente con un analizador de más margen dinámico. Todo lo anterior es de una radio con la **sección de RF A**;
en las RF-B (las que vienen con el firmware NRFB) el driver conserva los bytes de modulación de la propia placa y la
escala 17/21 de dPMR, sin medir: si tienes una, la desviación hay que comprobarla.

## Código y pruebas

| Dónde | Qué |
|---|---|
| `experimental/pocsag/pocsag_tx.h` | Codificador (BCH(31,21) y paridad, lotes y tramas, texto y numérico) y banda base NRZ; `test_pocsag_tx.c` lo pasa por el receptor de la radio con ruido, en las tres velocidades |
| `integration/current/pocsag-tx.patch` (`pocsag-tx-eu.patch` para la imagen EU, cuyos Mensajes llevan TETRA) | Driver HR_C7000 (perfil NRZ, relleno de la RAM con rampa a 2400, bytes de modulación a 3000 Hz, limitador), `core/radio/radio_pocsag.c` (ajustes, sesión de aire de un aviso), núcleo (`RREQ_POCSAG_SEND`, los avisos a Mi RIC a Mensajes), interfaz (Ajustes > Modos > POCSAG, Mensajes, redactor) y traducciones |
| Pruebas de host | `hrc7000AirTest` (la RAM de muestras), `radioCoreTestPocsagTx` (un aviso a nuestro número en Mensajes; el nuestro sale entero, el receptor vuelve), `uiSignalToolsTest` (la página de ajustes y el flujo de Mensajes) |

```sh
cc -O2 -Wall -Wextra -Werror -Iexperimental/data-rx experimental/pocsag/test_pocsag_tx.c -lm -o build/test_pocsag_tx && build/test_pocsag_tx
make -C build/current/tests/host hrc7000AirTest radioCoreTestPocsagTx uiSignalToolsTest
```

La función `CONFIG_POCSAG_TX` va con `CONFIG_CW` (los receptores de datos), `CONFIG_APRS_RX` (la lista de Mensajes) y
`CONFIG_DSTAR_TX_GMSK` (la vía de la RAM de muestras); sin una de ellas se apaga sola. `tools/build_current.py` lo avisa cuando una opción se la lleva por delante
(`--without p25` o `--with satellite` quitan D-STAR y con él la vía; `--without aprs`, la memoria).
