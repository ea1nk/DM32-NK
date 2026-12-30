# Estilos visuales Clásico refinado y Tarjetas

[English](styles.md) · **Español**

Dos estilos de pantalla para el **Baofeng DM-32UV**, inspirados en el firmware de fábrica. Muestran la misma
información que **Factory Classic** en todos los modos (FM, DMR, P25, NXDN, YSF, D-STAR y M17), pero dibujan el
canal sobre un panel:

- **Etiqueta de modo:** el panel lleva arriba la zona (o VFO) y una etiqueta con el color del modo.
- **Color según el estado:** el panel se pone **verde al recibir** y **rojo al transmitir**.

Se eligen en la radio en **Settings → Display → Visual style**, y son los dos únicos de la compilación normal.

> Las capturas salen del simulador del propio firmware con la geometría del DM-32UV: 240×320 píxeles, los 16
> colores de su pantalla y el bisel que tapa los bordes. Ambos estilos están probados en un DM-32UV real.

| | Clásico refinado | Tarjetas | Factory Classic (antes) |
|---|---|---|---|
| Inicio | <img src="refined-inicio-dmr.png" width="220" alt="Clásico refinado: inicio en un canal DMR"> | <img src="cards-inicio-dmr.png" width="220" alt="Tarjetas: inicio en un canal DMR"> | <img src="factory-inicio-dmr.png" width="220" alt="Factory Classic: inicio en un canal DMR"> |

## Clásico refinado

Paleta azul marino con el tema oscuro. La barra de estado y la barra de ayuda inferior tienen su propia franja. Los
títulos de los menús van sobre el color del panel. El menú principal es una cuadrícula de iconos que se abren con
su número del teclado.

| Inicio DMR | Inicio FM | VFO | Recibiendo DMR |
|---|---|---|---|
| <img src="refined-inicio-dmr.png" width="200" alt="Inicio en un canal DMR"> | <img src="refined-inicio-fm.png" width="200" alt="Inicio en un canal FM"> | <img src="refined-vfo.png" width="200" alt="VFO en FM"> | <img src="refined-rx-dmr.png" width="200" alt="Recibiendo una llamada DMR"> |

| Transmitiendo | Doble escucha | Menú principal | Ajustes |
|---|---|---|---|
| <img src="refined-tx.png" width="200" alt="Transmitiendo"> | <img src="refined-doble-escucha.png" width="200" alt="Doble escucha con el canal B recibiendo"> | <img src="refined-menu.png" width="200" alt="Menú principal en cuadrícula de iconos"> | <img src="refined-ajustes.png" width="200" alt="Lista de ajustes"> |

## Tarjetas

Fondo negro. El canal va en una tarjeta con el borde del color del estado y una pestaña del color del modo. Los
menús son filas redondeadas con el icono de cada entrada.

| Inicio DMR | Inicio FM | VFO | Recibiendo DMR |
|---|---|---|---|
| <img src="cards-inicio-dmr.png" width="200" alt="Inicio en un canal DMR"> | <img src="cards-inicio-fm.png" width="200" alt="Inicio en un canal FM"> | <img src="cards-vfo.png" width="200" alt="VFO en FM"> | <img src="cards-rx-dmr.png" width="200" alt="Recibiendo una llamada DMR"> |

| Transmitiendo | Doble escucha | Menú principal | Ajustes |
|---|---|---|---|
| <img src="cards-tx.png" width="200" alt="Transmitiendo"> | <img src="cards-doble-escucha.png" width="200" alt="Doble escucha con el canal B recibiendo"> | <img src="cards-menu.png" width="200" alt="Menú principal en filas"> | <img src="cards-ajustes.png" width="200" alt="Lista de ajustes"> |

## Modos digitales

Cada modo tiene su color: DMR verde, P25 azul, NXDN ámbar, YSF morado, D-STAR cian, M17 rosa y FM gris. Debajo de
la frecuencia aparecen los datos propios de cada modo (NAC, RAN, DG-ID, CAN…) y, al recibir, el indicativo o ID de
quien llama.

| | P25 | NXDN | YSF | D-STAR | M17 |
|---|---|---|---|---|---|
| Clásico refinado | <img src="refined-p25.png" width="150" alt="Recibiendo en P25"> | <img src="refined-nxdn.png" width="150" alt="Recibiendo en NXDN"> | <img src="refined-ysf.png" width="150" alt="Recibiendo en YSF"> | <img src="refined-dstar.png" width="150" alt="Recibiendo en D-STAR con mensaje"> | <img src="refined-m17.png" width="150" alt="Recibiendo en M17"> |
| Tarjetas | <img src="cards-p25.png" width="150" alt="Recibiendo en P25"> | <img src="cards-nxdn.png" width="150" alt="Recibiendo en NXDN"> | <img src="cards-ysf.png" width="150" alt="Recibiendo en YSF"> | <img src="cards-dstar.png" width="150" alt="Recibiendo en D-STAR con mensaje"> | <img src="cards-m17.png" width="150" alt="Recibiendo en M17"> |

## Otros temas

Los estilos respetan el tema elegido en **Settings → Display → Theme**. Con el tema claro:

| Clásico refinado | Tarjetas |
|---|---|
| <img src="refined-tema-claro.png" width="200" alt="Clásico refinado con el tema claro"> | <img src="cards-tema-claro.png" width="200" alt="Tarjetas con el tema claro"> |

Con los temas Noche, Negro/naranja y Alto contraste, las etiquetas de modo usan el único color del tema.

## Detalles

- **Mismas funciones:** cambia solo el dibujo. Las teclas, los menús y la información de cada modo son los de
  Factory Classic. Algunas pantallas especiales (llamadas DMR con alias, sistemas troncales, emergencia) conservan
  su diseño de siempre, con la paleta del estilo.
- **Memoria:** la compilación completa crece 2 996 bytes de flash (del 92,05 % al 92,38 %) y 8 bytes de RAM. La
  pila de la tarea de interfaz no cambia. No se añaden fuentes ni imágenes.
- **Paleta:** la pantalla admite 16 colores a la vez, y cuatro se reservan para el suavizado de las letras. Por eso
  cada estilo usa como mucho unos diez colores sólidos por pantalla.
- **Barra de estado:** los dos estilos dibujan la suya, así que la opción *Filled status bar* queda atenuada
  mientras están activos.

## Compilar y probar

El código está en [`integration/current/panel-styles.patch`](../../integration/current/panel-styles.patch), que
`tools/build_current.py` aplica al compilar:

```sh
python3 tools/build_current.py
```

La imagen queda en `build/current/build/dm32/rfoundry_dm32.bin`. Para instalarla, usa la opción **Usar mi propia
compilación del firmware** del [flasher web](https://donttellmeimcute.github.io/dm32-web-cps-flasher/) con el
respaldo activado.

Para ver las pantallas en el simulador sin flashear la radio:

```sh
make -C build/current/tests/host uiSimClassic check-classic-ui
build/current/tests/host/uiSimClassic --geom 240x320i10x5 --scale 2 --script "style:4" --out refinado.png
build/current/tests/host/uiSimClassic --geom 240x320i10x5 --scale 2 --script "style:5 ok" --out tarjetas-menu.png
```

`style:4` es Clásico refinado y `style:5` es Tarjetas. Más detalles técnicos en
[docs/classic-ui.md](../classic-ui.md).
