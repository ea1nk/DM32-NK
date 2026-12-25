<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 EA1NK -->
# DM-32UV: prueba de transmisión de todos los modos frente a las normas

[English](REPORT.md) · **Español**

24 de diciembre de 2026 · firmware `28b17644-eu` (imagen EU de trabajo, con TETRA en recepción y dPMR) · EA1NK

> Solo a título informativo: un montaje casero con un HackRF, no un laboratorio acreditado ([por qué](../LEEME.md)).

## Resumen

**Lo que está bien**

- **Modulación de todos los modos digitales.** Los niveles de cada símbolo están dentro de la tolerancia de ±10 % que usa DMR,
  con un error FSK del 3 al 8 %.
- **Decodificación por un receptor ajeno.** Lo comprobé en el PC:
  - dPMR: 50 de 50 CRC buenos.
  - D-STAR: dsdccx lee la cabecera, MY EA1NK, YOUR CQCQCQ.
  - YSF: 40 tramas en 4 s.
  - APRS: FCS bueno.
- **FM.**
  - El tono de 1750 Hz sale exacto (1750,0 Hz) y el CTCSS a 88,49 Hz, con 297 Hz de desviación.
  - Sin audio, el ruido residual de modulación es de 10 Hz rms.
- **dPMR es el modo más limpio.** Tiene un error FSK del 2,8 % y −54 dB netos en el canal adyacente. Se nota el filtro RRC del
  21 de diciembre.
- **Desplazamiento de portadora.** Está entre +30 y +86 Hz en todos los modos, unas 0,2 ppm respecto al HackRF. El límite de EN
  300 113 es ±1,0 a 1,5 kHz.

**Lo que se encontró, y cómo está ahora**

| Hallazgo | Estado |
|---|---|
| Transitorios del amplificador en FM (−29 dBc al soltar el PTT; EN 300 113 7.9.4.2 pide −50 dBc) | **Corregido**: rampa larga al soltar, ahora −40 dBc, dentro del suelo del HackRF ([RAMPA-AMPLIFICADOR.md](RAMPA-AMPLIFICADOR.md)) |
| Transitorios del amplificador en DMR (unos −30 dBc al final de cada ráfaga) | **Pendiente**: el lazo de potencia es demasiado lento para los 1,5 ms que deja la máscara DMR; hace falta otro mando ([RAMPA-AMPLIFICADOR.md](RAMPA-AMPLIFICADOR.md)) |
| NXDN 4800 sin el filtro de transmisión de dPMR (−43 dB en el canal adyacente) | **Corregido**: −54,4 dB, con todas las tramas bien (apartado 7.1) |
| YSF VW no transmitía en la imagen EU | **Corregido**: ya transmite (apartado 3.3) |
| Desviación un 4-5 % alta en la vía de 4800 símbolos/s | **Corregida**: en su nominal (apartado 7.2) |

La tabla de resultados del apartado 2 conserva las primeras medidas, con las posteriores marcadas "desde dbd1a49".

Ninguna medida de canal adyacente en régimen permanente puede confirmar los −60 dB de la norma: el suelo del HackRF está en
unos −45 dB en esa banda. Lo que sí sale es lo que añade cada modo por encima de ese suelo (apartado 3).

## 1. Montaje y método

| | |
|---|---|
| Radio | DM-32UV, VFO a 433,475 MHz, potencia **L−**, pulsaciones de 4 s por el enlace de depuración, con su antena |
| Receptor | HackRF One por antena, a unos 3 m, alimentado por un hub USB con fuente propia. Sintonizado 100 kHz por debajo, a 2 MS/s, con LNA 0 y VGA 10: picos del ADC de 44 a 62 sobre 127, sin recortar |
| Referencia | Portadora FM sin modular de la misma radio y con el mismo montaje (`00-referencia-portadora.png`). Cada modo se dibuja sobre ella en gris |
| Canal adyacente | EN 300 113 7.4: receptor de 8,5 kHz a ±12,5 kHz (16 kHz a ±25 kHz) y 4,25 kHz a ±6,25 kHz. "Neto" quiere decir con la potencia de la referencia en esa misma banda restada |
| Niveles de símbolo | Discriminador → filtro adaptado RRC (α 0,2; 0,5 en M17) → instante de muestreo de máxima apertura → 4 grupos. La portadora se toma a mitad de los niveles extremos, porque los datos no están equilibrados |
| Transitorios | El canal adyacente filtrado y su potencia en ventanas de 0,1 ms, respecto a la portadora vista por el mismo filtro (EN 300 113 7.9.3.3, aproximado) |

