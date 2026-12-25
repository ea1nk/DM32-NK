<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# P25 C4FM transmitter against TIA-102.CAAB-D

**English** · [Español](LEEME.md)

> [!IMPORTANT]
> For information only: a home setup with an uncalibrated HackRF One, not an accredited laboratory. See
> [the measurements' index](../README.md).

DM-32UV, normal image (`c63cf904`), VFO 434.375 MHz, lowest power (L−), 4 s of voice with the microphone silent. HackRF
One about 1 m away by antenna, tuned 100 kHz below, `-l 0 -g 10` (ADC peak 79 of 127, nothing clipped). Reference: an
unmodulated FM carrier from the same radio and setup. Measured with the script of the
[every-mode report](../tx-todos-los-modos/REPORT.md): a root raised cosine filter (0.2) on the discriminator, which is
not TIA-102.CAAA's measurement receiver.

![P25 spectrum over the reference carrier, and the four symbol levels](p25.png)

| Parameter (TIA-102.CAAB-D) | Limit, portable | Measured | |
|---|---|---|---|
| Deviation, ±3 symbols (3.2.16) | 1620-1980 Hz | ±1824 Hz | within |
| Deviation, ±1 symbols | nominal ±600 Hz | −612 / +607 Hz | as nominal |
| Modulation fidelity, rms error (3.2.16) | class A ≤ 5 %, class B ≤ 10 % | 6.4 % | class B |
| Carrier offset (3.2.2, 406-512 MHz) | ±2 ppm (±868 Hz) | +105 Hz from the HackRF | within, with the HackRF's own error |
| Occupied bandwidth, 99 % | (12.5 kHz channel) | 7.26 kHz | |
| Adjacent channel ±12.5 kHz (3.2.8) | ≥ 67 dB in 6 kHz | at the setup's floor (−44 dB that day) | can't be confirmed with this setup |
| Deviation with the test patterns (3.2.15) | 2544-3111 / 848-1037 Hz | not measured | the firmware has no test patterns |
| Symbol rate accuracy (3.2.17) | ≤ 10 ppm | not measured | |

- **The error, 6.4 %, is above class A.** The same method gives 2.7-2.8 % for NXDN48 and dPMR, which go through this
  line's own transmit filter. P25 still goes out with the radio chip's pulse, the one shared with DMR (7.0 % the same day).
- **The fine lines at about ±7, ±10 and ±12 kHz** are not in the reference: with the microphone silent the frames repeat,
  and a periodic signal gives lines. They are not a fault of the radio.
- **Decoded by an independent P25 receiver** (onAir, on the same day): unit 2141144 to talkgroup 1, NAC 293, the IMBE
  voice played, a 16.5 s call followed whole (531 voice frames). With the microphone silent it showed only about 3 s,
  silence frames that it doesn't count as speech; a HackRF capture of an 8 s pass shows the carrier for 7.98 s and a
  frame sync every 180 ms throughout, 43 of 44, so the radio sends the whole over. Not yet tried with a commercial P25
  radio.
