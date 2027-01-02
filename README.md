# DM32-NK — multimode firmware for the Baofeng DM-32UV

**English** · [Español](LEEME.md)

Open firmware for the **Baofeng DM-32UV**, by **EA1NK**: eight digital and analog voice modes, TETRA receive, pagers,
aircraft and ships, in a radio that costs a fraction of any one of the radios it stands in for.

<p align="center">
<a href="https://ea1nk.github.io/DM32-NK-CPS/en/flash/"><b>⚡ Flash it from the web</b></a> ·
<a href="https://ea1nk.github.io/DM32-NK-CPS/en/codeplug/"><b>📋 Codeplug editor</b></a> ·
<a href="../../releases"><b>📦 Releases</b></a> ·
<a href="https://ea1nk.github.io/DM32-NK-CPS/"><b>🌐 Site</b></a>
</p>

<p align="center">
<img src="docs/capturas/arranque.png" width="160" alt="The DM32-NK start-up screen">
<img src="docs/capturas/tetra.png" width="160" alt="TETRA receive screen">
<img src="docs/capturas/yaesu-mensaje.png" width="160" alt="Messages with one from a Yaesu radio">
<img src="docs/capturas/smart-nav.png" width="160" alt="The compass pointing at an APRS station">
</p>

- **Voice:** DMR, NXDN, YSF, M17, D-STAR, dPMR and FM, plus P25 in the normal image. **Receive only:** TETRA in the EU
  image, AM, and broadcast FM with RDS. The experimental **all-in-one** image has P25 and TETRA together.
- **Data:** ACARS (aircraft), AIS (ships), and POCSAG, FLEX and ERMES (pagers), received; **POCSAG pages sent** from the
  radio ([measured on the air](docs/pocsag-transmit.md)); APRS with iGate and digipeater.

