# TETRA RX · DM-32UV, imagen EU

[English](tetra-receive.md) · **Español**

Instala la **imagen EU** de DM32-NK con el [flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/flash/). Antes de escribir guarda el respaldo completo de tu equipo. La imagen publicada no lleva las tablas de voz de ETSI: sin ellas recibe la señalización, los grupos y las celdas, pero no la voz. Para añadirlas en tu ordenador, pon en una carpeta la imagen EU (`.bin` y `.json`), `tetra_tables.py` y `tetra_voice.py` de la release y el ZIP de ETSI (`en_30039502v010303p0.zip`) sin descomprimir, ejecuta `python3 tetra_voice.py` y flashea lo que deja en `con-voz/`. Es solo para tu radio: no compartas esa imagen.

En **VFO → Ajustes rápidos → 4 (Modo)** selecciona **TETRA TMO** para red o **TETRA DMO** para directo. Puedes cambiar de frecuencia, volver a FM y guardar canales desde el editor de la radio. En los ajustes rápidos, la tecla **5** abre la herramienta TETRA con la frecuencia seleccionada (en la pantalla principal, el 5 empieza a teclear una frecuencia). Con OK puedes buscar, filtrar grupos o guardar hasta 16 memorias de la herramienta. Con # ves información adicional. Al salir vuelves al canal o VFO.

En el [CPS](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/), abre **Canales → TETRA**, agrega el nombre y la frecuencia RX, elige **TETRA TMO** o **TETRA DMO** y añade el canal a una zona. Los archivos CSV usan esos mismos nombres. El perfil anuncia TETRA al conectarse. Sin radio también se pueden preparar canales. Para usarlos en el equipo instala la imagen EU.

Los identificadores del codeplug son 12 para TMO y 13 para DMO. Usan una etiqueta sin parámetros y un registro base DMR de solo recepción, sin desplazamiento. Los canales TETRA quedan fuera del escaneo convencional y la doble escucha. Para buscar portadoras usa la herramienta TETRA.

La imagen EU solo recibe TETRA: bloquea el PTT durante la sesión y silencia las comunicaciones cifradas. Es la imagen normal con TETRA en lugar de P25; todo lo demás es igual. El firmware publicado no lleva las tablas de ETSI ni el códec AMBE. Idiomas: inglés y español. [Por qué no puede transmitir TETRA](tetra-tx-limites.md).

En red (TMO) y en directo (DMO), los **mensajes cortos (SDS)** que van en claro llegan a **Mensajes**: los textos (texto simple y texto SDS-TL, en alfabeto de 7 bits, Latin-1 o UCS-2) y los estados predefinidos (D-STATUS o DM-SDS: «Estado 32770»; el 0 se muestra como «Emergencia»). Cada mensaje lleva el ISSI de quien lo envía, el número al que va y «(TETRA)»; de un texto se guardan los primeros 80 caracteres. No se pueden responder: la radio solo recibe y no confirma nada a la red. Los textos y las emergencias avisan como los demás mensajes; los demás estados solo se apuntan en la lista. Con el filtro de grupos, solo llegan los SDS a los grupos marcados y, con las llamadas privadas activadas, los que envían o reciben sus miembros; sin filtro llegan todos. Un mismo mensaje repetido en el mismo minuto se guarda una vez, y con la bandeja llena un SDS solo ocupa el sitio de otro de TETRA o de uno ya leído: nunca echa un mensaje tuyo sin leer, y un estado nunca echa un texto ni una emergencia sin leer. Los mensajes cifrados, los informes de entrega y los datos de otras aplicaciones (posición, por ejemplo) no se muestran. En directo se leen los DM-SDS UDATA y DATA, cortos o fragmentados (los fragmentados, sin repetidor ni pasarela); uno al que le falta un fragmento no se muestra. Con una pasarela DMO también se leen los SDS con las direcciones de pasarela (área, número externo) y las llamadas que un terminal pide a la pasarela: la pantalla muestra el grupo o número llamado y «Por pasarela, de» quien la pidió hasta que empieza la voz; si la pasarela no responde en 4 s, o la termina, desaparece.

<img src="capturas/tetra-pasarela.png" width="240" alt="Llamada pedida a una pasarela DMO: el grupo llamado y quién la pidió"> <img src="capturas/tetra-pasarela-sds.png" width="240" alt="Un estado enviado a través de la pasarela, en Mensajes">


## Compilación y pruebas

Usa la cadena C-SKY de este repositorio:

```sh
sh tools/fork/package_eu.sh                 # la imagen EU, en build/release-local/eu/
make -C build/eu/tests/host run-tetra check-tetra-ui
python3 build/eu/tools/tetra_tables.py --self-test
```

El receptor usa la salida de discriminador de 32 kHz de HR_C7000 y el filtro ancho de FD6818. La búsqueda recorre diez bandas de 380 a 470 MHz, cada 12,5 kHz; las de menos de 400 MHz también con **RX past bands** apagado (solo recepción), igual que los canales TETRA guardados y el VFO entre 380 y 400 MHz. Las memorias y el estado de la herramienta van en las claves RFKV 0x2100–0x210f y 0x2110 (la 0x2000 es la de la imagen de arranque). Para liberar RAM, el receptor toma prestada la ventana del vocoder solo durante la sesión. Al terminar devuelve el módem y restablece el reloj.

Probado con una celda TMO real (señalización, grupos, búsqueda de celdas y voz con las tablas) y con señales generadas en TMO y DMO. Las pruebas de host usan señales generadas.
