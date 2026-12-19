# DM32-NK — multimode firmware for the Baofeng DM-32UV

**English** · [Español](LEEME.md)

Open firmware for the **Baofeng DM-32UV**:

- **Voice:** DMR, P25, NXDN, YSF, M17, D-STAR and FM. **Receive only:** dPMR, AM and broadcast FM with RDS.
- **Data, receive only:** ACARS (aircraft), AIS (ships) and POCSAG (pagers).

This repository is **EA1NK**'s line, with features of its own and only two visual styles, to make room for the rest.

> Experimental firmware. Use it at your own risk, on frequencies you are licensed for, and with a backup of your radio.
> AES-256 is only for systems authorized to encrypt, not for the amateur bands.

## What this line adds

| | |
|---|---|
| <img src="docs/capturas/ais.png" width="200" alt="List of ships received over AIS"> | **Ships over AIS.** One row for each ship, with its name or MMSI, distance and bearing. Open one for its position, speed, destination and callsign. It listens on 161.975 and 162.025 MHz, one or both in turn.<br><br>**Tools > AIS** · [How to use it](docs/ais.md) · Tested with a test signal, not yet with real ships. |
| <img src="docs/capturas/acars.png" width="200" alt="List of ACARS messages"> | **Aircraft messages over ACARS.** The last eight, with the aircraft, flight and type, and each one whole when opened. Keys 1 to 4 tune the frequencies used in Europe.<br><br>**Tools > ACARS** · Tested with real aircraft. Some messages are lost when the signal is weak. |
| <img src="docs/capturas/pocsag.png" width="200" alt="List of pager messages received"><br><img src="docs/capturas/pocsag-mensaje.png" width="200" alt="A pager message opened"> | **Pager messages (POCSAG)**, such as DAPNET's, at 512, 1200 and 2400 bit/s. The last eight by their text; each one opens whole, with its number, function and speed. Lost characters show as "?". Key 1 tunes 439.9875 MHz. Receive only.<br><br>**Tools > POCSAG** · Tested with a test signal, not yet with real pager transmitters. |
| <img src="docs/capturas/fm-radio3.png" width="200" alt="Radio 3 with its name, level, program type and text"> | **Broadcast FM with full RDS.** The station's name in large type, the signal level, the program type and RadioText with accented letters. Damaged data no longer clears the screen.<br><br>Tested with real stations. |
| <img src="docs/capturas/fm-af.png" width="200" alt="The radio has moved to 88.500 MHz by itself"> | **Follows the station (AF).** When the signal fades, the radio moves by itself to another frequency of the same program.<br><br>**Settings > Talk & listen > Follow station (AF)** · Off by default. Tested on the bench, not yet on the move. |
| <img src="docs/capturas/fm-trafico.png" width="200" alt="Traffic news on the screen"> | **Traffic news and alarms.** The radio shows when traffic news is on. If another station of the group has it, the radio goes there and comes back afterwards (TA, EON and the PTY 31 alarm).<br><br>**Settings > Talk & listen > RDS alerts** |
| <img src="docs/capturas/menu.png" width="200" alt="Main menu as a grid"> | **Classic Refined and Cards.** Two styles drawn on panels: the mode in its color, green while receiving and red while transmitting. Classic Refined shows the main menu as a grid.<br><br>**Settings > Display > Visual style** · [More captures (in Spanish)](docs/estilos/README.md) |

*Captures taken from a DM-32UV. The ACARS, AIS, POCSAG, AF and traffic ones use test signals and invented data.*

Also:

- **Faster display:** a full screen in about 18 ms instead of 133 ms (HenriVSL's work).
- **P1 and P2 reach the VFO**, the GPS pages and the APRS stations heard, past the last zone.
- **APRS symbol and comment** set on the radio, in **Tools > APRS**.
- **Text messages from Yaesu radios** (Group Monitor) are announced and kept in **Messages**. Quick replies
  ("OK", "On my way") go back over YSF: an FT1D shows them. The radio says when one arrives, from
  the acknowledgment the FT1D sends; that notice is not yet tried on the air.
- **AUTO shows the call it receives**: who calls, whom, and the rest of the mode's data, also in DMR and dPMR.
- **AUTO fixed:** beeps, alerts and volume work while it listens, and it resumes by itself after a change of frequency.
- **P25 trunking:** a call without voice ends properly and keeps the hold on the talkgroup.
- **Monitor** in Frequency Scan.
- **Recent on every digital mode**, with your own calls (jeffgus's work).
- **Positions requested over DMR** shown in the format you chose: degrees, locator, UTM or MGRS (DISKONNECTD-DEV's work).
- **Hotspot with Pi-Star:** with `RFLevel` at 100 % the radio uses its own power setting, not full power (from RadioFoundry).
- **RadioFoundry's fixes** to DMR, busy channel lockout, APRS and satellites.
- **10 KB of flash saved in calculations**, without removing features.

## Checked against the standards

The digital modes were compared with their published standards (ETSI, TIA, NXDN Forum, Yaesu and M17). What changed:

| Mode | Change | Standard |
|---|---|---|
| NXDN48, NXDN96 and dPMR | **Less noise in reception.** The receiver uses the filter the standard defines, instead of a generic one. In simulation it decodes the same with a signal about 5 dB weaker in NXDN48, 4 dB in dPMR and 2 to 3 dB in NXDN96 | NXDN TS 1-A 3.5, ETSI TS 102 658 14.2 |
| dPMR | Shows who calls, the number or group called, the channel code and emergency calls, and keeps the call in Recent | ETSI TS 102 658 5.2, 6.1.5 and annex A |
| M17 | Shows the text and the position sent with the voice | M17 specification 3.2 |
| P25 and NXDN | Emergency calls are shown. In P25, calls with manufacturer code 01, which is also the standard one, are no longer ignored | TIA-102.AABF-A, NXDN TS 1-A 6.4 |
| YSF, WIRES-X | Nodes that send their position with the reply (the long form) are understood too; before, the radio acted as if they had not answered. Not yet tried with a real one | [RadioFoundry's YSF notes](https://radiofoundry.org/docs/spec/ysf-app) 5.2 |
| YSF | Shows the repeater or hotspot a call comes through and, in DN, the caller's distance or position | Yaesu's specification; the position, from [RadioFoundry's notes](https://radiofoundry.org/docs/spec/ysf-app) |

Already as the standards say: the deviation of every mode checked, P25's receive filter and how P25 handles damaged voice.

Still different: the radio's chip transmits P25, NXDN and M17 with its own pulse shape, which is close to the standard's but not
the same.

The NXDN48 filter was measured on the radio, with the same noisy test signal before and after: from 1344 to 1856 voice frames
received, of about 2400. Every other change above is tested on the radio with generated signals, also with the VFO in
AUTO for DMR, dPMR and YSF. With other makers' radios: YSF from a Yaesu FT1D, with its GPS position, and DMR simplex from a Radtel
RT4D, both also in AUTO.

## What was removed to free space

The radio's flash was **99.6 %** full and nothing more would fit. Options about looks were removed. It is now at
**95.6 %**, with about **39 KB free** for new features:

| Removed | What takes its place |
|---|---|
| The ten **Bubble** styles, Pink, RadioFoundry, Centered Home, Factory Classic and Factory Centered | **Classic Refined** and **Cards** |
| The **photo** on the start and PC Loader screens | RadioFoundry's screen, with your two lines of text |
| The **Large channel name** option, which only worked in the Pink style | – |

No mode, band or tool was removed. If you used one of the removed styles, the radio changes to Classic Refined. Channels and
the other settings stay as they are.

Do you prefer every style? They are in the [`todos-los-temas`](../../tree/todos-los-temas) branch.

## Modes

| Mode | Available |
|---|---|
| DMR | Tier II and Tier III trunking, RX and TX |
| P25 | Phase 1, conventional and trunked, RX and TX |
| NXDN48 and NXDN96 | Conventional and Type-C trunking |
| YSF | V/D-1, DN and VW, with WIRES-X and its room list and search |
| M17 | Voice with Codec 2. Experimental |
| D-STAR | DV in the VFO and in memories. Experimental |
| dPMR | Mode 1 voice, receive only. Experimental |
| FM, AM and broadcast FM | AM and broadcast FM are receive only |
| ACARS, AIS and POCSAG | Data, receive only, in **Tools** |

## Install

1. Build the image (below). This repository does not publish binaries.
2. Put the radio in update mode: with it off, hold **PTT + SK1** while switching it on (green LED).
3. Open the [web flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/) in Chrome or Edge and choose **Use my own
   firmware build**, with the `.bin` and its `.json`.
4. When it finishes, switch the radio off and on.

The flasher makes a backup and takes the AMBE+2 codec (DMR and NXDN voice) **from your own radio**. That codec belongs to DVSI
and Baofeng and **is not distributed here**. FM, AM and P25 work without it.

**Channels and contacts** are programmed with the
[web codeplug editor](https://donttellmeimcute.github.io/dm32-web-cps-flasher/en/codeplug/). This line stays compatible with
it, and the tests of its protocol are part of every check.

## Build

On Linux, macOS or WSL, with the C-SKY toolchain ([how to set it up](docs/build.md)):

```sh
sh tools/fork/check.sh      # builds from scratch and runs every test
sh tools/fork/package.sh    # leaves the .bin and its .json in build/release-local/
```

`python3 tools/build_current.py` builds without packaging; `--help` lists the modules that can be left out. The languages
included are English and Spanish.

The base is [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry), at the commit pinned in `tools/build_current.py`,
plus the patches in `integration/current/`.

## Documentation

- [User guide](docs/user-guide.md) · [Usage guide in Spanish](docs/guia.md)
- [AIS](docs/ais.md) · [The radio as a hotspot](docs/radio-as-hotspot.md)
- [Building](docs/build.md) · [Recovery](docs/recovery.md) · [Licenses and provenance](docs/licenses.md)

## Credits and license

- **[RadioFoundry](https://github.com/RadioFoundry/RadioFoundry)**: The RadioFoundry Authors (MIT; notices kept).
- **[Open25-DM32](https://github.com/tylerwatt12/Open25-DM32)**: tylerwatt12 (KD8ZMM).
- **[DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25)**: **lyra XE1POC**. This line starts from that work: the
  digital modes on the DM-32UV, AM, extended receive, AES-256, the editor and flasher, and the decoder ACARS is based on.
- **HenriVSL**: the fast display bus.
- **9V1BF**, **jeffgus**, **DISKONNECTD-DEV**, **na7q**, **Arielfoever**, **Jim Ancona (N1ADJ)** and the **M17 Project**: D-STAR, M17 and other
  contributions.

The project is distributed under [GPL-3.0-or-later](LICENSE) unless a file says otherwise (RadioFoundry's code is MIT). The
origin of each source: [docs/licenses.md](docs/licenses.md).