**Lo que pone el instrumento y no la radio.** Las líneas a ±13,5, ±24 y ±27 kHz (unos −56 dBc) y el suelo de unos −71 dB por bin
de 12 Hz:
- no se mueven al cambiar la frecuencia de muestreo (2 y 2,5 MS/s) ni la sintonía del HackRF;
- no cambiaron con el hub con fuente propia;
- el FT1D dio el mismo suelo, con 1 dB de diferencia, el 19 de diciembre.

Son ruido del oscilador del HackRF, que se mezcla con cualquier señal fuerte (mezcla recíproca). Por eso cada medida se compara
con la referencia y no en valor absoluto.

## 2. Resultados por modo

| Modo | Figura | Niveles medidos (Hz) | Nominal (Hz) | Error FSK | Ancho 99 % | Canal adyacente neto (inf / sup) |
|---|---|---|---|---|---|---|
| FM 12,5 kHz, 1750 Hz | 01 | pico 1096 | ≤ 2500 | — | 3,52 kHz | en el suelo / en el suelo |
| FM 12,5 kHz, CTCSS 88,5 | 02 | CTCSS 297 a 88,49 Hz | 10–15 % del máximo | — | 0,87 kHz | en el suelo / en el suelo |
| FM 25 kHz, 1750 Hz | 03 | pico 1451 | ≤ 5000 | — | 6,98 kHz | en el suelo / en el suelo |
| DMR (CC1, TS1) | 04 | ±1913 / ±654 | ±1944 / ±648 | 6,2 % | 7,32 kHz | en el suelo / **−53,1 dB** |
| NXDN 4800 | 05 | ±1026 / ±342 | ±1050 / ±350 | 7,0 % | 4,57 kHz | **−43,0 / −43,0 dB** (6,25 kHz) |
| NXDN 4800 (desde dbd1a49) | 23 | ±1076 / ±357 | ±1050 / ±350 | 2,7 % | 3,97 kHz | −54,3 / −54,5 dB (6,25 kHz) |
| NXDN 9600 | 06 | ±2530 / ±840 | ±2400 / ±800 | 5,2 % | 8,87 kHz | −50,3 / −51,6 dB |
| NXDN 9600 (desde dbd1a49) | — | ±2399 / ±802 | ±2400 / ±800 | 6,1 % | 8,58 kHz | −50,9 / −51,7 dB |
| YSF DN, Wide | 07 | ±2819 / ±950 | ±2700 / ±900 | 5,0 % | 9,84 kHz | −45,2 / −45,6 dB |
| YSF DN, Wide (desde dbd1a49) | — | ±2689 / ±908 | ±2700 / ±900 | 6,7 % | 9,61 kHz | −46,5 / −46,6 dB |
| YSF DN, Narrow | 09 | ±1421 / ±480 | ±1350 / ±450 | 8,0 % | 5,90 kHz | en el suelo / en el suelo |
| YSF VW, Wide (desde 7232074) | 08 | ±2812 / ±951 | ±2700 / ±900 | 4,9 % | 9,78 kHz | −45,0 / −45,9 dB |
| M17 | 10 | ±2497 / ±832 | ±2400 / ±800 | 5,5 % | 9,59 kHz | −47,5 / −48,4 dB |
| M17 (desde dbd1a49) | — | ±2373 / ±804 | ±2400 / ±800 | 5,6 % | 9,52 kHz | −48,5 / −49,2 dB |
| D-STAR (GMSK) | 11 | pico 1287 | ~1200 (h 0,5) | — | 4,48 kHz (JARL: ≤ 6) | en el suelo / en el suelo |
| dPMR | 12 | ±1074 / ±364 | ±1050 / ±350 | **2,8 %** | 4,09 kHz | −54,6 / −53,5 dB (6,25 kHz) |
| APRS AFSK 1200 | 13 | tonos 2686 / 2834; pico 3371 (99,9 %: 3819) | unos 3000 (diseño de la placa) | — | 9,11 kHz | −44,2 / −44,3 dB |

