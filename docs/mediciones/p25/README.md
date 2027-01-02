<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# P25 C4FM transmitter against TIA-102.CAAB-D

**English** · [Español](LEEME.md)

> [!IMPORTANT]
> For information only: a home setup with an uncalibrated HackRF One, not an accredited laboratory. See
> [the measurements' index](../README.md).

DM-32UV, normal image, VFO 434.375 MHz, lowest power (L−), 4 s with the microphone silent. HackRF One about 1 m away by
antenna, tuned 100 kHz below, `-l 0 -g 10` and `-g 16` (nothing clipped). Reference: an unmodulated FM carrier from the
same radio and setup.

Two transmitters compared: `c63cf904`, where P25 went out through the radio chip's 4FSK path with the DMR pulse, and
`bd74c3b1`, where it goes out through this line's own sample path with the standard's C4FM pulse (raised cosine 0.2 and
the inverse sinc shaper, TIA-102.BAAA 9.3-9.4).

> [!NOTE]
> **Correction, 2027-01-02.** The C4FM transmitter measured below (`bd74c3b1`) had a fault this page missed. The signal's
> peaks, past about 2.9 kHz, were lost inside the radio chip: up to four symbols of every frame sync came out wrong, and
> about 3 bits of each voice frame. The error figure hides it, because a wrong symbol lands near another level and counts
> as that one; and the independent receiver used here tolerated it. A receiver with a stricter sync, this firmware's own
> among them, may not open. Fixed by giving the peaks room (smaller samples, larger modulation setting). Captured again
> at 433.475 MHz and decoded with this firmware's own receiver code: every sync found, 0 bit errors in 171 voice frames,
> levels ±1784 to ±1865 Hz and ±584 to ±644 Hz. With one same script, the rms error against the outer level went from
> 5.1 % to between 2.5 and 4.4 % (three captures). Radios with the other RF section (RF-B), which I can't measure, go
> back to the chip's 4FSK path. The table below is the one from December.

**How the error is measured.** A C4FM transmitter boosts the high frequencies on purpose (the inverse sinc shaper) so
that a P25 receiver, which integrates each symbol, gets a clean raised cosine. The levels and the error below come from
that receiver: the discriminator integrated over one symbol, the best sampling instant, four levels by clustering. An
ideal C4FM signal through the same chain gives 0.9 %: the method's own floor.

![P25 with the C4FM pulse: spectrum over the reference carrier (the levels panel uses a DMR filter, not the C4FM receiver)](p25-c4fm.png)

| Parameter (TIA-102.CAAB-D) | Limit, portable | Measured | |
|---|---|---|---|
| Deviation, ±3 symbols (3.2.16) | 1620-1980 Hz | DMR pulse ±1656 Hz; **C4FM ±1826 Hz** | C4FM within, near nominal |
| Deviation, ±1 symbols | nominal ±600 Hz | DMR pulse ±560 Hz; **C4FM ±606 Hz** | |
| Modulation fidelity, rms error (3.2.16) | class A ≤ 5 %, class B ≤ 10 % | DMR pulse 8.1 %; **C4FM 5.8-6.0 %** | class B, the C4FM pulse near A |
| Carrier offset (3.2.2, 406-512 MHz) | ±2 ppm (±868 Hz) | +88 to +105 Hz from the HackRF | within, with the HackRF's own error |
| Occupied bandwidth, 99 % | (12.5 kHz channel) | DMR pulse 7.26 kHz; C4FM 7.90 kHz | the shaper widens it, as the standard's pulse does |
| Adjacent channel ±12.5 kHz (3.2.8) | ≥ 67 dB in 6 kHz | at the setup's floor (−44 dB that day) | can't be confirmed with this setup |
| Deviation with the test patterns (3.2.15) | 2544-3111 / 848-1037 Hz | not measured | the firmware has no test patterns |
| Symbol rate accuracy (3.2.17) | ≤ 10 ppm | not measured | |

- **The C4FM pulse cut the error by about a quarter** and put the deviation where the standard has it. What is left
  (5.8-6.0 %, the same with 6 dB more HackRF gain, so not the instrument's noise) comes from the radio: most likely the
  8 kHz sample path, close to C4FM's 2.9 kHz bandwidth. Compensating its response in the pulse table is the next step
  toward class A.
- A first figure of 6.4 % for the DMR pulse came from a root raised cosine filter (the DMR one) on the discriminator; with
  the P25 receiver above it is 8.1 %.
- **The fine lines at about ±7, ±10 and ±12 kHz** are not in the reference: with the microphone silent the frames repeat,
  and a periodic signal gives lines. They are not a fault of the radio.
- **Decoded by an independent P25 receiver** (onAir): with the DMR pulse, unit 2141144 to talkgroup 1, NAC 293, the IMBE
  voice played, a 16.5 s call followed whole (531 voice frames); with the C4FM pulse, a 13.5 s call with voice, 666 voice
  frames, 8 dB of margin. With the microphone silent it showed only about 3 s,
  silence frames that it doesn't count as speech; a HackRF capture of an 8 s pass shows the carrier for 7.98 s and a
  frame sync every 180 ms throughout, 43 of 44, so the radio sends the whole over. Not yet tried with a commercial P25
  radio.
