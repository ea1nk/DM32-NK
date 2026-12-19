# DM32-NK — firmware multimodo para el Baofeng DM-32UV

[English](README.md) · **Español**

Firmware abierto para el **Baofeng DM-32UV**:

- **Voz:** DMR, P25, NXDN, YSF, M17, D-STAR y FM. **Solo recepción:** dPMR, AM y FM comercial con RDS.
- **Datos, solo recepción:** ACARS (aviones), AIS (barcos) y POCSAG (buscas).

Este repositorio mantiene la línea de **EA1NK**, con funciones propias y solo dos estilos de pantalla, para dejar sitio a lo
demás.

> Firmware experimental. Úsalo bajo tu responsabilidad, en frecuencias en las que tengas licencia y con un respaldo de
> tu radio. AES-256 es solo para sistemas autorizados a cifrar, no para bandas de radioaficionado.

## Lo que añade esta línea

| | |
|---|---|
| <img src="docs/capturas/ais.png" width="200" alt="Lista de barcos recibidos por AIS"> | **Barcos por AIS.** Una línea por barco, con nombre o MMSI, distancia y rumbo. Al abrirlo, su posición, velocidad, destino e indicativo. Escucha 161,975 y 162,025 MHz, uno o los dos por turnos.<br><br>**Herramientas > AIS** · [Cómo se usa](docs/ais.md) · Probado con señal de prueba; faltan barcos reales. |
| <img src="docs/capturas/acars.png" width="200" alt="Lista de mensajes ACARS"> | **Mensajes de aviones por ACARS.** Los ocho últimos, con matrícula, vuelo y tipo, y cada uno entero al abrirlo. Las teclas 1 a 4 sintonizan las frecuencias de uso en Europa.<br><br>**Herramientas > ACARS** · Probado con aviones reales. Con señales flojas se pierden mensajes. |
| <img src="docs/capturas/pocsag.png" width="200" alt="Lista de mensajes de buscas recibidos"><br><img src="docs/capturas/pocsag-mensaje.png" width="200" alt="Un mensaje de busca abierto"> | **Mensajes de buscas (POCSAG)**, como los de DAPNET, a 512, 1200 y 2400 bit/s. Los ocho últimos por su texto; cada uno se abre entero, con su número, función y velocidad. Los caracteres perdidos salen como «?». La tecla 1 sintoniza 439,9875 MHz. Solo recepción.<br><br>**Herramientas > POCSAG** · Probado con señal de prueba; faltan transmisores reales. |
| <img src="docs/capturas/fm-radio3.png" width="200" alt="Radio 3 con nombre, nivel, tipo de programa y texto"> | **FM comercial con RDS completo.** Nombre de la emisora en grande, nivel de señal, tipo de programa y RadioText con acentos y ñ. Los datos dañados ya no borran la pantalla.<br><br>Probado con emisoras reales. |
| <img src="docs/capturas/fm-af.png" width="200" alt="La radio ha pasado sola a 88.500 MHz"> | **Sigue la emisora (AF).** Si la señal se debilita, la radio pasa sola a otra frecuencia del mismo programa.<br><br>**Ajustes > Hablar y escuchar > Seguir emisora (AF)** · Viene apagado. Probado en banco; falta probarlo en movimiento. |
| <img src="docs/capturas/fm-trafico.png" width="200" alt="Aviso de tráfico en pantalla"> | **Avisos de tráfico y alarmas.** Cuando hay un aviso de tráfico, la radio lo muestra, y si lo da otra emisora del grupo, cambia a ella y vuelve después (TA, EON y alarma PTY 31).<br><br>**Ajustes > Hablar y escuchar > Avisos RDS** |
| <img src="docs/capturas/menu.png" width="200" alt="Menú principal en cuadrícula"> | **Clásico refinado y Tarjetas.** Dos estilos sobre paneles: el modo en su color, verde al recibir y rojo al transmitir. Clásico refinado lleva el menú en cuadrícula.<br><br>**Ajustes > Pantalla > Estilo visual** · [Más capturas](docs/estilos/README.md) |

*Capturas tomadas de un DM-32UV. Las de ACARS, AIS, POCSAG, AF y tráfico son con señales de prueba y datos inventados.*

También:

- **Pantalla más rápida:** una pantalla completa en unos 18 ms en lugar de 133 ms (trabajo de HenriVSL).
- **P1 y P2 llegan al VFO**, a las páginas GPS y a las estaciones APRS oídas, después de la última zona.
- **Icono y comentario APRS** desde la radio, en **Herramientas > APRS**.
- **Los mensajes de texto de los equipos Yaesu** (Group Monitor) se avisan al llegar y se guardan en **Mensajes**. Las
  respuestas rápidas («OK», «En camino») se envían por YSF, y la radio avisa cuando llegan. También
  se pueden escribir mensajes nuevos, y se confirman los dirigidos a esta radio. Probado con un FT1D.
- **AUTO muestra la llamada que recibe**: quién llama, a quién y los demás datos del modo, también en DMR y dPMR.
- **AUTO corregido:** pitidos, avisos y volumen funcionan mientras escucha, y vuelve solo al cambiar de frecuencia.
- **P25 troncal:** una llamada sin voz termina bien y conserva la espera en el grupo.
- **Monitor** en el escaneo de frecuencias.
- **Recientes en todos los modos**, con tus propias llamadas (trabajo de jeffgus).
- **La posición pedida por DMR** sale en el formato que hayas elegido: grados, locator, UTM o MGRS (trabajo de
  DISKONNECTD-DEV).
