<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# VDL2 on the DM-32UV: why it doesn't decode yet

**English** · [Español](vdl2-limites.md)

**VDL2 is out of every image since 2026-12-29**: tried beside an airport that day, it decoded nothing. The receiver is
written and checked against the standards (its decoder and tools stay in the tree, behind `CONFIG_VDL2`), but on this
radio it does not decode real frames. This page says why, with what was measured.

## In short

- The decoder itself is right: on the PC it decodes generated signals that follow ETSI EN 301 841-2 and ICAO Doc 9776,
  and a public recording of real traffic confirmed its Reed-Solomon code.
- On the radio, bursts are found (their header is read), but **every frame fails its CRC**.
- **The cause is the radio's receive path, not the decoder.** The DM-32UV has no I/Q output: data modes are read from the
  RF chip's **FM discriminator**. VDL2 is D8PSK, and a quarter or more of its symbols come out wrong through it.
- With no other path on this hardware, it can't be fixed in firmware for now.

## Definitive finding (26 December 2026)

A campaign of controlled bursts sent with the HackRF, 8 without any 180 degree step and 8 with isolated ones, each
step compared with the one sent, settles the cause (tools in `tools/fork/vdl2_forense/`):

![Sample-by-sample traces around 135 and 180 degree transitions, capture against the ideal](vdl2-trazas-180-135.png)

| Steps | Symbol error |
|---|---|
| 180 degrees | **93 %** |
| The others, in bursts without 180 degree steps | 8.6 %; **0.3 % with a linear equalizer** |
| 180 degrees with that equalizer | 97 % |

- In an ideal FM discriminator a 180 degree transition is a narrow frequency peak, about 7.5 steps per symbol (some
  9.8 kHz), while the envelope passes near zero. The radio's output tops out near 4 steps per symbol (some 5.6 kHz),
  the height of a 135 degree transition, with either sign.
- Integrated, a 180 degree step reads like a 135 degree one (median 3.31 for both): **the half turn reaches the audio
  as a +-135 degree step of random sign**. The RF chip's demodulator compresses or truncates the peak, or loses phase
  where the envelope crosses near zero; no sample reaches the ADC's full scale.
- Against the ideal through the radio's fitted linear response, 98 % of 180 degree transitions keep a residual a linear
  path cannot explain (19 % in a linear simulation, with either sign), against the step's sign 98 % of the time, about two samples wide.
  Not an additive FM click. In that batch it leaves no dominant tail in the neighbors' error rate (13-14 % next to a 180
  degree step, 15 % elsewhere), at that signal level.
- The bandwidth and phase share is real but linear: a 21-tap equalizer takes the other steps from 8.6 % to 0.3 % wrong,
  and in the linear simulation it brings 180 degree steps from 27.5 % to 0.4 %. On the radio they stay 97 % wrong: the
  collapse is not linear and nothing brings it back.
- Clipping, median filters and a central window don't bring it back either, and Reed-Solomon erasures can't: a 180
  degree step can't be told from a 135 degree one.
- On real VDL2 the 180 degree steps alone give about 11.5 % symbol errors and the rest about 6 %: the 20 to 30 %
  measured on 25 December.

**The audio / FM discriminator path is closed for VDL2 on this radio.** Only a real IF or I/Q point, or an external SDR,
would reopen it.

## A shape detector, in simulation (28 December 2026)

The campaign left one question open: whether the shape of the pulse the chip leaves on a 180 degree step, even with
the integral of a 135 degree one, tells them apart. `tools/fork/vdl2_forense/modelo_chip.py` tests it in simulation,
without the radio: D8PSK with the standard's pulse, an IF filter, a limiter-discriminator at an internal rate, a
deviation clip (the nonlinearity that fits what was measured: a residual always against the step's sign, about two
samples wide), the measured audio roll-off and 32 kHz. On that output it compares the firmware's detector (the
symbol's integral) with a Viterbi over shape templates per step triple, each half turn's own way round learnt, trained
on the simulation itself: the best possible case, the exact model and as much training as one likes.

