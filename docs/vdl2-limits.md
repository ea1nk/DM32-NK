<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# VDL2 on the DM-32UV: why it doesn't decode yet

**English** · [Español](vdl2-limites.md)

**Signal tools > VDL2** is a **beta**: the receiver is written and checked against the standards, but on this radio it
does not yet decode real frames reliably. This page says why, with what was measured.

## In short

- The decoder itself is right: on the PC it decodes generated signals that follow ETSI EN 301 841-2 and ICAO Doc 9776,
  and a public recording of real traffic confirmed its Reed-Solomon code.
- On the radio, bursts are found (their header is read), but **almost every frame fails its CRC**.
- **The cause is the radio's receive path, not the decoder.** The DM-32UV has no I/Q output: data modes are read from the
  RF chip's **FM discriminator**. VDL2 is D8PSK, and its **180° phase steps get lost** in an FM discriminator.
- With no other path on this hardware, it can't be fixed in firmware for now.

## Known limits

| Limit | What happens |
|---|---|
| **180° phase steps** | D8PSK sends 3 bits per symbol as a phase step of 0°, ±45°, ±90°, ±135° or 180°. The FM discriminator gives the step as a frequency pulse. Steps up to ±135° come out clean; the **180° steps** pass through zero amplitude, and the discriminator loses part of the jump: they come out at 2.4-4.2 units, overlapping the ±135° steps (3 units) |
| **Symbol errors** | Even with the best threshold, about **10 wrong symbols out of 142** (about 7 %) remain in each burst |
| **Error correction can't absorb it** | VDL2's Reed-Solomon code (ICAO Annex 10 Vol. III 6.4.3.1.2) corrects a few octets per block. Tried on the PC on the radio's captures: it rescued 2 of 32 failed bursts (from 3 to 5 good out of 35), both short ones. Not worth putting in the radio |
| **No equalizer helps** | The error is not a filter shape that can be undone: information is lost when the signal passes through zero |
| **Audio level** | At the default audio gain the samples clip; about 5 dB less removes the clipping, but frames still fail. Not the cause |
| **Frequency and filter** | They don't matter: the data profile already widens the RF chip's filter, on any frequency and channel width |
| **False locks** | On a real air band frequency, many bursts are noise taken for a sync; the few real ones are weak |

**Why TETRA works through the same path and VDL2 doesn't:** TETRA uses π/4-DQPSK, whose steps are ±45° and ±135°, never
180°. The discriminator handles those. VDL2 is the only data mode here with 180° steps.

## How it was measured

On 22 December 2026, with a diagnostic build that keeps the radio's 32 kHz discriminator samples in memory:

1. A HackRF sent VDL2 bursts generated to the standard, on 434.375 MHz, at low power, to the DM-32UV nearby.
2. The diagnostic build stored the discriminator output the decoder sees; it was read over the USB debug link.
3. On the PC, each symbol's phase step was measured against the one that was sent. Steps of 0° to ±135° landed in their
   places; 180° steps spread over the ±135° ones.

Then on 23 December, VDL2's Reed-Solomon code was checked against ICAO Annex 10 (field, roots, which checks a short
block sends) and confirmed on a public recording, and tried on the radio's failed bursts, with the result above.

## What could still change it

- A wider FM demodulator range in the RF chip (FD6818), if a register for it exists; none is documented.
- An I/Q path from the RF chip, if one is ever found on this board.
- Captures from someone living near an airport, to see whether strong real signals fare better than the bench ones.

**For testers:** the diagnostic build is `python3 tools/build_current.py --vdl2-capture`; the captures are read with
[`tools/fork/vdl2_capture.py`](../tools/fork/vdl2_capture.py). Captures of real traffic are welcome.

## Standards

ETSI EN 301 841-1 and -2 (VDL Mode 2), ICAO Annex 10 Vol. III (6.4.3.1.2, the Reed-Solomon code), ICAO Doc 9776 (VDL
Mode 2 manual).
