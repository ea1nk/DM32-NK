# DM32-nxdn-p25 — NXDN-P25-DM32 multimodo para el Baofeng DM-32UV

Firmware abierto para el **Baofeng DM-32UV** con DMR, P25, NXDN, YSF, M17, D-STAR, FM y AM. Este repositorio mantiene la
línea de **EA1NK**, con funciones propias y solo dos estilos de pantalla, para dejar sitio a lo demás.

> Firmware experimental. Úsalo bajo tu responsabilidad, en frecuencias en las que tengas licencia y con un respaldo de
> tu radio. AES-256 es solo para sistemas autorizados a cifrar, no para bandas de radioaficionado.

## Lo que añade esta línea

| | |
|---|---|
| <img src="docs/capturas/ais.png" width="200" alt="Lista de barcos recibidos por AIS"> | **Barcos por AIS.** Una línea por barco, con nombre o MMSI, distancia y rumbo. Al abrirlo, su posición, velocidad, destino e indicativo. Escucha 161,975 y 162,025 MHz, uno o los dos por turnos.<br><br>**Herramientas > AIS** · [Cómo se usa](docs/ais.md) · Probado con señal de prueba; faltan barcos reales. |
| <img src="docs/capturas/acars.png" width="200" alt="Lista de mensajes ACARS"> | **Mensajes de aviones por ACARS.** Los ocho últimos, con matrícula, vuelo y tipo, y cada uno entero al abrirlo. Las teclas 1 a 4 sintonizan las frecuencias de uso en Europa.<br><br>**Herramientas > ACARS** · Probado con aviones reales. Con señales flojas se pierden mensajes. |
| <img src="docs/capturas/fm-radio3.png" width="200" alt="Radio 3 con nombre, nivel, tipo de programa y texto"> | **FM comercial con RDS completo.** Nombre de la emisora en grande, nivel de señal, tipo de programa y RadioText con acentos y ñ. Los datos dañados ya no borran la pantalla.<br><br>Probado con emisoras reales. |
| <img src="docs/capturas/fm-af.png" width="200" alt="La radio ha pasado sola a 88.500 MHz"> | **Sigue la emisora (AF).** Si la señal se debilita, la radio pasa sola a otra frecuencia del mismo programa.<br><br>**Ajustes > Hablar y escuchar > Seguir emisora (AF)** · Viene apagado. Probado en banco; falta probarlo en movimiento. |
| <img src="docs/capturas/fm-trafico.png" width="200" alt="Aviso de tráfico en pantalla"> | **Avisos de tráfico y alarmas.** Cuando hay un aviso de tráfico, la radio lo muestra, y si lo da otra emisora del grupo, cambia a ella y vuelve después (TA, EON y alarma PTY 31).<br><br>**Ajustes > Hablar y escuchar > Avisos RDS** |
| <img src="docs/capturas/menu.png" width="200" alt="Menú principal en cuadrícula"> | **Clásico refinado y Tarjetas.** Dos estilos sobre paneles: el modo en su color, verde al recibir y rojo al transmitir. Clásico refinado lleva el menú en cuadrícula.<br><br>**Ajustes > Pantalla > Estilo visual** · [Más capturas](docs/estilos/README.md) |

*Capturas tomadas de un DM-32UV. Las de ACARS, AIS, AF y tráfico son con señales de prueba y datos inventados.*

También:

- **Pantalla más rápida:** una pantalla completa en unos 18 ms en lugar de 133 ms (trabajo de HenriVSL).
- **P1 y P2 llegan al VFO**, a las páginas GPS y a las estaciones APRS oídas, después de la última zona.
- **Icono y comentario APRS** desde la radio, en **Herramientas > APRS**.
- **AUTO corregido:** pitidos, avisos y volumen funcionan mientras escucha, y vuelve solo al cambiar de frecuencia.
- **P25 troncal:** una llamada sin voz termina bien y conserva la espera en el grupo.
- **Monitor** en el escaneo de frecuencias.
- **10 KB de flash ahorrados en cálculos**, sin quitar funciones.

## Qué se ha quitado para ganar espacio

La memoria flash de la radio estaba al **99,6 %** y no cabía nada más. Se han retirado opciones de aspecto, y ahora está al
**94,9 %**, con unos **45 KB libres** para funciones nuevas:

| Retirado | Qué queda en su lugar |
|---|---|
| Los diez estilos de **burbujas**, Rosa, RadioFoundry, Centrado, Clásico de fábrica y Clásico centrado | **Clásico refinado** y **Tarjetas** |
| La **foto** de las pantallas de arranque y de PC Loader | La pantalla de RadioFoundry, con tus dos líneas de texto |
| La opción **Nombre de canal grande**, que solo servía en el estilo Rosa | – |

No se ha quitado ningún modo, banda ni herramienta. Si vienes de un estilo retirado, la radio pasa a Clásico refinado; los
canales y los demás ajustes no cambian.

