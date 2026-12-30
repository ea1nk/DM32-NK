# Classic Refined and Cards visual styles

**English** · [Español](README.md)

Two screen styles for the **Baofeng DM-32UV**, inspired by the factory firmware. They show the same information as
**Factory Classic** in every mode (FM, DMR, P25, NXDN, YSF, D-STAR and M17), but draw the channel on a panel:

- **Mode label:** the panel carries the zone (or VFO) at the top and a label in the mode's color.
- **Color by state:** the panel turns **green while receiving** and **red while transmitting**.

They are chosen on the radio in **Settings → Display → Visual style**, and they are the only two in the normal build.

> The captures come from the firmware's own simulator with the DM-32UV's geometry: 240×320 pixels, the 16 colors of its
> display and the bezel that covers the edges. Both styles are tested on a real DM-32UV.

| | Classic Refined | Cards | Factory Classic (before) |
|---|---|---|---|
| Home | <img src="refined-inicio-dmr.png" width="220" alt="Classic Refined: home on a DMR channel"> | <img src="cards-inicio-dmr.png" width="220" alt="Cards: home on a DMR channel"> | <img src="factory-inicio-dmr.png" width="220" alt="Factory Classic: home on a DMR channel"> |

## Classic Refined

A navy palette with the dark theme. The status bar and the help bar at the bottom have their own strip. Menu titles sit
on the panel's color. The main menu is a grid of icons, each opened with its keypad number.

| DMR home | FM home | VFO | Receiving DMR |
|---|---|---|---|
| <img src="refined-inicio-dmr.png" width="200" alt="Home on a DMR channel"> | <img src="refined-inicio-fm.png" width="200" alt="Home on an FM channel"> | <img src="refined-vfo.png" width="200" alt="FM VFO"> | <img src="refined-rx-dmr.png" width="200" alt="Receiving a DMR call"> |

| Transmitting | Dual watch | Main menu | Settings |
|---|---|---|---|
| <img src="refined-tx.png" width="200" alt="Transmitting"> | <img src="refined-doble-escucha.png" width="200" alt="Dual watch with channel B receiving"> | <img src="refined-menu.png" width="200" alt="Main menu as an icon grid"> | <img src="refined-ajustes.png" width="200" alt="Settings list"> |

## Cards

A black background. The channel sits on a card with a border in the state's color and a tab in the mode's color. Menus
are rounded rows with each entry's icon.

| DMR home | FM home | VFO | Receiving DMR |
|---|---|---|---|
| <img src="cards-inicio-dmr.png" width="200" alt="Home on a DMR channel"> | <img src="cards-inicio-fm.png" width="200" alt="Home on an FM channel"> | <img src="cards-vfo.png" width="200" alt="FM VFO"> | <img src="cards-rx-dmr.png" width="200" alt="Receiving a DMR call"> |

| Transmitting | Dual watch | Main menu | Settings |
|---|---|---|---|
| <img src="cards-tx.png" width="200" alt="Transmitting"> | <img src="cards-doble-escucha.png" width="200" alt="Dual watch with channel B receiving"> | <img src="cards-menu.png" width="200" alt="Main menu as rows"> | <img src="cards-ajustes.png" width="200" alt="Settings list"> |

## Digital modes

Each mode has its color: DMR green, P25 blue, NXDN amber, YSF purple, D-STAR cyan, M17 pink and FM gray. Below the
frequency come each mode's own data (NAC, RAN, DG-ID, CAN…) and, while receiving, the caller's callsign or ID.

| | P25 | NXDN | YSF | D-STAR | M17 |
|---|---|---|---|---|---|
| Classic Refined | <img src="refined-p25.png" width="150" alt="Receiving P25"> | <img src="refined-nxdn.png" width="150" alt="Receiving NXDN"> | <img src="refined-ysf.png" width="150" alt="Receiving YSF"> | <img src="refined-dstar.png" width="150" alt="Receiving D-STAR with a message"> | <img src="refined-m17.png" width="150" alt="Receiving M17"> |
| Cards | <img src="cards-p25.png" width="150" alt="Receiving P25"> | <img src="cards-nxdn.png" width="150" alt="Receiving NXDN"> | <img src="cards-ysf.png" width="150" alt="Receiving YSF"> | <img src="cards-dstar.png" width="150" alt="Receiving D-STAR with a message"> | <img src="cards-m17.png" width="150" alt="Receiving M17"> |

## Other themes

The styles follow the theme chosen in **Settings → Display → Theme**. With the light theme:

| Classic Refined | Cards |
|---|---|
| <img src="refined-tema-claro.png" width="200" alt="Classic Refined with the light theme"> | <img src="cards-tema-claro.png" width="200" alt="Cards with the light theme"> |

With the Night, Black/orange and High contrast themes, the mode labels use the theme's single color.

## Details

- **Same functions:** only the drawing changes. The keys, the menus and each mode's information are Factory Classic's.
  Some special screens (DMR calls with an alias, trunked systems, emergency) keep their usual layout, with the style's
  palette.
- **Memory:** the full build grows 2,996 bytes of flash (from 92.05 % to 92.38 %) and 8 bytes of RAM. The UI task's
  stack doesn't change. No fonts or images are added.
- **Palette:** the display takes 16 colors at once, and four are kept for anti-aliasing the letters. So each style uses
  at most about ten solid colors per screen.
- **Status bar:** both styles draw their own, so the *Filled status bar* option is dimmed while they are on.

## Build and try

The code is in [`integration/current/panel-styles.patch`](../../integration/current/panel-styles.patch), which
`tools/build_current.py` applies when building:

```sh
python3 tools/build_current.py
```

The image is left in `build/current/build/dm32/rfoundry_dm32.bin`. To install it, use the **Use my own firmware build**
option of the [web flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/) with the backup turned on.

To see the screens in the simulator without flashing the radio:

```sh
make -C build/current/tests/host uiSimClassic check-classic-ui
build/current/tests/host/uiSimClassic --geom 240x320i10x5 --scale 2 --script "style:4" --out refined.png
build/current/tests/host/uiSimClassic --geom 240x320i10x5 --scale 2 --script "style:5 ok" --out cards-menu.png
```

`style:4` is Classic Refined and `style:5` is Cards. More technical details in [docs/classic-ui.md](../classic-ui.md).
