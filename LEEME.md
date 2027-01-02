# DM32-NK — firmware multimodo para el Baofeng DM-32UV

[English](README.md) · **Español**

Firmware abierto para el **Baofeng DM-32UV**, de **EA1NK**: ocho modos de voz digitales y analógicos, recepción TETRA,
buscas, aviones y barcos, en una radio que cuesta una fracción de cualquiera de los equipos a los que sustituye.

<p align="center">
<a href="https://ea1nk.github.io/DM32-NK-CPS/flash/"><b>⚡ Flashear desde la web</b></a> ·
<a href="https://ea1nk.github.io/DM32-NK-CPS/codeplug/"><b>📋 Editor de codeplug</b></a> ·
<a href="../../releases"><b>📦 Versiones</b></a> ·
<a href="https://ea1nk.github.io/DM32-NK-CPS/"><b>🌐 Web</b></a>
</p>

<p align="center">
<img src="docs/capturas/arranque.png" width="160" alt="La pantalla de arranque de DM32-NK">
<img src="docs/capturas/tetra.png" width="160" alt="Pantalla de recepción TETRA">
<img src="docs/capturas/yaesu-mensaje.png" width="160" alt="Mensajes con uno de una radio Yaesu">
<img src="docs/capturas/smart-nav.png" width="160" alt="La brújula apuntando a una estación APRS">
</p>

- **Voz:** DMR, NXDN, YSF, M17, D-STAR, dPMR y FM, y P25 en la imagen normal. **Solo recepción:** TETRA en la imagen EU,
  AM y FM comercial con RDS. La imagen **todo en uno**, experimental, lleva P25 y TETRA a la vez.
- **Datos:** ACARS (aviones), AIS (barcos), y POCSAG, FLEX y ERMES (buscas), en recepción; **avisos POCSAG enviados** desde
  la radio ([medido en el aire](docs/pocsag-tx.md)); APRS con iGate y digipeater.

