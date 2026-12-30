<!-- SPDX-License-Identifier: GPL-3.0-or-later -->
<!-- Copyright (c) 2026 EA1NK -->

# POCSAG pages from the radio

**English** · [Español](pocsag-tx.md)

The radio already received POCSAG, FLEX and ERMES pages in **Signal tools > POCSAG**. It now also **sends POCSAG pages**
(ITU-R M.584-2, annex 1) from an FM channel, and pages **to your own number (RIC)** also reach **Messages**, where they
are answered like Yaesu or NXDN ones.

> Status: **tested on the air on 2026-12-29** on a DM-32UV (RF section A) at 434.375 MHz and minimum power: the three
> rates decode on a PC (HackRF and multimon-ng), a page sent from the HackRF to My RIC reaches Messages and is answered
> from there, and the deviation is ±4.5 kHz after the driver fix (below). It costs 3.9 KB of flash and 256 B of RAM
> (the stack check passes). Still to do: read it with a real pager, and measure the adjacent channel with a better
> analyzer than the HackRF.

## Settings

**Settings > Modes > POCSAG**:

| Row | What it is |
|---|---|
| **My RIC** | Your pager number, 0 to 2097151. With 0 no page is yours. A page to this number shows in the POCSAG list like the rest **and in Messages**, with a sound and vibration |
| **Send to RIC** | The number a new page goes to, to start with; it can be changed while writing. It is also where a **reply** from Messages goes: a POCSAG page doesn't say who sent it |
| **Rate** | 512, 1200 or 2400 bit/s. DAPNET and most pagers use 1200 |
| **Function** | A (numeric: digits, space, hyphen, parentheses and U) to D (7-bit text). Text pagers expect D |

They are kept in the codeplug (key 0x0011).

## Sending

