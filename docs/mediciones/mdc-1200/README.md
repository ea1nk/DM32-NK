<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->
# MDC-1200: the ID burst at the start of a transmission (2026-12-25)

**English** · [Español](LEEME.md)

> For information only: a home setup with a HackRF, not an accredited laboratory ([why](../README.md)).

Firmware `c4922592-eu`. FM VFO, 434.375 MHz, 12.5 kHz, L− power, 3 s PTT over the debug link.
Modes > FM: MDC PTT ID "At start", MDC unit ID 1234. Captured over the air with the HackRF (2 MS/s, 100 kHz below).

| Check | Result |
|---|---|
| Our own decoder on the PC (`mdcpy.py`, tones by correlation at 48 kHz) | sync 07 09 2A 44 6F with no errors, 56-bit 0101… preamble, op 01, arg 80 (start of TX), unit 1234 |
| CRC-16 | sent 7D57, computed 7D57 |
| Parity bits | 0 wrong of 56 |
| The firmware's decoder (`core/mdc/mdc1200.c`, at 8 kHz, `mdcfw.c`) | op 01 arg 80 unit 1234, 0 bad CRCs |
| Tones | 1200.0 Hz and 1805.8 Hz |
| Length | 173 ms (208 bits at 1200 bit/s) |
| Start | about 100 ms after the carrier comes up, as the specification says |
| Deviation | peak 786 Hz, rms 416 Hz (12.5 kHz channel) |

The deviation is low: the specification warns that the 12.5 kHz level is a first value, not yet tried. It decodes with no
errors on a strong signal; it is still to be tried with another radio that decodes MDC, and on a weak signal.

`mdc.raw`: the discriminator at 48 kHz, s16, 10 counts per Hz, taken from the HackRF's I/Q capture with `disc_full.py`
(2 MS/s I/Q, 100 kHz below). After the test MDC was left as it was: off, ID 0.