| Model (25 dB) | Integral: 180 degree wrong | Shape Viterbi: 180 degree wrong | Viterbi: the rest wrong |
|---|---|---|---|
| Linear, no clip | 0.6 % | 0 % | 0.1 % |
| Clip at 5.6 kHz, discriminator at 64 kHz | 100 % | 27 % | 3.9 % (the 135 degree ones) |
| Clip at 7 kHz, 6 kHz IF, discriminator at 64 kHz | 92 % | 33 % | 0.8 % |
| The same, trained on 16 bursts of 300 symbols (what a campaign gives) | 93 % | 58 % | 1.2 % |
| Clip at 9 kHz, 10 kHz IF | 99 % | 42 % | 0.3 % |

With any clip, the Viterbi leaves at least a quarter of the 180 degree steps wrong: 3.5 % symbol errors from them
alone, ten times what the Reed-Solomon corrects. No clip model fully reproduces the integral measured on the radio
(3.31; the models give 1.5 to 2.5), so the chip keeps somewhat more than they assume, but the shape that remains, at 3
samples per symbol and 9 kHz of audio, does not separate 180 from 135 degrees. It is a simulation, not a measurement:
`analyze.py` now carries the same detector (the "shape Viterbi" row) to run on the 26 December campaign's captures,
which are the definitive test; with 8 bursts of each kind it is short of data (on the linear simulation it fails 35 %
with 8 and 0.9 % with 16), so that campaign should be `--n 16` or more. It does not change the conclusion.

## Known limits

| Limit | What happens |
|---|---|
| **180° phase steps** | D8PSK sends 3 bits per symbol as a phase step of 0°, ±45°, ±90°, ±135° or 180°. The FM discriminator gives the step as a frequency pulse. Steps up to ±135° come out clean; the **180° steps** pass through zero amplitude, and the discriminator loses part of the jump: they come out at 2.4-4.2 units, overlapping the ±135° steps (3 units) |
| **Symbol errors** | On 22 December, with the best threshold, about 10 of 142 symbols were wrong in a burst. Compared symbol by symbol with what was sent, on 25 December: **35 to 55 of 164 wrong** (a quarter to a third), and at every step size, not only 180° |
| **Error correction can't absorb it** | VDL2's Reed-Solomon code (ICAO Annex 10 Vol. III 6.4.3.1.2) corrects a few octets per block. Tried on the PC on the radio's captures: it rescued 2 of 32 failed bursts (from 3 to 5 good out of 35), both short ones. Not worth putting in the radio |
| **The audio path** | Measured with FM tones: flat from 100 Hz to about 8 kHz, −4 dB at 9 kHz, −8 dB at 12 kHz, no high-pass and no de-emphasis. An equalizer that undoes that roll-off takes the errors from 46 to 39 of 164 on average (32 bursts): a little, far from decoding |
| **Audio level** | At the default audio gain the samples clip; about 5 dB less removes the clipping, but frames still fail. Not the cause |
| **Signal level** | The errors are lowest at a medium level and rise with a strong signal (the receiver overloads): a nearby aircraft would not fix it |
| **The RF chip's settings** | Tried on 25 December: its receive filter width, the AFC off, the gain after the demodulator and the audio gain. None gave a frame with a good CRC |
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

On 25 December a second round compared every symbol with the one sent, at fractions of a sample, and swept the audio
path with FM tones, the signal level and the RF chip's settings: the figures in the table.

## What could still change it

- An I/Q path from the RF chip, if one is ever found on this board.
- Captures from someone living near an airport, to see whether strong real signals fare better than the bench ones.

**For testers:** the diagnostic build is `python3 tools/build_current.py --vdl2-capture`; the captures are read with
[`tools/fork/vdl2_capture.py`](../tools/fork/vdl2_capture.py). Captures of real traffic are welcome.

## Standards

ETSI EN 301 841-1 and -2 (VDL Mode 2), ICAO Annex 10 Vol. III (6.4.3.1.2, the Reed-Solomon code), ICAO Doc 9776 (VDL
Mode 2 manual).
