<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# TETRA on the DM-32UV: why it can receive but not transmit

**English** · [Español](tetra-tx-limites.md)

The EU image receives TETRA (networks and direct mode: signalling, voice with ETSI's tables, statuses and text
messages). It cannot transmit TETRA, not even a short message in direct mode. This page says why, when the same radio
does transmit P25, NXDN and dPMR.

## In short

- P25, NXDN, dPMR, DMR and D-STAR are **constant-envelope FSK at 2400 or 4800 symbols/s**. Each needs a frequency
  modulator fed with a signal under 4 kHz wide and a deviation of 1 to 2 kHz. The radio has two such paths.
- TETRA is **π/4-DQPSK at 18 000 symbols/s** in a 25 kHz channel: a phase and amplitude modulation, 3.75 to 7.5 times
  faster than any of those.
- As FM, TETRA would need a **modulating signal up to 65 kHz wide and peaks of 26 kHz deviation**. The radio's paths
  carry **4 kHz at most, with about 5 kHz of deviation**.
- Receiving works because receive has a path transmit lacks: a **32 kHz copy of the discriminator**. There is no
  transmit counterpart.

## How the other modes transmit

The HR_C7000 baseband chip offers the MCU two ways to the modulator (RadioFoundry's `docs/spec/modem-hrc7000.md`; the
source files named here are in the firmware tree that `tools/build_current.py` builds):

| Path | What it carries | Modes sent through it |
|---|---|---|
| The chip's own DMR 4FSK modulator | 4800 symbols/s, root raised cosine 0.2 pulse; 2400 by sending each symbol twice | DMR, NXDN |
| The FM sample RAM | 16-bit samples at **8 kHz** (two 256-sample halves, 32 ms each) | P25 C4FM (4800 symbols/s), dPMR (2400), D-STAR GMSK (4800 bit/s) |

The second path is the one this fork uses for P25 and dPMR: the firmware computes the frequency waveform (the standard's
pulse, through `hrc7000_tx4800.inc` for P25) and the chip frequency-modulates the carrier with it. It works because
those signals fit:

| Mode | Symbol rate | Outer deviation | Modulating signal |
|---|---|---|---|
| P25 C4FM | 4800 /s | 1.8 kHz | about 2.9 kHz wide |
| dPMR | 2400 /s | 1.05 kHz | about 1.5 kHz wide |
| 8 kHz sample path | | about 5 kHz at most (measured, chapter 8.4 of the modem spec) | **4 kHz at most** (half the sample rate) |

The firmware's transmit model also only accepts 2- or 4-level FSK (`hrc7000_air_tx_fit`).

## What TETRA asks for

EN 300 392-2 5.3 and 5.6: 36 kbit/s, π/4-DQPSK, 18 000 symbols/s, root raised cosine filter with roll-off 0.35; the
signal occupies about 24.3 kHz. The phase steps ±45° or ±135° each symbol, and the **amplitude goes down almost to zero**
between some symbols. A transmitter for it needs an I/Q modulator and a linear power amplifier, which the DM-32UV doesn't
have: its transmit chain is a frequency modulator.

The one way left would be to send TETRA's phase through the frequency modulator, at constant amplitude (P25 does
something like it: its C4FM transmitter feeds CQPSK receivers). `tools/fork/tetra_fm_equivalent.py` computes what that
would take, from 20 000 random symbols through the standard's filter:

| Quantity | TETRA as FM | What the radio has |
|---|---|---|
| Envelope, minimum against rms | 0.02 (lost at constant amplitude) | constant |
| Deviation, rms | 7.1 kHz | about 5 kHz peak |
| Deviation, 99th percentile | 26.4 kHz | |
| Modulating signal, 99 % of its power below | 65 kHz | 4 kHz |

The peaks come from the near-zero amplitude: where the envelope passes close to zero the phase turns fast. Clipping them
and dropping the amplitude would add error that the standard limits (vector error at symbol time, 6.6.1.2); even
ignoring that, the 8 kHz path is **16 times too narrow** for the modulating signal and the deviation is short several
times over. The DMR modulator can't help either: its symbol rate and pulse are fixed for DMR.

## Why receive works

The receiver doesn't need the I/Q either: it takes a **32 kHz copy of the RF chip's FM discriminator**
(`rx_wide_start`), which carries TETRA's phase changes well enough to decode π/4-DQPSK differentially. The DM-32UV's
board table (`hrc_baseband` in `platform/hrc7000/dmr_glue.c`) declares that receive tap and **no transmit path from the
MCU** (`tx_start = NULL`): there is no 32 kHz or I/Q way into the modulator.

## Other things it would need

Even with a wide enough path, transmitting TETRA would also need the TDMA burst timing of direct mode (slots of
14.17 ms, ramps, the master's synchronization) and, for voice, an ACELP encoder. Those are firmware work; the path is
hardware.

## What can be done

- **Receive**, as the EU image does: networks and direct mode, calls, voice, statuses and text messages.
- **Transmit TETRA from a PC with an SDR** such as the HackRF: the bench generators used to test this receiver (built from the host tests' signal code in
  the firmware tree, `tests/host/tetraTest.c` and `tetraDmoTest.c`) already send a network cell and direct mode calls and short data that this radio receives (for tests, on a frequency and at a
  power the licence allows).

## Standards

- ETSI EN 300 392-2 V3.8.1, clauses 5.3 (modulation rate), 5.6 (modulation filter), 6.6.1.2 (vector error).
- ETSI EN 300 396-2 and -3 (direct mode).