On an FM channel that transmits: **Messages > New POCSAG page**, the destination RIC (keypad), a quick reply or
**Write...** (up to 80 characters; anything that isn't 7-bit ASCII goes out as "?"). On sending, the radio:

1. stops the data receiver that was listening (the POCSAG screen, for example);
2. puts the RF chip in its digital mode, as for dPMR or D-STAR;
3. sends the page through the HR_C7000's FM sample RAM: a preamble of 576 reversals, the sync word, the address in
   the frame its number belongs to (the three low bits), the text, idle words to close the batch and one idle word at
   the end; two-level NRZ, a 0 on the high frequency;
4. goes back to the FM channel as it was and, if the pager receiver was open, starts it again.

A page takes about 0.9 s at 1200 bit/s (one batch), longer if the text needs more than one batch. The radio says
**"Page sent"** or **"Page not sent"** (channel busy, scanning, TX inhibited, not FM, no air provider for the rate).
PTT while a page goes out is refused with a beep.

Receiving is unchanged: with the POCSAG screen open every page is decoded; those to **My RIC** are copied to Messages
(just one even if the network repeats it the next minute). Reception works only with that screen open, as before.

## Measured on the radio (2026-12-29)

Bench: DM-32UV with the EU image, FM VFO at 434.375 MHz, power **L-**; HackRF tuned 100 kHz below
(`hackrf_transfer -r … -f 434275000 -s 2000000 -a 0 -l 16 -g 16`), measured with `tools/fork/hackrf_measure.py` and
decoded with `multimon-ng -a POCSAG512|1200|2400` on the discriminator. The page: "On my way" to RIC 2000121, function
D. The HackRF doesn't go below about −44 dB in the 17.5 kHz window, so that figure is the instrument's floor.

| Rate | Plateaus (±) | Peak (p99) | 99 % occupied bandwidth | Adjacent at 12.5 kHz | Adjacent at 25 kHz | multimon-ng |
|---|---|---|---|---|---|---|
| 512 bit/s | 4.4-4.6 kHz | 4.8 kHz | 9.6 kHz | −40 dB | −44 dB (floor) | address, function and text right |
| 1200 bit/s | 4.4-4.6 kHz | 4.9 kHz | 10.4 kHz | −39 dB | −44 dB (floor) | right |
| 2400 bit/s | 4.3-4.7 kHz | 5.1 kHz | 12.8 kHz | −35 dB | −44 dB (floor) | right |

| | |
|---|---|
| ![The four spectra: 1200 before, 512, 1200 and 2400 final](capturas/pocsag-tx/espectros.png) | |
| ![Spectrum at 1200 bit/s](capturas/pocsag-tx/espectro-1200.png) | ![Spectrum at 2400 bit/s](capturas/pocsag-tx/espectro-2400.png) |
| ![The discriminator at the three rates](capturas/pocsag-tx/discriminador.png) | ![Spectrum at 1200 bit/s before the fix](capturas/pocsag-tx/espectro-1200-antes.png) |

What was found and changed:

- **The deviation came out at ±2.3-2.7 kHz** (half), the same at the three rates. It wasn't the FD6818's bandwidth:
  writing its register 0x43 to 25 kHz in the middle of a burst changed nothing. It was the two-point modulation
  setting: the sample RAM path used D-STAR's modulation bytes (scaled to 1200 Hz), and with them the chain saturates
  near 2.7 kHz. POCSAG now scales the modulation bytes to 3000 Hz (`NRZ_BIAS_HZ`) and the samples are 1200/3000 of what
  they were, in the linear range measured with dPMR; the scale also went down 4 % (`NRZ_COUNTS_PER_HZ_Q8` 596 → 570)
  because 596 gave 4.7 kHz, the same excess as the 4FSK tables.
- **At 2400 bit/s the unsmoothed step rang up to 6 kHz** through the chip's interpolation, with the adjacent channel at
  12.5 kHz at −25 dB. Each edge is now a two-sample ramp (half the step, then the rest): 5.1 kHz peak and −35 dB.
- **DC:** no tilt shows in the longest runs (the filler nulls at the end of the text); the FD6818's DC filter doesn't
  affect these rates.
- **Receive and reply** ([the page received](capturas/pocsag-tx/recibido.png), [opened in Messages](capturas/pocsag-tx/mensaje.png)):
  a page made with this repository's encoder (`pocsag_tx.h`) and sent by the HackRF at minimum gain to RIC 2000120 at
  1200 bit/s shows on the POCSAG screen ("1 received, 0 damaged"), in the pop-up and in Messages as "From POCSAG →
  2000120 (POCSAG)". Reply "OK" from there sends the page to the default RIC and it decodes on the PC. After sending,
  the POCSAG screen keeps receiving. At 512 and 2400 bit/s the same: both pages arrive whole ("2 received, 0 damaged",
  [capture](capturas/pocsag-tx/recibido-512-2400.png)).

Against the standards:

- **ITU-R M.584-2, annex 1:** direct FSK, ±4.5 kHz, 0 on the high frequency, 512/1200/2400 bit/s, a 576-reversal
  preamble, BCH(31,21) words with parity. It complies in format (multimon-ng and the radio's receiver read it) and in
  deviation (±4.4-4.7 kHz).
- **ETSI EN 300 113 (land mobile emissions):** asks for an adjacent channel of −60 dBc or less. With 25 kHz spacing,
  that of pager channels at ±4.5 kHz, the measurement gives −44 dB, which is the HackRF's floor: the radio is below it,
  but by how much this instrument can't tell. With 12.5 kHz spacing the signal doesn't fit (−35 to −40 dB, 9.6 to 12.8
  kHz occupied): a POCSAG page at ±4.5 kHz is a 25 kHz channel emission, and the frequency has to be chosen for that.

Still to do: read it with a real pager at 1200 bit/s (and on DAPNET only with its operator's authorization), and the
adjacent channel with an analyzer with more dynamic range. All of the above is from a radio with **RF section A**; on
RF-B radios (those that come with the NRFB firmware) the driver keeps the board's own modulation bytes and dPMR's 17/21
scale, unmeasured: if you have one, the deviation needs checking.

## Code and tests

| Where | What |
|---|---|
| `experimental/pocsag/pocsag_tx.h` | Encoder (BCH(31,21) and parity, batches and frames, text and numeric) and NRZ baseband; `test_pocsag_tx.c` runs it through the radio's receiver with noise, at the three rates |
| `integration/current/pocsag-tx.patch` (`pocsag-tx-eu.patch` for the EU image, whose Messages carry TETRA) | HR_C7000 driver (NRZ profile, sample RAM fill with a ramp at 2400, modulation bytes at 3000 Hz, limiter), `core/radio/radio_pocsag.c` (settings, the air session of a page), core (`RREQ_POCSAG_SEND`, pages to My RIC into Messages), UI (Settings > Modes > POCSAG, Messages, composer) and translations |
| Host tests | `hrc7000AirTest` (the sample RAM), `radioCoreTestPocsagTx` (a page to our number in Messages; ours goes out whole, the receiver comes back), `uiSignalToolsTest` (the settings page and the Messages flow) |

```sh
cc -O2 -Wall -Wextra -Werror -Iexperimental/data-rx experimental/pocsag/test_pocsag_tx.c -lm -o build/test_pocsag_tx && build/test_pocsag_tx
make -C build/current/tests/host hrc7000AirTest radioCoreTestPocsagTx uiSignalToolsTest
```

`CONFIG_POCSAG_TX` goes with `CONFIG_CW` (the data receivers), `CONFIG_APRS_RX` (the Messages list) and
`CONFIG_DSTAR_TX_GMSK` (the sample RAM path); without one of them it turns itself off. `tools/build_current.py` warns
when an option takes it away (`--without p25` or `--with satellite` drop D-STAR and with it the path; `--without aprs`,
the list).