**Índice:** [Siete radios en una](#todo-en-uno-siete-radios-en-una) · [Elige tu imagen](#tres-imágenes-normal-p25-eu-y-todo-en-uno) · [Instalar](#instalar) · [Lo más destacado](#lo-más-destacado) · [Más información](#más-información) · [Créditos y licencia](#créditos-y-licencia)

## Todo en uno: siete radios en una

La imagen **todo en uno**, experimental, convierte una DM-32UV en lo que harían siete equipos comerciales,
**exprimiendo la flash al límite** (quedan unos 4 KB). Ocho modos de voz, en recepción y transmisión:

| Modo | El equipo al que sustituye |
|---|---|
| YSF (C4FM) y FM | Yaesu FT1D |
| D-STAR | Icom ID-92 |
| DMR | Hytera PD785 |
| dPMR | Kenwood NX-220E dPMR |
| NXDN | Icom IC-F3161D |
| M17 | Connect Systems CS7000 M17 |
| P25 fase 1 | Motorola XTS 2500 |

Además: **TETRA** en recepción, **APRS** con iGate y digipeater, **buscas POCSAG** en transmisión (compatible con
DAPNET) y en recepción con **FLEX** y **ERMES**, **ACARS** y **AIS**. Con flasher web y editor de codeplug propios. Las
imágenes normal y EU siguen, con sitio de sobra: [lo que lleva cada imagen](#tres-imágenes-normal-p25-eu-y-todo-en-uno).

## Tres imágenes: normal (P25), EU y todo en uno

La radio tiene 880 KB de flash. Las imágenes normal y EU solo se diferencian en P25 o TETRA; todo lo demás está en las
dos. La **todo en uno** lleva las dos cosas **exprimiendo la flash al límite**: quedan unos 4 KB libres, así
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
| Flash libre | unos 55 KB | unos 45 KB | unos 4 KB |
| Nombre de la imagen | `rfoundry-dm32-<versión>.bin` | `…-eu.bin` | `…-universal.bin` |

**Por qué:** P25 es el estándar de emergencias de América y en Europa apenas se oye. TETRA es el estándar profesional
de Europa. Cada una de las dos imágenes principales deja fuera el que su usuario no va a oír: elígela según dónde vivas.
Coge la todo en uno si quieres las dos y aceptas una imagen con poco sitio para lo que venga.

La voz TETRA necesita las tablas de ETSI, que no se pueden redistribuir: el flasher web las añade en tu navegador.
[Cómo, y las otras formas](docs/nk/voz-tetra.md).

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
> - Las [mediciones](docs/nk/normas.md#mediciones-con-un-hackrf) son solo informativas. No son una homologación.
> - Firmware experimental, sin garantía (GPL). Guarda un respaldo de tu radio.

## Instalar

1. Conecta el cable de programación al ordenador y a la radio.
2. Abre el **[flasher web de DM32-NK](https://ea1nk.github.io/DM32-NK-CPS/flash/)** en Chrome o Edge y elige
   **Instalar** (o **Actualizar** si la radio ya lo lleva). Ofrece las imágenes de la última
   [versión publicada](../../releases), **Normal · P25**, **EU · TETRA** o la **todo en uno** (experimental), y comprueba su tamaño y su SHA-256 antes de
   escribir.
3. Sigue los pasos de la página. La primera vez te pide apagar la radio y encenderla **sin pulsar ninguna tecla**: la
   pantalla se queda negra mientras guarda el respaldo y toma el códec. Con DM32-NK ya instalado, no hay que pulsar nada.
4. Al terminar, apaga y enciende la radio.

> **No empieces con PTT + SK1 (LED verde).** Es el modo de actualización de Baofeng: borra el firmware y el códec, y no
> permite hacer el respaldo. Úsalo solo si el flasher te lo propone porque la otra vía falla.

Una imagen que compilaste tú, o la de una versión anterior: en el mismo flasher, **Usar mi propia compilación del
firmware**, con el `.bin` y su `.json`.

El flasher hace un respaldo y toma el códec AMBE+2 (la voz de DMR, NXDN, dPMR y YSF DN) **de tu propia radio**. Ese códec es
de DVSI y Baofeng, y **no se distribuye aquí**. Sin él funcionan FM, AM, P25, YSF VW, D-STAR y M17.

**Canales, contactos y ajustes:** se programan con el
**[editor de codeplug de DM32-NK](https://ea1nk.github.io/DM32-NK-CPS/codeplug/)**, que edita también lo propio de
DM32-NK: los canales dPMR y los ajustes de cada modo (POCSAG, estados NXDN, D-STAR, M17, dPMR). Esta línea mantiene
también la compatibilidad con el [editor de codeplug de lyra](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/),
y las pruebas del protocolo forman parte de cada comprobación.

## Lo más destacado

| | |
|---|---|
| <img src="docs/capturas/yaesu-mensaje.png" width="150" alt="Mensajes Yaesu"> | **Habla con equipos Yaesu, Icom y Kenwood.** Mensajes YSF, Group Monitor y WIRES-X; D-STAR con las funciones del Icom ID-92; llamadas de estado y textos NXDN; dPMR con marcación desde el teclado. |
| <img src="docs/capturas/tetra-busqueda.png" width="150" alt="Búsqueda de celdas TETRA"> | **Recepción TETRA** (EU y todo en uno): redes y modo directo, estados y mensajes de texto, y voz al añadir las tablas de ETSI. |
| <img src="docs/capturas/pocsag.png" width="150" alt="Mensajes de buscas"> | **Buscas en los dos sentidos:** POCSAG enviado desde la radio (compatible con DAPNET), y POCSAG, FLEX y ERMES en recepción. |
| <img src="docs/capturas/ais.png" width="150" alt="Barcos AIS"> | **Aviones y barcos:** mensajes ACARS y barcos AIS, con la brújula de Smart Navigation hacia cualquiera de ellos. |
| <img src="docs/mediciones/dpmr-filtro/final.png" width="150" alt="Espectro dPMR"> | **Medido, no supuesto:** cada modo revisado con su norma, y el transmisor medido en el aire con un HackRF. |
| <img src="docs/capturas/fm-radio3.png" width="150" alt="FM comercial con RDS"> | **FM comercial con RDS completo:** nombre de la emisora, RadioText, información de tráfico y frecuencias alternativas. |

Todo, pantalla a pantalla: **[funciones](docs/nk/funciones.md)**.

## Más información

| Página | Qué hay |
|---|---|
| **[Funciones](docs/nk/funciones.md)** | La filosofía, en qué se diferencia DM32-NK del firmware de fábrica, de RadioFoundry y de la línea de lyra, y cada función con su pantalla |
| **[Normas y mediciones](docs/nk/normas.md)** | Cada modo y la norma con la que se ha comprobado, lo que se cambió para cumplirlas, y las mediciones con el HackRF |
| **[Comparado con equipos comerciales](docs/nk/comparativas.md)** | Yaesu FT1D, Icom ID-92 e IC-F3161D, Kenwood NX-3220 y NX-220E dPMR, Motorola XTS 2500, Hytera PD785 |
| **[Voz TETRA](docs/nk/voz-tetra.md)** | Añadir las tablas de ETSI: en el flasher, desde una versión publicada o al compilar |
| **[Compilar](docs/nk/compilar.md)** | Compilar y empaquetar las imágenes tú mismo |

- [Guía de uso](docs/guia.md): P25 troncal, WIRES-X, escaneo, Morse, satélites, D-STAR, AES-256, PIN y más · [User guide (en inglés)](docs/user-guide.md)
- [AIS](docs/ais.md) · [Recepción TETRA](docs/tetra-rx.md) · [Por qué no se puede transmitir TETRA](docs/tetra-tx-limites.md) · [Filtro de transmisión dPMR](docs/dpmr-filtro-tx.md) · [Estilos visuales](docs/estilos/README.md) · [La radio como hotspot](docs/radio-as-hotspot.md)
- [Avisos POCSAG desde la radio](docs/pocsag-tx.md) · [Flash y RAM de cada cambio del 29-12-2026](docs/tamanos-2026-12-29.md): los catálogos de idioma y los formatos del enlace de depuración codificados por pares, 31 KB menos; la revisión del código del 30-12-2026 · [Flash: los cambios del 1-1-2027](docs/tamanos-2027-01-01.md): 3,8 KB menos en la todo en uno, sin quitar nada · [Flash: letras acentuadas, 2-1-2027](docs/tamanos-2027-01-02.md): 7,8 KB menos en cada imagen
- [Mediciones con un HackRF](docs/mediciones/LEEME.md) · [VDL2: por qué en esta radio no decodifica](docs/vdl2-limites.md)
- [Preparar el compilador](docs/build.md) · [Recuperación](docs/recovery.md) · [Licencias y procedencia](docs/licenses.md)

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
