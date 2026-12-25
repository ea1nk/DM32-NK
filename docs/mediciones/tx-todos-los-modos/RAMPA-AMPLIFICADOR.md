<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 EA1NK -->
# DM-32UV: transitorios del amplificador al encender y apagar

[English](PA-RAMP.md) · **Español**

24 de diciembre de 2026 · EA1NK · banco: DM-32UV a L− en 433,475 MHz, HackRF por antena a unos 3 m, LNA 0, VGA 10

> Solo a título informativo: un montaje casero con un HackRF, no un laboratorio acreditado ([por qué](../LEEME.md)).

## Resumen

- **El problema.**
  - Al final de cada ráfaga DMR y al soltar el PTT en FM, la radio echa unos **−30 dBc** a los canales adyacentes. EN 300
    113 7.9.4.2 permite **−50 dBc** a 12,5 kHz.
  - Al empezar cada ráfaga DMR el pico es de unos −42 dBc, menor pero también por encima del límite.
- **La causa.** El amplificador se apaga de golpe. La potencia cae en unos 0,3 ms, cuando lo que marca la caída es soltar el
  pin que selecciona el amplificador.
- **Primer intento: rampa del DAC del amplificador** (firmware 2717b36b-eu). **No sirvió:**
  - el pico siguió en −30/−31 dBc, con rampas de 600 µs, de 1500 µs y llevadas más abajo;
  - el lazo de potencia tarda milisegundos en seguir al DAC, y una ráfaga DMR solo deja 1,5 ms para la rampa.
- **Segundo intento: rampa larga solo en FM** (8 ms de bajada y 3 ms de subida, hasta el suelo real del amplificador; firmware
  3e49107e-eu). **Funciona al soltar el PTT:** el pico baja de −29 a −40 dBc. Eso ya está dentro de lo que el HackRF ve
  fluctuar con la portadora fija (apartado 6.1), así que el transitorio dejó de distinguirse del instrumento.
- **DMR** queda con el corte como estaba. Hace falta otro mando más rápido que el DAC (apartado 6).

## 1. Cómo se mide

Las capturas son del HackRF, a 2 MS/s y sintonizado 100 kHz por debajo. La potencia de cada canal se filtra y se sigue en el
tiempo:
- **canal propio:** ±10 kHz;
- **canal adyacente:** 8,5 kHz de ancho a ±12,5 kHz, el receptor de EN 300 113 7.4;
- **ventana:** de 0,05 a 0,1 ms;
- **referencia (0 dBc):** la potencia de la portadora vista por el mismo filtro.

Es una aproximación al aparato de medida de transitorios de la norma (7.9.3.4), que no tengo. Los picos de −30 dBc están 20
dB por encima del suelo del HackRF, así que son de la radio.

Herramientas (en `herramientas/` de esta carpeta):

| Herramienta | Qué hace |
|---|---|
| `tran.py` | la potencia del canal adyacente en el tiempo y su pico |
| `edges.py` | los picos por flanco: primera subida, flancos de ráfaga y bajada final |
| `edgeplot.py` | potencia y frecuencia, 2 ms a cada lado de un flanco |
| `adjedge.py` | la mediana de todos los flancos de una captura, para comparar dos capturas |

## 2. El problema, antes de tocar nada (firmware 28b17644-eu)

| Flanco | Pico en el canal adyacente |
|---|---|
| DMR, fin de cada ráfaga | −30,8 dBc (mediana), −29,5 dBc (máximo) |
| DMR, inicio de cada ráfaga | −41,5 dBc (mediana) |
| FM, al soltar el PTT | unos −30 dBc |
| FM, al pulsar el PTT | −42,8 dBc |

![DMR: potencia de los canales adyacentes en cada ráfaga](04b-dmr-transitorios.png)

![DMR: una ráfaga, flancos en detalle](04c-dmr-flanco.png)

![FM: flancos al pulsar y soltar](00c-fm-flancos.png)

- La potencia sube de −50 a 0 dB en unos 0,25 ms y baja en unos 0,5 ms, con un corte seco al final.
- La frecuencia no salta en los flancos. La salpicadura sale de la amplitud.
- El propio firmware lo dice en `docs/spec/hardware-dm32.md`: "The PA drops at once"; se apaga 0,3 ms después del último
  símbolo.

## 3. Cómo controla la DM-32UV su amplificador