- **Hotspot con Pi-Star:** con `RFLevel` al 100 % la radio usa su propia potencia, no la máxima (de RadioFoundry).
- **Arreglos de RadioFoundry** en DMR, canal ocupado, APRS y satélites.
- **10 KB de flash ahorrados en cálculos**, sin quitar funciones.

## Revisado con las normas

Los modos digitales se han comparado con sus normas publicadas (ETSI, TIA, NXDN Forum, Yaesu y M17). Esto es lo que ha
cambiado:

| Modo | Cambio | Norma |
|---|---|---|
| NXDN48, NXDN96 y dPMR | **Menos ruido en recepción.** El receptor usa el filtro que define la norma en lugar de uno genérico. En simulación decodifica igual con una señal unos 5 dB más débil en NXDN48, 4 dB en dPMR y de 2 a 3 dB en NXDN96 | NXDN TS 1-A 3.5, ETSI TS 102 658 14.2 |
| dPMR | Muestra quién llama, el número o grupo al que llama, el código de canal y las emergencias, y guarda la llamada en Recientes | ETSI TS 102 658 5.2, 6.1.5 y anexo A |
| M17 | Muestra el texto y la posición que van con la voz | Especificación M17 3.2 |
| P25 y NXDN | Se avisa de las llamadas de emergencia. En P25 ya no se ignoran las llamadas con código de fabricante 01, que también es el estándar | TIA-102.AABF-A, NXDN TS 1-A 6.4 |
| YSF, WIRES-X | También se entienden los nodos que mandan su posición en la respuesta (la forma larga); antes la radio actuaba como si no hubieran contestado. Aún sin probar con uno real | [Notas de RadioFoundry sobre YSF](https://radiofoundry.org/docs/spec/ysf-app) 5.2 |
| YSF | Muestra el repetidor o hotspot por el que llega la llamada y, en DN, la distancia o la posición de quien llama | Especificación de Yaesu; la posición, de las [notas de RadioFoundry](https://radiofoundry.org/docs/spec/ysf-app) |

Ya cumplían la norma: la desviación de todos los modos revisados, el filtro de recepción de P25 y su tratamiento de la voz
dañada.

Sigue siendo distinto: el chip de la radio transmite P25, NXDN y M17 con su propia forma de pulso, parecida a la de la norma
pero no igual.

El filtro de NXDN48 se ha medido en la radio, con la misma señal de prueba con ruido antes y después: de 1344 a 1856 tramas de
voz recibidas, de unas 2400. Todos los demás cambios de la tabla están probados en la radio con señales generadas, y también con el
VFO en AUTO en DMR, dPMR y YSF. Con equipos de otras marcas: YSF desde un Yaesu FT1D, con su posición GPS, y DMR símplex
desde un Radtel RT4D, los dos también en AUTO.

## Qué se ha quitado para ganar espacio

La memoria flash de la radio estaba al **99,6 %** y no cabía nada más. Se han retirado opciones de aspecto, y ahora está al
**95,6 %**, con unos **39 KB libres** para funciones nuevas:

| Retirado | Qué queda en su lugar |
|---|---|
| Los diez estilos de **burbujas**, Rosa, RadioFoundry, Centrado, Clásico de fábrica y Clásico centrado | **Clásico refinado** y **Tarjetas** |
| La **foto** de las pantallas de arranque y de PC Loader | La pantalla de RadioFoundry, con tus dos líneas de texto |
| La opción **Nombre de canal XL**, que solo servía en el estilo Rosa | – |

No se ha quitado ningún modo, banda ni herramienta. Si vienes de un estilo retirado, la radio pasa a Clásico refinado; los
canales y los demás ajustes no cambian.

¿Prefieres todos los estilos? Están en la rama [`todos-los-temas`](../../tree/todos-los-temas).

## Modos

| Modo | Disponible |
|---|---|
| DMR | Tier II y Tier III troncal, RX y TX |
| P25 | Fase 1 convencional y troncal, RX y TX |
| NXDN48 y NXDN96 | Convencional y troncal Type-C |
| YSF | V/D-1, DN y VW, con WIRES-X y su lista y búsqueda de salas |
| M17 | Voz con Codec 2. Experimental |
| D-STAR | DV en el VFO y en memorias. Experimental |
| dPMR | Voz en Modo 1, solo recepción. Experimental |
| FM, AM y FM comercial | AM y FM comercial, solo recepción |
| ACARS, AIS y POCSAG | Datos, solo recepción, en **Herramientas** |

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

- **[RadioFoundry](https://github.com/RadioFoundry/RadioFoundry)**: The RadioFoundry Authors (MIT; avisos conservados).
- **[Open25-DM32](https://github.com/tylerwatt12/Open25-DM32)**: tylerwatt12 (KD8ZMM).
- **[DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25)**: **lyra XE1POC**. Esta línea parte de su trabajo:
  modos digitales en el DM-32UV, AM, recepción ampliada, AES-256, editor y flasher, y el decodificador del que parte ACARS.
- **HenriVSL**: bus rápido de la pantalla.
- **9V1BF**, **jeffgus**, **DISKONNECTD-DEV**, **na7q**, **Arielfoever**, **Jim Ancona (N1ADJ)** y el **M17 Project**: D-STAR, M17 y otras
  contribuciones.

El proyecto se distribuye bajo [GPL-3.0-or-later](LICENSE) salvo que un archivo indique otra cosa (el código de
RadioFoundry es MIT). Procedencia de cada fuente: [docs/licenses.md](docs/licenses.md).
