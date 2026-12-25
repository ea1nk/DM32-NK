<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 EA1NK -->
# DM-32UV: power amplifier transients at switch-on and switch-off

**English** · [Español](RAMPA-AMPLIFICADOR.md)

24 December 2026 · EA1NK · bench: DM-32UV at L− on 433.475 MHz, HackRF by antenna about 3 m away, LNA 0, VGA 10

> For information only: a home setup with a HackRF, not an accredited laboratory ([why](../README.md)).

## Summary

- **The problem.**
  - At the end of every DMR burst and at FM PTT release, the radio throws about **−30 dBc** into the adjacent channels.
    EN 300 113 7.9.4.2 allows **−50 dBc** at 12.5 kHz.
  - At the start of every DMR burst the peak is about −42 dBc, lower but also above the limit.
- **The cause.** The amplifier switches off at once. Power falls in about 0.3 ms, and what sets the fall is releasing the
  pin that selects the amplifier.
- **First try: a ramp on the amplifier's DAC** (firmware 2717b36b-eu). **It didn't work:**
  - the peak stayed at −30/−31 dBc, with 600 µs and 1500 µs ramps and with ramps taken lower;
  - the power loop takes milliseconds to follow the DAC, and a DMR burst leaves only 1.5 ms for the ramp.
- **Second try: a long ramp in FM only** (8 ms down and 3 ms up, to the amplifier's real floor; firmware 3e49107e-eu).
  **It works at PTT release:** the peak falls from −29 to −40 dBc. That is within what the HackRF sees fluctuate with a
  steady carrier (section 6.1), so the transient can no longer be told from the instrument.
- **DMR** keeps its cut as it was. It needs a control faster than the DAC (section 7).

## 1. How it is measured

HackRF captures at 2 MS/s, tuned 100 kHz below. Each channel's power is filtered and followed in time:
- **own channel:** ±10 kHz;
- **adjacent channel:** 8.5 kHz wide at ±12.5 kHz, EN 300 113 7.4's receiver;
- **window:** 0.05 to 0.1 ms;
- **reference (0 dBc):** the carrier's power through the same filter.

It approximates the standard's transient measuring receiver (7.9.3.4), which I don't have. The −30 dBc peaks are 20 dB
above the HackRF's floor, so they are the radio's.

Tools (in this folder's `herramientas/`):

| Tool | What it does |
|---|---|
| `tran.py` | the adjacent channel's power over time and its peak |
| `edges.py` | the peaks per edge: first rise, burst edges and final fall |
| `edgeplot.py` | power and frequency, 2 ms each side of an edge |
| `adjedge.py` | the median of all the edges in a capture, to compare two captures |

## 2. The problem, before changing anything (firmware 28b17644-eu)

| Edge | Peak in the adjacent channel |
|---|---|
| DMR, end of every burst | −30.8 dBc (median), −29.5 dBc (maximum) |
| DMR, start of every burst | −41.5 dBc (median) |
| FM, PTT release | about −30 dBc |
| FM, PTT press | −42.8 dBc |

![DMR: adjacent channel power at every burst](04b-dmr-transitorios.png)

![DMR: one burst, edges in detail](04c-dmr-flanco.png)

![FM: edges at press and release](00c-fm-flancos.png)

- Power rises from −50 to 0 dB in about 0.25 ms and falls in about 0.5 ms, with a sharp cut at the end.
- The frequency doesn't jump at the edges. The splatter comes from the amplitude.
- The firmware itself says so in `docs/spec/hardware-dm32.md`: "The PA drops at once"; it switches off 0.3 ms after the
  last symbol.

## 3. How the DM-32UV controls its amplifier

- `DAC_DATA_B` (12 bits) is the reference of a **power loop** (APC).
- Two pins choose the VHF or the UHF amplifier.
- `pa_off()` sets the DAC to 0 and releases the pins at once. Then the RF chip (FD6818) goes to receive.
- DMR key-up (`docs/spec/pa-keyup.md`) already knows the loop is slow:
  - the reference goes through a low-pass;
  - its constants give 0.5 to 1.35 ms for it to rise;
  - to reach the first symbol in time, the firmware charges the loop with a "boost" before selecting the amplifier.

## 4. First try: a DAC ramp (firmware 2717b36b-eu)

**What was done** (`dm32-pa-ramp.patch`, first version):
- At the end of every DMR burst and at FM PTT release, the DAC falls in a cosine shape over 600 µs, down to the edge of the
  dead zone key-up uses (`dead_pm`, 0.793 of level L).
- Then the amplifier switches off, and 200 µs later the FD6818 goes to receive.
- In FM, also a 1 ms rise.
- The times can be changed over the debug link (operation 37).

**Result: the fall gets longer, but the peak doesn't drop.** The fall went from 0.15 to 0.81 ms (90 to 10 %), and the peak
stayed at −31 dBc:

![DMR with the 600 µs ramp: one edge](16b-dmr-rampa-600-flanco.png)

![DMR: before and with the 600 µs ramp, median of all edges](16-dmr-rampa-600-adyacente.png)

In the own channel (dotted lines), power before and now almost match. The adjacent channel's peak comes in the sharp
drop at the start, before the ramp does anything.

**With a 0 ramp and with 1500 µs** (changed through operation 37, without flashing), the peak goes from −30.3 to −36.7 dBc
and comes a little later. It helps a little, but power still falls 25 dB in about 0.25 ms:

![DMR: 0 ramp against a 1500 µs ramp](17-dmr-rampa-0-y-1500.png)

## 5. Why it didn't work

### 5.1 The ramp's floor was too high

Static power was measured with the radio in FM, setting the DAC with `radio tx-drive`, one 1 s press per value:

![Static power against the DAC](20-curva-potencia-dac.png)

| DAC | Power |
|---|---|
| 1575 (L−) | 0 dB |
| 1200 | −10.2 dB |
| 1000 | −32.1 dB |
| 900 | −40.7 dB |
| 800 | −46.2 dB |
| 700 or less | about −47.7 dB (the leak with the amplifier unpowered) |

- A first series, between 1300 and 1650, gave only about 5 dB of change. It matches the curve's shape, but two presses
  weren't detected in that series and it isn't used for the figures.
- **In amplitude the curve is almost a straight line crossing zero at about 990** (0.57 of level L).
- The first ramp stopped at 1386 (0.793 of level L), where power was almost L−'s. It took off only about 3 dB, and the rest
  was still cut at once.
- `dead_pm` is for timing key-up; it is not where the amplifier switches off.

### 5.2 The power loop is slow

With the floor corrected (0.45 of level L, about 787) and a 1 ms ramp, tried through operation 37:
- power falls only about 4 dB in the first 0.8 ms;
- then drops at once when the pin is released.

![FM: the fall with the three ramps](19-fm-bajada-tres-rampas.png)

![DMR: ramp to 0.45 of level L in 1 ms](18-dmr-rampa-honda-1ms.png)

So:
- The loop follows the DAC with a delay of milliseconds. A DAC ramp shorter than that hardly moves the power.
- The fall is set by releasing the amplifier's pin, which is a switch and drops it in about 0.3 ms.
- **DMR:** TS 102 361-1's mask (10.2.3.1.1) leaves only 1.5 ms after the last symbol, then the radio must receive again.
  There is no time to lower the power with the DAC.
- **FM:** at release there is no hurry, and a ramp of several milliseconds should show.

### 5.3 Before and after the first try

![Before and after: DMR and FM](15-rampa-antes-despues.png)

| Case | Peak in the adjacent channel at the end |
|---|---|
| DMR, before | −30.2 dBc |
| DMR, 600 µs ramp | −30.2 dBc |
| DMR, 1500 µs ramp | −31.1 dBc |
| FM, before / 600 µs / 1 ms deeper | −29.0 / −30.5 / −31.2 dBc |

## 6. Second try: a long ramp in FM only (firmware 3e49107e-eu)

**What was done** (`dm32-pa-ramp.patch`, second version):

| Constant | Value | What it does |
|---|---|---|
| `fm_fall_us` | 8000 | at PTT release: the DAC, from the level to the floor, in a cosine shape |
| `fm_tail_us` | 300 | then the amplifier stays off this long before the FD6818 goes to receive |
| `fm_rise_us` | 3000 | at PTT press: the amplifier selected with the DAC at the floor, and the DAC rises in a cosine shape |
| `fm_floor_pm` | 450 | the floor: 0.45 of level L, below where the amplifier starts to give power |

- DMR cuts as before again: the ramp gained nothing and delayed the return to receive by about 0.8 ms.
- The four constants can be changed through operation 37, for example
  `radio pa-keyup 793 500 1350 1500 400 900 0 8000 300 3000 450`. The view shows them in `pa_keyup.fm_ramp`.

### 6.1 Result

Measured with the same setup as "before", after flashing 3e49107e-eu (`pa_keyup.fm_ramp=8000/300/3000/450`):

![FM: before and with the long ramp, at press and release](21-fm-rampa-larga-antes-despues.png)

To know what counts as a transient, each edge is compared with how much the adjacent channel fluctuates mid-transmission,
with the same 0.05 ms window:

| | Steady: median / p99.9 / maximum | At press | At release |
|---|---|---|---|
| Before | −48.4 / −39.2 / −37.1 dBc | −41.4 dBc | **−29.1 dBc** |
| Long ramp | −47.9 / −38.6 / −36.3 dBc | −40.6 dBc | **−40.3 dBc** |

- **At release.**
  - Before, the peak stood 8 dB above the steady maximum. Now it is within the fluctuation: at least about 11 dB less.
  - Power falls smoothly for about 4 ms down to about −37 dB. The final cut, from −37 to −60 dB, leaves no peak any more.
- **At press.**
  - The peak is within the fluctuation both before and now. In FM there was no transient that stood out.
  - The rise is still fast (−42 to 0 dB in about 0.3 ms), although the ramp is 3 ms: the loop rises fast and falls slowly.
- **The measurement's limit.** The median of the HackRF's floor in the adjacent channel is −48 dBc. This setup can't
  confirm the −50 dBc is met, only that the transient can no longer be told from the instrument.

**DMR, unchanged**, as intended. The peak at the end of the burst is −30.3 dBc (−30.7 before), and the levels are still
right (±1902 / ±654 Hz):

![DMR on 3e49107e: the same as before](22-dmr-3e49107e-sin-cambio.png)

## 7. DMR: what is left to try

- **A fast power control.** An output gain in the FD6818, if one exists and is documented. I know of none.
- **Starting the fall earlier.** Lowering the reference before the end of the burst, allowing for the loop's delay. But
  that lowers the power of the last symbols, and the mask allows only −3 dB within the 27.5 ms.
- **The rise (−42 dBc).** Power appears at once when the amplifier is selected with the loop already charged. `ease_pm`,
  the setting that limits how fast the loop rises, didn't change it (tried with 100 and 40 through operation 37). Fixing it
  means redesigning key-up.

## 8. Files

| What | Where |
|---|---|
| Patch | `integration/current/dm32-pa-ramp.patch` |
| Firmware measured | 28b17644-eu (before), 2717b36b-eu (first try), 3e49107e-eu (FM ramp) |
| Main report | [REPORT.md](REPORT.md), in this folder |
