<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026-2027 EA1NK -->

# MDC-1200 ID: level and spectrum on the air

**English** · [Español](mdc1200-medidas.md)

On 12.5 kHz channels the MDC-1200 ID went out with half the deviation it should have: the firmware halved the level
and the modulator halved it again. Since 1 January 2027 the same level is used on both bandwidths
(`integration/current/mdc-tx-level.patch`). Measured on one DM-32UV, before and after.

| Channel | ID at the start | ID at PTT release |
|---|---|---|
| 12.5 kHz, before | 685 Hz | 676 Hz |
| **12.5 kHz, now** | **1356 Hz** | **1374 Hz** |
| 12.5 kHz, now, with CTCSS 88.5 Hz (sum of both) | 1558 Hz | 1565 Hz |
| 25 kHz (unchanged) | 2707 Hz | 2736 Hz |

Peak deviation (99th percentile). Every ID was decoded with a good CRC by a separate decoder on the computer.

- **CTCSS does not clip the ID.** With the tone on, the ID alone keeps its level: 1312 and 1322 Hz, against 1314 and
  1326 Hz without it. The tone adds about 300 Hz.
- **The sum stays well inside ±2.5 kHz**, the maximum deviation of a 12.5 kHz channel.
- **Receiving doesn't change.** What improves is how far the ID is decoded: it goes out 6 dB higher.

![Deviation during the ID, with and without CTCSS](capturas/mdc1200/deviation.png)

## Spectrum

![Spectrum of the MDC-1200 ID on a 12.5 kHz channel](capturas/mdc1200/spectrum.png)

99 % of the power of the ID with CTCSS is within 4.6 kHz. In the adjacent channels (8.75 kHz wide, at ±12.5 kHz) the
power is the same during the ID as with the carrier and CTCSS alone, about 47 dB below the channel's. **That is the
floor of the HackRF, not a figure for the radio**: the ID adds nothing visible over it, but this set-up can't show
whether the radio meets a limit of 60 dB. The small humps at ±13.5 kHz are the receiver's too.

## How it was measured

DM-32UV at its lowest power (L-), 433.475 MHz, transmissions of 3 s keyed from the debug link, and a HackRF One with an
antenna a few metres away (8 bits, 2 MS/s, tuned 100 kHz below). The 12.5 kHz "now" rows are from
a build with the patch; the 25 kHz and "before" rows, from the build just before it. The figures come from
[`mdc_fig.py`](capturas/mdc1200/mdc_fig.py). For information only: it is not a type approval.
