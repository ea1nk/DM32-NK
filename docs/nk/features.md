# DM32-NK: features

**English** · [Español](funciones.md) · [← DM32-NK](../../README.md)

## Philosophy

Few features, but ones that work and are useful. Each one is:

- **checked against its published standard** (ETSI, TIA, ITU, NXDN Forum, JARL, M17), not only against another radio or
  a decoder, and where this firmware differs from the standard, it says so;
- **measured on the air** when it transmits, with the measurements published along with their limits;
- **tested on the radio** before it comes here. What has only been tried with generated signals, or on the PC, says so.

Voice comes first: nothing that could make voice worse goes in to make room for something else. What is missing or still
to be tried is written down, not hidden. Development happens in a work repository; this one gets what has passed.

## What makes it different

| | Factory firmware | [RadioFoundry](https://github.com/RadioFoundry/RadioFoundry) | lyra's [DM32-nxdn-p25](https://github.com/donttellmeimcute/DM32-nxdn-p25), which this line starts from | DM32-NK |
|---|---|---|---|---|
| Voice modes | DMR, FM | DMR, P25 (Phase 1 and 2), NXDN, YSF, FM | DMR, P25, NXDN, YSF, M17, D-STAR, FM | lyra's, plus **dPMR** (receive and transmit) |
| How a change is checked | – | Host tests and bring-up records on each radio | RadioFoundry's tests | The same tests, plus **the published standard** of each mode, and **the transmitter measured on the air** with a HackRF, with the results [published](../mediciones/README.md) |
| TETRA | – | – | A separate receive-only profile | **EU image**: TETRA receive in place of P25, every other mode kept |
| Data receive (besides APRS, AM and broadcast FM) | – | – | ACARS | ACARS, **AIS, POCSAG, FLEX, ERMES**; RDS with traffic news and AF; **POCSAG pages sent** too |
| Messages | DMR SMS | DMR SMS, APRS | DMR, APRS | Also **Yaesu (YSF) messages**, Group Monitor, NXDN status, call alert and texts, D-STAR TX messages, M17 text, **POCSAG pages**, TETRA statuses and texts (EU image) |
| D-STAR | – | – | DV | Also the **Icom ID-92's functions**: calls heard, quick reply, DSQL, CSQL, pocket beep, EMR, BK |
| Languages | Factory | English and Spanish by default; Italian, French, Portuguese and Chinese can be built | Several | **English and Spanish**, and **two styles** (Classic Refined, Cards), to make room for the rest |
| Releases | Baofeng | From its project | Every commit | **By hand**, once a change is tested on the radio |

*RadioFoundry's column is its DM-32UV default build ([feature matrix](https://github.com/RadioFoundry/RadioFoundry/blob/main/docs/feature-matrix.md), 2026-12-24); lyra's, that repository in December 2026.*

## What this line adds

| | |
|---|---|
| <img src="../capturas/arranque.png" width="200" alt="The DM32-NK start-up screen: radio waves, DM32-NK, the callsign, and the credits to RadioFoundry and donttellmeimcute"> | **Its own start-up screen.** DM32-NK, the two lines of text you set (here the callsign), and the credits to RadioFoundry and lyra (donttellmeimcute), whose work this line builds on. The same screen shows in PC Loader, and **About** names DM32-NK.<br><br>**Settings > My radio > DMR ID, name, splash > Preview splash** shows it without restarting. A picture of your own can still replace it from the codeplug editor. |
| <img src="../capturas/yaesu-mensaje.png" width="200" alt="The list of messages with one from a Yaesu radio"> | **Text messages with Yaesu radios (YSF).** They are announced and kept in **Messages**, with who sent them and to whom. Answer with a quick reply, or write a new one to everyone or to a call sign, up to 80 characters. The radio says **"Delivered to"** when the other one confirms it, and confirms by itself those sent to you.<br><br>**Group Monitor** lists the Yaesu radios heard, with distance and bearing, and marks those out of range; the radio can announce itself in theirs (off by default). **AMS**: it answers in the mode heard, V/D-1, DN or VW.<br><br>**Messages > New Yaesu message** and **Messages > Group Monitor**, on a YSF channel · **Settings > Modes > YSF**: Auto mode (AMS), Answer messages, GM beacon · Tested with a Yaesu FT1D, in both directions. |
| <img src="../capturas/wiresx-nodo.png" width="200" alt="The WIRES-X screen with a node found"> | **WIRES-X rooms.** Find the node, browse or search its rooms, connect and disconnect from the radio. The work of lyra and jeffgus; this line adds the nodes that answer with their position.<br><br>**Quick > 9 WX** · Tested with a Pi-Star hotspot. The replies of Yaesu's own nodes are tested only with simulated ones. |
| <img src="../capturas/m17-texto.png" width="200" alt="An M17 call with its text on the screen"><br><img src="../capturas/dpmr-emergencia.png" width="200" alt="A dPMR emergency call to a group"> | **Calls say more.** The text and position sent with an M17 call, who calls whom in dPMR with its channel code, emergency calls in P25, NXDN and dPMR, and in YSF the repeater and how far the caller is. In AUTO too.<br><br>Tested with generated signals; the YSF position, with a Yaesu FT1D. |
| <img src="../mediciones/dpmr-filtro/final.png" width="200" alt="Spectrum of a dPMR transmission inside its 6.25 kHz channel"> | **dPMR transmit, with the standard's filter.** The radio sends dPMR with the root raised cosine pulse of ETSI TS 102 490, instead of the chip's near rectangle, which spilled into the next channel. Measured on the air: 3.88 kHz occupied bandwidth, the adjacent channels below the receiver's floor (−48 dB), about 1070 Hz at the outer symbols (1050 in the standard), and 50 of 50 frames decoded.<br><br>[The measurements](../dpmr-tx-filter.md) · Not yet tried against another maker's radio. Not approved for dPMR446. |
| <img src="../capturas/tetra.png" width="200" alt="TETRA receive screen, waiting for a call on a network"><br><img src="../capturas/tetra-busqueda.png" width="200" alt="The TETRA search listing the cells found, with their level"> | **TETRA receive, in the EU image.** P25 isn't used in Europe, so this image puts lyra's TETRA receiver in its place: TMO networks and DMO direct mode, open calls with voice, groups and the cell search. Statuses and text messages (SDS) sent in clear, on a network or in direct mode, go to **Messages** with the sender's and the destination's numbers; they are received only. TETRA can't be transmitted on this radio: [why](../tetra-tx-limits.md). The search measures every 12.5 kHz over ten bands from 380 to 470 MHz (this line adds 380-385 and 380-390), those below 400 MHz, and stored channels there, also with RX past bands off; the access channel's code corrects three errors. Everything else stays as in the normal image.<br><br>**VFO > Quick settings > 4 Mode > TETRA TMO / DMO** · [How to use it](../tetra-receive.md) · Voice needs ETSI's tables, which `tetra_voice.py` adds from ETSI's ZIP on your computer ([how](tetra-voice.md#tetra-voice-etsis-tables)); they are not distributed. Tested on a real cell. |
| <img src="../capturas/ais.png" width="200" alt="List of ships received over AIS"> | **Ships over AIS.** One row for each ship, with its name or MMSI, distance and bearing. Open one for its position, speed, destination and callsign. It listens on 161.975 and 162.025 MHz, one or both in turn.<br><br>**Tools > AIS** · [How to use it](../ais.md) · Tested with real ships and an aid to navigation (AtoN). |
| <img src="../capturas/smart-nav.png" width="200" alt="The compass pointing at an APRS station 3.5 km to the northwest"> | **Smart Navigation.** As on Yaesu radios: on an APRS station, a Group Monitor member or an AIS ship, P1 or P2 turn to a compass with an arrow to it, its distance and its bearing; north up when standing still, your course up when moving. **Backtrack** keeps three points (star, L1, L2) to be guided back to them.<br><br>A station's, member's or ship's details: **P1 / P2** · **Tools > Position > OK**: Backtrack, OK held saves the point · Tested on the radio with a generated APRS station; not yet on the move. |
| <img src="../capturas/acars.png" width="200" alt="List of ACARS messages"> | **Aircraft messages over ACARS.** The last eight, with the aircraft, flight and type, and each one whole when opened. Keys 1 to 4 tune the frequencies used in Europe.<br><br>**Tools > ACARS** · Tested with real aircraft. Some messages are lost when the signal is weak. |
| <img src="../capturas/pocsag.png" width="200" alt="List of pager messages received"><br><img src="../capturas/pocsag-mensaje.png" width="200" alt="A pager message opened"><br><img src="../capturas/ermes.png" width="200" alt="ERMES messages: one carried into the next batch, a long message joined, another network, transparent data, digits"><br><img src="../capturas/ermes-mensaje.png" width="200" alt="An ERMES message opened, with an n with tilde"><br><img src="../capturas/flex-mensaje.png" width="200" alt="A FLEX page at 3200 bit/s, four levels"> | **Pager messages: POCSAG, FLEX and ERMES.** POCSAG, such as DAPNET's, at 512, 1200 and 2400 bit/s, the three listened for at once: there is no rate to choose. A word with up to three weak bits is repaired from how sure each bit was, and a page heard again fills in the characters the first copy lost. FLEX in its four modes (1600/2, 3200/2, 3200/4 and 6400/4, the speed found from the frame) and ERMES (3125 bit/s, four levels) share the list. The last eight by their text; each one opens whole, with its number, function and speed. Lost characters show as "?". Receive only.<br><br>**Tools > POCSAG**: keys 1 POCSAG, 2 FLEX, 3 ERMES, on the frequency tuned; 1 held tunes DAPNET's 439.9875 MHz · Tested on the radio with test signals: FLEX's four modes and ERMES's cases above, whole; POCSAG, FLEX and ERMES also decode real recordings. No ERMES network is known on the air. |
| <img src="../capturas/fm-radio3.png" width="200" alt="Radio 3 with its name, level, program type and text"> | **Broadcast FM with full RDS.** The station's name in large type, the signal level, the program type and RadioText with accented letters. Damaged data no longer clears the screen.<br><br>Tested with real stations. |
| <img src="../capturas/fm-af.png" width="200" alt="The radio has moved to 88.500 MHz by itself"> | **Follows the station (AF).** When the signal fades, the radio moves by itself to another frequency of the same program.<br><br>**Settings > Talk & listen > Follow station (AF)** · Off by default. Tested on the bench, not yet on the move. |
| <img src="../capturas/fm-trafico.png" width="200" alt="Traffic news on the screen"> | **Traffic news and alarms.** The radio shows when traffic news is on. If another station of the group has it, the radio goes there and comes back afterwards (TA, EON and the PTY 31 alarm).<br><br>**Settings > Talk & listen > RDS alerts** |
| <img src="../capturas/menu.png" width="200" alt="Main menu as a grid"> | **Classic Refined and Cards.** Two styles drawn on panels: the mode in its color, green while receiving and red while transmitting. Classic Refined shows the main menu as a grid.<br><br>**Settings > Display > Visual style** · [More captures](../estilos/styles.md) |

*Captures taken from a DM-32UV. The M17, dPMR, ACARS, POCSAG, FLEX, ERMES, AF, traffic and Smart Navigation ones use test signals and invented data; the TETRA ones, a real network, with its frequencies and codes blurred.*

Also:

- **D-STAR with the Icom ID-92's functions:** emergency and break-in sent, automatic reply, FM detected on a DV channel, callsign and code squelch (DSQL, CSQL) and pocket beep, in **Settings > Modes > D-STAR**. Tested on the radio with generated calls and a HackRF; [the comparison with the ID-92](comparisons.md#d-star-icom-id-92-and-dm-32uv).
- **YSF DG-ID as the FT1D does it:** with a receive DG-ID set, a call on DG-ID 00 is shown but not played. Checked both ways with a Yaesu FT1D.
- **Clock:** set from the GPS, shown on the home screen and in Cards, with the UTC offset in **Settings > Display**. Hidden until it has been set (lyra's work).
- **VDL2 (aircraft): out of every image.** Beside an airport (2026-12-29) it decoded nothing. The decoder follows ETSI EN 301 841-2 and ICAO Doc 9776, but on the radio every frame fails its CRC: the DM-32UV reads data through its FM discriminator, whose demodulator compresses D8PSK's 180° steps until they read as ±135° steps of random sign (93 % of them wrong, measured with controlled bursts), far more than VDL2's Reed-Solomon code can correct. Its 2.1 KB of flash go to other things; the decoder and its tools stay in the tree. **[Why it can't be fixed for now](../vdl2-limits.md).**
- **NXDN positions both ways:** the radio sends its position after the voice when the channel has GPS on (lyra's work; it now carries the Message CRC the standard asks for), and reads the positions Icom radios send: the station shows in **APRS > Heard** as NX and its unit ID, with distance and the compass, and its details say NXDN. Other data calls are kept for study. Received on the radio from a generated signal in Icom's format; not yet from a real Icom.
- **NXDN status calls:** **Settings > Modes > NXDN** sends a radio check or your status (0-255) to a unit, and says whether it answered ("In range, status N" or "No answer" after 4 s). A radio check or status received shows on the screen, and **Answer radio check** (off by default, since the radio then transmits by itself) answers on its own. Data calls now go out as the standard asks: UDCH frames, then the release in FACCH2. Tested on the radio: a radio check and a status received from a generated signal, answered on its own, and its own radio check sent and decoded on the PC (request and release, CRC good). Not yet against a real Icom or Kenwood.
- **NXDN call alert and text messages:** **Call alert** in Settings > Modes > NXDN sends the paging status (0xD0) to the unit; one received rings and vibrates like a DMR call alert, and an emergency status is announced. Text messages of up to 80 characters go out as a data call; received ones land in **Messages** beside APRS and Yaesu ones (as NX and the unit), answered from there or with **New NXDN message** on an NXDN channel. Tested on the radio: an alert and a message received from generated signals, and its own alert and message sent and decoded on the PC. The standard leaves the text format to each maker, so how an Icom or Kenwood shows them is still to be seen.
- **Every way to write, in Messages:** besides APRS, Yaesu and NXDN, **New DMR message** on a DMR channel (a contact, then Message) and **D-STAR TX message** on a D-STAR channel (the text every transmission carries). **M17 TX text** (Settings > Modes > M17) goes with every M17 call, in the stream's metadata, up to 52 characters. Tested on the radio: the rows open where they should, and an M17 call recorded with the HackRF carries the text in its LSF.
- **POCSAG pages from the radio:** on an FM channel, **Messages > New POCSAG page** sends a page (ITU-R M.584-2) to the RIC you choose, at 512, 1200 or 2400 bit/s; **Settings > Modes > POCSAG** keeps your RIC, the destination, the rate and the function. Pages to your RIC also reach **Messages** and are answered there; PTT while a page goes out is refused with a beep. Measured on the air (2026-12-29): ±4.5 kHz, the three rates decoded on a PC, a page sent to the radio received and answered: [the measurements](../pocsag-transmit.md). Not yet read by a real pager.
- **FM rows in Settings > Modes > FM:** **CTCSS RX**, **CTCSS TX**, **DCS RX** and **DCS TX** (typed as in the channel editor: 885 = 88.5 Hz, 023 = D023N), **Width** (12.5/25 kHz) and **Talkaround**, for the channel or VFO in use, as Quick settings does; another channel takes its own again. The rows are on the radio; changing each value tested on the PC.
- **MDC-1200 PTT ID checked on air:** the burst at the start of a transmission, captured with the HackRF and decoded by an independent decoder and by the firmware's: sync, unit ID, CRC and parity all correct, 1200/1800 Hz, 173 ms. Peak deviation 786 Hz on 12.5 kHz: low, still to try with another MDC radio.
- **220-230 MHz is receive only:** the FM VFO no longer transmits there (outside the factory rating; DAB in Europe).
- **Cleaner DMR transmit on the DM-32UV:** the burst edges, with the modulator bias and modem setting measured by RadioFoundry.
- **YSF Group Monitor:** the Yaesu radios heard, with distance and bearing, in **Messages > Group Monitor**; the radio can announce itself in theirs every 15-19 s (off by default). Tested with a Yaesu FT1D.
- **YSF AMS:** the radio answers in the mode it heard, V/D-1, DN or VW; a mode chosen in Quick wins. **Settings > Modes > YSF > Auto mode (AMS)**.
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
- **P25 conventional, closer to a professional radio** *(in the source since 2027-01-02, not in a release yet; the images
  with P25)*:
  - **The caller's name and position** (Motorola's Soft ID, and the GPS position in the call) show on the screen. Yours go
    out with the channel's **Talker alias**, and with **Settings > Modes > P25 > Send my position** (off by default).
    Receiving both is the work of jeffgus.
  - **Call alert and radio check**, sent from **Settings > Modes > P25** to the unit set in **Unit to check**.
    **Answer radio check** is off by default, since the radio then transmits by itself. An order to disable the radio is
    shown and never obeyed.
  - **Emergency:** hold the key you set to Emergency (none is from the factory). The alarm goes out up to ten times until
    it is acknowledged, and your calls carry the emergency bit until you hold the key again. In AUTO, a signal scan or
    TETRA the radio can't transmit: it says "EMERGENCY not sent: RX only".
  - **Text messages** of up to 80 characters, in **Messages > New P25 message**; those received are answered from there.
    Each goes out twice and nobody confirms it: "Sent" means it went out, not that it arrived.
    **Texts are never encrypted**, not even on a channel with AES, DES or ADP.

  Tested on the radio with a HackRF and a PC decoder, in both directions. Not yet against another maker's radio. Not on
  trunked channels.
- **Long P25 messages no longer lost after switching on:** the receiver now follows its own frequency drift between
  frame syncs. In the PC tests it also makes fewer errors with noise and echoes. *(Not in a release yet.)*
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