**Contents:** [Seven radios in one](#all-in-one-seven-radios-in-one) · [Choose your image](#three-images-normal-p25-eu-and-all-in-one) · [Install](#install) · [Highlights](#highlights) · [Learn more](#learn-more) · [Credits and license](#credits-and-license)

## All-in-one: seven radios in one

The experimental **all-in-one** image turns one DM-32UV into what would take seven commercial radios, **pushing the
flash to the limit** (about 4 KB left). Eight voice modes, receive and transmit:

| Mode | The radio it stands in for |
|---|---|
| YSF (C4FM) and FM | Yaesu FT1D |
| D-STAR | Icom ID-92 |
| DMR | Hytera PD785 |
| dPMR | Kenwood NX-220E dPMR |
| NXDN | Icom IC-F3161D |
| M17 | Connect Systems CS7000 M17 |
| P25 Phase 1 | Motorola XTS 2500 |

On top of that: **TETRA** receive, **APRS** with iGate and digipeater, **POCSAG** paging sent (DAPNET compatible) and
received with **FLEX** and **ERMES**, **ACARS** and **AIS**. Its own web flasher and codeplug editor. The normal and EU
images stay, with room to spare: [what each image has](#three-images-normal-p25-eu-and-all-in-one).

## Three images: normal (P25), EU and all-in-one

The radio has 880 KB of flash. The normal and EU images differ only in P25 against TETRA; everything else is in both.
The **all-in-one** image has both, **pushing the flash to the limit**: about 4 KB are left, so it is
**experimental**, and a later release may come without it if a change no longer fits. Satellite tracking is in none: it
only predicted passes, without correcting the Doppler on both receivers, and its room went to the rest.

| | Normal (P25) | EU | All-in-one (experimental) |
|---|:---:|:---:|:---:|
| DMR Tier II and Tier III (trunking), SMS, GPS, privacy and AES | ✅ | ✅ | ✅ |
| NXDN48 and NXDN96, status calls, data, scrambler and AES | ✅ | ✅ | ✅ |
| dPMR Mode 1, receive and transmit, keypad dialling | ✅ | ✅ | ✅ |
| YSF (DN and VW), Group Monitor, messages, WIRES-X | ✅ | ✅ | ✅ |
| M17 and D-STAR, receive and transmit | ✅ | ✅ | ✅ |
| FM with tones, DTMF and MDC1200; AM; broadcast FM with RDS | ✅ | ✅ | ✅ |
| APRS (AFSK and DMR), iGate, Smart Navigation | ✅ | ✅ | ✅ |
| ACARS, AIS, POCSAG, FLEX and ERMES received; POCSAG sent | ✅ | ✅ | ✅ |
| Hotspot (MMDVM), network over USB | ✅ | ✅ | ✅ |
| **P25** Phase 1, conventional and trunked | ✅ | ❌ | ✅ |
| **TETRA** receive, TMO and DMO, with statuses and text messages (SDS) | ❌ | ✅ | ✅ |
| Flash left free | about 55 KB | about 45 KB | about 4 KB |
| Image name | `rfoundry-dm32-<version>.bin` | `…-eu.bin` | `…-universal.bin` |

**Why:** P25 is the public safety standard of the Americas and is hardly heard in Europe. TETRA is Europe's
professional standard. Each of the two main images gives up the one its user won't hear: choose it by where you live.
Take the all-in-one if you want both and accept an image with little room left for what comes next.

TETRA's voice needs ETSI's tables, which can't be redistributed: the web flasher adds them in your browser.
[How, and the other ways](docs/nk/tetra-voice.md).

> [!WARNING]
> **Legal notice. Read it before transmitting.**
>
> - **You are responsible** for every transmission made with this firmware, and for following your country's rules.
> - The radio transmits only within its factory ranges, **136-174 MHz and 400-480 MHz**. Nothing is unlocked beyond
>   them: 220-230 MHz is receive only.
> - **Radio amateurs:** only on the bands and modes your licence allows. Encryption (AES, DES, the DMR and NXDN
>   scramblers) is not allowed on the amateur bands.
> - **dPMR on PMR446 (446.0-446.2 MHz) is not legal with this radio**, not even at 0.5 W. PMR446 and other
>   licence-free services need type-approved equipment with a fixed antenna, and the DM-32UV is not approved for them.
> - **Professional and business frequencies** need a licence and type-approved equipment. This firmware is not
>   type-approved for any service.
> - The [measurements](docs/nk/standards.md#measurements-with-a-hackrf) are for information only. They are not a type approval.
> - Experimental firmware with no warranty (GPL). Keep a backup of your radio.

## Install

1. Connect the programming cable to the computer and to the radio.
2. Open the **[DM32-NK web flasher](https://ea1nk.github.io/DM32-NK-CPS/en/flash/)** in Chrome or Edge and choose
   **Install** (or **Update** on a radio that already runs it). It offers the images of the latest
   [release](../../releases), **Standard · P25**, **EU · TETRA** or the **all-in-one** (experimental), and checks their size and SHA-256 before writing.
3. Follow the steps on the page. The first time, it asks you to switch the radio off and then on **without holding any
   key**: the screen stays black while it saves the backup and takes the codec. With DM32-NK already installed, there is
   no key to press.
4. When it finishes, switch the radio off and on.

> **Do not start with PTT + SK1 (green LED).** That is Baofeng's update mode: it erases the firmware and the codec, and
> allows no backup. Use it only if the flasher offers it because the other way fails.

An image you built yourself, or one from an older release: in the same flasher, **Use my own firmware build**, with the
`.bin` and its `.json`.

The flasher makes a backup and takes the AMBE+2 codec (the voice of DMR, NXDN, dPMR and YSF DN) **from your own radio**. That
codec belongs to DVSI and Baofeng and **is not distributed here**. FM, AM, P25, YSF VW, D-STAR and M17 work without it.

**Channels, contacts and settings** are programmed with the
**[DM32-NK codeplug editor](https://ea1nk.github.io/DM32-NK-CPS/en/codeplug/)**, which also edits what is DM32-NK's own:
dPMR channels, and each mode's settings (POCSAG, NXDN status, D-STAR, M17, dPMR). This line stays compatible with
[lyra's codeplug editor](https://donttellmeimcute.github.io/dm32-web-cps-flasher/en/codeplug/) too, and the tests of its
protocol are part of every check.

## Highlights

| | |
|---|---|
| <img src="docs/capturas/yaesu-mensaje.png" width="150" alt="Yaesu messages"> | **Talks to Yaesu, Icom and Kenwood radios.** YSF messages, Group Monitor and WIRES-X; D-STAR with the Icom ID-92's functions; NXDN status calls and texts; dPMR with keypad dialling. |
| <img src="docs/capturas/tetra-busqueda.png" width="150" alt="TETRA cell search"> | **TETRA receive** (EU and all-in-one): networks and direct mode, statuses and text messages, voice once ETSI's tables are added. |
| <img src="docs/capturas/pocsag.png" width="150" alt="Pager messages"> | **Pagers both ways:** POCSAG sent from the radio (DAPNET compatible), POCSAG, FLEX and ERMES received. |
| <img src="docs/capturas/ais.png" width="150" alt="AIS ships"> | **Aircraft and ships:** ACARS messages and AIS ships, with Smart Navigation's compass to any of them. |
| <img src="docs/mediciones/dpmr-filtro/final.png" width="150" alt="dPMR spectrum"> | **Measured, not guessed:** every mode checked against its standard, and the transmitter measured on the air with a HackRF. |
| <img src="docs/capturas/fm-radio3.png" width="150" alt="Broadcast FM with RDS"> | **Broadcast FM with full RDS:** station name, RadioText, traffic news and alternative frequencies. |

Everything, screen by screen: **[features](docs/nk/features.md)**.

## Learn more

| Page | What is in it |
|---|---|
| **[Features](docs/nk/features.md)** | The philosophy, how DM32-NK differs from the factory firmware, RadioFoundry and lyra's line, and every feature with its screen |
| **[Standards and measurements](docs/nk/standards.md)** | Each mode and the standard used to check it, what was changed to follow them, and the HackRF measurements |
| **[Compared with commercial radios](docs/nk/comparisons.md)** | Yaesu FT1D, Icom ID-92 and IC-F3161D, Kenwood NX-3220 and NX-220E dPMR, Motorola XTS 2500, Hytera PD785 |
| **[TETRA voice](docs/nk/tetra-voice.md)** | Adding ETSI's tables: in the flasher, from a release, or when building |
| **[Building](docs/nk/building.md)** | Building and packaging the images yourself |

- [User guide](docs/user-guide.md) · [Usage guide](docs/usage-guide.md)
- [AIS](docs/ais.md) · [TETRA receive](docs/tetra-receive.md) · [Why TETRA can't be transmitted](docs/tetra-tx-limits.md) · [dPMR transmit filter](docs/dpmr-tx-filter.md) · [The radio as a hotspot](docs/radio-as-hotspot.md)
- [Measurements with a HackRF](docs/mediciones/README.md) · [VDL2: why it does not decode on this radio](docs/vdl2-limits.md)
- [POCSAG pages from the radio](docs/pocsag-transmit.md) · [Flash and RAM of each change on 2026-12-29](docs/sizes-2026-12-29.md): the language tables and the debug link's formats byte-pair coded, 31 KB less; the 2026-12-30 code review · [Flash: the changes of 2027-01-01](docs/sizes-2027-01-01.md): 3.8 KB less in the all-in-one, nothing left out · [Flash: accented letters, 2027-01-02](docs/sizes-2027-01-02.md): 7.8 KB less in every image
- [Visual styles](docs/estilos/styles.md)
- [Toolchain set-up](docs/build.md) · [Recovery](docs/recovery.md) · [Licenses and provenance](docs/licenses.md)

## Credits and license

- **[RadioFoundry](https://github.com/RadioFoundry/RadioFoundry)**: The RadioFoundry Authors (MIT; notices kept).
- **[Open25-DM32](https://github.com/tylerwatt12/Open25-DM32)**: tylerwatt12 (KD8ZMM).
- **[DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25)**: **lyra XE1POC**. This line starts from that work: the
  digital modes on the DM-32UV, AM, extended receive, AES-256, the editor and flasher, and the decoder ACARS is based on.
- **HenriVSL**: the fast display bus.
- **9V1BF**, **jeffgus**, **DISKONNECTD-DEV**, **na7q**, **Arielfoever**, **Jim Ancona (N1ADJ)** and the **M17 Project**: D-STAR, M17 and other
  contributions.

The project is distributed under [GPL-3.0-or-later](LICENSE) unless a file says otherwise (RadioFoundry's code is MIT;
EA1NK's dPMR work is [AGPL-3.0-only](LICENSES/AGPL-3.0-only.txt)). The
origin of each source: [docs/licenses.md](docs/licenses.md).
