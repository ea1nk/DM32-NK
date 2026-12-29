<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# Measurements with a HackRF

**English** · [Español](LEEME.md)

> [!IMPORTANT]
> **For information only.** These measurements were made by the author with a HackRF One, over the air, in a home
> setup. They were **not made in an accredited laboratory**, the instrument is not calibrated, and they are **not a
> type approval** nor a declaration of conformity with any standard. They show how the transmitter was checked and what
> was found, so anyone can repeat them and judge.

## Setup

| | |
|---|---|
| Radio | DM-32UV, lowest power (**L−**), its own antenna, keyed over the USB debug link for 3-4 s |
| Frequencies | 433.475 and 434.375 MHz (70 cm amateur band) |
| Receiver | HackRF One, about 1-3 m away, by antenna; tuned 100 kHz below the carrier, 2 MS/s, int8 I/Q |
| Reference | an unmodulated FM carrier from the same radio and setup: every mode is compared with it, so the HackRF's own lines and floor are not counted as the radio's |
| Tools | [`tools/fork/hackrf_measure.py`](../../tools/fork/hackrf_measure.py) and the scripts in each folder |

Firmware labels such as `dbd1a49a-eu` name the work builds that were measured.

## Reports

| Report | What | Standards used as reference |
|---|---|---|
| [Every mode's transmitter](tx-todos-los-modos/REPORT.md) | Symbol levels and FSK error, occupied bandwidth, adjacent channel, carrier offset, DMR timing, harmonics compared with a type-approved Yaesu FT1D in the same spot. What was found and what was fixed | EN 300 113, ETSI TS 102 361-1 (DMR), TS 102 490 (dPMR), NXDN TS 1-A, JARL STD 6.0 (D-STAR), M17 specification |
| [Power amplifier transients](tx-todos-los-modos/PA-RAMP.md) | The amplifier's switching transients, and the FM ramp that lowered them from −29 to −40 dBc | EN 300 113 7.9, TS 102 361-1 10.2.3 |
| [dPMR transmit filter](../dpmr-tx-filter.md) | dPMR with the standard's root raised cosine filter: before and after | ETSI TS 102 490 12.2.2 |
| [P25](p25/README.md) | The P25 C4FM transmitter: symbol levels, modulation fidelity, carrier offset | TIA-102.CAAB-D |
| [MDC-1200](mdc-1200/README.md) | The PTT ID burst, decoded by an independent decoder and by the firmware's | the published MDC-1200 format |
| [POCSAG](../pocsag-tx.md) (Spanish) | Pages sent at 512, 1200 and 2400 bit/s: deviation, spectra, decoding with multimon-ng; a page sent to the radio received and answered. What was found and what was fixed | ITU-R M.584-2, EN 300 113 7.4 |

The adjacent channel limits of EN 300 113 are for professional (PMR) equipment. Amateur equipment is not bound by them,
but they are the reference for a well-made transmitter.