- **"En el suelo"** quiere decir que el modo no añade nada medible a la referencia. En ese caso su canal adyacente está por debajo
  de unos −54 dB, pero no puedo afirmar que llegue a −60.
- **Límites de canal adyacente.**
  - EN 300 113 7.4.3 pide −60 dB a 12,5 y 25 kHz, sin necesidad de bajar de −37 dBm.
  - Para 6,25 kHz se usa la misma cifra (EN 301 166 y EN 303 405, según las notas del banco; no tengo esos textos).
  - Estas normas son para equipos PMR. Un equipo de radioaficionado no está obligado por ellas, pero son la referencia de un
    transmisor bien hecho.

**La temporización DMR es correcta.** Las ráfagas duran 28,1 ms, cada 60,00 ms. Entre ráfagas la portadora queda en el suelo del
receptor, a −55 dB o menos.

## 3. Hallazgos

### 3.1 Transitorios del amplificador (importante)

> **Actualización del 24 de diciembre:**
> - **FM:** una rampa larga al soltar el PTT (firmware 3e49107e-eu) baja el pico de −29 a −40 dBc, ya dentro del suelo del
>   HackRF.
> - **DMR:** la rampa del DAC no basta, porque el lazo de potencia es demasiado lento para 1,5 ms.
>
> La investigación completa, con capturas, está en [RAMPA-AMPLIFICADOR.md](RAMPA-AMPLIFICADOR.md).

Figuras `04b-dmr-transitorios.png`, `04c-dmr-flanco.png`, `00b-fm-transitorios.png` y `00c-fm-flancos.png`.

| Flanco | Pico en el canal adyacente | Límite EN 300 113 7.9.4.2 (12,5 kHz) |
|---|---|---|
| DMR, fin de cada ráfaga | −30,8 dBc (mediana), −29,5 dBc (máximo) | −50 dBc |
| DMR, inicio de cada ráfaga | −41,5 dBc (mediana) | −50 dBc |
| FM, al soltar el PTT | unos −30 dBc respecto a la portadora de ese momento | −50 dBc |
| FM, al pulsar el PTT | −42,8 dBc | −50 dBc |

- La potencia sube de −50 a 0 dB en unos 0,25 ms.
- Al bajar tarda unos 0,5 ms y acaba con un corte seco desde −32 dB.
- La frecuencia se mantiene estable durante los flancos, así que la salpicadura sale de encender y apagar la amplitud, no de un
  salto del sintetizador.
- El propio firmware lo dice en `docs/spec/hardware-dm32.md`: "The PA drops at once", y se apaga 0,3 ms después del último
  símbolo (`off_after_us`).
- La máscara de TS 102 361-1 (10.2.3.1.1, figura 10.3) deja 1,5 ms para cada rampa. Ahora usamos una décima parte.

Estos picos están 20 dB por encima del suelo del HackRF, así que son de la radio. La medida es aproximada: no tengo el aparato de
medida de transitorios que define la norma (7.9.3.4). Aun así, la distancia al límite es grande.

### 3.2 NXDN 4800 sin el filtro de transmisión de dPMR (corregido, apartado 7)

Figura `14-comparacion-nxdn48-dpmr.png`.

- dPMR y NXDN 4800 comparten capa física: 2400 símbolos/s, ±1050 / ±350 Hz y RRC 0,2.
- dPMR pasa por la vía de 2400 símbolos/s con su propio filtro.
- NXDN no entra en esa vía porque su perfil lleva el término sinc de la norma (`drivers/modem/hrc7000/hrc7000_air.c:72-76`,
  `fsk2400_profile` exige `!p->sinc`). Por eso cae en el filtro de 4800 del chip, con cada símbolo enviado dos veces.
- Resultado: −43 dB frente a −54 dB.
- La simulación del 19 de diciembre daba −68 dB para NXDN 4800 con RRC + sinc.

