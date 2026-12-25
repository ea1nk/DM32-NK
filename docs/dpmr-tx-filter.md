<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 EA1NK -->

# dPMR: the transmit filter

**English** · [Español](dpmr-filtro-tx.md)

> For information only: a home setup with a HackRF, not an accredited laboratory ([why](mediciones/README.md)).

dPMR sends 2400 symbols/s, shaped by a root raised cosine with roll-off 0.2 and with ±1050 Hz at the outer symbols
(ETSI TS 102 490 12.2.2). The HR_C7000's 4FSK path only filters at 4800 symbols/s. Until now each dPMR symbol went
through it twice, which gives a pulse close to a rectangle. Its sidelobes fell into the next 6.25 kHz channel.

Now dPMR plays from the FM sample RAM at 8 kHz, as D-STAR's Gaussian path does, with the pulse of the standard:

| | |
|---|---|
| Patch | [`integration/current/dpmr-tx-filter.patch`](../integration/current/dpmr-tx-filter.patch) |
| Pulse | root raised cosine 0.2, 12 symbols long, 10 phases (3 symbols are 10 samples), Kaiser window |
| Table | `drivers/modem/hrc7000/hrc7000_tx2400.inc`, from [`tools/fork/gen_tx2400.py`](../tools/fork/gen_tx2400.py) |
| Deviation | 1050 Hz at the outer symbols, scale measured on the air on a radio with the RF-A section |
| FM limiter | raised from the board's 5 to 8 while dPMR sends, so the pulse's overshoots pass (about 2.2 kHz) |
| NXDN | unchanged: it keeps the chip's path |

## Measurements

DM-32UV at L− on 433.475 MHz. HackRF One at 3 m with an antenna, captured 100 kHz below the channel and measured with
[`tools/fork/hackrf_measure.py`](../tools/fork/hackrf_measure.py). Adjacent channel: power in 4.375 kHz (0.7 × the
spacing) centered at ±6.25 kHz, relative to the channel's own.

| | Before | 1. Filter | 2. + deviation | 3. + limiter |
|---|---|---|---|---|
| 99 % occupied bandwidth | 4.41 kHz | 3.27 kHz | 3.74 kHz | 3.88 kHz |
| Adjacent channel, raw | −40.4 / −40.3 dB | −48.9 dB | −48.4 dB | −48.3 dB |
| Adjacent channel, the radio's own (receiver floor subtracted) | −44.6 / −42.3 dB | below the floor | below the floor | below the floor |
| Deviation at the symbols (`dpmr_rx.py`, its 2 % excess taken off) | about 1020 Hz | about 790 Hz | about 930 Hz (peaks clipped) | about 1070 Hz |
| Deviation peaks, 99.9th percentile | 1491 Hz | 1491 Hz | 1457 Hz | 1775 Hz |
| Decoding | CRC ok | 50 of 50 CRC ok | 50 of 50 | 50 of 50 |

`dpmr_rx.py` reads an ideal 1050 Hz signal as about 1073 Hz: the figures above have that taken off.

Before, each symbol twice through the 4800 filter:

![Before](mediciones/dpmr-filtro/antes.png)

After, with the standard's pulse (receiver at the same gain):

![After](mediciones/dpmr-filtro/despues.png)

After, with 16 dB more receiver gain. The flat floor and the bumps at ±13.5 kHz are the HackRF's own: a Yaesu FT1D
shows them too. The radio's skirt reaches that floor at about ±4 kHz.

![After, more gain](mediciones/dpmr-filtro/despues-ganancia.png)

Final: filter, measured deviation and the limiter raised (same receiver gain as above):

![Final](mediciones/dpmr-filtro/final.png)

## Limits

- The HackRF can't show an adjacent channel below about −49 dB here. EN 301 166 and EN 303 405 ask for −60 dB. The
  pulse is the standard's, but a receiver with more dynamic range is needed to confirm that figure.
- The first build sent 790 Hz instead of 1050 Hz: the table took D-STAR's scale (2100 counts for 1200 Hz), and this
  radio gave less. Step 2 uses the measured scale. Its levels were then right, but the board's 12.5 kHz FM limiter
  (5) clipped the pulse's peaks near 1.4 kHz; step 3 raises it to 8 while dPMR sends.
- RF-B radios take 17/21 of the RF-A scale, the ratio D-STAR's two tables have. Not measured on an RF-B radio.
- A DM-32UV is not PMR446 equipment, whatever its spectrum: that needs type approval, an integral antenna and 500 mW
  ERP at most.
