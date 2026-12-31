# DM32-NK — multimode firmware for the Baofeng DM-32UV

**English** · [Español](LEEME.md)

Open firmware for the **Baofeng DM-32UV**, by **EA1NK**.

**Flash it from the web: [DM32-NK web flasher](https://ea1nk.github.io/DM32-NK-CPS/en/flash/)** · [codeplug editor](https://ea1nk.github.io/DM32-NK-CPS/en/codeplug/) · [site](https://ea1nk.github.io/DM32-NK-CPS/)

- **Voice:** DMR, NXDN, YSF, M17, D-STAR, dPMR and FM, plus P25 in the normal image. **Receive only:** TETRA in the EU
  image, AM, and broadcast FM with RDS. The experimental **all-in-one** image has P25 and TETRA together.
- **Data:** ACARS (aircraft), AIS (ships), and POCSAG, FLEX and ERMES (pagers), received; **POCSAG pages sent** from the radio ([measured on the air](docs/pocsag-transmit.md)).

## All-in-one: seven radios in one

The experimental **all-in-one** image turns one DM-32UV into what would take seven commercial radios, **pushing the
flash to the limit** (under 100 bytes left). Eight voice modes, receive and transmit:

| Mode | The radio it stands in for |
|---|---|
| YSF (C4FM) and FM | Yaesu FT1D |
| D-STAR | Icom ID-92 |
| DMR | Hytera PD785 |
| dPMR | Kenwood TK-3601DE |
| NXDN | Icom IC-F3161D |
| M17 | Connect Systems CS7000 M17 |
| P25 | Kenwood NX-5300 |

On top of that: **TETRA** receive, **APRS** with iGate and digipeater, **POCSAG** paging sent (DAPNET compatible) and
received with **FLEX** and **ERMES**, **ACARS** and **AIS**. Its own web flasher and codeplug editor. The normal and EU
images stay, with room to spare: [what each image has](#three-images-normal-p25-eu-and-all-in-one).

## Philosophy

Few features, but ones that work and are useful. Each one is:

- **checked against its published standard** (ETSI, TIA, ITU, NXDN Forum, JARL, M17), not only against another radio or
  a decoder, and where this firmware differs from the standard, it says so;
- **measured on the air** when it transmits, with the measurements published along with their limits;
- **tested on the radio** before it comes here. What has only been tried with generated signals, or on the PC, says so.

Voice comes first: nothing that could make voice worse goes in to make room for something else. What is missing or still
to be tried is written down, not hidden. Development happens in a work repository; this one gets what has passed.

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
> - The [measurements](#measurements-with-a-hackrf) are for information only. They are not a type approval.
> - Experimental firmware with no warranty (GPL). Keep a backup of your radio.

**Contents:** [All-in-one: seven radios in one](#all-in-one-seven-radios-in-one) · [What makes it different](#what-makes-it-different) · [Three images: normal (P25), EU and all-in-one](#three-images-normal-p25-eu-and-all-in-one) · [TETRA voice: ETSI's tables](#tetra-voice-etsis-tables) · [Modes and the standards used to check them](#modes-and-the-standards-used-to-check-them) · [Measurements with a HackRF](#measurements-with-a-hackrf) · [What this line adds](#what-this-line-adds) · [Checked against the standards](#checked-against-the-standards) · [Compared with commercial radios](#compared-with-commercial-radios) · [Install](#install) · [Build](#build) · [Documentation](#documentation) · [Credits and license](#credits-and-license)

## What makes it different

| | Factory firmware | [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry) | lyra's [DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25), which this line starts from | DM32-NK |
|---|---|---|---|---|
| Voice modes | DMR, FM | DMR, P25 (Phase 1 and 2), NXDN, YSF, FM | DMR, P25, NXDN, YSF, M17, D-STAR, FM | lyra's, plus **dPMR** (receive and transmit) |
| How a change is checked | – | Host tests and bring-up records on each radio | RadioFoundry's tests | The same tests, plus **the published standard** of each mode, and **the transmitter measured on the air** with a HackRF, with the results [published](docs/mediciones/README.md) |
| TETRA | – | – | A separate receive-only profile | **EU image**: TETRA receive in place of P25, every other mode kept |
| Data receive (besides APRS, AM and broadcast FM) | – | – | ACARS | ACARS, **AIS, POCSAG, FLEX, ERMES**; RDS with traffic news and AF; **POCSAG pages sent** too |
| Messages | DMR SMS | DMR SMS, APRS | DMR, APRS | Also **Yaesu (YSF) messages**, Group Monitor, NXDN status, call alert and texts, D-STAR TX messages, M17 text, **POCSAG pages**, TETRA statuses and texts (EU image) |
| D-STAR | – | – | DV | Also the **Icom ID-92's functions**: calls heard, quick reply, DSQL, CSQL, pocket beep, EMR, BK |
| Languages | Factory | English and Spanish by default; Italian, French, Portuguese and Chinese can be built | Several | **English and Spanish**, and **two styles** (Classic Refined, Cards), to make room for the rest |
| Releases | Baofeng | From its project | Every commit | **By hand**, once a change is tested on the radio |

*RadioFoundry's column is its DM-32UV default build ([feature matrix](https://github.com/RadioFoundry/RadioFoundry/blob/main/docs/feature-matrix.md), 2026-12-24); lyra's, that repository in December 2026.*

## Three images: normal (P25), EU and all-in-one

The radio has 880 KB of flash. The normal and EU images differ only in P25 against TETRA; everything else is in both.
The **all-in-one** image has both, **pushing the flash to the limit**: under 100 bytes are left, so it is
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
| Flash left free | about 51 KB | about 33 KB | under 100 bytes |
| Image name | `rfoundry-dm32-<version>.bin` | `…-eu.bin` | `…-universal.bin` |

**Why:** P25 is the public safety standard of the Americas and is hardly heard in Europe. TETRA is Europe's
professional standard. Each of the two main images gives up the one its user won't hear: choose it by where you live.
Take the all-in-one if you want both and accept an image with no room left for what comes next.

## TETRA voice: ETSI's tables

TETRA's voice codec is defined in **ETSI EN 300 395-2**. Decoding it needs tables that ETSI publishes with that
standard. They are **ETSI's copyright and may not be redistributed**, so no image published here carries them: the EU
and all-in-one images receive TETRA's signalling, groups and cells, and play the voice only once the tables are added.

Add them on your own computer, for your own radio:

- **In the web flasher:** in the [DM32-NK web flasher](https://ea1nk.github.io/DM32-NK-CPS/en/flash/), choose
  **EU · TETRA** (or the all-in-one), open **TETRA voice (optional)** and pick ETSI's ZIP. The tables go into the image in your browser:
  nothing is uploaded, and the result goes straight to the radio.
- **From the release, no build:** download the EU or all-in-one image (its `.bin` and `.json`), `tetra_tables.py` and
  `tetra_voice.py` from the release, and ETSI's ZIP of **EN 300 395-2 V1.3.3** (`en_30039502v010303p0.zip`, from
  ETSI's site; read its terms first). Put the five files in one folder and run `python3 tetra_voice.py` there. It
  writes `con-voz/` with the image, its `.json` with the new SHA-256 and a new `SHA256SUMS`, and stops with an error
  if the tables did not go in. Flash the `.bin` and `.json` in `con-voz/` with the web flasher.
- **When building:** download the ZIP of **EN 300 395-2 V1.3.3** from ETSI (`en_30039502v010303p0.zip`), build the EU
  image and fill them in:

  ```sh
  sh tools/fork/package_eu.sh
  python3 build/eu/tools/tetra_tables.py en_30039502v010303p0.zip \
      --image build/release-local/eu/rfoundry-dm32-<version>-eu.bin -o mine-eu.bin
  ```

  The result changes about 8900 bytes. Its sha256 is no longer the one in the `.json`: put the new one there before
  flashing it as your own build. **Don't share that image.**

## Modes and the standards used to check them

| Mode | In this firmware | Standards used to check it |
|---|---|---|
| FM | 12.5 and 25 kHz, CTCSS and DCS, 1750 Hz tone, talkaround, MDC-1200 PTT ID | EN 300 113 for the transmitter (deviation, adjacent channel, transients, harmonics); the published MDC-1200 format |
| DMR | Tier II and Tier III trunking, receive and transmit, SMS, positions | ETSI TS 102 361-1 to -4; the burst timing and ramps, TS 102 361-1 10.2.3 |
| P25 (normal image) | Phase 1, conventional and trunked, receive and transmit | TIA-102.BAAA-B (air interface), TIA-102.AABF-A (link control), TIA-102.BABA (IMBE voice), TIA-102.AABC-E and AABD-B (trunking); the transmitter, TIA-102.CAAB-D ([measured](docs/mediciones/p25/README.md)) |
| NXDN | NXDN48 and NXDN96, conventional and Type-C trunking, data calls, status, alert and texts | NXDN TS 1-A (common air interface), and TS 1-B, 1-D and 2-B |
| YSF | V/D-1, DN and VW, WIRES-X, messages, Group Monitor, AMS | Yaesu's System Fusion specification and captures of a Yaesu FT1D |
| D-STAR | DV in the VFO and memories, the ID-92's functions | JARL STD 6.0 (the header flags 4.1.1, the code squelch 6.5) |
| M17 | Voice with Codec 2, text and position | M17 specification |
| dPMR | Mode 1 voice, receive and transmit; keypad dialling | ETSI TS 102 490 (with the transmit filter, 12.2.2, and annex A) and TS 102 658 |
| TETRA (EU image) | TMO and DMO receive, voice with ETSI's tables, statuses and text messages, direct mode through a gateway; no transmit ([why](docs/tetra-tx-limits.md)) | ETSI EN 300 392-2, EN 300 396-2, -3 and -5, EN 300 395-2, TS 100 392-15 |
| POCSAG | Receive and transmit, 512, 1200 and 2400 bit/s; pages to your RIC in Messages, answered there ([measurements](docs/pocsag-transmit.md)) | ITU-R M.584-2 |
| FLEX | Receive, its four speeds | No public standard: checked with real recordings and test signals |
| ERMES | Receive | ETSI ETS 300 133-2 and -4 |
| AIS | Receive | ITU-R M.1371 |
| ACARS | Receive | Checked with real aircraft |
| VDL2 | Out of the images since 2026-12-29: [it doesn't decode on this radio](docs/vdl2-limits.md) | ETSI EN 301 841-1 and -2, ICAO Annex 10 Vol. III, ICAO Doc 9776 |
| Broadcast FM | RDS: name, RadioText, program type, traffic news, AF | IEC 62106 |

## Measurements with a HackRF

The transmitter of every mode was measured over the air with a HackRF One: symbol levels and FSK error, occupied bandwidth,
adjacent channel, carrier offset, timing, transients and harmonics. The harmonics were compared with a type-approved
Yaesu FT1D in the same spot, and came out the same.

**[See the measurements and the technical analysis](docs/mediciones/README.md).**

> [!NOTE]
> They were made by the author in a home setup, **not in an accredited laboratory**, with an uncalibrated instrument.
> They are shown **for information only**: they are not a type approval nor a declaration of conformity.

## What this line adds

| | |
|---|---|
| <img src="docs/capturas/arranque.png" width="200" alt="The DM32-NK start-up screen: radio waves, DM32-NK, the callsign, and the credits to RadioFoundry and donttellmeimcute"> | **Its own start-up screen.** DM32-NK, the two lines of text you set (here the callsign), and the credits to RadioFoundry and lyra (donttellmeimcute), whose work this line builds on. The same screen shows in PC Loader, and **About** names DM32-NK.<br><br>**Settings > My radio > DMR ID, name, splash > Preview splash** shows it without restarting. A picture of your own can still replace it from the codeplug editor. |
| <img src="docs/capturas/yaesu-mensaje.png" width="200" alt="The list of messages with one from a Yaesu radio"> | **Text messages with Yaesu radios (YSF).** They are announced and kept in **Messages**, with who sent them and to whom. Answer with a quick reply, or write a new one to everyone or to a call sign, up to 80 characters. The radio says **"Delivered to"** when the other one confirms it, and confirms by itself those sent to you.<br><br>**Group Monitor** lists the Yaesu radios heard, with distance and bearing, and marks those out of range; the radio can announce itself in theirs (off by default). **AMS**: it answers in the mode heard, V/D-1, DN or VW.<br><br>**Messages > New Yaesu message** and **Messages > Group Monitor**, on a YSF channel · **Settings > Connections**: Answer Yaesu messages, Announce in Group Monitor, YSF answers in the mode heard · Tested with a Yaesu FT1D, in both directions. |
| <img src="docs/capturas/wiresx-nodo.png" width="200" alt="The WIRES-X screen with a node found"> | **WIRES-X rooms.** Find the node, browse or search its rooms, connect and disconnect from the radio. The work of lyra and jeffgus; this line adds the nodes that answer with their position.<br><br>**Quick > 9 WX** · Tested with a Pi-Star hotspot. The replies of Yaesu's own nodes are tested only with simulated ones. |
| <img src="docs/capturas/m17-texto.png" width="200" alt="An M17 call with its text on the screen"><br><img src="docs/capturas/dpmr-emergencia.png" width="200" alt="A dPMR emergency call to a group"> | **Calls say more.** The text and position sent with an M17 call, who calls whom in dPMR with its channel code, emergency calls in P25, NXDN and dPMR, and in YSF the repeater and how far the caller is. In AUTO too.<br><br>Tested with generated signals; the YSF position, with a Yaesu FT1D. |
| <img src="docs/mediciones/dpmr-filtro/final.png" width="200" alt="Spectrum of a dPMR transmission inside its 6.25 kHz channel"> | **dPMR transmit, with the standard's filter.** The radio sends dPMR with the root raised cosine pulse of ETSI TS 102 490, instead of the chip's near rectangle, which spilled into the next channel. Measured on the air: 3.88 kHz occupied bandwidth, the adjacent channels below the receiver's floor (−48 dB), about 1070 Hz at the outer symbols (1050 in the standard), and 50 of 50 frames decoded.<br><br>[The measurements](docs/dpmr-tx-filter.md) · Not yet tried against another maker's radio. Not approved for dPMR446. |
| <img src="docs/capturas/tetra.png" width="200" alt="TETRA receive screen, waiting for a call on a network"><br><img src="docs/capturas/tetra-busqueda.png" width="200" alt="The TETRA search listing the cells found, with their level"> | **TETRA receive, in the EU image.** P25 isn't used in Europe, so this image puts lyra's TETRA receiver in its place: TMO networks and DMO direct mode, open calls with voice, groups and the cell search. Statuses and text messages (SDS) sent in clear, on a network or in direct mode, go to **Messages** with the sender's and the destination's numbers; they are received only. TETRA can't be transmitted on this radio: [why](docs/tetra-tx-limits.md). The search measures every 12.5 kHz over ten bands from 380 to 470 MHz (this line adds 380-385 and 380-390), those below 400 MHz, and stored channels there, also with RX past bands off; the access channel's code corrects three errors. Everything else stays as in the normal image.<br><br>**VFO > Quick settings > 4 Mode > TETRA TMO / DMO** · [How to use it](docs/tetra-receive.md) · Voice needs ETSI's tables, which `tetra_voice.py` adds from ETSI's ZIP on your computer ([how](#tetra-voice-etsis-tables)); they are not distributed. Tested on a real cell. |
| <img src="docs/capturas/ais.png" width="200" alt="List of ships received over AIS"> | **Ships over AIS.** One row for each ship, with its name or MMSI, distance and bearing. Open one for its position, speed, destination and callsign. It listens on 161.975 and 162.025 MHz, one or both in turn.<br><br>**Tools > AIS** · [How to use it](docs/ais.md) · Tested with real ships and an aid to navigation (AtoN). |
| <img src="docs/capturas/smart-nav.png" width="200" alt="The compass pointing at an APRS station 3.5 km to the northwest"> | **Smart Navigation.** As on Yaesu radios: on an APRS station, a Group Monitor member or an AIS ship, P1 or P2 turn to a compass with an arrow to it, its distance and its bearing; north up when standing still, your course up when moving. **Backtrack** keeps three points (star, L1, L2) to be guided back to them.<br><br>A station's, member's or ship's details: **P1 / P2** · **Tools > Position > OK**: Backtrack, OK held saves the point · Tested on the radio with a generated APRS station; not yet on the move. |
| <img src="docs/capturas/acars.png" width="200" alt="List of ACARS messages"> | **Aircraft messages over ACARS.** The last eight, with the aircraft, flight and type, and each one whole when opened. Keys 1 to 4 tune the frequencies used in Europe.<br><br>**Tools > ACARS** · Tested with real aircraft. Some messages are lost when the signal is weak. |
| <img src="docs/capturas/pocsag.png" width="200" alt="List of pager messages received"><br><img src="docs/capturas/pocsag-mensaje.png" width="200" alt="A pager message opened"><br><img src="docs/capturas/ermes.png" width="200" alt="ERMES messages: one carried into the next batch, a long message joined, another network, transparent data, digits"><br><img src="docs/capturas/ermes-mensaje.png" width="200" alt="An ERMES message opened, with an n with tilde"><br><img src="docs/capturas/flex-mensaje.png" width="200" alt="A FLEX page at 3200 bit/s, four levels"> | **Pager messages: POCSAG, FLEX and ERMES.** POCSAG, such as DAPNET's, at 512, 1200 and 2400 bit/s, the three listened for at once: there is no rate to choose. A word with up to three weak bits is repaired from how sure each bit was, and a page heard again fills in the characters the first copy lost. FLEX in its four modes (1600/2, 3200/2, 3200/4 and 6400/4, the speed found from the frame) and ERMES (3125 bit/s, four levels) share the list. The last eight by their text; each one opens whole, with its number, function and speed. Lost characters show as "?". Receive only.<br><br>**Tools > POCSAG**: keys 1 POCSAG, 2 FLEX, 3 ERMES, on the frequency tuned; 1 held tunes DAPNET's 439.9875 MHz · Tested on the radio with test signals: FLEX's four modes and ERMES's cases above, whole; POCSAG, FLEX and ERMES also decode real recordings. No ERMES network is known on the air. |
| <img src="docs/capturas/fm-radio3.png" width="200" alt="Radio 3 with its name, level, program type and text"> | **Broadcast FM with full RDS.** The station's name in large type, the signal level, the program type and RadioText with accented letters. Damaged data no longer clears the screen.<br><br>Tested with real stations. |
| <img src="docs/capturas/fm-af.png" width="200" alt="The radio has moved to 88.500 MHz by itself"> | **Follows the station (AF).** When the signal fades, the radio moves by itself to another frequency of the same program.<br><br>**Settings > Talk & listen > Follow station (AF)** · Off by default. Tested on the bench, not yet on the move. |
| <img src="docs/capturas/fm-trafico.png" width="200" alt="Traffic news on the screen"> | **Traffic news and alarms.** The radio shows when traffic news is on. If another station of the group has it, the radio goes there and comes back afterwards (TA, EON and the PTY 31 alarm).<br><br>**Settings > Talk & listen > RDS alerts** |
| <img src="docs/capturas/menu.png" width="200" alt="Main menu as a grid"> | **Classic Refined and Cards.** Two styles drawn on panels: the mode in its color, green while receiving and red while transmitting. Classic Refined shows the main menu as a grid.<br><br>**Settings > Display > Visual style** · [More captures](docs/estilos/styles.md) |

*Captures taken from a DM-32UV. The M17, dPMR, ACARS, POCSAG, FLEX, ERMES, AF, traffic and Smart Navigation ones use test signals and invented data; the TETRA ones, a real network, with its frequencies and codes blurred.*

Also:

- **D-STAR with the Icom ID-92's functions:** emergency and break-in sent, automatic reply, FM detected on a DV channel, callsign and code squelch (DSQL, CSQL) and pocket beep, in **Settings > Modes > D-STAR**. Tested on the radio with generated calls and a HackRF; [the comparison with the ID-92](#d-star-icom-id-92-and-dm-32uv).
- **YSF DG-ID as the FT1D does it:** with a receive DG-ID set, a call on DG-ID 00 is shown but not played. Checked both ways with a Yaesu FT1D.
- **Clock:** set from the GPS, shown on the home screen and in Cards, with the UTC offset in **Settings > Display**. Hidden until it has been set (lyra's work).
- **VDL2 (aircraft): out of every image.** Beside an airport (2026-12-29) it decoded nothing. The decoder follows ETSI EN 301 841-2 and ICAO Doc 9776, but on the radio every frame fails its CRC: the DM-32UV reads data through its FM discriminator, whose demodulator compresses D8PSK's 180° steps until they read as ±135° steps of random sign (93 % of them wrong, measured with controlled bursts), far more than VDL2's Reed-Solomon code can correct. Its 2.1 KB of flash go to other things; the decoder and its tools stay in the tree. **[Why it can't be fixed for now](docs/vdl2-limits.md).**
- **NXDN positions both ways:** the radio sends its position after the voice when the channel has GPS on (lyra's work; it now carries the Message CRC the standard asks for), and reads the positions Icom radios send: the station shows in **APRS > Heard** as NX and its unit ID, with distance and the compass, and its details say NXDN. Other data calls are kept for study. Received on the radio from a generated signal in Icom's format; not yet from a real Icom.
- **NXDN status calls:** **Settings > Modes > NXDN** sends a radio check or your status (0-255) to a unit, and says whether it answered ("In range, status N" or "No answer" after 4 s). A radio check or status received shows on the screen, and **Answer radio check** (off by default, since the radio then transmits by itself) answers on its own. Data calls now go out as the standard asks: UDCH frames, then the release in FACCH2. Tested on the radio: a radio check and a status received from a generated signal, answered on its own, and its own radio check sent and decoded on the PC (request and release, CRC good). Not yet against a real Icom or Kenwood.
- **NXDN call alert and text messages:** **Call alert** in Settings > Modes > NXDN sends the paging status (0xD0) to the unit; one received rings and vibrates like a DMR call alert, and an emergency status is announced. Text messages of up to 80 characters go out as a data call; received ones land in **Messages** beside APRS and Yaesu ones (as NX and the unit), answered from there or with **New NXDN message** on an NXDN channel. Tested on the radio: an alert and a message received from generated signals, and its own alert and message sent and decoded on the PC. The standard leaves the text format to each maker, so how an Icom or Kenwood shows them is still to be seen.
- **Every way to write, in Messages:** besides APRS, Yaesu and NXDN, **New DMR message** on a DMR channel (a contact, then Message) and **D-STAR TX message** on a D-STAR channel (the text every transmission carries). **M17 TX text** (Settings > Modes > M17) goes with every M17 call, in the stream's metadata, up to 52 characters. Tested on the radio: the rows open where they should, and an M17 call recorded with the HackRF carries the text in its LSF.
- **POCSAG pages from the radio:** on an FM channel, **Messages > New POCSAG page** sends a page (ITU-R M.584-2) to the RIC you choose, at 512, 1200 or 2400 bit/s; **Settings > Modes > POCSAG** keeps your RIC, the destination, the rate and the function. Pages to your RIC also reach **Messages** and are answered there; PTT while a page goes out is refused with a beep. Measured on the air (2026-12-29): ±4.5 kHz, the three rates decoded on a PC, a page sent to the radio received and answered: [the measurements](docs/pocsag-transmit.md). Not yet read by a real pager.
- **FM rows in Settings > Modes > FM:** **CTCSS RX**, **CTCSS TX**, **DCS RX** and **DCS TX** (typed as in the channel editor: 885 = 88.5 Hz, 023 = D023N), **Width** (12.5/25 kHz) and **Talkaround**, for the channel or VFO in use, as Quick settings does; another channel takes its own again. The rows are on the radio; changing each value tested on the PC.
- **MDC-1200 PTT ID checked on air:** the burst at the start of a transmission, captured with the HackRF and decoded by an independent decoder and by the firmware's: sync, unit ID, CRC and parity all correct, 1200/1800 Hz, 173 ms. Peak deviation 786 Hz on 12.5 kHz: low, still to try with another MDC radio.
- **220-230 MHz is receive only:** the FM VFO no longer transmits there (outside the factory rating; DAB in Europe).
- **Cleaner DMR transmit on the DM-32UV:** the burst edges, with the modulator bias and modem setting measured by RadioFoundry.
- **YSF Group Monitor:** the Yaesu radios heard, with distance and bearing, in **Messages > Group Monitor**; the radio can announce itself in theirs every 15-19 s (off by default). Tested with a Yaesu FT1D.
- **YSF AMS:** the radio answers in the mode it heard, V/D-1, DN or VW; a mode chosen in Quick wins. **Settings > Connections**.
- **Faster display:** a full screen in about 18 ms instead of 133 ms (HenriVSL's work).
- **P1 and P2 reach the VFO**, the GPS pages and the APRS stations heard, past the last zone.
- **APRS symbol and comment** set on the radio, in **Tools > APRS**.
- **APRS digipeater:** **Tools > APRS > Digipeater** turns on the digipeater already in the firmware: **Fill-in** repeats
  WIDE1-1, **Wide** also WIDE2-N. It puts your callsign in the path, drops duplicates heard within 30 s and never
  repeats your own frames. Off by default; the row stays dimmed without a callsign or APRS receive. Tested on the radio
  (2026-12-30) with frames sent from a HackRF, each repeat decoded on the PC. **An unattended digipeater needs its own
  authorization in many countries, Spain included.**
- **FM squelch at level 1 no longer chatters** on a signal right at its threshold: one noise count now lies between
  opening and closing, where the DM-32UV had none (lyra's fix, issue #648). Same sensitivity.
- **AUTO shows the call it receives**: who calls, whom, and the rest of the mode's data, also in DMR and dPMR.
- **AUTO fixed:** beeps, alerts and volume work while it listens, and it resumes by itself after a change of frequency.
- **P25 trunking:** a call without voice ends properly and keeps the hold on the talkgroup.
- **Monitor** in Frequency Scan.
- **Recent on every digital mode**, with your own calls (jeffgus's work).
- **Positions requested over DMR** shown in the format you chose: degrees, locator, UTM or MGRS (DISKONNECTD-DEV's work).
- **Hotspot with Pi-Star:** with `RFLevel` at 100 % the radio uses its own power setting, not full power (from RadioFoundry).
- **RadioFoundry's fixes** to DMR, busy channel lockout and APRS, and after the base, adapted to this line: a settings change
  made while the radio is busy is kept and in force before the next PTT; a PTT held through a DMR data message keys at once;
  each DMR over starts with three superframes of the voice LC, so a radio that joins late shows the right caller; a DMR call
  that comes right after one cut off (a fade) no longer joins late and loses its first two seconds.
- **DM32-NK's own start-up screen**, with the credits to RadioFoundry and lyra; **About** says DM32-NK.
- **10 KB of flash saved in calculations**, without removing features.

## Checked against the standards

The digital modes were compared with their published standards (ETSI, ITU, TIA, NXDN Forum, Yaesu and M17). What changed:

| Mode | Change | Standard |
|---|---|---|
| NXDN48, NXDN96 and dPMR | **Less noise in reception.** The receiver uses the filter the standard defines, instead of a generic one. In simulation it decodes the same with a signal about 5 dB weaker in NXDN48, 4 dB in dPMR and 2 to 3 dB in NXDN96 | NXDN TS 1-A 3.5, ETSI TS 102 658 14.2 |
| dPMR | Shows who calls, the number or group called, the channel code and emergency calls, and keeps the call in Recent | ETSI TS 102 658 5.2, 6.1.5 and annex A |
| dPMR | **Keypad dialling.** Digits typed on a dPMR channel call a Common ID (ISF), or replace the last digits of your own CSF address (abbreviated dialling: with ID 2112345, 56 calls 2112356) | ETSI TS 102 490 annex A.3.4.1.2 |
| M17 | Shows the text and the position sent with the voice | M17 specification 3.2 |
| P25 and NXDN | Emergency calls are shown. In P25, calls with manufacturer code 01, which is also the standard one, are no longer ignored | TIA-102.AABF-A, NXDN TS 1-A 6.4 |
| YSF, WIRES-X | Nodes that send their position with the reply (the long form) are understood too; before, the radio acted as if they had not answered. Not yet tried with a real one | [RadioFoundry's YSF notes](https://radiofoundry.org/docs/spec/ysf-app) 5.2 |
| YSF | Shows the repeater or hotspot a call comes through and, in DN, the caller's distance or position | Yaesu's specification; the position, from [RadioFoundry's notes](https://radiofoundry.org/docs/spec/ysf-app) |
| TETRA (EU image) | The access assignment (AACH) is decoded by syndrome and corrects up to three wrong bits; the majority vote it had missed one in five single errors | ETSI EN 300 392-2, the Reed-Muller (30,14) code |
| TETRA (EU image) | **Statuses and text messages (SDS)** on a network and in direct mode, to Messages: simple and SDS-TL text in the 7-bit alphabet, Latin-1 or UCS-2; the frame check sequence checked; fragmented messages put back together. Checked on the radio with test signals | ETSI EN 300 392-2 14.7.1.10/11 and clause 29, EN 300 396-3 9.5.15/16 and 8.5.4 |
| TETRA (EU image) | **Direct mode through a gateway**: calls a radio asks of the gateway (DM-GSETUP, DM-GCONNECT, DM-GRELEASE), shown with who asked; short data with the gateway's addressing; messages longer than a burst put together on a gateway channel. Checked on the radio with test signals | ETSI EN 300 396-5 14.5, 14.7 |
| TETRA (EU image) | Stored TETRA channels from 380 to 400 MHz tune with RX past bands off: before, the radio refused the frequency and the channel never started. Checked on the radio | ETSI EN 300 392-2 |
| TETRA (EU image) | The search measures every 12.5 kHz, so cells 12.5 kHz off the 25 kHz raster are found: seven on the air where it found none | ETSI EN 300 392-2 and TS 100 392-15, the channel offsets |
| YSF | Group Monitor: the beacons and texts of Yaesu radios, with and without position, and our own beacon, as an FT1D sends them | [RadioFoundry's YSF notes](https://radiofoundry.org/docs/spec/ysf-app) 2-4 and captures of an FT1D |
| dPMR | **Transmit with the standard's pulse**, root raised cosine 0.2 at 2400 symbols/s: 3.88 kHz occupied, the adjacent channels below the receiver's floor ([the measurements](docs/dpmr-tx-filter.md)) | ETSI TS 102 490 12.2.2 |
| ERMES | **The synchronization word was 2 symbols off**, so a real batch only locked when every other symbol was perfect: a real recording now locks 40 batches where it locked 26. The paging category is read from its own bits (a text message read as tone-only before), digits use the standard's table (/, space, U, -, ., %), letters the ERMES alphabet (accents, Ñ, ¿, ¡), and the characters after a word past repair are still read. Also read now: a message that goes on in the next batch, a long message sent in parts (joined by its link counter), the longer last batch of a subsequence on any channel, messages for receivers of another network, and transparent data, in hexadecimal | ETSI ETS 300 133-2 tables B.1 and B.3, ETS 300 133-4 4.1, 5.2, 5.5 and 10.4-10.5 |
| POCSAG | Two copies of a page are combined only when every character both have agrees; before, two different messages to one number could mix | ITU-R M.584-2 |

Already as the standards say: the deviation of every mode checked, P25's receive filter and how P25 handles damaged voice,
in TETRA the rest of the air interface and the direct mode with repeaters and gateways (EN 300 392-2, EN 300 396-2 to -5), and
in POCSAG the code, the word layouts and both character sets (ITU-R M.584-2). Not shown in ERMES, as a pager's display
doesn't need them: remote programming, group pointers (CTAP) and the optional character sets.

Still different: the radio's chip transmits NXDN96 and M17 with its own pulse shape, which is close to the standard's but not
the same. NXDN48, dPMR and P25 go through this line's own filter, the standard's (P25: C4FM, [measured](docs/mediciones/p25/README.md)).

The NXDN48 filter was measured on the radio, with the same noisy test signal before and after: from 1344 to 1856 voice frames
received, of about 2400. Every other change above is tested on the radio with generated signals, also with the VFO in
AUTO for DMR, dPMR and YSF. With other makers' radios: YSF from a Yaesu FT1D, with its GPS position, and DMR simplex from a Radtel
RT4D, both also in AUTO.

## Compared with commercial radios

A Yaesu FT1D, an Icom ID-92, an Icom IC-F3161D, a Kenwood NX-3220/3320, two Kenwood dPMR radios (TK-3601DE and
NX-220E dPMR) and a Hytera PD785: what each does in YSF, D-STAR, NXDN, dPMR and DMR. ✅ yes · 🟡 in part · ❌ no. *On air* means tried on the air with a real
radio or hotspot; *bench* means tried only with generated signals or host tests.

### YSF: Yaesu FT1D and DM-32UV

| Feature | FT1D | DM-32UV | Notes on the DM-32UV |
|---|:---:|:---:|---|
| DN voice (V/D) | ✅ | ✅ | On air, with an FT1D |
| VW voice (Voice FR, full rate) | ✅ | ✅ | Also in the EU image |
| Analog FM on the same radio | ✅ | ✅ | |
| AMS (answers in the mode heard) | ✅ | ✅ | V/D-1, DN or VW; a mode chosen in Quick wins |
| Digital squelch (DG-ID) | ✅ | ✅ | For each channel. Checked both ways with an FT1D: only the same DG-ID plays; 00 and other codes don't |
| Your GPS position in DN calls | ✅ | ✅ | Sent opt-in; the caller's distance shown. On air, with an FT1D |
| Group Monitor list | ✅ | ✅ | With distance and bearing, and out-of-range marks. On air, with an FT1D |
| Group Monitor beacon (others see us) | ✅ | ✅ | Off by default |
| Text messages | ✅ | ✅ | To everyone or to a callsign, 80 characters, acknowledged both ways. On air, with an FT1D |
| Smart Navigation (compass to a station, backtrack) | ✅ | ✅ | The compass from APRS, Group Monitor and AIS, and Backtrack with three points |
| WIRES-X: connect, room list and search | ✅ | ✅ | On air with a Pi-Star hotspot; Yaesu's own nodes only simulated |
| WIRES-X news stations | ✅ | ❌ | |
| Pictures (camera microphone, Data FR) | ✅ | ❌ | Data FR is received, its pictures not shown |

### D-STAR: Icom ID-92 and DM-32UV

| Feature | ID-92 | DM-32UV | Notes on the DM-32UV |
|---|:---:|:---:|---|
| DV voice, receive and transmit | ✅ | ✅ | Software AMBE. On air, through a Pi-Star hotspot |
| Routing: MY, UR, RPT1, RPT2, CQCQCQ, echo | ✅ | ✅ | Set for each channel in the CPS |
| Callsign memories (UR and RPT lists) | ✅ | 🟡 | One route for each channel; any caller from the call log as UR |
| Quick reply to the last caller (RX→CS) | ✅ | ✅ | On air |
| Calls heard (RX history) | ✅ | ✅ | MY, UR, RPT1, RPT2 and time. On air |
| Repeater answers shown (UR?, RPT?) | ✅ | ✅ | Bench, with a generated answer |
| Emergency and break-in, received | ✅ | ✅ | Bench |
| Emergency and break-in, sent | ✅ | ✅ | **Settings > Modes > D-STAR**. Sent from the radio and decoded with a HackRF |
| Short messages (20 characters), sent and received | ✅ | ✅ | On air |
| Message memories (5 × 20 characters) | ✅ | ✅ | Bench |
| Automatic reply | ✅ | ✅ | **Settings > Modes > D-STAR > Auto reply**. The radio answered a generated call; its answer decoded with a HackRF |
| FM auto-detect on a DV channel | ✅ | ✅ | **Settings > Modes > D-STAR > FM detect**. On the radio, with a generated carrier |
| GPS position (GPS-A / D-PRS) | 🟡 | ✅ | The ID-92 needs an external GPS on its cable; the DM-32UV has its own |
| Digital callsign and code squelch (DSQL, CSQL) | ✅ | ✅ | **Settings > Modes > D-STAR**. Tested on the radio (TX and RX); not yet against an Icom |
| Pocket beep | ✅ | ✅ | With DSQL and CSQL. Tested on the radio |
| Low-speed data to a PC through the cable | ✅ | ❌ | Not planned (used by D-RATS) |

### NXDN: Icom IC-F3161D, Kenwood NX-3220/3320 and DM-32UV

The Icom needs its UT-119 / UT-126 board for any digital feature. ? = not confirmed in the maker's documents. The Kenwood
also does DMR.

| Feature | IC-F3161D | NX-3220/3320 | DM-32UV | Notes on the DM-32UV |
|---|:---:|:---:|:---:|---|
| Voice, NXDN48 and NXDN96 | ✅ | ✅ | ✅ | |
| RAN, group and unit calls, emergency | ✅ | ✅ | ✅ | |
| 15-bit scrambler | ✅ | ✅ | ✅ | |
| Position (GPS) | ❓ | ✅ | ✅ | Sent after the voice in Icom's format, and received in that format: on the radio, from a generated signal |
| Data calls received | ✅ | ✅ | 🟡 | Packets taken whole with their CRC, on the radio; Icom positions and plain texts read |
| Status messages | ✅ | ✅ | ✅ | Sent, received and answered. Tested on the radio with generated signals |
| Short data messages | ✅ | ✅ | 🟡 | Plain text as a data call, sent and received on the radio. Not yet against an Icom |
| Call alert / paging | ✅ | ? | ✅ | The paging status, sent and received. Tested on the radio with generated signals |
| Radio check | ✅ | ? | ✅ | Sent and answered (answering is off by default). Tested on the radio with generated signals |
| Remote stun, kill, monitor | ✅ | ? | ❌ | Fleet features: not planned |
| Trunking | ? | ✅ | 🟡 | Type-C; Type-D only listened to |
| MDC1200 (analog) | ? | ✅ | ✅ | PTT ID sent and decoded; checked on air with the HackRF |
| AES / DES encryption | ? | ✅ | ✅ | NXDN AES with a key loaded in the radio |
| Bluetooth, built-in motion sensor (man-down) | ❌ | ✅ | ❌ | |

### dPMR: Kenwood TK-3601DE, Kenwood NX-220E dPMR and DM-32UV

The TK-3601DE is a license-free PMR446 radio (446.0–446.2 MHz, 0.5 W). The NX-220E (VHF, so no 446 MHz) and its UHF
twin NX-320E are professional radios with Kenwood's dPMR firmware. Both are discontinued. ? = not stated in Kenwood's
documents.

| Feature | TK-3601DE | NX-220E dPMR | DM-32UV | Notes on the DM-32UV |
|---|:---:|:---:|:---:|---|
| Voice, Mode 1 (direct), AMBE+2, 6.25 kHz | ✅ | ✅ | ✅ | Transmit with the standard's filter, measured. Not yet tried against another maker's radio |
| Mode 2 (through a repeater) | ❌ | ✅ | ❌ | |
| The 32 dPMR446 channels | ✅ | ❌ | ✅ | Picked from the list in the codeplug editor, channel code automatic. **Not approved for PMR446** |
| Analog FM on the same radio | ✅ | ✅ | ✅ | |
| FM and dPMR on one channel, mode detected | ❌ | ✅ | ❌ | |
| Individual, group and all calls | ? | ✅ | ✅ | ISF (Common IDs) and CSF (seven digits, wildcard groups) |
| Channel code ("colour code") | ? | ✅ | ✅ | 0 to 63; plays only the channel's calls |
| Keypad dialling (Kenwood's "Dialing Enter", "Prefix Call") | ❌ | ✅ | ✅ | Abbreviated dialling of TS 102 490 annex A. Tested on the radio |
| Late entry | ? | ✅ | ✅ | The first 80 ms of a call are lost |
| Caller shown, emergency received | ? | ? | ✅ | |
| Busy channel lock-out | ? | ✅ | ✅ | Listen before transmit: refused on any activity |
| Scan | ✅ | ✅ | ✅ | |
| VOX | ✅ | ✅ | 🟡 | FM only |
| Voice encryption | ✅ | ❌ | ❌ | Kenwood's own: not in the ETSI standards. The NX-220E's scrambler is analog only |
| Status and short data messages | ? | ? | ❌ | |

### DMR: Hytera PD785 and DM-32UV

The PD785G adds GPS. Discontinued: its successor is the HP785.

| Feature | PD785 | DM-32UV | Notes on the DM-32UV |
|---|:---:|:---:|---|
| Voice, Tier II, both timeslots; group, private and all calls | ✅ | ✅ | |
| Text messages | ✅ | ✅ | ETSI and Motorola TMS formats |
| Call alert, radio check | ✅ | ✅ | Sent and answered |
| Emergency | ✅ | ✅ | |
| GPS position | PD785G | ✅ | Built in; answers position requests (LRRP) |
| Talker alias | ? | ✅ | |
| Basic privacy | ✅ | ✅ | |
| Enhanced privacy (ARC4), AES | option | ✅ | Keys loaded in the radio |
| Trunking | ? | ✅ | Tier III, site roaming |
| Man-down, lone worker | option | ❌ | No motion sensor |
| Hotspot, network over USB | ❌ | ✅ | MMDVM hotspot, PPP |

Kenwood and Hytera data: [Kenwood TK-3601DE](https://www.kenwood.es/comm/digital/dpmr/dpmr_portatiles/TK-3601DE/?view=details),
[Kenwood NX-220E dPMR](https://kenwood.it/comm/digitale/dpmr/portatili/NX-220E%20dPMR/?view=details),
[Kenwood NX-3220/3320](https://www.kenwood.com/ca/com/lmr/nx-3220_3320),
[Kenwood brochure](https://kenwoodcommunications.co.uk/files/file/comms/uk/brochures/nx/NX-3220_3320_portable_E_221220.pdf),
[Hytera PD785](https://hytera-europe.com/products/pd785),
[Hytera PD7 data sheet](https://radiotronics.co.uk/pdf/hytera/pd7/hytera-pd7-series-data-sheet.pdf).

## Install

1. Put the radio in update mode: with it off, hold **PTT + SK1** while switching it on (green LED).
2. Open the **[DM32-NK web flasher](https://ea1nk.github.io/DM32-NK-CPS/en/flash/)** in Chrome or Edge and choose
   **Install** (or **Update** on a radio that already runs it). It offers the images of the latest
   [release](../../releases), **Standard · P25** or **EU · TETRA**, and checks their size and SHA-256 before writing.
3. When it finishes, switch the radio off and on.

An image you built yourself, or one from an older release: in the same flasher, **Use my own firmware build**, with the
`.bin` and its `.json`.

The flasher makes a backup and takes the AMBE+2 codec (the voice of DMR, NXDN, dPMR and YSF DN) **from your own radio**. That
codec belongs to DVSI and Baofeng and **is not distributed here**. FM, AM, P25, YSF VW, D-STAR and M17 work without it.

**Channels, contacts and settings** are programmed with the
**[DM32-NK codeplug editor](https://ea1nk.github.io/DM32-NK-CPS/en/codeplug/)**, which also edits what is DM32-NK's own:
dPMR channels, and each mode's settings (POCSAG, NXDN status, D-STAR, M17, dPMR). This line stays compatible with
[lyra's codeplug editor](https://donttellmeimcute.github.io/dm32-web-cps-flasher/en/codeplug/) too, and the tests of its
protocol are part of every check.

## Build

On Linux, macOS or WSL, with the C-SKY toolchain ([how to set it up](docs/build.md)):

```sh
sh tools/fork/check.sh      # builds from scratch and runs every test
sh tools/fork/package.sh    # leaves the .bin and its .json in build/release-local/
sh tools/fork/package_eu.sh # the EU image (TETRA instead of P25), in build/release-local/eu/, without ETSI's tables
```

`python3 tools/build_current.py` builds without packaging; `--help` lists the modules that can be left out. The languages
included are English and Spanish.

The base is [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry), at the commit pinned in `tools/build_current.py`,
plus the patches in `integration/current/`.

## Documentation

- [User guide](docs/user-guide.md) · [Usage guide](docs/usage-guide.md)
- [AIS](docs/ais.md) · [TETRA receive](docs/tetra-receive.md) · [Why TETRA can't be transmitted](docs/tetra-tx-limits.md) · [dPMR transmit filter](docs/dpmr-tx-filter.md) · [The radio as a hotspot](docs/radio-as-hotspot.md)
- [Measurements with a HackRF](docs/mediciones/README.md) · [VDL2: why it does not decode on this radio](docs/vdl2-limits.md)
- [POCSAG pages from the radio](docs/pocsag-transmit.md) · [Flash and RAM of each change on 2026-12-29](docs/sizes-2026-12-29.md): the language tables and the debug link's formats byte-pair coded, 31 KB less; the 2026-12-30 code review
- [Visual styles](docs/estilos/styles.md)
- [Building](docs/build.md) · [Recovery](docs/recovery.md) · [Licenses and provenance](docs/licenses.md)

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
