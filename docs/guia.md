# Guía de uso

Instrucciones de las funciones del firmware. Las novedades de esta línea, la instalación y la compilación están en el
[LEEME](../LEEME.md).

- [Motorola Capacity Plus · experimental](#motorola-capacity-plus--experimental)
- [Fijar un grupo en P25T](#fijar-un-grupo-en-p25t)
- [Recepción P25 en redes simulcast](#recepción-p25-en-redes-simulcast)
- [Continuidad de audio FM](#continuidad-de-audio-fm)
- [Talk Around y acceso directo al VFO](#talk-around-y-acceso-directo-al-vfo)
- [Editor de codeplug DM-32UV y DM-36](#editor-de-codeplug-dm-32uv-y-dm-36)
- [Programación con CHIRP](#programación-con-chirp)
- [Seguimiento de satélites](#seguimiento-de-satélites)
- [Gráfica RSSI](#gráfica-rssi)
- [Frequency Scan y Morse incluidos](#frequency-scan-y-morse-incluidos)
- [Hotspots, repetidores y otras radios](#hotspots-repetidores-y-otras-radios)
- [D-STAR DV experimental](#d-star-dv-experimental)
- [PIN opcionales en la DM-32UV](#pin-opcionales-en-la-dm-32uv)
- [AUTO digital reception](#auto-digital-reception)

## Motorola Capacity Plus · experimental

El editor reutiliza la ficha de **DMR Tier III** para guardar un sistema **Capacity Plus** de un solo sitio. Cada sistema conserva su propia configuración. Esta opción sigue llamadas de grupo y permite probar el PTT en redes propias o autorizadas. La interoperabilidad por radio sigue pendiente de una prueba con repetidor real.

1. Crea un sistema nuevo y activa **Motorola Capacity Plus** en la sección de radio. Desactiva la marcación ETSI de grupos. No uses itinerancia ni registro de Tier III.
2. Añade una fila por repetidor con su LCN físico (1–8), frecuencia de recepción y código de color. Marca al menos una fila como control. El radio busca el canal de reposo en las frecuencias programadas y sigue sus cambios.
3. Asocia el canal al sistema, selecciona un contacto de grupo (1–255) y configura la lista de grupos de recepción. Prueba primero en solo recepción.
4. Para probar transmisión, programa el ID asignado por el administrador (1–65535) y la frecuencia TX de cada repetidor. Habilita TX en el sistema y el canal, además de **Permitir PTT de grupo en Capacity Plus**. Espera un anuncio reciente del canal de reposo libre. Si ya hay una llamada, suelta el PTT y espera otro anuncio.

Se han probado tramas sintéticas, audio simulado, selección del slot y bloqueo de PTT. Quedan fuera de esta versión Linked Capacity Plus, acceso restringido RAS, llamadas privadas, datos, emergencia y entrada por PTT a una llamada en curso. Conserva una copia del codeplug y usa un firmware y un editor compatibles.

## Fijar un grupo en P25T

En la pantalla principal, mantén pulsado **9** mientras escuchas una llamada de grupo P25T.
Verás **HOLD TG** y el número del grupo. El escaneo de zona se pausa y la radio sigue las respuestas
del grupo aunque el sistema le asigne otra frecuencia de voz. Funciona también sin escaneo de zona.

Mantén pulsado **9** de nuevo, incluso entre llamadas, para soltar el grupo y reanudar el escaneo si
estaba activo. Cambiar de canal también borra la selección. Es un ajuste temporal de recepción.
El destino del PTT, la afiliación y el codeplug se mantienen. **Sin TG activo** indica que necesitas
esperar a una llamada de grupo para fijarla.

## Recepción P25 en redes simulcast

La compensación experimental de ecos viene activada en el receptor P25 Fase 1, tanto en canales convencionales como en el canal de control y la voz FDMA de sistemas troncales. No requiere editar el codeplug. El módem estima el efecto de los símbolos vecinos durante la sincronización y solo aplica la corrección si reduce el error. Al perder la sincronización o cambiar de frecuencia descarta esos coeficientes.

Se probó con audio de discriminador a 8 kHz y ecos simulados. La entrada del módem carece de muestras I/Q, así que esta mejora tiene límites frente a distorsión LSM intensa. Falta validarla en redes reales. La transmisión no cambia.

En la imagen experimental `-p25p2`, el receptor de voz TDMA también puede sincronizarse desde cualquiera de las dos cabeceras de una pareja fuerte. Sigue verificando la ranura, el grupo y el estado de cifrado antes de abrir el audio.

## Continuidad de audio FM

El DM-32UV confirma la pérdida de señal durante dos lecturas antes de cerrar el audio FM, incluso en el cierre
rápido. Esto evita que un pico aislado de ruido interrumpa la voz. La doble escucha también conserva una respuesta
FM que empieza justo antes de comprobar el otro canal. Las regresiones se reproducen y verifican en software;
la confirmación en el radio sigue pendiente. [Detalles y prueba de recepción](fm-rx-continuity.md).

## Talk Around y acceso directo al VFO

En **Ajustes → Teclas**, puedes asignar **Modo directo (Talk Around)** a la pulsación corta
o larga de una tecla programable. En un canal convencional FM o DMR con desplazamiento,
transmite en la frecuencia de recepción. Pulsa la tecla otra vez para recuperar el desplazamiento.

Mantén pulsado **Back** para ir al VFO que ya tienes configurado en el radio.
La pulsación corta sigue retrocediendo en los menús.

### Radio FM y frecuencias dPMR446

En **Ajustes → Teclas**, elige **FM comercial** (Broadcast FM) para una pulsación corta o larga. Desde la
pantalla principal, usa la tecla para escuchar, gira la perilla para sintonizar y vuelve a usar la tecla para
regresar al canal o VFO anterior. Empieza en 88.1 MHz y recuerda la estación hasta apagar el radio.

En **RX** escribe **446003125**, pulsa **OK**, selecciona **dPMR** y mantén pulsado **OK** para guardar.
Las memorias dPMR y AUTO y el editor de esta versión conservan los seis decimales. En el VFO usa **AUTO**
para recibir dPMR. Para transmitir (experimental), pon en el canal tu ID, el destino y el código y quita «RX only»;
esta radio no está homologada para dPMR446. El controlador del FD6818 usa pasos de 10 Hz. Sin corrección de referencia, programa 446.003130 MHz para ese centro nominal.

**English.** Assign **Broadcast FM** in **Settings → Keys** to a press or hold. Use the same shortcut to return.
Type **446003125** in the RX field for dPMR446 channel 1, select **dPMR** and hold **OK** to save.
Use **AUTO** in the VFO. To transmit (experimental), set the channel's own ID, destination and code and clear RX only;
this radio is not approved for dPMR446.

## Editor de codeplug DM-32UV y DM-36

En el DM-36, abre el BIN del codeplug o su respaldo ZIP de firmware abierto. Comprueba el tipo de canal y el NAC antes de escribir. Para verificar el resultado, vuelve a leer el radio y revisa el canal de control si usas P25 troncal.

Descarga [dm32-codeplug-editor.zip](https://github.com/donttellmeimcute/DM32-nxdn-p25/releases/latest/download/dm32-codeplug-editor.zip) de la misma versión que el firmware. Descomprime el ZIP, abre una terminal en esa carpeta y ejecuta `py -m http.server 8000 --bind 127.0.0.1` en Windows o `python3 -m http.server 8000 --bind 127.0.0.1` en Linux o macOS. Abre <http://localhost:8000/codeplug/> en Chrome o Edge. Enciende el radio normalmente, conecta el cable de programación de dos pines, cierra cualquier flasher o programa que use el puerto y selecciona el puerto serie del cable.

**English.** Extract the editor ZIP from the matching release. Run the command above from the extracted folder, then open <http://localhost:8000/en/codeplug/> in Chrome or Edge. Start the radio normally, connect its two-pin programming cable, close the flasher and select the cable's serial port in the editor.

- **P25 troncal.** Cada lista RX admite hasta 64 talkgroups. Los primeros 32 también se guardan en el formato compartido con otros modos.
- **P25 en hotspot.** Si el SDR mide la portadora P25 500 Hz arriba de la frecuencia programada, selecciona `P25 TX offset` y prueba −500 Hz. El ajuste inicial es 0 Hz y solo afecta al transmisor P25.
- **DMR.** El ajuste de canal `CRC rejects` tiene tres estados. `Unchecked` admite cabeceras de llamada de voz y entradas tardías con un CRC incorrecto.
- **Protección de claves.** El PIN de lectura del CPS omite las claves de tráfico y los índices Basic. Para revisar o editar tus claves, concede acceso en `Settings → My radio → Unlock or relock programming` y vuelve a leer el radio. Al devolver un respaldo protegido al mismo equipo, el firmware conserva las claves instaladas.
- **NRFB 01.050.** La base detecta la variante RF-B y el flasher reconoce su códec. Esta versión incorpora además las correcciones de RadioFoundry para AM en RF-B y para la ruta de audio APRS.

**Nivel de recepción digital.** Abre **Settings → Sound → Digital RX level → Auto level**
para compensar voces fuertes y débiles en DMR, P25, NXDN, YSF, M17 y D-STAR. El ajuste inicial es **Off (0 dB)**.

### Tono de transmisión D-STAR y tema negro/naranja

En **Settings → Talk & listen → D-STAR TX tone**, **Treble (Agudos)** reduce los graves profundos y
realza la voz. Es el nuevo ajuste inicial. Si antes tenías **Normal**, selecciona **Normal** de nuevo
para desactivar la ecualización. **Low cut** y **Bright** conservan su ajuste. El cambio se guarda y
se aplica en la siguiente pulsación de PTT.

Adaptación del [audio D-STAR de Jeff Gustafson (jeffgus)](https://github.com/jeffgus/DM32-nxdn-p25/releases/tag/v2026.12.13-b50da3a8).
El preamplificador digital de D-STAR usa +30 dB con limitador de picos. **Mic gain** sigue ajustando el nivel.
El codificador realza los armónicos de la voz cuando distingue el habla del ruido de fondo.
La calidad de este cambio queda pendiente de escucha en un receptor físico.

En **Settings → Display → Theme → Night Shift Green** (en español, **Noche (verde)**),
el texto y los indicadores aparecen en verde sobre negro. Al cambiar de tema se recuperan
los colores personalizados.

En **Settings → Display → Theme → Black/orange**, la pantalla usa fondo negro y texto y números
naranja, incluidos los menús. El tema funciona con los estilos de pantalla existentes y conserva
los colores personalizados para cuando selecciones otro tema.

**English.** **Settings → Talk & listen → D-STAR TX tone** defaults to **Treble**. Select **Normal**
again after updating to bypass the tone filter. **Low cut** and **Bright** keep their previous responses.
All four settings use the new D-STAR preamp and block peak limiter. Select **Settings → Display → Theme → Black/orange** for orange
text and numbers on a black background across Home and the menus.

### VFO con P1 y P2

En la pantalla de inicio, **P1** y **P2** (pulsadas o mantenidas) recorren las zonas y, después de la última, llegan
al **VFO**. **P2** desde la última zona o **P1** desde la primera lo abren, y la siguiente pulsación vuelve a la
primera o a la última zona. En el VFO, teclea la frecuencia como siempre: si está entre 88 y 108 MHz suena por el
receptor de FM comercial. En **Settings > Keys**, P1 y P2 con el valor por defecto aparecen como **Zona ant./VFO** y
**Zona sig./VFO**. Las teclas asignadas a **Next zone** o **Prev zone** siguen recorriendo solo las zonas. Probado en
un DM-32UV real.

Después del VFO, P1 y P2 siguen por dos paradas más, solo cuando se usan: las **páginas GPS** si el GPS está
activado y las **estaciones APRS oídas** si las balizas automáticas están activas o ya se ha oído alguna estación.
Desde esas pantallas, P1 y P2 siguen el recorrido y vuelven a las zonas.

**English.** On Home, **P1** and **P2** (pressed or held) step through the zones and, past the last one, to the
**VFO**. Type a frequency there as usual; one in the broadcast band plays on the broadcast FM receiver. Past the VFO
they also stop at the GPS pages (with GPS on) and at the APRS stations heard (with automatic beacons on or a station
heard), then go back to the zones.

### Copiar ajustes entre dos DM-32UV

Con ambos radios encendidos en modo normal, usa su cable de programación y cierra el CPS antes de abrir el puerto. El perfil incluye VOX, escaneo, tonos de teclado, temporizadores, bloqueo de transmisión y ahorro de batería. Cada equipo conserva su identidad y su calibración. Para copiar canales, contactos y zonas, usa el editor de codeplug.

Desde la copia del repositorio, instala pyserial y ejecuta lo siguiente. Cambia los puertos por los de tus equipos. Descarga [rfoundry_debug.py](https://raw.githubusercontent.com/RadioFoundry/RadioFoundry/e89121e9/tools/rfoundry_debug.py) y guárdalo junto a `tools/clone_settings.py`. También puedes usar `--client-dir RUTA` si ya lo tienes en otra carpeta.

```sh
python -m pip install pyserial
python tools/clone_settings.py export ajustes.json --port COM4
python tools/clone_settings.py import ajustes.json --port COM5
```

La importación relee los ajustes al terminar. Si se interrumpe el cable, repite la importación para completar los valores pendientes.

### Registrar una falla de recepción en el DM-32UV

Usa el mismo cable y cliente `rfoundry_debug.py` de la sección anterior. Selecciona el canal afectado en el radio, inicia la captura y reproduce el fallo como de costumbre. Para DMR simplex o por repetidor, ejecuta lo siguiente.

```sh
python tools/capture_rx.py dmr recepcion.jsonl --port COM4
```

Para C4FM o FM, cambia `dmr` por `ysf` o `fm`. El archivo conserva la revisión RF cuando el firmware la informa, las frecuencias y los contadores antes, durante y después del fallo. Una captura DMR permite distinguir señal sin llamadas decodificadas de llamadas descartadas por CC o TS. La captura YSF incluye las interrupciones en la entrega de símbolos de transmisión. Puedes adjuntar el archivo a la issue y anotar el instante del fallo.

### Codeplugs grandes en el DM-32UV

El editor web puede repartir los ajustes RFKV entre dos sectores de 4 KiB. El segundo almacena únicamente etiquetas de modo por canal. Los sistemas y las claves permanecen en el sector principal. La capacidad útil combinada llega a 8,160 bytes, según el tamaño de los registros.

Antes de programar, guarda un respaldo completo. Usa el firmware y el editor con soporte de continuación y acceso completo por cable. Los archivos grandes se pueden guardar y abrir sin conexión. Un firmware que no indique compatibilidad no podrá recibirlos desde el editor. Para cambiar las etiquetas de canal de un archivo ampliado, usa el editor. Una vez ampliado, reduce el archivo a un sector antes de volver a una versión anterior.

El primer sector adicional está en `0xF000`. Para cambiar sus registros, el editor alterna con `0xD000` y se detiene si el espacio contiene datos ajenos. Comprueba el bloque nuevo antes de cambiar el enlace del sector principal `0xE000`. La recuperación ante desconexiones protege los ajustes RFKV. El resto del codeplug se programa por bloques independientes.

## Programación con CHIRP

La comunidad comparte un controlador beta para [PocketCHIRP](https://pocketchirp.com)
y [CHIRP de escritorio](https://chirpmyradio.com).

- **Driver más reciente (6 de diciembre de 2026):** [`pc_dm32uv_multimode.py`](https://github.com/user-attachments/files/35927113/pc_dm32uv_multimode.py), publicado por @mjwgeek en el [issue #152](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/269). Corrige la lectura de los bytes del codeplug con el API actual de CHIRP de escritorio. La actualización de PocketCHIRP está pendiente de publicación por su autor.
- **Versión anterior:** [driver con la corrección de nombres](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/116#issuecomment-7207860534), preparado con el firmware `8ec4a85d`.

En CHIRP de escritorio, habilita el modo de desarrollador (Help → Developer Mode) y carga el archivo Python con File → Load Module. Busca el modelo **PC-DM-32UV Multimode**. Se verificó la lectura de bytes del driver con CHIRP de escritorio 6d04bd6. La prueba no incluyó lectura ni escritura en una radio física. Conserva una copia del codeplug y prueba primero la lectura, antes de escribir en la radio.

## Seguimiento de satélites

En el DM-32UV, instala **Full** con `SATELLITE_TLE` o **P25 + NXDN + YSF + Satellite**.
La segunda variante omite M17 y D-STAR. Las imágenes Full anteriores y P25 Phase 2 no incluyen
el servicio TLE. Si aparece `command 0x26: status 4`, comprueba la versión en el
[flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/flash/).

Enciende el radio normalmente, cierra el CPS y usa el
[actualizador TLE](https://donttellmeimcute.github.io/dm32-web-cps-flasher/satellite/).
El envío reemplaza todos los satélites y perfiles instalados. Al terminar, abre
**Herramientas → Satélite**. El cálculo usa la posición y la hora UTC del GPS o una posición fija y una
referencia de hora válida.

## Gráfica RSSI

Abre **Menú → Herramientas → Gráfica RSSI** para ver la intensidad en dBm de la frecuencia sintonizada,
incluso con el squelch cerrado. **Arriba/Abajo** cambia la ventana entre 2, 5, 10, 20 y 30 segundos.
**OK** alterna entre escala fija (−150 a −30 dBm) y automática. La escala fija conserva la referencia
al girar una antena direccional. Los huecos indican que faltó una lectura del receptor.

## Frequency Scan y Morse incluidos

El escaneo VFO recorre todas las bandas RX activas. Con **RX past bands**
en **On** y sin límites guardados, la tabla del DM-32UV cubre **16–1120 MHz**.
El ajuste viene activado por defecto; se conserva una elección explícita de
**Off** al actualizar. Mantén **OK** sobre **Scan low** o **Scan high** para
borrar un límite anterior. El barrido conserva el modo seleccionado al salir
de AM o FM comercial. La sensibilidad y el enganche por encima de 740 MHz
siguen pendientes de medición física; el rango ampliado es experimental.

**Frequency Scan / Escaneo cercano** ofrece **Band → All RX bands**, usa el RSSI para decidir
cuándo probar los decodificadores y mantiene la radio en solo recepción.
Puedes detenerte en un resultado, escucharlo y guardar la frecuencia
como canal RX Only. Desde el VFO, abre el menú rápido y pulsa **#** para
abrir **Señales → Escaneo cercano**. Selecciona **Digital** para buscar DMR,
NXDN, YSF y los demás modos digitales habilitados en la compilación.

La herramienta Morse decodifica tonos sobre una portadora FM continua con
**RX source → FM audio** (**Entrada RX → Audio FM**), la fuente predeterminada.
Acepta tonos de **400 a 1000 Hz**; ajusta **Speed** (**Velocidad**) al transmisor,
entre **5 y 40 WPM**. La velocidad no se detecta automáticamente. Elige
**RF envelope** (**Envolvente RF**) para una portadora que se encienda y apague
con los puntos y rayas. También permite practicar en el altavoz con texto,
CQ, el indicativo y 73, además del envío explícito de tonos Morse por FM.
**Full, Multimode y DMR + FM incluyen ambas
herramientas**, accesibles desde **Herramientas** y **Rápido → Señales**.
También aparecen al buscarlas por nombre en la pantalla de inicio.
Los perfiles de combinación de modos digitales incluyen ambas; Custom Modes
conserva los controles para omitir cada una. Las pruebas en placa siguen pendientes.

Frequency Scan busca por pasos y por intensidad RSSI, mantiene una señal
para escucharla y permite guardarla. La frecuencia mostrada es la sintonía
del receptor: no es un contador instantáneo de banda ancha ni un medidor de
distancia. Una banda estrecha reduce el tiempo para volver a cada frecuencia.
La fuente de audio y la de envolvente se seleccionan de forma explícita.
La corrección no se ha probado en un DM-32UV físico. Consulta el
[procedimiento para recibir Morse](cw-envelope.md) y la
[configuración, validación y límites de RF](monitor-scan-cw.md).

Menús generados por el simulador del firmware:

![Frequency Scan](ui/frequency-scan.png) ![Morse](ui/morse.png)

## Hotspots, repetidores y otras radios

El NAC/RAN de **TX** debe coincidir con el del otro equipo; Pi-Star usa NAC 293 y RAN 1. NXDN 4800 es el «VN» de Icom
(6,25 kHz). Si el hotspot necesita un offset de cientos de Hz, corrige la radio en **Ajustes › Avanzado › Ajuste frec**.

La radio también funciona como hotspot M17 para un MMDVMHost con M17 y M17Gateway: el host codifica las tramas y la
radio solo las transmite y devuelve lo que recibe. Un DM-32UV con el interruptor de encendido defectuoso o sin
altavoz sirve como hotspot dedicado DMR o M17: ver [docs/radio-as-hotspot.md](radio-as-hotspot.md) (puente
entre los pads **BAT** y **SW** de la placa principal).

Para cambiar el grupo sin editar el codeplug, abre **Menú rápido › TG** en el canal P25 o NXDN e introduce el ID con el teclado o las flechas; en YSF, **Menú rápido › Dest** edita el callsign de destino. **Menú rápido › Code** cambia NAC, RAN o DG-ID según el modo. Estos valores son temporales; usa **Guardar canal** si quieres conservarlos.

### Pantalla de actualización

Al entrar en **PC Loader** desde el firmware, la foto del gato aparece en todos
los temas junto con el estado de conexión y la indicación para salir. La pantalla
la dibuja la versión instalada, así que el cambio se verá al volver a entrar en
PC Loader después de instalar esta versión. El cargador de fábrica queda intacto.

### FM fuera de banda nominal en la imagen experimental

Para transmitir en **todos los modos disponibles** en 200–350 MHz, usa
`python3 tools/build_current.py --extended-tx`. La imagen **-xtx** permite FM, DMR, P25, NXDN,
YSF, M17 y D-STAR en el VFO y en memorias con TX autorizado. Conserva los límites de
excitación del amplificador durante las ráfagas digitales. Los canales de solo recepción,
AM y AUTO siguen sin transmitir. Esta opción es experimental y requiere validación de RF en banco.

La opción `python3 tools/build_current.py --extended-fm` genera una imagen separada con el sufijo
`-xfm`. Habilita 200–350 MHz para recepción y PTT manual en FM estrecha (12,5 kHz), incluso con
**RX past bands** desactivado. Elige FM en el VFO o una memoria autorizada para TX. Se conservan los bloqueos
de los canales de solo recepción, de los modos digitales y del hotspot en ese intervalo. La compilación
normal conserva sus límites anteriores.

El equipo requiere datos de calibración válidos y limita la excitación del amplificador. La potencia indicada
en pantalla no es una medida de salida en este intervalo. La sensibilidad, la potencia y las emisiones
espurias están pendientes de medición. Verifica el equipo en banco con carga de 50 Ω y analizador antes
de usar una antena. Transmite únicamente en las frecuencias y condiciones autorizadas.

### WIRES-X desde el DM-32UV

En un canal o VFO YSF, abre **Menú rápido › 9 WX**. **Buscar nodo** consulta qué nodo responde y muestra la sala
enlazada. Para cambiarla, selecciona **Conectar por ID**, teclea los cinco dígitos y pulsa **OK**. **Desconectar**
solicita cerrar el enlace. Espera el estado que confirma el nodo antes de hablar con PTT.

**Guardar una sala por canal.** En una memoria YSF, usa **Conectar por ID** y, cuando responda el nodo,
vuelve a la pantalla principal y mantén pulsado **OK**. Se guardarán la sala y los demás cambios temporales
del canal. También puedes escribir los cinco dígitos en **Sala WIRES-X** en el editor del canal o en el CPS,
sin transmitir. Para quitar la sala, deja ese campo vacío y guarda. En CSV usa la columna `YSF Room ID`
y conserva los ceros iniciales, por ejemplo `00014`.

**Conectar desde memoria.** Selecciona el canal y mantén pulsado **9** en la pantalla principal. Espera
la confirmación del nodo. Cambiar de canal o escanear no transmite. **Conectar por ID** también muestra
la sala guardada y permite escribir otra. **Desconectar** conserva la memoria. Si habías puesto el número
en **Destino**, pásalo a **Sala WIRES-X**. **Destino** es el indicativo de voz y **DG-ID** controla el grupo de radio.

Si el radio indica **RX** y después aparece **Sin respuesta**, revisa la fila **RX**.
**Data FR 1/4** indica que llegó en orden el primer fragmento de los cuatro esperados.
Con **4/4**, aún se exige que la respuesta corresponda a la consulta y pase la suma de verificación.
**DG-ID** indica que el filtro rechazó tráfico. **DN**, **VW** o **V/D-1** indican un modo de voz.
El receptor vuelve a decodificar los bloques dañados usando el nivel de cada símbolo y conserva
las comprobaciones de CRC. Esta segunda pasada se realiza en recepción, sin volver a transmitir.

El equipo envía la orden de conectar o desconectar una vez. Acepta el acuse del nodo o un informe
de estado que confirme la sala solicitada o la desconexión. Si a los seis segundos de terminar la transmisión
falta la confirmación y el equipo sigue libre en la misma frecuencia, envía una sola consulta **Buscar nodo**.
**Sin confirmar** significa que el nodo pudo aplicar la orden, pero el equipo no recibió una confirmación válida.
**Sin respuesta** queda reservado para una consulta manual sin respuesta válida.

Si aparece **Desconectado** junto con el
nombre del nodo, la consulta tuvo éxito y el nodo está libre. Si aparece **Sin respuesta**, verifica el indicativo
YSF, las frecuencias y la desviación del nodo. El DG-ID de recepción 00 acepta respuestas de cualquier DG-ID.

Para un hotspot WPSD o Pi-Star con YSFGateway, usa las frecuencias del hotspot, el indicativo YSF del radio y
el modo **YSF DN**, destino **ALL** y **DG-ID 00** para la primera prueba. En un canal guardado, ajusta **Desviación baja** según MMDVMHost. Usa **Off** si el hotspot tiene <code>LowDeviation=0</code> y **On** si tiene <code>LowDeviation=1</code>. El VFO usa desviación normal. Para enlazar un repetidor de la red Yaesu, el nodo local tiene que ofrecer WIRES-X por radio.
Consulta el ID de cinco dígitos en la lista del gateway o de la red que estés usando. Esta implementación cubre
detección, conexión directa y desconexión. La interoperabilidad por RF queda pendiente de prueba con radio físico.

### DMR AES-256 con el firmware de fábrica

1. En el CPS de Baofeng, abre **Digital Encrypt Systems** y consulta la clave **AES256** de 32 bytes y su número en la columna **Encryption ID**. Usa el valor completo de 64 caracteres hexadecimales del editor de la clave. La cuadrícula puede ocultar los primeros ocho.
2. En el CPS web, abre **Radio → Claves AES-256**, registra el mismo valor para **DMR** con ese **ID de clave** y selecciónalo en cada canal que lo use. Por ejemplo, una clave en la fila **No. 1** con **Encryption ID 4** debe quedar como **ID 4**.
3. Guarda el codeplug y comprueba una llamada en cada sentido con el mismo grupo, CC y ranura. Para este procedimiento ambos radios deben usar AES-256. Para AES-128, selecciona el tipo **DMR AES-128** y una clave de 32 dígitos hexadecimales en ambos radios ([#47](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/47)). **ARC4** usa una clave DMR Motorola de 5 bytes ([#28](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/28)).

El importador de respaldos de fábrica requiere volver a cargar y asignar las claves manualmente. La ubicación de **Encryption ID** en el archivo `.data` sigue por confirmar. [Reporte de interoperabilidad y formato del respaldo](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/42)

En DMR, AES protege la voz. Los SMS/TMS y los datos LRRP se transmiten en claro. Los identificadores de origen y destino, incluido el grupo de conversación, y la posición enviada como GPS Info siguen visibles en la señalización. [Seguimiento del cifrado de datos](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/70).

## D-STAR DV experimental

El DM‑32UV RF‑A usa el nuevo perfil de transmisión GMSK de ±2100 cuentas del archivo de prueba.
El perfil RF‑B conserva su nivel de ±1900 cuentas. Las dos revisiones se detectan al arrancar.

Selecciona **D-STAR** en **Canales → Editar canal → Modo** y mantén **OK** para guardar.
En el VFO se puede elegir en **Menú rápido → Modo**. En el [CPS web](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/),
abre un canal, elige **D-STAR** en **Modo** y escribe el codeplug. Para NXDN, la opción **Velocidad** del editor permite
elegir 4800 o 9600 bit/s.

Configura tu indicativo en **Ajustes → Mi radio → Nombre de radio**. Para un hotspot externo,
configura `RPT1` y `RPT2` en el canal D-STAR del CPS. Si es simplex, pon la misma frecuencia en RX y TX.
Consulta [cómo configurar D-STAR y probar el eco](dstar-experimental.md#external-hotspot).

## PIN opcionales en la DM-32UV

En **Ajustes → Mi radio** puedes activar cada protección por separado. Ambas vienen desactivadas.

- **PIN de encendido.** Elige cuatro dígitos. La radio los pide antes de iniciar su funcionamiento normal. Si ya usabas un PIN de seis dígitos, sigue funcionando después de actualizar. Al cambiarlo, el nuevo será de cuatro dígitos.
- **PIN de lectura CPS.** Elige seis dígitos. Cuando pulses **Leer de la radio** en el editor web compatible, introdúcelos en la computadora. Para cambiar o quitar este PIN se pide el actual en la radio. Para escribir o usar un CPS antiguo con la protección activa, desbloquea la programación desde la radio.

## AUTO digital reception

Select **AUTO** in the VFO mode tile or the memory channel editor, then tune to a digital voice or control frequency. AUTO probes the decoders included in the installed build. In **Tools → Frequency Scan**, the held signal shows the detected mode, signaling identifiers and the control or voice frequency when available. **Save RX Only** stores the frequency as an AUTO memory. Add that memory through the zone editor.

AUTO uses the radio's receive-only interlock. The DMR Tier III follower can use a matching programmed control channel and its logical channel table. It can also follow an absolute frequency grant. P25 Phase 1 uses its identifier tables. NXDN Type-C uses site broadcasts where frequency assignments are available. An unresolved grant stays on the control frequency. A saved AUTO memory reacquires the system when selected. PTT and subscriber access are disabled while AUTO owns the receiver.

The host simulator exercises invalid control CRCs, an unlisted talkgroup, a missing mapping, an absolute grant on another frequency, PTT during a call, loss of signal, and return to the original VFO. Phase 2 TDMA voice is unavailable in this decoder. Field checks are still needed for acquisition time, weak signals, audio and grant following on each board and modem revision. A single receiver probes modes sequentially and may miss short transmissions.

### Entering a missing grant channel

Open **Tools → Frequency Scan** while AUTO is receiving a control channel, then select **Missing channel**. In **Map channel**, press OK, enter the voice frequency in MHz and press OK again. The radio stores up to eight receive mappings per control frequency, keyed by protocol and by the complete grant channel number. Selecting the same control frequency in the VFO or a saved AUTO memory uses the same entries. Existing programmed plans and broadcast identifiers still work. P25 overrides are for Phase 1 FDMA. An advertised TDMA grant remains unsupported.

### Recepción, identificación y avisos

- **DMR**. En **Settings → Talk & listen → DMR alias format** elige ASCII de 7 bits, ISO de 8 bits (predeterminado), UTF-8 o UTF-16BE. Activa el envío de texto en el slot correspondiente del canal. El nombre del radio sigue siendo la fuente del alias.
- **D-STAR**. El indicativo MY sale del nombre general del codeplug. Si ese campo no contiene un indicativo válido, se consulta el nombre guardado en el radio. Se admiten espacios iniciales, SSID de APRS y sufijos /P o /M. Comprueba el indicativo antes de transmitir.
- **FM**. Con el tono de permiso activado, Default reproduce el chirrido antes de transmitir. Al soltar PTT durante el aviso se cancela la transmisión. Las preferencias de silencio del canal se respetan.
- **Barras y LED**. Las barras apagadas usan el fondo del tema. La actividad digital con señal suficiente y poco ruido puede encender el LED verde antes de decodificar voz. Las mediciones de la gráfica RSSI se conservan.
- **PL y DCS**. El audio se silencia tras cuatro lecturas consecutivas sin el tono configurado. Si el chip mantiene la detección durante un cambio de fase, todavía puede escucharse el cierre.
- **700–900 MHz**. La ruta experimental puede aplicar la ganancia máxima de recepción también en la revisión A con señal débil. Revierte al perder el enganche del sintetizador. La ganancia adicional puede elevar el ruido. Falta medir la sensibilidad con un generador de RF.
- **CPS compartido**. En sistemas Tier III del DM36 con el firmware compatible, activa **Marcación ETSI de grupos (DM36)** solo para redes que usen esta numeración, como dmrtc. Los sistemas existentes conservan los identificadores directos.

### Opciones para compilaciones personalizadas del DM32

El perfil habitual conserva sus modos y sus idiomas. La opción `--lto` de `tools/build_current.py` solicita optimización durante el enlazado. La selección de idiomas es opcional. La tecla Monitor permite escuchar APRS aunque el altavoz esté silenciado, sin abrir la transmisión durante el escaneo. La modulación AFSK compensa la diferencia de nivel entre tonos en el DM32.

Usa `--extension NOMBRE` para probar funciones adicionales. Dentro de cada grupo puedes repetir la opción. Los tres grupos modifican archivos comunes y se compilan por separado.

- `p25-gps`, `p25-alias`, `dstar-gps`, `ysf-gps` y `m17-gps` muestran información recibida de la estación. El envío de Soft ID en P25 requiere activar Talker alias en el canal convencional.
- `caller-details` añade **Herramientas → Datos del llamante**: la última estación escuchada en cualquier modo, con lo que las opciones anteriores elegidas leen de ella.
- `networks` y `repeaters` permiten definir redes y buscar repetidores. La acción Link puede iniciar una transmisión breve. Comprueba el destino y la autorización de tu canal antes de usarla.
- `units` permite seleccionar unidades métricas o imperiales.

La opción `--extension saver` amplía los intervalos de ahorro de batería en FM. No cambia el valor guardado. Las funciones adicionales requieren espacio en flash y RAM. Si una combinación excede la capacidad, la compilación falla sin retirar otros modos automáticamente. Las pruebas de estos extras son de simulación y faltan pruebas en el equipo.

Gracias a jeffgus, na7q, Arielfoever y ea1nk por sus contribuciones.