¿Prefieres todos los estilos? Están en la rama [`todos-los-temas`](../../tree/todos-los-temas).

## Modos

| Modo | Disponible |
|---|---|
| DMR | Tier II y Tier III troncal, RX y TX |
| P25 | Fase 1 convencional y troncal, RX y TX |
| NXDN48 y NXDN96 | Convencional y troncal Type-C |
| YSF | V/D-1, DN y VW, con WIRES-X |
| M17 | Voz con Codec 2. Experimental |
| D-STAR | DV en el VFO y en memorias. Experimental |
| dPMR | Solo recepción. Experimental |
| FM, AM y FM comercial | AM y FM comercial, solo recepción |

## Instalar

1. Compila la imagen (abajo). Este repositorio no publica binarios.
2. Pon la radio en modo actualización: apagada, mantén **PTT + SK1** al encenderla (LED verde).
3. Abre el [flasher web](https://donttellmeimcute.github.io/dm32-web-cps-flasher/) en Chrome o Edge y elige **Usar mi
   propia compilación del firmware** (*Use my own firmware build*), con el `.bin` y su `.json`.
4. Al terminar, apaga y enciende la radio.

El flasher hace un respaldo y toma el códec AMBE+2 (voz DMR y NXDN) **de tu propia radio**. Ese códec es de DVSI y
Baofeng, y **no se distribuye aquí**. Sin él funcionan FM, AM y P25.

**Canales y contactos:** se programan con el
[editor de codeplug web](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/). Esta línea mantiene la
compatibilidad con él, y las pruebas del protocolo forman parte de cada comprobación.

## Compilar

En Linux, macOS o WSL, con el toolchain C-SKY ([cómo prepararlo](docs/build.md)):

```sh
sh tools/fork/check.sh      # compila desde cero y pasa todas las pruebas
sh tools/fork/package.sh    # deja el .bin y su .json en build/release-local/
```

`python3 tools/build_current.py` compila sin empaquetar; `--help` muestra los módulos que se pueden quitar. Los idiomas
incluidos son inglés y español.

La base es [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry), en el commit fijado en `tools/build_current.py`,
más los parches de `integration/current/`.

## Documentación

- [Guía de uso](docs/guia.md): P25 troncal, WIRES-X, escaneo, Morse, satélites, D-STAR, AES-256, PIN y más
- [AIS](docs/ais.md) · [Estilos visuales](docs/estilos/README.md) · [La radio como hotspot](docs/radio-as-hotspot.md)
- [Compilación](docs/build.md) · [Recuperación](docs/recovery.md) · [Licencias y procedencia](docs/licenses.md)

## Créditos y licencia

- **RadioFoundry**: The RadioFoundry Authors (MIT; avisos conservados).
- **Open25-DM32**: tylerwatt12 (KD8ZMM).
- **[DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25)**: **lyra XE1POC**. Esta línea parte de su trabajo:
  modos digitales en el DM-32UV, AM, recepción ampliada, AES-256, editor y flasher, y el decodificador del que parte ACARS.
- **HenriVSL**: bus rápido de la pantalla.
- **9V1BF**, **jeffgus**, **na7q**, **Arielfoever**, **Jim Ancona (N1ADJ)** y el **M17 Project**: D-STAR, M17 y otras
  contribuciones.

El proyecto se distribuye bajo [GPL-3.0-or-later](LICENSE) salvo que un archivo indique otra cosa (el código de
RadioFoundry es MIT). Procedencia de cada fuente: [docs/licenses.md](docs/licenses.md).

## English

Open firmware for the **Baofeng DM-32UV**: DMR, P25 Phase 1, NXDN, YSF, M17, D-STAR, FM and AM. This is **EA1NK**'s line. It
adds:

- **AIS**: the ships heard, with distance and bearing. Tested with a test signal, not yet with real ships.
- **ACARS**: aircraft messages, tested with real aircraft.
- **Broadcast FM with full RDS**: a screen with the station's name, level, program type and text; following a weak station to
  its other frequencies (AF); traffic news, EON and the PTY 31 alarm.
- A faster display, P1 / P2 to the VFO, and the APRS symbol and comment on the radio.

**Removed to free flash:** every visual style but Classic Refined and Cards, and the photo on the start and PC Loader screens.
Flash went from 99.6 % to 94.9 % full, with about 45 KB free. No mode, band or tool was removed. The branch
[`todos-los-temas`](../../tree/todos-los-temas) has every style.

Build it with `sh tools/fork/package.sh` and install it with the
[web flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/), option *Use my own firmware build*. It takes the AMBE
codec from your own radio; it is not distributed here. Channels are programmed with the
[web codeplug editor](https://donttellmeimcute.github.io/dm32-web-cps-flasher/en/codeplug/).

GPL-3.0-or-later; RadioFoundry code is MIT. Experimental: transmit only where you are licensed to.