### 3.3 YSF VW no transmitía en la imagen EU (corregido)

**El fallo** (firmware 28b17644-eu):
- El PTT no hacía nada. `tx_deny` quedaba en `none` y no había aviso en pantalla; solo subía `ysf.tx_pcm_fails` (dos intentos).

**La causa.** Mi primera lectura fue que la imagen EU no tenía la vía VW. No era eso:
- La vía VW y el vocoder IMBE sí van en la imagen EU (`eu-ysf-vw.patch`).
- Lo que faltaba era darle al vocoder su audio de micrófono y altavoz. Eso solo lo hacía `radio_p25_init()`, que sin P25 no se
  compila.
- Sin audio, `p25VoiceStreaming()` devolvía falso y la llamada se abandonaba. La recepción VW tampoco sonaba.

**El arreglo** (`eu-ysf-vw-init.patch`):
- `radio_sm_init` llama a `p25VoiceInit` cuando hay IMBE sin P25.
- El test de host de YSF compila VW sin P25 y lo comprueba. Sin el arreglo, falla igual que la radio.

**En el aire** (firmware 2717b36b-eu):
- Transmite, con `tx_pcm_fails=0`.
- dsdccx ve 39 sincronismos YSF en 4 s.
- Los niveles son los de DN: ±2812 / ±951 Hz, con un error FSK del 4,9 % (figura 08).

### 3.4 DMR: canal adyacente superior por encima del suelo

- El espectro de DMR es asimétrico, con un hombro entre +7 y +10 kHz.
- El canal adyacente superior queda en −53 dB netos, y el inferior en el suelo.
- La modulación DMR la genera el chip (HR_C7000), no nuestro filtro.
- Mejorar esto pasa por los registros de conformado del chip, si los tiene, y hay que estudiarlo.

### 3.5 Desviaciones un poco altas en la vía de 4800 símbolos/s (corregido, apartado 7)

- NXDN 9600, YSF y M17 salen entre un 4 y un 5 % por encima del nominal; YSF Narrow, entre un 5 y un 7 %.
- DMR sale un 1,6 % por debajo.
- Todo está dentro de ±10 %.
- La escala parte de un byte calibrado para 1944 Hz (`hrc7000_air.c`, `scale_byte`). Bajarla un 4 % centraría los tres modos.

### 3.6 FM ancha y APRS

- **El tono de 1750 Hz en FM ancha** sale a 1451 Hz, solo 1,3 veces el de FM estrecha (1096 Hz), cuando lo esperable es 2 veces.
  No incumple nada.
  - **Revisado:** es el tope del generador de tonos del chip. Su campo de desviación ya está al máximo (0xFF) en FM ancha, frente
    a 0xC0 en estrecha.
  - Para pasar de ahí habría que reproducir el tono como muestras de audio, como hace APRS. Con 1,45 kHz se abren los
    repetidores, así que se deja así.
- **APRS.** El pico de 3,4 kHz (3,8 kHz al 99,9 %) incluye los saltos entre tonos.
  - **Revisado:** los tonos salen a 2,69 kHz (mark) y 2,83 kHz (space). Encaja con el diseño de la placa ("unos 3 kHz a 25 kHz",
    `aprs.md`) y con su propia medida (3,23 kHz). No se cambia.
  - Sí sigue siendo cierto que es más de los 2,5 kHz de un canal de 12,5 kHz: es la desviación habitual de APRS.
  - Tonos: space a 2199 Hz, mark a unos 1240 Hz, twist de 0,5 dB.

### 3.7 Armónicos: iguales que los de un equipo homologado

| | Medido por antena | Límite EN 300 113 (absoluto) |
|---|---|---|
| 2.º (866,95 MHz) | unos −40 dBc | −36 dBm |
| 3.º (1300,4 MHz) | unos −32 dBc | −30 dBm |

- Los dos crecen dB a dB con la ganancia del HackRF.
- Eso también lo hace una respuesta espuria del propio HackRF, que mezcla la fundamental con los armónicos de su oscilador.
- Además, las dos antenas trabajan fuera de su banda y el camino no está calibrado.
- Para saberlo hace falta medir con un filtro paso alto o de banda eliminada que quite la fundamental antes del HackRF, o
  comparar con el FT1D en el mismo montaje.
