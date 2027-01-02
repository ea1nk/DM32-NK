# DM32-NK: funciones

[English](features.md) · **Español** · [← DM32-NK](../../LEEME.md)

## Filosofía

Pocas funciones, pero que funcionen y sean útiles. Cada una:

- **se comprueba con su norma publicada** (ETSI, TIA, ITU, NXDN Forum, JARL, M17), no solo contra otra radio o un
  decodificador, y donde este firmware se aparta de la norma, se dice;
- **se mide en el aire** si transmite, y las medidas se publican con sus límites;
- **se prueba en la radio** antes de llegar aquí. Lo que solo se ha probado con señales generadas, o en el PC, lo dice.

La voz es lo primero: no entra nada que pueda empeorarla para hacer sitio a otra cosa. Lo que falta o queda por probar se
escribe, no se esconde. El desarrollo se hace en un repositorio de trabajo; a este llega lo que ha pasado las pruebas.

## En qué se diferencia

| | Firmware de fábrica | [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry) | [DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25) de lyra, del que parte esta línea | DM32-NK |
|---|---|---|---|---|
| Modos de voz | DMR, FM | DMR, P25 (Fase 1 y 2), NXDN, YSF, FM | DMR, P25, NXDN, YSF, M17, D-STAR, FM | Los de lyra, y además **dPMR** (recepción y transmisión) |
| Cómo se comprueba un cambio | – | Pruebas en el PC y registros de puesta en marcha en cada radio | Las pruebas de RadioFoundry | Las mismas pruebas, y además **la norma publicada** de cada modo y **el transmisor medido en el aire** con un HackRF, con los resultados [publicados](../mediciones/LEEME.md) |
| TETRA | – | – | Un perfil aparte, solo recepción | **Imagen EU**: recepción TETRA en lugar de P25, con todos los demás modos |
| Recepción de datos (además de APRS, AM y FM comercial) | – | – | ACARS | ACARS, **AIS, POCSAG, FLEX, ERMES**; RDS con información de tráfico y AF; también **envío de avisos POCSAG** |
| Mensajes | SMS de DMR | SMS de DMR, APRS | DMR, APRS | También **mensajes de Yaesu (YSF)**, Group Monitor, estados, aviso de llamada y textos NXDN, mensajes TX de D-STAR, texto de M17, **avisos POCSAG**, estados y textos TETRA (imagen EU) |
| D-STAR | – | – | DV | También **las funciones del Icom ID-92**: llamadas oídas, respuesta rápida, DSQL, CSQL, pitido de bolsillo, EMR, BK |
| Idiomas | De fábrica | Inglés y español por defecto; italiano, francés, portugués y chino se pueden compilar | Varios | **Inglés y español**, y **dos estilos** (Classic Refined, Cards), para dejar sitio a lo demás |
| Versiones | Baofeng | Las de su proyecto | Cada commit | **A mano**, cuando un cambio está probado en la radio |