- `DAC_DATA_B` (12 bits) da la referencia de un **lazo de potencia** (APC).
- Dos pines eligen el amplificador de VHF o de UHF.
- `pa_off()` pone el DAC a 0 y suelta los pines a la vez. Después, el chip de RF (FD6818) pasa a recepción.
- El encendido DMR (`docs/spec/pa-keyup.md`) ya sabe que el lazo es lento:
  - la referencia pasa por un paso bajo;
  - sus constantes dan de 0,5 a 1,35 ms para que suba;
  - para llegar a tiempo al primer símbolo, el firmware carga el lazo con un "boost" antes de seleccionar el amplificador.

## 4. Primer intento: rampa del DAC (firmware 2717b36b-eu)

**Qué se hizo** (`dm32-pa-ramp.patch`, primera versión):
- Al final de cada ráfaga DMR y al soltar el PTT en FM, el DAC baja con forma de coseno en 600 µs. Llega hasta el borde de la
  zona muerta que usa el encendido (`dead_pm`, 0,793 del nivel L).
- Después se apaga el amplificador, y 200 µs más tarde el FD6818 pasa a recepción.
- En FM, además, una subida de 1 ms.
- Los tiempos se pueden cambiar por el enlace de depuración (operación 37).

**Resultado: la caída se alarga, pero el pico no baja.** La bajada pasó de 0,15 a 0,81 ms (del 90 al 10 %), y el pico se
quedó en −31 dBc:

![DMR con la rampa de 600 µs: un flanco](16b-dmr-rampa-600-flanco.png)

![DMR: antes y con la rampa de 600 µs, mediana de todos los flancos](16-dmr-rampa-600-adyacente.png)

En el canal propio (las líneas de puntos), la potencia de antes y la de ahora casi coinciden. El pico del canal adyacente sale
en la caída brusca del principio, antes de que la rampa haga nada.

**Con rampa 0 y con 1500 µs** (cambiada por la operación 37, sin flashear), el pico pasa de −30,3 a −36,7 dBc y llega algo
más tarde. Ayuda un poco, pero la potencia sigue cayendo 25 dB en unos 0,25 ms:

![DMR: rampa 0 frente a rampa de 1500 µs](17-dmr-rampa-0-y-1500.png)

## 5. Por qué no sirvió

### 5.1 El suelo de la rampa estaba demasiado alto

La potencia estática se midió con la radio en FM, fijando el DAC con `radio tx-drive` y con una pulsación de 1 s por valor:

![Potencia estática frente al DAC](20-curva-potencia-dac.png)

| DAC | Potencia |
|---|---|
| 1575 (L−) | 0 dB |
| 1200 | −10,2 dB |
| 1000 | −32,1 dB |
| 900 | −40,7 dB |
| 800 | −46,2 dB |
| 700 o menos | unos −47,7 dB (la fuga con el amplificador sin potencia) |

- Una primera serie, entre 1300 y 1650, dio solo unos 5 dB de variación. Coincide con la forma de la curva, pero en esa serie
  no se detectaron dos pulsaciones y no la uso para los números.
- **En amplitud la curva es casi una recta que corta en unos 990** (0,57 del nivel L).
- La primera rampa paraba en 1386 (0,793 del nivel L), donde la potencia era casi la de L−. Solo quitaba unos 3 dB, y el resto
  seguía cortándose de golpe.
- `dead_pm` sirve para calcular el tiempo del encendido, no es el punto donde el amplificador se apaga.

### 5.2 El lazo de potencia es lento

Con el suelo corregido (0,45 del nivel L, unos 787) y una rampa de 1 ms, probada por la operación 37:
- la potencia solo baja unos 4 dB en los primeros 0,8 ms;
- después cae de golpe al soltar el pin.

![FM: la bajada con las tres rampas](19-fm-bajada-tres-rampas.png)

![DMR: rampa hasta 0,45 del nivel L en 1 ms](18-dmr-rampa-honda-1ms.png)

Así que:
- El lazo sigue al DAC con un retraso de milisegundos. Una rampa del DAC más corta que eso apenas mueve la potencia.
- La caída la marca soltar el pin del amplificador, que es un interruptor y la baja en unos 0,3 ms.
- **DMR:** la máscara de TS 102 361-1 (10.2.3.1.1) solo deja 1,5 ms tras el último símbolo, y luego hay que volver a recibir.
  Con el DAC no hay tiempo de bajar la potencia.
- **FM:** al soltar no hay prisa, y una rampa de varios milisegundos sí debería verse.

### 5.3 Resumen antes y después del primer intento

![Antes y después: DMR y FM](15-rampa-antes-despues.png)