- Si los niveles fueran reales serían altos, así que vale la pena comprobarlo.

**Comparación con el FT1D** (24 de diciembre, por la tarde):
- **Montaje:** la DM-32 (L−) y después el Yaesu FT1D (potencia baja), los dos en el mismo sitio y con la antena igual, en FM
  sin modular a 433,475 MHz.
- **Captura:** un bucle de capturas de 1,2 s, la fundamental, el 2.º y el 3.º con dos ganancias cada uno. Solo cuentan las
  rondas en que la portadora estuvo encendida toda la ronda. La fundamental llegaba con un nivel parecido en las dos radios
  (pico del ADC de 12 y 15).

| dBc, mismo sitio | DM-32UV (L−) | Yaesu FT1D (baja) |
|---|---|---|
| 2.º armónico | −50,2 / −51,5 | −52,5 a −57,3 (mediana unos −55) |
| 3.er armónico | −61,7 / −62,3 | −58,5 a −69,2 (mediana unos −60) |

![Armónicos: DM-32 frente a FT1D](27-armonicos-dm32-ft1d.png)

- La DM-32 da prácticamente lo mismo que un equipo homologado: el 2.º unos 4 dB más alto y el 3.º unos 2 dB más bajo.
- Las dos están en el orden de lo que el montaje puede medir (por antena, sin calibrar, con las respuestas espurias del
  propio HackRF).
- **No hay indicio de un problema de armónicos en la DM-32.**
- Los −40 / −32 dBc de la mañana eran del montaje. La DM-32 estaba en otro sitio, con la fundamental 16 dB más fuerte, y la
  distorsión del propio HackRF crece más deprisa que la señal.
- Una medida absoluta frente a los límites (−36 dBm y −30 dBm) sigue pidiendo medida conducida con atenuador y filtro.

### 3.8 Cosas del banco, no de la radio

- `radio burst on` pone la radio en transmisión, pero el tono solo arranca con una segunda llamada, cuando ya está transmitiendo
  (`radio_sm.c`, `tone_burst`).
- En el VFO, la velocidad de NXDN la decide la variante del VFO (NXDN48 o NXDN96 en el modo rápido), no `radio nxdn rate=`
  (`radio_nxdn.c:425`).
- `aprs set path ""` falla en la herramienta, porque espera un número.
- dPMR no aparecía en el modo rápido (tecla 4). **Hecho** (apartado 7).

## 4. Lo que no se pudo verificar

- **Canal adyacente hasta −60 dB.** El suelo del HackRF está en unos −45 dB en la banda de 8,5 kHz. Hace falta un analizador con
  más margen o un atenuador con filtro de banda eliminada para la portadora.
- **Potencia absoluta.** Sin vatímetro no puedo aplicar los límites absolutos (−37 dBm y −27 dBm), que en L− podrían ser los que
  rigen.
- **Error de frecuencia absoluto.** El reloj del HackRF no está calibrado. Que la radio y el HackRF coincidan en 0,2 ppm sugiere
  que los dos van bien, pero no lo prueba.
- **Espurias y armónicos, en absoluto.** Por antena, la DM-32 da lo mismo que el FT1D (apartado 3.7). Para compararlos con
  los límites en dBm hace falta medida conducida.
- **CW.** No lo transmití. Aquí es morse con tono sobre FM (MCW, `core/radio/morse.c`), por la misma vía que el tono de 1750 Hz.
  Su espectro es el de FM con un tono.
- **P25 y TETRA.** P25 no está en la imagen EU, y TETRA solo recibe.

## 5. Mejoras propuestas, por orden

1. **Rampas del amplificador.** Probado el 24 de diciembre ([RAMPA-AMPLIFICADOR.md](RAMPA-AMPLIFICADOR.md)):
   - **FM:** hecho. Una rampa de 8 ms al soltar baja el pico de −29 a −40 dBc (`dm32-pa-ramp.patch`).
   - **DMR:** sin resolver. El lazo de potencia es demasiado lento para una rampa de 1,5 ms, y hace falta otro mando.
