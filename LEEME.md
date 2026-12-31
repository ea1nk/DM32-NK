# DM32-NK — firmware multimodo para el Baofeng DM-32UV

[English](README.md) · **Español**

Firmware abierto para el **Baofeng DM-32UV**, de **EA1NK**.

**Flashéalo desde la web: [flasher web de DM32-NK](https://ea1nk.github.io/DM32-NK-CPS/flash/)** · [editor de codeplug](https://ea1nk.github.io/DM32-NK-CPS/codeplug/) · [web](https://ea1nk.github.io/DM32-NK-CPS/)

- **Voz:** DMR, NXDN, YSF, M17, D-STAR, dPMR y FM, y P25 en la imagen normal. **Solo recepción:** TETRA en la imagen EU,
  AM y FM comercial con RDS. La imagen **todo en uno**, experimental, lleva P25 y TETRA a la vez.
- **Datos:** ACARS (aviones), AIS (barcos), y POCSAG, FLEX y ERMES (buscas), en recepción; **avisos POCSAG enviados** desde la radio ([medido en el aire](docs/pocsag-tx.md)).

## Todo en uno: siete radios en una

La imagen **todo en uno**, experimental, convierte una DM-32UV en lo que harían siete equipos comerciales,
**exprimiendo la flash al límite** (quedan menos de 100 bytes). Ocho modos de voz, en recepción y transmisión:

| Modo | El equipo al que sustituye |
|---|---|
| YSF (C4FM) y FM | Yaesu FT1D |
| D-STAR | Icom ID-92 |
| DMR | Hytera PD785 |
| dPMR | Kenwood TK-3601DE |
| NXDN | Icom IC-F3161D |
| M17 | Connect Systems CS7000 M17 |
| P25 | Kenwood NX-5300 |

Además: **TETRA** en recepción, **APRS** con iGate y digipeater, **buscas POCSAG** en transmisión (compatible con
DAPNET) y en recepción con **FLEX** y **ERMES**, **ACARS** y **AIS**. Con flasher web y editor de codeplug propios. Las
imágenes normal y EU siguen, con sitio de sobra: [lo que lleva cada imagen](#tres-imágenes-normal-p25-eu-y-todo-en-uno).

## Filosofía

Pocas funciones, pero que funcionen y sean útiles. Cada una:

- **se comprueba con su norma publicada** (ETSI, TIA, ITU, NXDN Forum, JARL, M17), no solo contra otra radio o un
  decodificador, y donde este firmware se aparta de la norma, se dice;
- **se mide en el aire** si transmite, y las medidas se publican con sus límites;
- **se prueba en la radio** antes de llegar aquí. Lo que solo se ha probado con señales generadas, o en el PC, lo dice.

La voz es lo primero: no entra nada que pueda empeorarla para hacer sitio a otra cosa. Lo que falta o queda por probar se
escribe, no se esconde. El desarrollo se hace en un repositorio de trabajo; a este llega lo que ha pasado las pruebas.

> [!WARNING]
> **Aviso legal. Léelo antes de transmitir.**
>
> - **Eres responsable** de cada transmisión hecha con este firmware y de cumplir las normas de tu país.
> - La radio solo transmite dentro de sus márgenes de fábrica, **136-174 MHz y 400-480 MHz**. No se desbloquea nada
>   fuera de ellos: 220-230 MHz es solo recepción.
> - **Radioaficionados:** solo en las bandas y modos que permita tu licencia. El cifrado (AES, DES, los codificadores
>   de DMR y NXDN) no está permitido en las bandas de aficionado.
> - **dPMR en PMR446 (446,0-446,2 MHz) no es legal con esta radio**, ni siquiera a 0,5 W. PMR446 y los demás servicios
>   de uso libre exigen equipos homologados con antena fija, y la DM-32UV no lo está para ellos.
> - **Las frecuencias profesionales y de empresa** necesitan licencia y equipos homologados. Este firmware no está
>   homologado para ningún servicio.
> - Las [mediciones](#mediciones-con-un-hackrf) son solo informativas. No son una homologación.
> - Firmware experimental, sin garantía (GPL). Guarda un respaldo de tu radio.

**Índice:** [Todo en uno: siete radios en una](#todo-en-uno-siete-radios-en-una) · [En qué se diferencia](#en-qué-se-diferencia) · [Tres imágenes: normal (P25), EU y todo en uno](#tres-imágenes-normal-p25-eu-y-todo-en-uno) · [Voz TETRA: las tablas de ETSI](#voz-tetra-las-tablas-de-etsi) · [Modos y normas con las que se han comprobado](#modos-y-normas-con-las-que-se-han-comprobado) · [Mediciones con un HackRF](#mediciones-con-un-hackrf) · [Lo que añade esta línea](#lo-que-añade-esta-línea) · [Revisado con las normas](#revisado-con-las-normas) · [Comparado con equipos comerciales](#comparado-con-equipos-comerciales) · [Instalar](#instalar) · [Compilar](#compilar) · [Documentación](#documentación) · [Créditos y licencia](#créditos-y-licencia)

## En qué se diferencia

| | Firmware de fábrica | [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry) | [DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25) de lyra, del que parte esta línea | DM32-NK |
|---|---|---|---|---|
| Modos de voz | DMR, FM | DMR, P25 (Fase 1 y 2), NXDN, YSF, FM | DMR, P25, NXDN, YSF, M17, D-STAR, FM | Los de lyra, y además **dPMR** (recepción y transmisión) |
| Cómo se comprueba un cambio | – | Pruebas en el PC y registros de puesta en marcha en cada radio | Las pruebas de RadioFoundry | Las mismas pruebas, y además **la norma publicada** de cada modo y **el transmisor medido en el aire** con un HackRF, con los resultados [publicados](docs/mediciones/LEEME.md) |
| TETRA | – | – | Un perfil aparte, solo recepción | **Imagen EU**: recepción TETRA en lugar de P25, con todos los demás modos |
| Recepción de datos (además de APRS, AM y FM comercial) | – | – | ACARS | ACARS, **AIS, POCSAG, FLEX, ERMES**; RDS con información de tráfico y AF; también **envío de avisos POCSAG** |
| Mensajes | SMS de DMR | SMS de DMR, APRS | DMR, APRS | También **mensajes de Yaesu (YSF)**, Group Monitor, estados, aviso de llamada y textos NXDN, mensajes TX de D-STAR, texto de M17, **avisos POCSAG**, estados y textos TETRA (imagen EU) |
| D-STAR | – | – | DV | También **las funciones del Icom ID-92**: llamadas oídas, respuesta rápida, DSQL, CSQL, pitido de bolsillo, EMR, BK |
| Idiomas | De fábrica | Inglés y español por defecto; italiano, francés, portugués y chino se pueden compilar | Varios | **Inglés y español**, y **dos estilos** (Classic Refined, Cards), para dejar sitio a lo demás |
| Versiones | Baofeng | Las de su proyecto | Cada commit | **A mano**, cuando un cambio está probado en la radio |

*La columna de RadioFoundry es su compilación por defecto para el DM-32UV ([matriz de funciones](https://github.com/RadioFoundry/RadioFoundry/blob/main/docs/feature-matrix.md), 24-12-2026); la de lyra, ese repositorio en diciembre de 2026.*

## Tres imágenes: normal (P25), EU y todo en uno

La radio tiene 880 KB de flash. Las imágenes normal y EU solo se diferencian en P25 o TETRA; todo lo demás está en las
dos. La **todo en uno** lleva las dos cosas **exprimiendo la flash al límite**: quedan menos de 100 bytes libres, así
que es **experimental**, y una release futura puede salir sin ella si un cambio ya no cabe. El seguimiento de satélites
no está en ninguna: solo calculaba los pases, sin corregir el Doppler en los dos receptores, y su sitio fue para el resto.

| | Normal (P25) | EU | Todo en uno (experimental) |
|---|:---:|:---:|:---:|
| DMR Tier II y Tier III (trunking), SMS, GPS, privacidad y AES | ✅ | ✅ | ✅ |
| NXDN48 y NXDN96, llamadas de estado, datos, scrambler y AES | ✅ | ✅ | ✅ |
| dPMR modo 1, recepción y transmisión, marcación con el teclado | ✅ | ✅ | ✅ |
| YSF (DN y VW), Group Monitor, mensajes, WIRES-X | ✅ | ✅ | ✅ |
| M17 y D-STAR, recepción y transmisión | ✅ | ✅ | ✅ |
| FM con tonos, DTMF y MDC1200; AM; FM comercial con RDS | ✅ | ✅ | ✅ |
| APRS (AFSK y DMR), iGate, Smart Navigation | ✅ | ✅ | ✅ |
| ACARS, AIS, POCSAG, FLEX y ERMES en recepción; POCSAG en transmisión | ✅ | ✅ | ✅ |
| Hotspot (MMDVM), red por USB | ✅ | ✅ | ✅ |
| **P25** fase 1, convencional y trunking | ✅ | ❌ | ✅ |
| Recepción **TETRA**, TMO y DMO, con estados y mensajes de texto (SDS) | ❌ | ✅ | ✅ |
| Flash libre | unos 51 KB | unos 33 KB | menos de 100 bytes |
| Nombre de la imagen | `rfoundry-dm32-<versión>.bin` | `…-eu.bin` | `…-universal.bin` |

**Por qué:** P25 es el estándar de emergencias de América y en Europa apenas se oye. TETRA es el estándar profesional
de Europa. Cada una de las dos imágenes principales deja fuera el que su usuario no va a oír: elígela según dónde vivas.
Coge la todo en uno si quieres las dos y aceptas una imagen sin sitio para lo que venga.

## Voz TETRA: las tablas de ETSI

El códec de voz de TETRA está definido en **ETSI EN 300 395-2**. Para decodificarlo hacen falta unas tablas que ETSI
publica con esa norma. **Son de ETSI y no se pueden redistribuir**, así que ninguna imagen publicada aquí las lleva: la
imagen EU y la todo en uno reciben la señalización, los grupos y las celdas de TETRA, y reproducen la voz solo cuando se
añaden las tablas.

Añádelas en tu propio ordenador, para tu propia radio:

- **En el flasher web:** en el [flasher web de DM32-NK](https://ea1nk.github.io/DM32-NK-CPS/flash/), elige
  **EU · TETRA** (o la todo en uno), abre **Voz TETRA (opcional)** y elige el ZIP de ETSI. Las tablas entran en la imagen en tu
  navegador: no se sube nada y el resultado va directo a la radio.
- **Desde la release, sin compilar:** descarga de la release la imagen EU o la todo en uno (su `.bin` y su `.json`), `tetra_tables.py` y
  `tetra_voice.py`, y de la web de ETSI el ZIP de **EN 300 395-2 V1.3.3** (`en_30039502v010303p0.zip`; lee antes sus
  condiciones). Pon los cinco archivos en una carpeta y ejecuta allí `python3 tetra_voice.py`. Crea `con-voz/` con la
  imagen, su `.json` con el SHA-256 nuevo y un `SHA256SUMS` nuevo, y se para con un error si las tablas no entraron.
  Flashea el `.bin` y el `.json` de `con-voz/` con el flasher web.
- **Al compilar:** descarga de ETSI el ZIP de **EN 300 395-2 V1.3.3** (`en_30039502v010303p0.zip`), compila la imagen
  EU y añádelas:

  ```sh
  sh tools/fork/package_eu.sh
  python3 build/eu/tools/tetra_tables.py en_30039502v010303p0.zip \
      --image build/release-local/eu/rfoundry-dm32-<versión>-eu.bin -o mia-eu.bin
  ```

  Cambian unos 8900 bytes. Su sha256 ya no es el del `.json`: pon el nuevo ahí antes de flashearla como compilación
  propia. **No compartas esa imagen.**

## Modos y normas con las que se han comprobado

| Modo | En este firmware | Normas con las que se ha comprobado |
|---|---|---|
| FM | 12,5 y 25 kHz, CTCSS y DCS, tono de 1750 Hz, modo directo, ID PTT MDC-1200 | EN 300 113 para el transmisor (desviación, canal adyacente, transitorios, armónicos); el formato publicado de MDC-1200 |
| DMR | Tier II y trunking Tier III, recepción y transmisión, SMS, posiciones | ETSI TS 102 361-1 a -4; los tiempos y rampas de la ráfaga, TS 102 361-1 10.2.3 |
| P25 (imagen normal) | Fase 1, convencional y trunking, recepción y transmisión | TIA-102.BAAA-B (interfaz aire), TIA-102.AABF-A (control de enlace), TIA-102.BABA (voz IMBE), TIA-102.AABC-E y AABD-B (trunking); el transmisor, TIA-102.CAAB-D ([medido](docs/mediciones/p25/LEEME.md)) |
| NXDN | NXDN48 y NXDN96, convencional y trunking Tipo C, llamadas de datos, estados, aviso y textos | NXDN TS 1-A (interfaz aire común), y TS 1-B, 1-D y 2-B |
| YSF | V/D-1, DN y VW, WIRES-X, mensajes, Group Monitor, AMS | La especificación System Fusion de Yaesu y capturas de un Yaesu FT1D |
| D-STAR | DV en el VFO y en memorias, las funciones del ID-92 | JARL STD 6.0 (las banderas del encabezado 4.1.1, el silenciador por código 6.5) |
| M17 | Voz con Codec 2, texto y posición | Especificación de M17 |
| dPMR | Voz en modo 1, recepción y transmisión; marcación con el teclado | ETSI TS 102 490 (con el filtro de transmisión, 12.2.2, y anexo A) y TS 102 658 |
| TETRA (imagen EU) | Recepción TMO y DMO, voz con las tablas de ETSI, estados y mensajes de texto, modo directo a través de pasarela; sin transmisión ([por qué](docs/tetra-tx-limites.md)) | ETSI EN 300 392-2, EN 300 396-2, -3 y -5, EN 300 395-2, TS 100 392-15 |
| POCSAG | Recepción y transmisión, 512, 1200 y 2400 bit/s; los avisos a tu RIC en Mensajes, y se contestan desde ahí ([medidas](docs/pocsag-tx.md)) | ITU-R M.584-2 |
| FLEX | Recepción, sus cuatro velocidades | Sin norma pública: comprobado con grabaciones reales y señales de prueba |
| ERMES | Recepción | ETSI ETS 300 133-2 y -4 |
| AIS | Recepción | ITU-R M.1371 |
| ACARS | Recepción | Comprobado con aviones reales |
| VDL2 | Fuera de las imágenes desde el 29-12-2026: [en esta radio no decodifica](docs/vdl2-limites.md) | ETSI EN 301 841-1 y -2, ICAO Anexo 10 Vol. III, ICAO Doc 9776 |
| FM comercial | RDS: nombre, RadioText, tipo de programa, tráfico, AF | IEC 62106 |

## Mediciones con un HackRF

El transmisor de cada modo se midió en el aire con un HackRF One: niveles de símbolo y error FSK, ancho ocupado, canal
adyacente, desplazamiento de portadora, tiempos, transitorios y armónicos. Los armónicos se compararon con un Yaesu FT1D
homologado en el mismo sitio, y salieron iguales.

**[Ver las mediciones y el análisis técnico](docs/mediciones/LEEME.md).**

> [!NOTE]
> Las hizo el autor en un montaje casero, **no en un laboratorio acreditado**, con un instrumento sin calibrar. Se
> muestran **solo a título informativo**: no son una homologación ni una declaración de conformidad.

## Lo que añade esta línea

| | |
|---|---|
| <img src="docs/capturas/arranque.png" width="200" alt="La pantalla de arranque de DM32-NK: ondas de radio, DM32-NK, el indicativo y los créditos a RadioFoundry y a donttellmeimcute"> | **Pantalla de arranque propia.** DM32-NK, las dos líneas de texto que configures (aquí el indicativo) y los créditos a RadioFoundry y a lyra (donttellmeimcute), sobre cuyo trabajo se apoya esta línea. La misma pantalla sale en PC Loader, y **Acerca de** dice DM32-NK.<br><br>**Ajustes > Mi radio > DMR ID, nombre, pantalla > Preview splash** la muestra sin reiniciar. Una imagen propia la sigue sustituyendo desde el editor de codeplug. |
| <img src="docs/capturas/yaesu-mensaje.png" width="200" alt="Lista de mensajes con uno de un equipo Yaesu"> | **Mensajes de texto con equipos Yaesu (YSF).** Se avisan al llegar y se guardan en **Mensajes**, con quién los manda y a quién. Puedes contestar con una respuesta rápida o escribir uno nuevo, a todos o a un indicativo, de hasta 80 caracteres. La radio pone **«Entregado a»** cuando el otro equipo lo confirma, y confirma sola los que te mandan a ti.<br><br>**Group Monitor** lista los equipos Yaesu oídos, con distancia y rumbo, y marca los que quedan fuera de alcance; la radio puede anunciarse en el suyo (viene apagado). **AMS**: contesta en el modo oído, V/D-1, DN o VW.<br><br>**Mensajes > Nuevo mensaje Yaesu** y **Mensajes > Group Monitor**, en un canal YSF · **Ajustes > Conexiones**: Confirmar a Yaesu, Anunciarse en Group Monitor, YSF contesta en el modo oído · Probado con un Yaesu FT1D, en los dos sentidos. |
| <img src="docs/capturas/wiresx-nodo.png" width="200" alt="Pantalla WIRES-X con un nodo encontrado"> | **Salas WIRES-X.** Busca el nodo, recorre o busca sus salas, conecta y desconecta desde la radio. Es trabajo de lyra y jeffgus; esta línea añade los nodos que contestan con su posición.<br><br>**Menú rápido > 9 WX** · Probado con un hotspot Pi-Star. Las respuestas de los nodos del propio Yaesu, solo simuladas. |
| <img src="docs/capturas/m17-texto.png" width="200" alt="Una llamada M17 con su texto en pantalla"><br><img src="docs/capturas/dpmr-emergencia.png" width="200" alt="Una llamada dPMR de emergencia a un grupo"> | **Las llamadas cuentan más.** El texto y la posición que van con una llamada M17, quién llama a quién en dPMR con su código de canal, las emergencias en P25, NXDN y dPMR, y en YSF el repetidor y a qué distancia está quien habla. También en AUTO.<br><br>Probado con señales generadas; la posición de YSF, con un Yaesu FT1D. |
| <img src="docs/mediciones/dpmr-filtro/final.png" width="200" alt="Espectro de una transmisión dPMR dentro de su canal de 6,25 kHz"> | **Transmisión dPMR, con el filtro de la norma.** La radio transmite dPMR con el pulso de coseno alzado en raíz de ETSI TS 102 490, en lugar del casi rectángulo del chip, que se salía al canal de al lado. Medido en el aire: 3,88 kHz de ancho de banda ocupado, los canales adyacentes por debajo del suelo del receptor (−48 dB), unos 1070 Hz en los símbolos extremos (1050 en la norma) y 50 de 50 tramas decodificadas.<br><br>[Las medidas](docs/dpmr-filtro-tx.md) · Sin probar aún contra un equipo de otro fabricante. No homologado para dPMR446. |
| <img src="docs/capturas/tetra.png" width="200" alt="Pantalla de recepción TETRA, esperando llamada en una red"><br><img src="docs/capturas/tetra-busqueda.png" width="200" alt="La búsqueda TETRA con las celdas encontradas y su nivel"> | **Recepción TETRA, en la imagen EU.** P25 no se usa en Europa, así que esta imagen pone en su lugar el receptor TETRA de lyra: redes TMO y modo directo DMO, llamadas en abierto con voz, grupos y búsqueda de celdas. Los estados y mensajes de texto (SDS) en claro, en red o en directo, llegan a **Mensajes** con el número de quien los envía y el de destino; solo se reciben. En esta radio no se puede transmitir TETRA: [por qué](docs/tetra-tx-limites.md). La búsqueda mide cada 12,5 kHz en diez bandas de 380 a 470 MHz (esta línea añade 380-385 y 380-390), las de menos de 400 MHz, y los canales guardados en ellas, también con RX past bands apagado; el código del canal de acceso corrige tres errores. Todo lo demás queda como en la imagen normal.<br><br>**VFO > Ajustes rápidos > 4 Modo > TETRA TMO / DMO** · [Cómo se usa](docs/tetra-rx.md) · La voz necesita las tablas de ETSI, que `tetra_voice.py` añade desde el ZIP de ETSI en tu ordenador ([cómo](#voz-tetra-las-tablas-de-etsi)); no se distribuyen. Probado con una celda real. |
| <img src="docs/capturas/ais.png" width="200" alt="Lista de barcos recibidos por AIS"> | **Barcos por AIS.** Una línea por barco, con nombre o MMSI, distancia y rumbo. Al abrirlo, su posición, velocidad, destino e indicativo. Escucha 161,975 y 162,025 MHz, uno o los dos por turnos.<br><br>**Herramientas > AIS** · [Cómo se usa](docs/ais.md) · Probado con barcos reales y una ayuda a la navegación (AtoN). |
| <img src="docs/capturas/smart-nav.png" width="200" alt="La brújula apuntando a una estación APRS a 3,5 km al noroeste"> | **Smart Navigation.** Como en los Yaesu: en una estación APRS, un miembro de Group Monitor o un barco AIS, P1 o P2 pasan a una brújula con una flecha hacia él, su distancia y su rumbo; parado, el norte arriba; en marcha, tu rumbo arriba. **Regreso (Backtrack)** guarda tres puntos (estrella, L1, L2) para guiarte de vuelta a ellos.<br><br>Ficha de la estación, el miembro o el barco: **P1 / P2** · **Herramientas > Posición > OK**: Regreso; OK mantenido guarda el punto · Probado en la radio con una estación APRS generada; falta probarlo en marcha. |
| <img src="docs/capturas/acars.png" width="200" alt="Lista de mensajes ACARS"> | **Mensajes de aviones por ACARS.** Los ocho últimos, con matrícula, vuelo y tipo, y cada uno entero al abrirlo. Las teclas 1 a 4 sintonizan las frecuencias de uso en Europa.<br><br>**Herramientas > ACARS** · Probado con aviones reales. Con señales flojas se pierden mensajes. |
| <img src="docs/capturas/pocsag.png" width="200" alt="Lista de mensajes de buscas recibidos"><br><img src="docs/capturas/pocsag-mensaje.png" width="200" alt="Un mensaje de busca abierto"><br><img src="docs/capturas/ermes.png" width="200" alt="Mensajes ERMES: uno que sigue en el lote siguiente, uno largo unido, otra red, datos transparentes, dígitos"><br><img src="docs/capturas/ermes-mensaje.png" width="200" alt="Un mensaje ERMES abierto, con una eñe"><br><img src="docs/capturas/flex-mensaje.png" width="200" alt="Una página FLEX a 3200 bit/s, cuatro niveles"> | **Mensajes de buscas: POCSAG, FLEX y ERMES.** POCSAG, como los de DAPNET, a 512, 1200 y 2400 bit/s, las tres escuchadas a la vez: no hay velocidad que elegir. Una palabra con hasta tres bits dudosos se repara según lo seguro que era cada bit, y un mensaje que se repite completa los caracteres que perdió la primera copia. FLEX en sus cuatro modos (1600/2, 3200/2, 3200/4 y 6400/4, la velocidad sacada de la trama) y ERMES (3125 bit/s, cuatro niveles) comparten la lista. Los ocho últimos por su texto; cada uno se abre entero, con su número, función y velocidad. Los caracteres perdidos salen como «?». Solo recepción.<br><br>**Herramientas > POCSAG**: teclas 1 POCSAG, 2 FLEX, 3 ERMES, en la frecuencia sintonizada; 1 mantenida sintoniza 439,9875 MHz, la de DAPNET · Probado en la radio con señales de prueba: los cuatro modos de FLEX y los casos de ERMES de arriba, enteros; POCSAG, FLEX y ERMES también decodifican grabaciones reales. No se conoce ninguna red ERMES en el aire. |
| <img src="docs/capturas/fm-radio3.png" width="200" alt="Radio 3 con nombre, nivel, tipo de programa y texto"> | **FM comercial con RDS completo.** Nombre de la emisora en grande, nivel de señal, tipo de programa y RadioText con acentos y ñ. Los datos dañados ya no borran la pantalla.<br><br>Probado con emisoras reales. |
| <img src="docs/capturas/fm-af.png" width="200" alt="La radio ha pasado sola a 88.500 MHz"> | **Sigue la emisora (AF).** Si la señal se debilita, la radio pasa sola a otra frecuencia del mismo programa.<br><br>**Ajustes > Hablar y escuchar > Seguir emisora (AF)** · Viene apagado. Probado en banco; falta probarlo en movimiento. |
| <img src="docs/capturas/fm-trafico.png" width="200" alt="Aviso de tráfico en pantalla"> | **Avisos de tráfico y alarmas.** Cuando hay un aviso de tráfico, la radio lo muestra, y si lo da otra emisora del grupo, cambia a ella y vuelve después (TA, EON y alarma PTY 31).<br><br>**Ajustes > Hablar y escuchar > Avisos RDS** |
| <img src="docs/capturas/menu.png" width="200" alt="Menú principal en cuadrícula"> | **Clásico refinado y Tarjetas.** Dos estilos sobre paneles: el modo en su color, verde al recibir y rojo al transmitir. Clásico refinado lleva el menú en cuadrícula.<br><br>**Ajustes > Pantalla > Estilo visual** · [Más capturas](docs/estilos/README.md) |

*Capturas tomadas de un DM-32UV. Las de M17, dPMR, ACARS, POCSAG, FLEX, ERMES, AF, tráfico y Smart Navigation son con señales de prueba y datos inventados; las de TETRA, de una red real, con frecuencias y códigos difuminados.*

También:

- **D-STAR con las funciones del Icom ID-92:** envío de emergencia y break-in, respuesta automática, detección de FM en un canal DV, silenciador digital por indicativo y por código (DSQL, CSQL) y pocket beep, en **Ajustes > Modos > D-STAR**. Probado en la radio con llamadas generadas y un HackRF; [la comparación con el ID-92](#d-star-icom-id-92-y-dm-32uv).
- **DG-ID de YSF como en el FT1D:** con un DG-ID de recepción puesto, una llamada con DG-ID 00 se ve pero no suena. Comprobado en los dos sentidos con un Yaesu FT1D.
- **Reloj:** puesto en hora por el GPS, en la pantalla principal y en Tarjetas, con el desfase UTC en **Ajustes > Pantalla**. No se muestra hasta que está en hora (trabajo de lyra).
- **VDL2 (aviones): fuera de todas las imágenes.** Al lado de un aeropuerto (29-12-2026) no decodificó nada. El decodificador sigue ETSI EN 301 841-2 y el ICAO Doc 9776, pero en la radio todas las tramas fallan el CRC: el DM-32UV lee los datos por su discriminador FM, cuyo demodulador comprime los saltos de 180° de D8PSK hasta que se leen como saltos de ±135° de signo al azar (el 93 % mal, medido con ráfagas controladas), mucho más de lo que puede corregir el código Reed-Solomon de VDL2. Sus 2,1 KB de flash quedan para otras cosas; el decodificador y sus herramientas siguen en el árbol. **[Por qué no se puede arreglar de momento](docs/vdl2-limites.md).**
- **Posiciones NXDN en los dos sentidos:** la radio manda su posición tras la voz si el canal tiene el GPS activado (trabajo de lyra; ahora con el CRC de mensaje que pide la norma), y lee las posiciones que mandan los Icom: la estación sale en **APRS > Oídas** como NX y su número de unidad, con distancia y brújula, y su ficha dice NXDN. Las demás llamadas de datos se guardan para estudiarlas. Recibido en la radio desde una señal generada con el formato de Icom; aún no desde un Icom real.
- **Llamadas de estado NXDN:** **Ajustes > Modos > NXDN** manda un radio check o tu estado (0-255) a una unidad, y dice si contestó ("En alcance, estado N" o "Sin respuesta" a los 4 s). Un radio check o un estado recibido sale en pantalla, y **Contestar radio check** (apagado de fábrica, porque la radio transmite sola) contesta por su cuenta. Las llamadas de datos salen ya como pide la norma: tramas UDCH y la liberación en FACCH2. Probado en la radio: un radio check y un estado recibidos de una señal generada, contestados solos, y su propio radio check enviado y decodificado en el PC (petición y liberación, CRC bien). Aún no contra un Icom o un Kenwood reales.
- **Aviso de llamada y mensajes de texto NXDN:** **Aviso de llamada** en Ajustes > Modos > NXDN manda a la unidad el estado de paging (0xD0); uno recibido suena y vibra como un aviso de llamada DMR, y un estado de emergencia se avisa. Los mensajes de hasta 80 caracteres salen como llamada de datos; los recibidos llegan a **Mensajes** junto a los de APRS y Yaesu (como NX y la unidad), y se contestan desde ahí o con **Nuevo mensaje NXDN** en un canal NXDN. Probado en la radio: un aviso y un mensaje recibidos de señales generadas, y su propio aviso y mensaje enviados y decodificados en el PC. La norma deja el formato del texto a cada fabricante: falta ver cómo los muestra un Icom o un Kenwood.
- **Todas las formas de escribir, en Mensajes:** además de APRS, Yaesu y NXDN, **Nuevo mensaje DMR** en un canal DMR (un contacto y luego Mensaje) y **Mensaje TX D-STAR** en un canal D-STAR (el texto que lleva cada transmisión). El **texto TX de M17** (Ajustes > Modos > M17) va con cada llamada M17, en los metadatos del stream, hasta 52 caracteres. Probado en la radio: las filas abren donde deben, y una llamada M17 grabada con la HackRF lleva el texto en su LSF.
- **Avisos POCSAG desde la radio:** en un canal FM, **Mensajes > Nuevo aviso POCSAG** manda un aviso (ITU-R M.584-2) al RIC que elijas, a 512, 1200 o 2400 bit/s; **Ajustes > Modos > POCSAG** guarda tu RIC, el de destino, la velocidad y la función. Los avisos a tu RIC llegan además a **Mensajes** y se contestan desde ahí; el PTT mientras sale un aviso se rechaza con un pitido. Medido en el aire (29-12-2026): ±4,5 kHz, las tres velocidades decodificadas en el PC, un aviso enviado a la radio recibido y contestado: [las medidas](docs/pocsag-tx.md). Falta leerlo con un busca real.
- **Filas FM en Ajustes > Modos > FM:** **CTCSS RX**, **CTCSS TX**, **DCS RX** y **DCS TX** (se teclean como en el editor de canales: 885 = 88,5 Hz, 023 = D023N), **Ancho de banda** (12,5/25 kHz) y **Modo directo**, del canal o VFO en uso, como los Ajustes rápidos; otro canal vuelve a tomar los suyos. Las filas están en la radio; cambiar cada valor, probado en el PC.
- **ID PTT MDC-1200 comprobado en el aire:** la ráfaga al empezar a transmitir, capturada con el HackRF y decodificada con un decodificador independiente y con el del firmware: sincronismo, ID de unidad, CRC y paridad correctos, 1200/1800 Hz, 173 ms. Desviación de pico 786 Hz en 12,5 kHz: baja, falta probarla con otra radio MDC.
- **220-230 MHz solo en recepción:** el VFO FM ya no transmite ahí (fuera de lo que da la radio de fábrica; DAB en Europa).
- **Transmisión DMR más limpia en el DM-32UV:** los flancos de las ráfagas, con la polarización del modulador y el ajuste del módem que midió RadioFoundry.
- **Group Monitor en YSF:** los equipos Yaesu oídos, con distancia y rumbo, en **Mensajes > Group Monitor**; la radio puede anunciarse en el suyo cada 15-19 s (viene apagado). Probado con un Yaesu FT1D.
- **AMS en YSF:** la radio contesta en el modo oído, V/D-1, DN o VW; un modo elegido en Rápido manda. **Ajustes > Conexiones**.
- **Pantalla más rápida:** una pantalla completa en unos 18 ms en lugar de 133 ms (trabajo de HenriVSL).
- **P1 y P2 llegan al VFO**, a las páginas GPS y a las estaciones APRS oídas, después de la última zona.
- **Icono y comentario APRS** desde la radio, en **Herramientas > APRS**.
- **Digipeater APRS:** **Herramientas > APRS > Digipeater** enciende el digipeater que ya llevaba el firmware:
  **Relleno** repite WIDE1-1, **Amplio** también WIDE2-N. Pone tu indicativo en el camino, descarta las tramas repetidas
  oídas en 30 s y nunca repite las tuyas. Viene apagado; la fila queda atenuada sin indicativo o sin recepción APRS.
  Probado en la radio (30-12-2026) con tramas enviadas desde un HackRF, cada repetición decodificada en el PC. **Un
  digipeater que funcione sin operador necesita en muchos países, España incluida, una autorización aparte.**
- **El silenciador FM en nivel 1 ya no abre y cierra sin parar** con una señal justo en su umbral: ahora hay una cuenta
  de ruido entre abrir y cerrar, donde la DM-32UV no tenía ninguna (arreglo de lyra, issue #648). La misma sensibilidad.
- **AUTO muestra la llamada que recibe**: quién llama, a quién y los demás datos del modo, también en DMR y dPMR.
- **AUTO corregido:** pitidos, avisos y volumen funcionan mientras escucha, y vuelve solo al cambiar de frecuencia.
- **P25 troncal:** una llamada sin voz termina bien y conserva la espera en el grupo.
- **Monitor** en el escaneo de frecuencias.
- **Recientes en todos los modos**, con tus propias llamadas (trabajo de jeffgus).
- **La posición pedida por DMR** sale en el formato que hayas elegido: grados, locator, UTM o MGRS (trabajo de
  DISKONNECTD-DEV).
- **Hotspot con Pi-Star:** con `RFLevel` al 100 % la radio usa su propia potencia, no la máxima (de RadioFoundry).
- **Arreglos de RadioFoundry** en DMR, canal ocupado y APRS, y posteriores a la base, adaptados a esta línea: un cambio de
  ajuste hecho con la radio ocupada se conserva y está en vigor antes del siguiente PTT; un PTT mantenido durante un mensaje de
  datos DMR transmite enseguida; cada pasada DMR empieza con tres supertramas del LC de voz, para que una radio que entra tarde
  muestre bien quién llama; una llamada DMR que llega justo después de otra cortada (un desvanecimiento) ya no entra tarde
  ni pierde sus dos primeros segundos.
- **Pantalla de arranque propia de DM32-NK**, con el crédito a RadioFoundry y a lyra; **Acerca de** dice DM32-NK.
- **10 KB de flash ahorrados en cálculos**, sin quitar funciones.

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
| dPMR | **Transmisión con el pulso de la norma**, coseno alzado en raíz 0,2 a 2400 símbolos/s: 3,88 kHz ocupados, los canales adyacentes por debajo del suelo del receptor ([las medidas](docs/dpmr-filtro-tx.md)) | ETSI TS 102 490 12.2.2 |
| ERMES | **La palabra de sincronismo tenía 2 símbolos mal**, así que un lote real solo enganchaba si todos los demás símbolos llegaban perfectos: una grabación real engancha ahora 40 lotes donde enganchaba 26. La categoría del mensaje se lee de sus bits (antes un mensaje de texto salía como solo tono), los dígitos usan la tabla de la norma (/, espacio, U, -, ., %), las letras el alfabeto ERMES (acentos, Ñ, ¿, ¡), y los caracteres tras una palabra irreparable se siguen leyendo. Ahora también se leen: un mensaje que sigue en el lote siguiente, un mensaje largo enviado por partes (unidas por su contador de enlace), el último lote más largo de una subsecuencia en cualquier canal, los mensajes a receptores de otra red y los datos transparentes, en hexadecimal | ETSI ETS 300 133-2 tablas B.1 y B.3, ETS 300 133-4 4.1, 5.2, 5.5 y 10.4-10.5 |
| POCSAG | Dos copias de un mensaje solo se combinan si coinciden en todos los caracteres que tienen las dos; antes podían mezclarse dos mensajes distintos al mismo número | UIT-R M.584-2 |

Ya cumplían la norma: la desviación de todos los modos revisados, el filtro de recepción de P25 y su tratamiento de la voz
dañada, en TETRA el resto de la interfaz radio y el modo directo con repetidores y pasarelas (EN 300 392-2, EN 300 396-2 a -5),
y en POCSAG el código, la estructura de las palabras y los dos juegos de caracteres (UIT-R M.584-2). No se muestran en ERMES,
porque la pantalla de un busca no los necesita: la programación remota, los punteros de grupo (CTAP) y los juegos de caracteres
opcionales.

Sigue siendo distinto: el chip de la radio transmite NXDN96 y M17 con su propia forma de pulso, parecida a la de la norma
pero no igual. NXDN48, dPMR y P25 salen por el filtro propio de esta línea, el de la norma (P25: C4FM, [medido](docs/mediciones/p25/LEEME.md)).

El filtro de NXDN48 se ha medido en la radio, con la misma señal de prueba con ruido antes y después: de 1344 a 1856 tramas de
voz recibidas, de unas 2400. Todos los demás cambios de la tabla están probados en la radio con señales generadas, y también con el
VFO en AUTO en DMR, dPMR y YSF. Con equipos de otras marcas: YSF desde un Yaesu FT1D, con su posición GPS, y DMR símplex
desde un Radtel RT4D, los dos también en AUTO.

## Comparado con equipos comerciales

Un Yaesu FT1D, un Icom ID-92, un Icom IC-F3161D, un Kenwood NX-3220/3320, dos Kenwood dPMR (TK-3601DE y NX-220E dPMR)
y un Hytera PD785: lo que hace cada equipo en YSF, D-STAR, NXDN, dPMR y DMR. ✅ sí · 🟡 en parte · ❌ no. *En el aire* quiere decir probado en el aire con un
equipo o hotspot real; *en banco*, probado solo con señales generadas o pruebas en el PC.

### YSF: Yaesu FT1D y DM-32UV

| Función | FT1D | DM-32UV | Notas sobre la DM-32UV |
|---|:---:|:---:|---|
| Voz DN (V/D) | ✅ | ✅ | En el aire, con un FT1D |
| Voz VW (Voice FR, velocidad completa) | ✅ | ✅ | También en la imagen EU |
| FM analógica en el mismo equipo | ✅ | ✅ | |
| AMS (contesta en el modo oído) | ✅ | ✅ | V/D-1, DN o VW; manda el modo elegido en Rápido |
| Silenciador digital (DG-ID) | ✅ | ✅ | Por canal. Probado en los dos sentidos con un FT1D: solo suena el mismo DG-ID; el 00 y los demás códigos, no |
| Tu posición GPS en las llamadas DN | ✅ | ✅ | Se envía si se activa; se ve la distancia del que llama. En el aire, con un FT1D |
| Lista de Group Monitor | ✅ | ✅ | Con distancia y rumbo, y marca los que están fuera de alcance. En el aire, con un FT1D |
| Baliza de Group Monitor (los demás nos ven) | ✅ | ✅ | Desactivada de serie |
| Mensajes de texto | ✅ | ✅ | A todos o a un indicativo, 80 caracteres, con acuse en los dos sentidos. En el aire, con un FT1D |
| Smart Navigation (brújula hacia una estación, backtrack) | ✅ | ✅ | La brújula desde APRS, Group Monitor y AIS, y Regreso con tres puntos |
| WIRES-X: conectar, lista y búsqueda de salas | ✅ | ✅ | En el aire con un hotspot Pi-Star; los nodos de Yaesu, solo simulados |
| Noticias de WIRES-X (news stations) | ✅ | ❌ | |
| Fotos (micrófono con cámara, Data FR) | ✅ | ❌ | Data FR se recibe, pero sus fotos no se muestran |

### D-STAR: Icom ID-92 y DM-32UV

| Función | ID-92 | DM-32UV | Notas sobre la DM-32UV |
|---|:---:|:---:|---|
| Voz DV, recepción y transmisión | ✅ | ✅ | AMBE por software. En el aire, a través de un hotspot Pi-Star |
| Encaminamiento: MY, UR, RPT1, RPT2, CQCQCQ, eco | ✅ | ✅ | Por canal, desde el CPS |
| Memorias de indicativos (listas UR y RPT) | ✅ | 🟡 | Una ruta por canal; cualquier estación del registro de llamadas como UR |
| Respuesta rápida al último que llamó (RX→CS) | ✅ | ✅ | En el aire |
| Llamadas oídas (historial de RX) | ✅ | ✅ | MY, UR, RPT1, RPT2 y hora. En el aire |
| Respuestas del repetidor (UR?, RPT?) | ✅ | ✅ | En banco, con una respuesta generada |
| Emergencia y break-in, al recibir | ✅ | ✅ | En banco |
| Emergencia y break-in, al transmitir | ✅ | ✅ | **Ajustes > Modos > D-STAR**. Transmitido por la radio y decodificado con un HackRF |
| Mensajes cortos (20 caracteres), enviar y recibir | ✅ | ✅ | En el aire |
| Memorias de mensajes (5 × 20 caracteres) | ✅ | ✅ | En banco |
| Respuesta automática | ✅ | ✅ | **Ajustes > Modos > D-STAR > Respuesta automática**. La radio contestó a una llamada generada; su respuesta, decodificada con un HackRF |
| Detección de FM en un canal DV | ✅ | ✅ | **Ajustes > Modos > D-STAR > Detectar FM**. En la radio, con una portadora generada |
| Posición GPS (GPS-A / D-PRS) | 🟡 | ✅ | El ID-92 necesita un GPS externo por cable; la DM-32UV lleva el suyo |
| Silenciador digital por indicativo y por código (DSQL, CSQL) | ✅ | ✅ | **Ajustes > Modos > D-STAR**. Probado en la radio (TX y RX); aún no contra un Icom |
| Pocket beep | ✅ | ✅ | Con DSQL y CSQL. Probado en la radio |
| Datos de baja velocidad al PC por el cable | ✅ | ❌ | No previsto (lo usa D-RATS) |

### NXDN: Icom IC-F3161D, Kenwood NX-3220/3320 y DM-32UV

El Icom necesita su placa UT-119 / UT-126 para cualquier función digital. ? = no confirmado en la documentación del
fabricante. El Kenwood también hace DMR.

| Función | IC-F3161D | NX-3220/3320 | DM-32UV | Notas sobre el DM-32UV |
|---|:---:|:---:|:---:|---|
| Voz, NXDN48 y NXDN96 | ✅ | ✅ | ✅ | |
| RAN, llamadas a grupo y a unidad, emergencia | ✅ | ✅ | ✅ | |
| Scrambler de 15 bits | ✅ | ✅ | ✅ | |
| Posición (GPS) | ❓ | ✅ | ✅ | Se envía tras la voz en el formato de Icom, y se recibe en ese formato: en la radio, desde una señal generada |
| Recibir llamadas de datos | ✅ | ✅ | 🟡 | Paquetes enteros con su CRC, en la radio; se leen las posiciones de Icom y los textos planos |
| Mensajes de estado | ✅ | ✅ | ✅ | Se envían, se reciben y se contestan. Probado en la radio con señales generadas |
| Mensajes cortos de datos | ✅ | ✅ | 🟡 | Texto plano en llamada de datos, se envía y se recibe en la radio. Aún no contra un Icom |
| Aviso de llamada / paging | ✅ | ? | ✅ | El estado de paging, se envía y se recibe. Probado en la radio con señales generadas |
| Radio check | ✅ | ? | ✅ | Se envía y se contesta (contestar viene apagado). Probado en la radio con señales generadas |
| Bloqueo, anulación y escucha remotos | ✅ | ? | ❌ | De flota: no previsto |
| Trunking | ? | ✅ | 🟡 | Tipo C; el Tipo D solo se escucha |
| MDC1200 (analógico) | ? | ✅ | ✅ | ID PTT enviado y decodificado; comprobado en el aire con el HackRF |
| Cifrado AES / DES | ? | ✅ | ✅ | AES de NXDN con una clave cargada en la radio |
| Bluetooth, sensor de movimiento (hombre caído) | ❌ | ✅ | ❌ | |

### dPMR: Kenwood TK-3601DE, Kenwood NX-220E dPMR y DM-32UV

El TK-3601DE es un equipo PMR446 de uso libre (446,0–446,2 MHz, 0,5 W). El NX-220E (VHF, así que sin 446 MHz) y su
gemelo de UHF NX-320E son equipos profesionales con el firmware dPMR de Kenwood. Los dos están descatalogados. ? = no
consta en la documentación de Kenwood.

| Función | TK-3601DE | NX-220E dPMR | DM-32UV | Notas sobre el DM-32UV |
|---|:---:|:---:|:---:|---|
| Voz en modo 1 (directo), AMBE+2, 6,25 kHz | ✅ | ✅ | ✅ | Transmisión con el filtro de la norma, medida. Aún no probada contra un equipo de otro fabricante |
| Modo 2 (por repetidor) | ❌ | ✅ | ❌ | |
| Los 32 canales dPMR446 | ✅ | ❌ | ✅ | Se eligen de la lista en el editor de codeplug, con el código de canal automático. **No homologado para PMR446** |
| FM analógica en el mismo equipo | ✅ | ✅ | ✅ | |
| FM y dPMR en un mismo canal, con detección | ❌ | ✅ | ❌ | |
| Llamadas individuales, de grupo y a todos | ? | ✅ | ✅ | ISF (IDs comunes) y CSF (siete cifras, grupos con comodines) |
| Código de canal ("colour code") | ? | ✅ | ✅ | 0 a 63; solo suenan las llamadas del canal |
| Marcación con el teclado ("Dialing Enter", "Prefix Call" de Kenwood) | ❌ | ✅ | ✅ | Marcación abreviada del anexo A de TS 102 490. Probada en la radio |
| Entrada tardía | ? | ✅ | ✅ | Se pierden los primeros 80 ms de la llamada |
| Quién llama, emergencias recibidas | ? | ? | ✅ | |
| Bloqueo por canal ocupado | ? | ✅ | ✅ | Escucha antes de transmitir: no transmite si hay cualquier actividad |
| Escaneo | ✅ | ✅ | ✅ | |
| VOX | ✅ | ✅ | 🟡 | Solo en FM |
| Cifrado de voz | ✅ | ❌ | ❌ | El de Kenwood es propio: no está en las normas de ETSI. El scrambler del NX-220E es solo analógico |
| Mensajes de estado y de datos cortos | ? | ? | ❌ | |

### DMR: Hytera PD785 y DM-32UV

El PD785G añade GPS. Descatalogado: su sucesor es el HP785.

| Función | PD785 | DM-32UV | Notas sobre el DM-32UV |
|---|:---:|:---:|---|
| Voz, Tier II, los dos slots; llamadas a grupo, privadas y a todos | ✅ | ✅ | |
| Mensajes de texto | ✅ | ✅ | Formatos ETSI y Motorola TMS |
| Aviso de llamada, radio check | ✅ | ✅ | Se envían y se contestan |
| Emergencia | ✅ | ✅ | |
| Posición GPS | PD785G | ✅ | De serie; contesta a las peticiones de posición (LRRP) |
| Talker alias | ? | ✅ | |
| Privacidad básica | ✅ | ✅ | |
| Privacidad mejorada (ARC4), AES | opción | ✅ | Claves cargadas en la radio |
| Trunking | ? | ✅ | Tier III, roaming entre sitios |
| Hombre caído, trabajador solitario | opción | ❌ | Sin sensor de movimiento |
| Hotspot, red por USB | ❌ | ✅ | Hotspot MMDVM, PPP |

Datos de Kenwood y Hytera: [Kenwood TK-3601DE](https://www.kenwood.es/comm/digital/dpmr/dpmr_portatiles/TK-3601DE/?view=details),
[Kenwood NX-220E dPMR](https://kenwood.it/comm/digitale/dpmr/portatili/NX-220E%20dPMR/?view=details),
[Kenwood NX-3220/3320](https://www.kenwood.com/ca/com/lmr/nx-3220_3320),
[folleto de Kenwood](https://kenwoodcommunications.co.uk/files/file/comms/uk/brochures/nx/NX-3220_3320_portable_E_221220.pdf),
[Hytera PD785](https://hytera-europe.com/products/pd785),
[hoja de datos Hytera PD7](https://radiotronics.co.uk/pdf/hytera/pd7/hytera-pd7-series-data-sheet.pdf).

## Instalar

1. Pon la radio en modo actualización: apagada, mantén **PTT + SK1** al encenderla (LED verde).
2. Abre el **[flasher web de DM32-NK](https://ea1nk.github.io/DM32-NK-CPS/flash/)** en Chrome o Edge y elige
   **Instalar** (o **Actualizar** si la radio ya lo lleva). Ofrece las imágenes de la última
   [versión publicada](../../releases), **Normal · P25** o **EU · TETRA**, y comprueba su tamaño y su SHA-256 antes de
   escribir.
3. Al terminar, apaga y enciende la radio.

Una imagen que compilaste tú, o la de una versión anterior: en el mismo flasher, **Usar mi propia compilación del
firmware**, con el `.bin` y su `.json`.

El flasher hace un respaldo y toma el códec AMBE+2 (la voz de DMR, NXDN, dPMR y YSF DN) **de tu propia radio**. Ese códec es
de DVSI y Baofeng, y **no se distribuye aquí**. Sin él funcionan FM, AM, P25, YSF VW, D-STAR y M17.

**Canales, contactos y ajustes:** se programan con el
**[editor de codeplug de DM32-NK](https://ea1nk.github.io/DM32-NK-CPS/codeplug/)**, que edita también lo propio de
DM32-NK: los canales dPMR y los ajustes de cada modo (POCSAG, estados NXDN, D-STAR, M17, dPMR). Esta línea mantiene
también la compatibilidad con el [editor de codeplug de lyra](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/),
y las pruebas del protocolo forman parte de cada comprobación.

## Compilar

En Linux, macOS o WSL, con el toolchain C-SKY ([cómo prepararlo](docs/build.md)):

```sh
sh tools/fork/check.sh      # compila desde cero y pasa todas las pruebas
sh tools/fork/package.sh    # deja el .bin y su .json en build/release-local/
sh tools/fork/package_eu.sh # la imagen EU (TETRA en lugar de P25), en build/release-local/eu/, sin las tablas de ETSI
```

`python3 tools/build_current.py` compila sin empaquetar; `--help` muestra los módulos que se pueden quitar. Los idiomas
incluidos son inglés y español.

La base es [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry), en el commit fijado en `tools/build_current.py`,
más los parches de `integration/current/`.

## Documentación

- [Guía de uso](docs/guia.md): P25 troncal, WIRES-X, escaneo, Morse, satélites, D-STAR, AES-256, PIN y más · [User guide (en inglés)](docs/user-guide.md)
- [AIS](docs/ais.md) · [Recepción TETRA](docs/tetra-rx.md) · [Por qué no se puede transmitir TETRA](docs/tetra-tx-limites.md) · [Filtro de transmisión dPMR](docs/dpmr-filtro-tx.md) · [Estilos visuales](docs/estilos/README.md) · [La radio como hotspot](docs/radio-as-hotspot.md)
- [Avisos POCSAG desde la radio](docs/pocsag-tx.md) · [Flash y RAM de cada cambio del 29-12-2026](docs/tamanos-2026-12-29.md): los catálogos de idioma y los formatos del enlace de depuración codificados por pares, 31 KB menos; la revisión del código del 30-12-2026
- [Mediciones con un HackRF](docs/mediciones/LEEME.md) · [VDL2: por qué en esta radio no decodifica](docs/vdl2-limites.md)
- [Compilar](docs/build.md) · [Recuperación](docs/recovery.md) · [Licencias y procedencia](docs/licenses.md)

## Créditos y licencia

- **[RadioFoundry](https://github.com/RadioFoundry/RadioFoundry)**: The RadioFoundry Authors (MIT; avisos conservados).
- **[Open25-DM32](https://github.com/tylerwatt12/Open25-DM32)**: tylerwatt12 (KD8ZMM).
- **[DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25)**: **lyra XE1POC**. Esta línea parte de su trabajo:
  modos digitales en el DM-32UV, AM, recepción ampliada, AES-256, editor y flasher, y el decodificador del que parte ACARS.
- **HenriVSL**: bus rápido de la pantalla.
- **9V1BF**, **jeffgus**, **DISKONNECTD-DEV**, **na7q**, **Arielfoever**, **Jim Ancona (N1ADJ)** y el **M17 Project**: D-STAR, M17 y otras
  contribuciones.

El proyecto se distribuye bajo [GPL-3.0-or-later](LICENSE) salvo que un archivo indique otra cosa (el código de
RadioFoundry es MIT;
el trabajo de EA1NK sobre dPMR es [AGPL-3.0-only](LICENSES/AGPL-3.0-only.txt)). Procedencia de cada fuente: [docs/licenses.md](docs/licenses.md).