*La columna de RadioFoundry es su compilación por defecto para el DM-32UV ([matriz de funciones](https://github.com/RadioFoundry/RadioFoundry/blob/main/docs/feature-matrix.md), 24-12-2026); la de lyra, ese repositorio en diciembre de 2026.*

## Lo que añade esta línea

| | |
|---|---|
| <img src="../capturas/arranque.png" width="200" alt="La pantalla de arranque de DM32-NK: ondas de radio, DM32-NK, el indicativo y los créditos a RadioFoundry y a donttellmeimcute"> | **Pantalla de arranque propia.** DM32-NK, las dos líneas de texto que configures (aquí el indicativo) y los créditos a RadioFoundry y a lyra (donttellmeimcute), sobre cuyo trabajo se apoya esta línea. La misma pantalla sale en PC Loader, y **Acerca de** dice DM32-NK.<br><br>**Ajustes > Mi radio > DMR ID, nombre, pantalla > Preview splash** la muestra sin reiniciar. Una imagen propia la sigue sustituyendo desde el editor de codeplug. |
| <img src="../capturas/yaesu-mensaje.png" width="200" alt="Lista de mensajes con uno de un equipo Yaesu"> | **Mensajes de texto con equipos Yaesu (YSF).** Se avisan al llegar y se guardan en **Mensajes**, con quién los manda y a quién. Puedes contestar con una respuesta rápida o escribir uno nuevo, a todos o a un indicativo, de hasta 80 caracteres. La radio pone **«Entregado a»** cuando el otro equipo lo confirma, y confirma sola los que te mandan a ti.<br><br>**Group Monitor** lista los equipos Yaesu oídos, con distancia y rumbo, y marca los que quedan fuera de alcance; la radio puede anunciarse en el suyo (viene apagado). **AMS**: contesta en el modo oído, V/D-1, DN o VW.<br><br>**Mensajes > Nuevo mensaje Yaesu** y **Mensajes > Group Monitor**, en un canal YSF · **Ajustes > Modos > YSF**: Modo auto (AMS), Responder mensajes, Baliza GM · Probado con un Yaesu FT1D, en los dos sentidos. |
| <img src="../capturas/wiresx-nodo.png" width="200" alt="Pantalla WIRES-X con un nodo encontrado"> | **Salas WIRES-X.** Busca el nodo, recorre o busca sus salas, conecta y desconecta desde la radio. Es trabajo de lyra y jeffgus; esta línea añade los nodos que contestan con su posición.<br><br>**Menú rápido > 9 WX** · Probado con un hotspot Pi-Star. Las respuestas de los nodos del propio Yaesu, solo simuladas. |
| <img src="../capturas/m17-texto.png" width="200" alt="Una llamada M17 con su texto en pantalla"><br><img src="../capturas/dpmr-emergencia.png" width="200" alt="Una llamada dPMR de emergencia a un grupo"> | **Las llamadas cuentan más.** El texto y la posición que van con una llamada M17, quién llama a quién en dPMR con su código de canal, las emergencias en P25, NXDN y dPMR, y en YSF el repetidor y a qué distancia está quien habla. También en AUTO.<br><br>Probado con señales generadas; la posición de YSF, con un Yaesu FT1D. |
| <img src="../mediciones/dpmr-filtro/final.png" width="200" alt="Espectro de una transmisión dPMR dentro de su canal de 6,25 kHz"> | **Transmisión dPMR, con el filtro de la norma.** La radio transmite dPMR con el pulso de coseno alzado en raíz de ETSI TS 102 490, en lugar del casi rectángulo del chip, que se salía al canal de al lado. Medido en el aire: 3,88 kHz de ancho de banda ocupado, los canales adyacentes por debajo del suelo del receptor (−48 dB), unos 1070 Hz en los símbolos extremos (1050 en la norma) y 50 de 50 tramas decodificadas.<br><br>[Las medidas](../dpmr-filtro-tx.md) · Sin probar aún contra un equipo de otro fabricante. No homologado para dPMR446. |
| <img src="../capturas/tetra.png" width="200" alt="Pantalla de recepción TETRA, esperando llamada en una red"><br><img src="../capturas/tetra-busqueda.png" width="200" alt="La búsqueda TETRA con las celdas encontradas y su nivel"> | **Recepción TETRA, en la imagen EU.** P25 no se usa en Europa, así que esta imagen pone en su lugar el receptor TETRA de lyra: redes TMO y modo directo DMO, llamadas en abierto con voz, grupos y búsqueda de celdas. Los estados y mensajes de texto (SDS) en claro, en red o en directo, llegan a **Mensajes** con el número de quien los envía y el de destino; solo se reciben. En esta radio no se puede transmitir TETRA: [por qué](../tetra-tx-limites.md). La búsqueda mide cada 12,5 kHz en diez bandas de 380 a 470 MHz (esta línea añade 380-385 y 380-390), las de menos de 400 MHz, y los canales guardados en ellas, también con RX past bands apagado; el código del canal de acceso corrige tres errores. Todo lo demás queda como en la imagen normal.<br><br>**VFO > Ajustes rápidos > 4 Modo > TETRA TMO / DMO** · [Cómo se usa](../tetra-rx.md) · La voz necesita las tablas de ETSI, que `tetra_voice.py` añade desde el ZIP de ETSI en tu ordenador ([cómo](voz-tetra.md#voz-tetra-las-tablas-de-etsi)); no se distribuyen. Probado con una celda real. |
| <img src="../capturas/ais.png" width="200" alt="Lista de barcos recibidos por AIS"> | **Barcos por AIS.** Una línea por barco, con nombre o MMSI, distancia y rumbo. Al abrirlo, su posición, velocidad, destino e indicativo. Escucha 161,975 y 162,025 MHz, uno o los dos por turnos.<br><br>**Herramientas > AIS** · [Cómo se usa](../ais.md) · Probado con barcos reales y una ayuda a la navegación (AtoN). |
| <img src="../capturas/smart-nav.png" width="200" alt="La brújula apuntando a una estación APRS a 3,5 km al noroeste"> | **Smart Navigation.** Como en los Yaesu: en una estación APRS, un miembro de Group Monitor o un barco AIS, P1 o P2 pasan a una brújula con una flecha hacia él, su distancia y su rumbo; parado, el norte arriba; en marcha, tu rumbo arriba. **Regreso (Backtrack)** guarda tres puntos (estrella, L1, L2) para guiarte de vuelta a ellos.<br><br>Ficha de la estación, el miembro o el barco: **P1 / P2** · **Herramientas > Posición > OK**: Regreso; OK mantenido guarda el punto · Probado en la radio con una estación APRS generada; falta probarlo en marcha. |
| <img src="../capturas/acars.png" width="200" alt="Lista de mensajes ACARS"> | **Mensajes de aviones por ACARS.** Los ocho últimos, con matrícula, vuelo y tipo, y cada uno entero al abrirlo. Las teclas 1 a 4 sintonizan las frecuencias de uso en Europa.<br><br>**Herramientas > ACARS** · Probado con aviones reales. Con señales flojas se pierden mensajes. |
| <img src="../capturas/pocsag.png" width="200" alt="Lista de mensajes de buscas recibidos"><br><img src="../capturas/pocsag-mensaje.png" width="200" alt="Un mensaje de busca abierto"><br><img src="../capturas/ermes.png" width="200" alt="Mensajes ERMES: uno que sigue en el lote siguiente, uno largo unido, otra red, datos transparentes, dígitos"><br><img src="../capturas/ermes-mensaje.png" width="200" alt="Un mensaje ERMES abierto, con una eñe"><br><img src="../capturas/flex-mensaje.png" width="200" alt="Una página FLEX a 3200 bit/s, cuatro niveles"> | **Mensajes de buscas: POCSAG, FLEX y ERMES.** POCSAG, como los de DAPNET, a 512, 1200 y 2400 bit/s, las tres escuchadas a la vez: no hay velocidad que elegir. Una palabra con hasta tres bits dudosos se repara según lo seguro que era cada bit, y un mensaje que se repite completa los caracteres que perdió la primera copia. FLEX en sus cuatro modos (1600/2, 3200/2, 3200/4 y 6400/4, la velocidad sacada de la trama) y ERMES (3125 bit/s, cuatro niveles) comparten la lista. Los ocho últimos por su texto; cada uno se abre entero, con su número, función y velocidad. Los caracteres perdidos salen como «?». Solo recepción.<br><br>**Herramientas > POCSAG**: teclas 1 POCSAG, 2 FLEX, 3 ERMES, en la frecuencia sintonizada; 1 mantenida sintoniza 439,9875 MHz, la de DAPNET · Probado en la radio con señales de prueba: los cuatro modos de FLEX y los casos de ERMES de arriba, enteros; POCSAG, FLEX y ERMES también decodifican grabaciones reales. No se conoce ninguna red ERMES en el aire. |
| <img src="../capturas/fm-radio3.png" width="200" alt="Radio 3 con nombre, nivel, tipo de programa y texto"> | **FM comercial con RDS completo.** Nombre de la emisora en grande, nivel de señal, tipo de programa y RadioText con acentos y ñ. Los datos dañados ya no borran la pantalla.<br><br>Probado con emisoras reales. |
| <img src="../capturas/fm-af.png" width="200" alt="La radio ha pasado sola a 88.500 MHz"> | **Sigue la emisora (AF).** Si la señal se debilita, la radio pasa sola a otra frecuencia del mismo programa.<br><br>**Ajustes > Hablar y escuchar > Seguir emisora (AF)** · Viene apagado. Probado en banco; falta probarlo en movimiento. |
| <img src="../capturas/fm-trafico.png" width="200" alt="Aviso de tráfico en pantalla"> | **Avisos de tráfico y alarmas.** Cuando hay un aviso de tráfico, la radio lo muestra, y si lo da otra emisora del grupo, cambia a ella y vuelve después (TA, EON y alarma PTY 31).<br><br>**Ajustes > Hablar y escuchar > Avisos RDS** |
| <img src="../capturas/menu.png" width="200" alt="Menú principal en cuadrícula"> | **Clásico refinado y Tarjetas.** Dos estilos sobre paneles: el modo en su color, verde al recibir y rojo al transmitir. Clásico refinado lleva el menú en cuadrícula.<br><br>**Ajustes > Pantalla > Estilo visual** · [Más capturas](../estilos/README.md) |

*Capturas tomadas de un DM-32UV. Las de M17, dPMR, ACARS, POCSAG, FLEX, ERMES, AF, tráfico y Smart Navigation son con señales de prueba y datos inventados; las de TETRA, de una red real, con frecuencias y códigos difuminados.*

También:

- **D-STAR con las funciones del Icom ID-92:** envío de emergencia y break-in, respuesta automática, detección de FM en un canal DV, silenciador digital por indicativo y por código (DSQL, CSQL) y pocket beep, en **Ajustes > Modos > D-STAR**. Probado en la radio con llamadas generadas y un HackRF; [la comparación con el ID-92](comparativas.md#d-star-icom-id-92-y-dm-32uv).
- **DG-ID de YSF como en el FT1D:** con un DG-ID de recepción puesto, una llamada con DG-ID 00 se ve pero no suena. Comprobado en los dos sentidos con un Yaesu FT1D.
- **Reloj:** puesto en hora por el GPS, en la pantalla principal y en Tarjetas, con el desfase UTC en **Ajustes > Pantalla**. No se muestra hasta que está en hora (trabajo de lyra).
- **VDL2 (aviones): fuera de todas las imágenes.** Al lado de un aeropuerto (29-12-2026) no decodificó nada. El decodificador sigue ETSI EN 301 841-2 y el ICAO Doc 9776, pero en la radio todas las tramas fallan el CRC: el DM-32UV lee los datos por su discriminador FM, cuyo demodulador comprime los saltos de 180° de D8PSK hasta que se leen como saltos de ±135° de signo al azar (el 93 % mal, medido con ráfagas controladas), mucho más de lo que puede corregir el código Reed-Solomon de VDL2. Sus 2,1 KB de flash quedan para otras cosas; el decodificador y sus herramientas siguen en el árbol. **[Por qué no se puede arreglar de momento](../vdl2-limites.md).**
- **Posiciones NXDN en los dos sentidos:** la radio manda su posición tras la voz si el canal tiene el GPS activado (trabajo de lyra; ahora con el CRC de mensaje que pide la norma), y lee las posiciones que mandan los Icom: la estación sale en **APRS > Oídas** como NX y su número de unidad, con distancia y brújula, y su ficha dice NXDN. Las demás llamadas de datos se guardan para estudiarlas. Recibido en la radio desde una señal generada con el formato de Icom; aún no desde un Icom real.
- **Llamadas de estado NXDN:** **Ajustes > Modos > NXDN** manda un radio check o tu estado (0-255) a una unidad, y dice si contestó ("En alcance, estado N" o "Sin respuesta" a los 4 s). Un radio check o un estado recibido sale en pantalla, y **Contestar radio check** (apagado de fábrica, porque la radio transmite sola) contesta por su cuenta. Las llamadas de datos salen ya como pide la norma: tramas UDCH y la liberación en FACCH2. Probado en la radio: un radio check y un estado recibidos de una señal generada, contestados solos, y su propio radio check enviado y decodificado en el PC (petición y liberación, CRC bien). Aún no contra un Icom o un Kenwood reales.
- **Aviso de llamada y mensajes de texto NXDN:** **Aviso de llamada** en Ajustes > Modos > NXDN manda a la unidad el estado de paging (0xD0); uno recibido suena y vibra como un aviso de llamada DMR, y un estado de emergencia se avisa. Los mensajes de hasta 80 caracteres salen como llamada de datos; los recibidos llegan a **Mensajes** junto a los de APRS y Yaesu (como NX y la unidad), y se contestan desde ahí o con **Nuevo mensaje NXDN** en un canal NXDN. Probado en la radio: un aviso y un mensaje recibidos de señales generadas, y su propio aviso y mensaje enviados y decodificados en el PC. La norma deja el formato del texto a cada fabricante: falta ver cómo los muestra un Icom o un Kenwood.
- **Todas las formas de escribir, en Mensajes:** además de APRS, Yaesu y NXDN, **Nuevo mensaje DMR** en un canal DMR (un contacto y luego Mensaje) y **Mensaje TX D-STAR** en un canal D-STAR (el texto que lleva cada transmisión). El **texto TX de M17** (Ajustes > Modos > M17) va con cada llamada M17, en los metadatos del stream, hasta 52 caracteres. Probado en la radio: las filas abren donde deben, y una llamada M17 grabada con la HackRF lleva el texto en su LSF.
- **Avisos POCSAG desde la radio:** en un canal FM, **Mensajes > Nuevo aviso POCSAG** manda un aviso (ITU-R M.584-2) al RIC que elijas, a 512, 1200 o 2400 bit/s; **Ajustes > Modos > POCSAG** guarda tu RIC, el de destino, la velocidad y la función. Los avisos a tu RIC llegan además a **Mensajes** y se contestan desde ahí; el PTT mientras sale un aviso se rechaza con un pitido. Medido en el aire (29-12-2026): ±4,5 kHz, las tres velocidades decodificadas en el PC, un aviso enviado a la radio recibido y contestado: [las medidas](../pocsag-tx.md). Falta leerlo con un busca real.
- **Filas FM en Ajustes > Modos > FM:** **CTCSS RX**, **CTCSS TX**, **DCS RX** y **DCS TX** (se teclean como en el editor de canales: 885 = 88,5 Hz, 023 = D023N), **Ancho de banda** (12,5/25 kHz) y **Modo directo**, del canal o VFO en uso, como los Ajustes rápidos; otro canal vuelve a tomar los suyos. Las filas están en la radio; cambiar cada valor, probado en el PC.
- **ID PTT MDC-1200 comprobado en el aire:** la ráfaga al empezar a transmitir, capturada con el HackRF y decodificada con un decodificador independiente y con el del firmware: sincronismo, ID de unidad, CRC y paridad correctos, 1200/1800 Hz, 173 ms. Desviación de pico 786 Hz en 12,5 kHz: baja, falta probarla con otra radio MDC.
- **220-230 MHz solo en recepción:** el VFO FM ya no transmite ahí (fuera de lo que da la radio de fábrica; DAB en Europa).
- **Transmisión DMR más limpia en el DM-32UV:** los flancos de las ráfagas, con la polarización del modulador y el ajuste del módem que midió RadioFoundry.
- **Group Monitor en YSF:** los equipos Yaesu oídos, con distancia y rumbo, en **Mensajes > Group Monitor**; la radio puede anunciarse en el suyo cada 15-19 s (viene apagado). Probado con un Yaesu FT1D.
- **AMS en YSF:** la radio contesta en el modo oído, V/D-1, DN o VW; un modo elegido en Rápido manda. **Ajustes > Modos > YSF > Modo auto (AMS)**.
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
- **P25 convencional, más cerca de un equipo profesional** *(en el código desde el 2-1-2027, todavía en ninguna versión
  publicada; las imágenes con P25)*:
  - **El nombre y la posición de quien llama** (el Soft ID de Motorola y la posición GPS de la llamada) salen en pantalla.
    Los tuyos se envían con el **Alias** del canal y con **Ajustes > Modos > P25 > Enviar mi posición** (viene apagado).
    La recepción de los dos es trabajo de jeffgus.
  - **Aviso de llamada y radio check**, desde **Ajustes > Modos > P25**, a la unidad puesta en **Unidad a comprobar**.
    **Contestar radio check** viene apagado, porque entonces la radio transmite sola. Una orden de bloquear la radio se
    muestra y nunca se obedece.
  - **Emergencia:** mantén la tecla que hayas asignado a Emergencia (de fábrica no hay ninguna). La alarma sale hasta diez
    veces hasta que la confirman, y tus llamadas llevan la marca de emergencia hasta que vuelves a mantener la tecla. En
    AUTO, en una búsqueda de señales o en TETRA la radio no puede transmitir: dice «EMERGENCIA no enviada: solo RX».
  - **Mensajes de texto** de hasta 80 caracteres, en **Mensajes > Nuevo mensaje P25**; los recibidos se contestan desde ahí.
    Cada uno sale dos veces y nadie lo confirma: «Enviado» quiere decir que salió, no que llegó.
    **Los textos nunca van cifrados**, tampoco en un canal con AES, DES o ADP.

  Probado en la radio con un HackRF y un decodificador en el PC, en los dos sentidos. Aún no contra un equipo de otro
  fabricante. No funciona en canales troncales.
- **Los mensajes P25 largos ya no se pierden al encender la radio:** el receptor sigue ahora su propia deriva de
  frecuencia entre sincronismos. En las pruebas en el PC comete además menos errores con ruido y ecos. *(Todavía en
  ninguna versión publicada.)*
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