2. ~~**NXDN 4800 por la vía filtrada de dPMR.**~~ Hecho: −54,4 dB (apartado 7).
3. ~~**YSF VW en la imagen EU.**~~ Hecho: ya transmite (apartado 3.3).
4. ~~**Escala de desviación de la vía de 4800.**~~ Hecho: en su nominal (apartado 7).
5. ~~**APRS.**~~ Revisado: los tonos están en su diseño (apartado 3.6). No se cambia.
6. ~~**Tono de 1750 Hz en FM ancha.**~~ Es el tope del generador del chip (apartado 3.6). Se deja así.
7. ~~**Armónicos.**~~ Comparados con el FT1D: iguales (apartado 3.7). Queda la medida conducida para los límites absolutos.

## 6. Incidencia durante la prueba

En la prueba de APRS no pude vaciar la ruta: la herramienta no acepta un valor vacío. La trama salió con `WIDE1-1`, a 433,475
MHz, en L− y durante 0,67 s. No es una frecuencia APRS, así que no debería haber llegado a ningún digirrepetidor. Dejé APRS como
estaba: región EU, 144,800 y `WIDE1-1`.

## 7. Segunda ronda de correcciones (firmware dbd1a49a-eu)

Medido el 24 de diciembre con el mismo montaje: L−, 433,475 MHz, HackRF a unos 3 m. Los modos se eligieron con la tecla 4 del
modo rápido, como lo haría el usuario.

### 7.1 NXDN 4800 por la vía filtrada de dPMR

**El cambio** (`tx-report-fixes.patch`):
- `fsk2400_profile` ya no exige `!sinc`, así que NXDN 4800 toma la vía de 2400 símbolos/s con su RRC.
- No aplica la compensación sinc de la norma, así que el encaje lo marca como `SHAPE_APPROX`.

| | Antes | Ahora |
|---|---|---|
| Canal adyacente (neto) | −43,0 dB | **−54,3 / −54,5 dB** |
| Error FSK | 7,0 % | 2,7 % |
| Ancho 99 % | 4,57 kHz | 3,97 kHz |
| FSW (sincronismo de trama) sin errores | 27 de 42 | **48 de 48**, uno cada 192 símbolos (80 ms) |

![NXDN 4800 antes y después](24-nxdn-4800-antes-despues.png)

![NXDN 4800 por la vía filtrada](23-nxdn-4800-filtrado.png)

### 7.2 La referencia de desviación de la DM-32

**El cambio:**
- `hrc7000_t.dmr_dev_hz` es nuevo: la desviación exterior que dan los bytes DMR calibrados de cada placa.
- El driver partía de 1820 Hz, que se midió en otra radio. La DM-32 con RF-A da 1905 Hz.
- Solo se aplica a la vía 4FSK del chip. La gaussiana (D-STAR) y la de 2400 símbolos/s mantienen la suya.

| Modo | Antes | Ahora | Nominal |
|---|---|---|---|
| NXDN 9600 | ±2530 / ±840 | ±2399 / ±802 | ±2400 / ±800 |
| YSF DN | ±2819 / ±950 | ±2689 / ±908 | ±2700 / ±900 |
| M17 | ±2497 / ±832 | ±2373 / ±804 | ±2400 / ±800 |

### 7.3 dPMR en el modo rápido (tecla 4)

**El cambio:**
- NXDN tiene una tercera variante de VFO: dPMR. Es un VFO de tipo dPMR que usa las direcciones de toda la radio (Ajustes >
  Modos > dPMR).
- El ciclo de la tecla 4 queda NXDN48 → NXDN96 → **dPMR** → YSF.

**En el aire:**
- Con el código en automático, el PTT se negaba con "dPMR: ID or code missing / Settings > Modes > dPMR". El código automático
  solo existe en los canales de PMR446 (446,003125 a 446,196875 MHz), y en 433,475 no hay ninguno.
- Con el código a 1 transmite:
  - cabecera con propio `01FFFF` (ISF 1) y destino `FFFFFF` (255);
  - **50 CRC buenos, 0 malos**;
  - ±1072 / ±354 Hz, error FSK del 3,0 %, 4,16 kHz de ancho, −52 dB en el canal adyacente.