| Caso | Pico en el canal adyacente al final |
|---|---|
| DMR, antes | −30,2 dBc |
| DMR, rampa de 600 µs | −30,2 dBc |
| DMR, rampa de 1500 µs | −31,1 dBc |
| FM, antes / 600 µs / 1 ms más honda | −29,0 / −30,5 / −31,2 dBc |

## 6. Segundo intento: rampa larga solo en FM (firmware 3e49107e-eu)

**Qué se hizo** (`dm32-pa-ramp.patch`, segunda versión):

| Constante | Valor | Qué hace |
|---|---|---|
| `fm_fall_us` | 8000 | al soltar el PTT: el DAC, del nivel al suelo, con forma de coseno |
| `fm_tail_us` | 300 | después, el amplificador apagado durante este tiempo antes de que el FD6818 pase a recepción |
| `fm_rise_us` | 3000 | al pulsar el PTT: el amplificador seleccionado con el DAC en el suelo, y el DAC sube con forma de coseno |
| `fm_floor_pm` | 450 | el suelo: 0,45 del nivel L, por debajo del punto donde el amplificador empieza a dar potencia |

- DMR vuelve a cortar como antes: la rampa no ganaba nada y retrasaba la vuelta a recepción unos 0,8 ms.
- Las cuatro constantes se cambian por la operación 37, por ejemplo
  `radio pa-keyup 793 500 1350 1500 400 900 0 8000 300 3000 450`. La vista las muestra en `pa_keyup.fm_ramp`.

### 6.1 Resultado

Medido con el mismo montaje que el "antes", tras flashear 3e49107e-eu (`pa_keyup.fm_ramp=8000/300/3000/450`):

![FM: antes y con la rampa larga, al pulsar y al soltar](21-fm-rampa-larga-antes-despues.png)

Para saber qué cuenta como transitorio, comparo cada flanco con lo que fluctúa el canal adyacente en mitad de la transmisión,
con la misma ventana de 0,05 ms:

| | Estable: mediana / p99,9 / máximo | Al pulsar | Al soltar |
|---|---|---|---|
| Antes | −48,4 / −39,2 / −37,1 dBc | −41,4 dBc | **−29,1 dBc** |
| Rampa larga | −47,9 / −38,6 / −36,3 dBc | −40,6 dBc | **−40,3 dBc** |

- **Al soltar.**
  - Antes, el pico sobresalía 8 dB del máximo estable. Ahora queda dentro de la fluctuación: unos 11 dB menos, al menos.
  - La potencia baja de forma suave durante unos 4 ms hasta unos −37 dB. El corte final, de −37 a −60 dB, ya no deja pico.
- **Al pulsar.**
  - El pico está dentro de la fluctuación tanto antes como ahora. En FM no había un transitorio que se distinguiera.
  - La subida sigue siendo rápida (−42 a 0 dB en unos 0,3 ms), aunque la rampa es de 3 ms: el lazo sube rápido y baja
    lento.
- **Límite de la medida.** La mediana del suelo del HackRF en el canal adyacente es de −48 dBc. Con este montaje no se puede
  confirmar que se cumplan los −50 dBc, solo que el transitorio ya no se distingue del instrumento.

**DMR, sin cambios**, como se buscaba. El pico al final de la ráfaga es de −30,3 dBc (antes −30,7), y los niveles siguen bien
(±1902 / ±654 Hz):

![DMR en 3e49107e: igual que antes](22-dmr-3e49107e-sin-cambio.png)

## 7. DMR: qué queda por probar

- **Un mando de potencia rápido.** Una ganancia de salida en el FD6818, si existe y está documentada. No conozco ninguna.
- **Empezar la bajada antes.** Bajar la referencia antes del final de la ráfaga, contando con el retraso del lazo. Pero eso
  baja la potencia de los últimos símbolos, y la máscara solo admite −3 dB dentro de los 27,5 ms.
- **La subida (−42 dBc).** La potencia aparece de golpe al seleccionar el amplificador con el lazo ya cargado. `ease_pm`, el
  ajuste que limita lo rápido que sube el lazo, no la cambió (probado con 100 y 40 por la operación 37). Arreglarla pide
  rediseñar el encendido.

## 8. Archivos

| Qué | Dónde |
|---|---|
| Parche | `integration/current/dm32-pa-ramp.patch` |
| Firmware medido | 28b17644-eu (antes), 2717b36b-eu (primer intento), 3e49107e-eu (rampa FM) |
| Informe general | [INFORME.md](INFORME.md), en esta carpeta |
