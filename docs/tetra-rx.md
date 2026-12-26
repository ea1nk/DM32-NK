# TETRA RX · DM-32UV, imagen EU

[English](tetra-receive.md) · **Español**

Instala la **imagen EU** de DM32-NK con el [flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/flash/). Antes de escribir guarda el respaldo completo de tu equipo. La imagen publicada no lleva las tablas de voz de ETSI: sin ellas recibe la señalización, los grupos y las celdas, pero no la voz. Para añadirlas en tu ordenador, pon en una carpeta la imagen EU (`.bin` y `.json`), `tetra_tables.py` y `tetra_voice.py` de la release y el ZIP de ETSI (`en_30039502v010303p0.zip`) sin descomprimir, ejecuta `python3 tetra_voice.py` y flashea lo que deja en `con-voz/`. Es solo para tu radio: no compartas esa imagen.

En **VFO → Ajustes rápidos → 4 (Modo)** selecciona **TETRA TMO** para red o **TETRA DMO** para directo. Puedes cambiar de frecuencia, volver a FM y guardar canales desde el editor de la radio. En los ajustes rápidos, la tecla **5** abre la herramienta TETRA con la frecuencia seleccionada (en la pantalla principal, el 5 empieza a teclear una frecuencia). Con OK puedes buscar, filtrar grupos o guardar hasta 16 memorias de la herramienta. Con # ves información adicional. Al salir vuelves al canal o VFO.

En el [CPS](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/), abre **Canales → TETRA**, agrega el nombre y la frecuencia RX, elige **TETRA TMO** o **TETRA DMO** y añade el canal a una zona. Los archivos CSV usan esos mismos nombres. El perfil anuncia TETRA al conectarse. Sin radio también se pueden preparar canales. Para usarlos en el equipo instala la imagen EU.

Los identificadores del codeplug son 12 para TMO y 13 para DMO. Usan una etiqueta sin parámetros y un registro base DMR de solo recepción, sin desplazamiento. Los canales TETRA quedan fuera del escaneo convencional y la doble escucha. Para buscar portadoras usa la herramienta TETRA.

La imagen EU solo recibe TETRA: bloquea el PTT durante la sesión y silencia las comunicaciones cifradas. Es la imagen normal con TETRA en lugar de P25; todo lo demás es igual. El firmware publicado no lleva las tablas de ETSI ni el códec AMBE. Idiomas: inglés y español.

## Compilación y pruebas

Usa la cadena C-SKY de este repositorio:

```sh
sh tools/fork/package_eu.sh                 # la imagen EU, en build/release-local/eu/
make -C build/eu/tests/host run-tetra check-tetra-ui
python3 build/eu/tools/tetra_tables.py --self-test
```

El receptor usa la salida de discriminador de 32 kHz de HR_C7000 y el filtro ancho de FD6818. La búsqueda recorre diez bandas de 380 a 470 MHz, cada 12,5 kHz; las de menos de 400 MHz también con **RX past bands** apagado (solo recepción). Las memorias y el estado de la herramienta van en las claves RFKV 0x2100–0x210f y 0x2110 (la 0x2000 es la de la imagen de arranque). Para liberar RAM, el receptor toma prestada la ventana del vocoder solo durante la sesión. Al terminar devuelve el módem y restablece el reloj.

Probado con una celda TMO real (señalización, grupos, búsqueda de celdas y voz con las tablas) y con señales generadas en TMO y DMO. Las pruebas de host usan señales generadas.
