# DM32-NK: normas y mediciones

[English](standards.md) · **Español** · [← DM32-NK](../../LEEME.md)

## Modos y normas con las que se han comprobado

| Modo | En este firmware | Normas con las que se ha comprobado |
|---|---|---|
| FM | 12,5 y 25 kHz, CTCSS y DCS, tono de 1750 Hz, modo directo, ID PTT MDC-1200 | EN 300 113 para el transmisor (desviación, canal adyacente, transitorios, armónicos); el formato publicado de MDC-1200 |
| DMR | Tier II y trunking Tier III, recepción y transmisión, SMS, posiciones | ETSI TS 102 361-1 a -4; los tiempos y rampas de la ráfaga, TS 102 361-1 10.2.3 |
| P25 (imagen normal) | Fase 1, convencional y trunking, recepción y transmisión | TIA-102.BAAA-B (interfaz aire), TIA-102.AABF-A (control de enlace), TIA-102.BABA (voz IMBE), TIA-102.AABC-E y AABD-B (trunking); el transmisor, TIA-102.CAAB-D ([medido](../mediciones/p25/LEEME.md)) |
| NXDN | NXDN48 y NXDN96, convencional y trunking Tipo C, llamadas de datos, estados, aviso y textos | NXDN TS 1-A (interfaz aire común), y TS 1-B, 1-D y 2-B |
| YSF | V/D-1, DN y VW, WIRES-X, mensajes, Group Monitor, AMS | La especificación System Fusion de Yaesu y capturas de un Yaesu FT1D |
| D-STAR | DV en el VFO y en memorias, las funciones del ID-92 | JARL STD 6.0 (las banderas del encabezado 4.1.1, el silenciador por código 6.5) |
| M17 | Voz con Codec 2, texto y posición | Especificación de M17 |
| dPMR | Voz en modo 1, recepción y transmisión; marcación con el teclado | ETSI TS 102 490 (con el filtro de transmisión, 12.2.2, y anexo A) y TS 102 658 |
| TETRA (imagen EU) | Recepción TMO y DMO, voz con las tablas de ETSI, estados y mensajes de texto, modo directo a través de pasarela; sin transmisión ([por qué](../tetra-tx-limites.md)) | ETSI EN 300 392-2, EN 300 396-2, -3 y -5, EN 300 395-2, TS 100 392-15 |
| POCSAG | Recepción y transmisión, 512, 1200 y 2400 bit/s; los avisos a tu RIC en Mensajes, y se contestan desde ahí ([medidas](../pocsag-tx.md)) | ITU-R M.584-2 |
| FLEX | Recepción, sus cuatro velocidades | Sin norma pública: comprobado con grabaciones reales y señales de prueba |
| ERMES | Recepción | ETSI ETS 300 133-2 y -4 |
| AIS | Recepción | ITU-R M.1371 |
| ACARS | Recepción | Comprobado con aviones reales |
| VDL2 | Fuera de las imágenes desde el 29-12-2026: [en esta radio no decodifica](../vdl2-limites.md) | ETSI EN 301 841-1 y -2, ICAO Anexo 10 Vol. III, ICAO Doc 9776 |
| FM comercial | RDS: nombre, RadioText, tipo de programa, tráfico, AF | IEC 62106 |

## Revisado con las normas

Los modos digitales se han comparado con sus normas publicadas (ETSI, UIT, TIA, NXDN Forum, Yaesu y M17). Esto es lo que ha
cambiado:

| Modo | Cambio | Norma |
|---|---|---|
| NXDN48, NXDN96 y dPMR | **Menos ruido en recepción.** El receptor usa el filtro que define la norma en lugar de uno genérico. En simulación decodifica igual con una señal unos 5 dB más débil en NXDN48, 4 dB en dPMR y de 2 a 3 dB en NXDN96 | NXDN TS 1-A 3.5, ETSI TS 102 658 14.2 |
| dPMR | Muestra quién llama, el número o grupo al que llama, el código de canal y las emergencias, y guarda la llamada en Recientes | ETSI TS 102 658 5.2, 6.1.5 y anexo A |
| dPMR | **Marcación con el teclado.** Las cifras tecleadas en un canal dPMR llaman a un ID común (ISF), o sustituyen las últimas cifras de tu propia dirección CSF (marcación abreviada: con el ID 2112345, 56 llama al 2112356) | ETSI TS 102 490 anexo A.3.4.1.2 |
| M17 | Muestra el texto y la posición que van con la voz | Especificación M17 3.2 |
| P25 y NXDN | Se avisa de las llamadas de emergencia. En P25 ya no se ignoran las llamadas con código de fabricante 01, que también es el estándar | TIA-102.AABF-A, NXDN TS 1-A 6.4 |
| YSF, WIRES-X | También se entienden los nodos que mandan su posición en la respuesta (la forma larga); antes la radio actuaba como si no hubieran contestado. Aún sin probar con uno real | [Notas de RadioFoundry sobre YSF](https://radiofoundry.org/docs/spec/ysf-app) 5.2 |
| YSF | Muestra el repetidor o hotspot por el que llega la llamada y, en DN, la distancia o la posición de quien llama | Especificación de Yaesu; la posición, de las [notas de RadioFoundry](https://radiofoundry.org/docs/spec/ysf-app) |
| TETRA (imagen EU) | La asignación de acceso (AACH) se decodifica por síndrome y corrige hasta tres bits erróneos; el voto por mayoría que tenía fallaba uno de cada cinco errores simples | ETSI EN 300 392-2, el código Reed-Muller (30,14) |
| TETRA (imagen EU) | **Estados y mensajes de texto (SDS)** en red y en directo, a Mensajes: texto simple y SDS-TL en alfabeto de 7 bits, Latin-1 o UCS-2; se comprueba la secuencia de verificación (FCS); los mensajes fragmentados se rearman. Comprobado en la radio con señales de prueba | ETSI EN 300 392-2 14.7.1.10/11 y capítulo 29, EN 300 396-3 9.5.15/16 y 8.5.4 |
| TETRA (imagen EU) | **Modo directo a través de pasarela**: las llamadas que un terminal pide a la pasarela (DM-GSETUP, DM-GCONNECT, DM-GRELEASE), con quién la pidió; los SDS con las direcciones de pasarela; los mensajes de más de una ráfaga se rearman en canal de pasarela. Comprobado en la radio con señales de prueba | ETSI EN 300 396-5 14.5, 14.7 |
| TETRA (imagen EU) | Los canales TETRA guardados de 380 a 400 MHz sintonizan con RX past bands apagado: antes la radio rechazaba la frecuencia y el canal no llegaba a arrancar. Comprobado en la radio | ETSI EN 300 392-2 |
| TETRA (imagen EU) | La búsqueda mide cada 12,5 kHz, así que encuentra las celdas desplazadas 12,5 kHz de la trama de 25 kHz: siete en el aire donde antes no encontraba ninguna | ETSI EN 300 392-2 y TS 100 392-15, los desplazamientos de canal |
| YSF | Group Monitor: las balizas y textos de los equipos Yaesu, con y sin posición, y nuestra baliza, como los manda un FT1D | [Notas de RadioFoundry sobre YSF](https://radiofoundry.org/docs/spec/ysf-app) 2-4 y capturas de un FT1D |
| dPMR | **Transmisión con el pulso de la norma**, coseno alzado en raíz 0,2 a 2400 símbolos/s: 3,88 kHz ocupados, los canales adyacentes por debajo del suelo del receptor ([las medidas](../dpmr-filtro-tx.md)) | ETSI TS 102 490 12.2.2 |
| ERMES | **La palabra de sincronismo tenía 2 símbolos mal**, así que un lote real solo enganchaba si todos los demás símbolos llegaban perfectos: una grabación real engancha ahora 40 lotes donde enganchaba 26. La categoría del mensaje se lee de sus bits (antes un mensaje de texto salía como solo tono), los dígitos usan la tabla de la norma (/, espacio, U, -, ., %), las letras el alfabeto ERMES (acentos, Ñ, ¿, ¡), y los caracteres tras una palabra irreparable se siguen leyendo. Ahora también se leen: un mensaje que sigue en el lote siguiente, un mensaje largo enviado por partes (unidas por su contador de enlace), el último lote más largo de una subsecuencia en cualquier canal, los mensajes a receptores de otra red y los datos transparentes, en hexadecimal | ETSI ETS 300 133-2 tablas B.1 y B.3, ETS 300 133-4 4.1, 5.2, 5.5 y 10.4-10.5 |
| POCSAG | Dos copias de un mensaje solo se combinan si coinciden en todos los caracteres que tienen las dos; antes podían mezclarse dos mensajes distintos al mismo número | UIT-R M.584-2 |

Ya cumplían la norma: la desviación de todos los modos revisados, el filtro de recepción de P25 y su tratamiento de la voz
dañada, en TETRA el resto de la interfaz radio y el modo directo con repetidores y pasarelas (EN 300 392-2, EN 300 396-2 a -5),
y en POCSAG el código, la estructura de las palabras y los dos juegos de caracteres (UIT-R M.584-2). No se muestran en ERMES,
porque la pantalla de un busca no los necesita: la programación remota, los punteros de grupo (CTAP) y los juegos de caracteres
opcionales.

Sigue siendo distinto: el chip de la radio transmite NXDN96 y M17 con su propia forma de pulso, parecida a la de la norma
pero no igual. NXDN48, dPMR y P25 salen por el filtro propio de esta línea, el de la norma (P25: C4FM, [medido](../mediciones/p25/LEEME.md)).

El filtro de NXDN48 se ha medido en la radio, con la misma señal de prueba con ruido antes y después: de 1344 a 1856 tramas de
voz recibidas, de unas 2400. Todos los demás cambios de la tabla están probados en la radio con señales generadas, y también con el
VFO en AUTO en DMR, dPMR y YSF. Con equipos de otras marcas: YSF desde un Yaesu FT1D, con su posición GPS, y DMR símplex
desde un Radtel RT4D, los dos también en AUTO.

## Mediciones con un HackRF

El transmisor de cada modo se midió en el aire con un HackRF One: niveles de símbolo y error FSK, ancho ocupado, canal
adyacente, desplazamiento de portadora, tiempos, transitorios y armónicos. Los armónicos se compararon con un Yaesu FT1D
homologado en el mismo sitio, y salieron iguales.

**[Ver las mediciones y el análisis técnico](../mediciones/LEEME.md).**

> [!NOTE]
> Las hizo el autor en un montaje casero, **no en un laboratorio acreditado**, con un instrumento sin calibrar. Se
> muestran **solo a título informativo**: no son una homologación ni una declaración de conformidad.
