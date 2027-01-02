# DM32-NK compared with commercial radios

**English** · [Español](comparativas.md) · [← DM32-NK](../../README.md)

## Compared with commercial radios

A Yaesu FT1D, an Icom ID-92, an Icom IC-F3161D, a Kenwood NX-3220/3320, a Motorola XTS 2500, a Kenwood NX-220E
dPMR and a Hytera PD785: what each does in YSF, D-STAR, NXDN, P25, dPMR and DMR. ✅ yes · 🟡 in part · ❌ no. *On air* means tried on the air with a real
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

### P25: Motorola XTS 2500 and DM-32UV

The XTS 2500 is Motorola's P25 Phase 1 portable of its generation. Discontinued. ? = not stated in Motorola's product
page or user manual. Every DM32-NK image with P25 (normal and all-in-one) has what the DM-32UV column says.
† in the source since 2027-01-02, not in a release yet; on conventional channels, tested on the radio with a HackRF and a
PC decoder, not yet against another maker's radio.

| Feature | XTS 2500 | DM-32UV | Notes on the DM-32UV |
|---|:---:|:---:|---|
| Voice, P25 Phase 1 conventional (IMBE), receive and transmit | ✅ | ✅ | The transmitter measured on the air ([C4FM](../mediciones/p25/README.md)) |
| P25 Phase 1 trunking | ✅ | 🟡 | Receive follows the control channel and its grants. Transmit (registration, affiliation, calls) is experimental, behind the channel's Trunk TX switch: bench only |
| P25 Phase 2 (TDMA) | ? | ❌ | Not in DM32-NK's images |
| Motorola SmartZone and SMARTNET trunking | ✅ | ❌ | |
| Analog FM on the same radio | ✅ | ✅ | |
| AES-256 encryption | ✅ | ✅ | Keys loaded in the radio. Follows the standard's layout (TIA-102.AAAD-A, OP25's masks); bench only, not yet against another maker's radio |
| DES-OFB | ✅ | ✅ | As AES-256 |
| ADP (Motorola's ARC4) | ✅ | ✅ | As AES-256 |
| Emergency calls received, shown | ? | ✅ | |
| Emergency alarm and call, sent | ✅ | ✅ † | The alarm up to ten times until acknowledged, then our calls with the emergency bit. Needs a key set to Emergency; none is from the factory |
| Private (unit) calls | ✅ | ✅ | Conventional |
| Call alert paging | ✅ | ✅ † | Sent and received; radio check too. Answering by itself is off by default |
| Telephone calls (trunking) | ✅ | ❌ | |
| Text messages | ✅ | 🟡 † | Up to 80 characters, in Motorola's text format in unconfirmed packets, sent twice; never encrypted, no delivery report. Whether an XTS 2500 shows them is not known |
| Caller's name (Soft ID) | ? | ✅ † | Received and sent |
| GPS position over P25 | ? | ✅ † | In the voice call, received and sent; sending is off by default |
| Man-down | option | ❌ | No motion sensor |
| Over-the-air programming (OTAP) | ✅ | ❌ | |
| Bands | VHF, UHF, 700/800 MHz | VHF, UHF | |

### dPMR: Kenwood NX-220E dPMR and DM-32UV

The NX-220E (VHF) and its UHF twin NX-320E are professional radios with Kenwood's dPMR firmware. Discontinued. ? = not
stated in Kenwood's documents.

| Feature | NX-220E dPMR | DM-32UV | Notes on the DM-32UV |
|---|:---:|:---:|---|
| Voice, Mode 1 (direct), AMBE+2, 6.25 kHz | ✅ | ✅ | Transmit with the standard's filter, measured. Not yet tried against another maker's radio |
| Mode 2 (through a repeater) | ✅ | ❌ | |
| The 32 dPMR446 channels | ❌ | ✅ | Picked from the list in the codeplug editor, channel code automatic. **Not approved for PMR446** |
| Analog FM on the same radio | ✅ | ✅ | |
| FM and dPMR on one channel, mode detected | ✅ | ❌ | |
| Individual, group and all calls | ✅ | ✅ | ISF (Common IDs) and CSF (seven digits, wildcard groups) |
| Channel code ("colour code") | ✅ | ✅ | 0 to 63; plays only the channel's calls |
| Keypad dialling (Kenwood's "Dialing Enter", "Prefix Call") | ✅ | ✅ | Abbreviated dialling of TS 102 490 annex A. Tested on the radio |
| Late entry | ✅ | ✅ | The first 80 ms of a call are lost |
| Caller shown, emergency received | ? | ✅ | |
| Busy channel lock-out | ✅ | ✅ | Listen before transmit: refused on any activity |
| Scan | ✅ | ✅ | |
| VOX | ✅ | 🟡 | FM only |
| Voice encryption | ❌ | ❌ | Kenwood's own: not in the ETSI standards. The NX-220E's scrambler is analog only |
| Status and short data messages | ? | ❌ | |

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

Kenwood, Motorola and Hytera data: [Motorola XTS 2500](https://www.motorolasolutions.com/en_us/products/two-way-radios/project-25-radios/discontinued/xts2500.html),
[XTS 2500 user manual](https://www.manualslib.com/manual/258894/Motorola-Xts2500.html),
[Kenwood NX-220E dPMR](https://kenwood.it/comm/digitale/dpmr/portatili/NX-220E%20dPMR/?view=details),
[Kenwood NX-3220/3320](https://www.kenwood.com/ca/com/lmr/nx-3220_3320),
[Kenwood brochure](https://kenwoodcommunications.co.uk/files/file/comms/uk/brochures/nx/NX-3220_3320_portable_E_221220.pdf),
[Hytera PD785](https://hytera-europe.com/products/pd785),
[Hytera PD7 data sheet](https://radiotronics.co.uk/pdf/hytera/pd7/hytera-pd7-series-data-sheet.pdf).