**Mejoras del aviso y la pantalla** (`dpmr-vfo-hints.patch`, firmware 6da747be-eu):
- El aviso dice qué falta: "dPMR: no own ID", "dPMR: no destination" o "Auto code: PMR446 only", siempre con "Settings > Modes
  > dPMR".
- Un canal con su propio bloque conserva el texto genérico, acortado a "dPMR: ID/code missing" para que quepa.
- La pantalla del VFO muestra el destino y el ID propio de toda la radio aunque no pueda transmitir.

**Comprobado:**
- En el simulador, los tres avisos caben en una línea a 240x320. El resto de esa pantalla es del simulador, que no imita la
  vista dPMR.
- En la radio:
  - el VFO vuelve en dPMR tras el reinicio y pone "To 255";
  - transmite igual que antes: 50 CRC buenos de 50, error FSK del 3,0 % y −54,5 dB en el canal adyacente.

![Los tres avisos, en el simulador](25-dpmr-vfo-avisos-sim.png)

![El VFO dPMR en la radio, con el destino](26-dpmr-vfo-destino.png)

## Archivos

- **Figuras.** `00`–`27`, en esta carpeta.
- **Herramientas.** En `herramientas/`:
  - `anal.py`: espectro sobre la referencia, canal adyacente bruto y neto, niveles de símbolo y error FSK;
  - `tran.py`: transitorios en el canal adyacente;
  - `edgeplot.py`: los flancos en detalle;
  - `cap.sh`: captura durante un PTT.
- **Medidas en bruto.** `medidas/*.json`.

## Figuras

### 00-referencia-portadora.png

![00-referencia-portadora.png](00-referencia-portadora.png)

### 00b-fm-transitorios.png

![00b-fm-transitorios.png](00b-fm-transitorios.png)

### 00c-fm-flancos.png

![00c-fm-flancos.png](00c-fm-flancos.png)

### 01-fm-12k5-tono-1750.png

![01-fm-12k5-tono-1750.png](01-fm-12k5-tono-1750.png)

### 02-fm-12k5-ctcss.png

![02-fm-12k5-ctcss.png](02-fm-12k5-ctcss.png)

### 03-fm-25k-tono-1750.png

![03-fm-25k-tono-1750.png](03-fm-25k-tono-1750.png)

### 04-dmr.png

![04-dmr.png](04-dmr.png)

### 04b-dmr-transitorios.png

![04b-dmr-transitorios.png](04b-dmr-transitorios.png)

### 04c-dmr-flanco.png

![04c-dmr-flanco.png](04c-dmr-flanco.png)

### 05-nxdn-4800.png

![05-nxdn-4800.png](05-nxdn-4800.png)

### 06-nxdn-9600.png

![06-nxdn-9600.png](06-nxdn-9600.png)

### 07-ysf-dn.png

![07-ysf-dn.png](07-ysf-dn.png)

### 08-ysf-vw.png

![08-ysf-vw.png](08-ysf-vw.png)

### 09-ysf-dn-narrow.png

![09-ysf-dn-narrow.png](09-ysf-dn-narrow.png)

### 10-m17.png

![10-m17.png](10-m17.png)

### 11-dstar.png

![11-dstar.png](11-dstar.png)

### 23-nxdn-4800-filtrado.png

![23-nxdn-4800-filtrado.png](23-nxdn-4800-filtrado.png)

### 24-nxdn-4800-antes-despues.png

![24-nxdn-4800-antes-despues.png](24-nxdn-4800-antes-despues.png)

### 27-armonicos-dm32-ft1d.png

![27-armonicos-dm32-ft1d.png](27-armonicos-dm32-ft1d.png)

### 12-dpmr.png

![12-dpmr.png](12-dpmr.png)

### 13-aprs-afsk.png

![13-aprs-afsk.png](13-aprs-afsk.png)

### 14-comparacion-nxdn48-dpmr.png

![14-comparacion-nxdn48-dpmr.png](14-comparacion-nxdn48-dpmr.png)

