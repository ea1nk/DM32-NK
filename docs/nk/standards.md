# DM32-NK: standards and measurements

**English** · [Español](normas.md) · [← DM32-NK](../../README.md)

## Modes and the standards used to check them

| Mode | In this firmware | Standards used to check it |
|---|---|---|
| FM | 12.5 and 25 kHz, CTCSS and DCS, 1750 Hz tone, talkaround, MDC-1200 PTT ID | EN 300 113 for the transmitter (deviation, adjacent channel, transients, harmonics); the published MDC-1200 format |
| DMR | Tier II and Tier III trunking, receive and transmit, SMS, positions | ETSI TS 102 361-1 to -4; the burst timing and ramps, TS 102 361-1 10.2.3 |
| P25 (normal image) | Phase 1, conventional and trunked, receive and transmit | TIA-102.BAAA-B (air interface), TIA-102.AABF-A (link control), TIA-102.BABA (IMBE voice), TIA-102.AABC-E and AABD-B (trunking); the transmitter, TIA-102.CAAB-D ([measured](../mediciones/p25/README.md)) |
| NXDN | NXDN48 and NXDN96, conventional and Type-C trunking, data calls, status, alert and texts | NXDN TS 1-A (common air interface), and TS 1-B, 1-D and 2-B |
| YSF | V/D-1, DN and VW, WIRES-X, messages, Group Monitor, AMS | Yaesu's System Fusion specification and captures of a Yaesu FT1D |
| D-STAR | DV in the VFO and memories, the ID-92's functions | JARL STD 6.0 (the header flags 4.1.1, the code squelch 6.5) |
| M17 | Voice with Codec 2, text and position | M17 specification |
| dPMR | Mode 1 voice, receive and transmit; keypad dialling | ETSI TS 102 490 (with the transmit filter, 12.2.2, and annex A) and TS 102 658 |
| TETRA (EU image) | TMO and DMO receive, voice with ETSI's tables, statuses and text messages, direct mode through a gateway; no transmit ([why](../tetra-tx-limits.md)) | ETSI EN 300 392-2, EN 300 396-2, -3 and -5, EN 300 395-2, TS 100 392-15 |
| POCSAG | Receive and transmit, 512, 1200 and 2400 bit/s; pages to your RIC in Messages, answered there ([measurements](../pocsag-transmit.md)) | ITU-R M.584-2 |
| FLEX | Receive, its four speeds | No public standard: checked with real recordings and test signals |
| ERMES | Receive | ETSI ETS 300 133-2 and -4 |
| AIS | Receive | ITU-R M.1371 |
| ACARS | Receive | Checked with real aircraft |
| VDL2 | Out of the images since 2026-12-29: [it doesn't decode on this radio](../vdl2-limits.md) | ETSI EN 301 841-1 and -2, ICAO Annex 10 Vol. III, ICAO Doc 9776 |
| Broadcast FM | RDS: name, RadioText, program type, traffic news, AF | IEC 62106 |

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
| dPMR | **Transmit with the standard's pulse**, root raised cosine 0.2 at 2400 symbols/s: 3.88 kHz occupied, the adjacent channels below the receiver's floor ([the measurements](../dpmr-tx-filter.md)) | ETSI TS 102 490 12.2.2 |
| ERMES | **The synchronization word was 2 symbols off**, so a real batch only locked when every other symbol was perfect: a real recording now locks 40 batches where it locked 26. The paging category is read from its own bits (a text message read as tone-only before), digits use the standard's table (/, space, U, -, ., %), letters the ERMES alphabet (accents, Ñ, ¿, ¡), and the characters after a word past repair are still read. Also read now: a message that goes on in the next batch, a long message sent in parts (joined by its link counter), the longer last batch of a subsequence on any channel, messages for receivers of another network, and transparent data, in hexadecimal | ETSI ETS 300 133-2 tables B.1 and B.3, ETS 300 133-4 4.1, 5.2, 5.5 and 10.4-10.5 |
| POCSAG | Two copies of a page are combined only when every character both have agrees; before, two different messages to one number could mix | ITU-R M.584-2 |

Already as the standards say: the deviation of every mode checked, P25's receive filter and how P25 handles damaged voice,
in TETRA the rest of the air interface and the direct mode with repeaters and gateways (EN 300 392-2, EN 300 396-2 to -5), and
in POCSAG the code, the word layouts and both character sets (ITU-R M.584-2). Not shown in ERMES, as a pager's display
doesn't need them: remote programming, group pointers (CTAP) and the optional character sets.

Still different: the radio's chip transmits NXDN96 and M17 with its own pulse shape, which is close to the standard's but not
the same. NXDN48, dPMR and P25 go through this line's own filter, the standard's (P25: C4FM, [measured](../mediciones/p25/README.md)).

The NXDN48 filter was measured on the radio, with the same noisy test signal before and after: from 1344 to 1856 voice frames
received, of about 2400. Every other change above is tested on the radio with generated signals, also with the VFO in
AUTO for DMR, dPMR and YSF. With other makers' radios: YSF from a Yaesu FT1D, with its GPS position, and DMR simplex from a Radtel
RT4D, both also in AUTO.

## Measurements with a HackRF

The transmitter of every mode was measured over the air with a HackRF One: symbol levels and FSK error, occupied bandwidth,
adjacent channel, carrier offset, timing, transients and harmonics. The harmonics were compared with a type-approved
Yaesu FT1D in the same spot, and came out the same.

**[See the measurements and the technical analysis](../mediciones/README.md).**

> [!NOTE]
> They were made by the author in a home setup, **not in an accredited laboratory**, with an uncalibrated instrument.
> They are shown **for information only**: they are not a type approval nor a declaration of conformity.
