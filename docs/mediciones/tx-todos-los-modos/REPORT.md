<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 EA1NK -->
# DM-32UV: every mode's transmitter against the standards

**English** · [Español](INFORME.md)

24 December 2026 · firmware `28b17644-eu` (EU work image, with TETRA receive and dPMR) · EA1NK

> For information only: a home setup with a HackRF, not an accredited laboratory ([why](../README.md)).

## Summary

**What is right**

- **Modulation of every digital mode.** Each symbol's level is within the ±10 % tolerance DMR uses, with an FSK error of
  3 to 8 %.
- **Decoded by a third-party receiver.** Checked on the PC:
  - dPMR: 50 of 50 CRCs good.
  - D-STAR: dsdccx reads the header, MY EA1NK, YOUR CQCQCQ.
  - YSF: 40 frames in 4 s.
  - APRS: FCS good.
- **FM.**
  - The 1750 Hz tone is exact (1750.0 Hz), and the CTCSS is at 88.49 Hz with 297 Hz of deviation.
  - With no audio, the residual modulation noise is 10 Hz rms.
- **dPMR is the cleanest mode.** 2.8 % FSK error and −54 dB net in the adjacent channel: the RRC filter of 21 December
  shows.
- **Carrier offset.** Between +30 and +86 Hz in every mode, about 0.2 ppm against the HackRF. EN 300 113's limit is ±1.0 to
  1.5 kHz.

**What was found, and its state now**

| Finding | State |
|---|---|
| Power amplifier transients in FM (−29 dBc at PTT release; EN 300 113 7.9.4.2 asks for −50 dBc) | **Fixed**: a long ramp at release, now −40 dBc, within the HackRF's floor ([PA-RAMP.md](PA-RAMP.md)) |
| Power amplifier transients in DMR (about −30 dBc at the end of every burst) | **Open**: the power loop is too slow for the 1.5 ms the DMR mask allows; it needs another control ([PA-RAMP.md](PA-RAMP.md)) |
| NXDN 4800 without dPMR's transmit filter (−43 dB in the adjacent channel) | **Fixed**: −54.4 dB, every frame good (section 7.1) |
| YSF VW didn't transmit in the EU image | **Fixed**: it transmits (section 3.3) |
| Deviation 4-5 % high on the 4800 symbols/s path | **Fixed**: at nominal (section 7.2) |

The results table in section 2 keeps the first measurements, with the later ones marked "from dbd1a49".

No steady-state adjacent channel measurement can confirm the standard's −60 dB: the HackRF's floor is about −45 dB in that
band. What does show is what each mode adds above that floor (section 3).

## 1. Setup and method

| | |
|---|---|
| Radio | DM-32UV, VFO at 433.475 MHz, **L−** power, 4 s presses over the debug link, with its antenna |
| Receiver | HackRF One by antenna, about 3 m away, powered from a USB hub with its own supply. Tuned 100 kHz below, 2 MS/s, LNA 0 and VGA 10: ADC peaks of 44 to 62 out of 127, not clipped |
| Reference | An unmodulated FM carrier from the same radio and setup (`00-referencia-portadora.png`). Every mode is drawn over it in grey |
| Adjacent channel | EN 300 113 7.4: an 8.5 kHz receiver at ±12.5 kHz (16 kHz at ±25 kHz) and 4.25 kHz at ±6.25 kHz. "Net" means with the reference's power in that same band subtracted |
| Symbol levels | Discriminator → RRC matched filter (α 0.2; 0.5 for M17) → the sampling instant of widest opening → 4 groups. The carrier is taken halfway between the outer levels, since the data isn't balanced |
| Transients | The filtered adjacent channel and its power in 0.1 ms windows, against the carrier through the same filter (EN 300 113 7.9.3.3, approximately) |

**What the instrument adds, not the radio.** The lines at ±13.5, ±24 and ±27 kHz (about −56 dBc) and the floor of about
−71 dB per 12 Hz bin:
- don't move when the sample rate (2 and 2.5 MS/s) or the HackRF's tuning changes;
- didn't change with the self-powered hub;
- a Yaesu FT1D gave the same floor, within 1 dB, on 19 December.

They are the HackRF oscillator's noise, mixed with any strong signal (reciprocal mixing). So every measurement is compared
with the reference, not taken as an absolute value.

## 2. Results by mode

| Mode | Figure | Measured levels (Hz) | Nominal (Hz) | FSK error | 99 % bandwidth | Net adjacent channel (lower / upper) |
|---|---|---|---|---|---|---|
| FM 12.5 kHz, 1750 Hz | 01 | peak 1096 | ≤ 2500 | — | 3.52 kHz | at the floor / at the floor |
| FM 12.5 kHz, CTCSS 88.5 | 02 | CTCSS 297 at 88.49 Hz | 10–15 % of the maximum | — | 0.87 kHz | at the floor / at the floor |
| FM 25 kHz, 1750 Hz | 03 | peak 1451 | ≤ 5000 | — | 6.98 kHz | at the floor / at the floor |
| DMR (CC1, TS1) | 04 | ±1913 / ±654 | ±1944 / ±648 | 6.2 % | 7.32 kHz | at the floor / **−53.1 dB** |
| NXDN 4800 | 05 | ±1026 / ±342 | ±1050 / ±350 | 7.0 % | 4.57 kHz | **−43.0 / −43.0 dB** (6.25 kHz) |
| NXDN 4800 (from dbd1a49) | 23 | ±1076 / ±357 | ±1050 / ±350 | 2.7 % | 3.97 kHz | −54.3 / −54.5 dB (6.25 kHz) |
| NXDN 9600 | 06 | ±2530 / ±840 | ±2400 / ±800 | 5.2 % | 8.87 kHz | −50.3 / −51.6 dB |
| NXDN 9600 (from dbd1a49) | — | ±2399 / ±802 | ±2400 / ±800 | 6.1 % | 8.58 kHz | −50.9 / −51.7 dB |
| YSF DN, Wide | 07 | ±2819 / ±950 | ±2700 / ±900 | 5.0 % | 9.84 kHz | −45.2 / −45.6 dB |
| YSF DN, Wide (from dbd1a49) | — | ±2689 / ±908 | ±2700 / ±900 | 6.7 % | 9.61 kHz | −46.5 / −46.6 dB |
| YSF DN, Narrow | 09 | ±1421 / ±480 | ±1350 / ±450 | 8.0 % | 5.90 kHz | at the floor / at the floor |
| YSF VW, Wide (from 7232074) | 08 | ±2812 / ±951 | ±2700 / ±900 | 4.9 % | 9.78 kHz | −45.0 / −45.9 dB |
| M17 | 10 | ±2497 / ±832 | ±2400 / ±800 | 5.5 % | 9.59 kHz | −47.5 / −48.4 dB |
| M17 (from dbd1a49) | — | ±2373 / ±804 | ±2400 / ±800 | 5.6 % | 9.52 kHz | −48.5 / −49.2 dB |
| D-STAR (GMSK) | 11 | peak 1287 | ~1200 (h 0.5) | — | 4.48 kHz (JARL: ≤ 6) | at the floor / at the floor |
| dPMR | 12 | ±1074 / ±364 | ±1050 / ±350 | **2.8 %** | 4.09 kHz | −54.6 / −53.5 dB (6.25 kHz) |
| APRS AFSK 1200 | 13 | tones 2686 / 2834; peak 3371 (99.9 %: 3819) | about 3000 (the board's design) | — | 9.11 kHz | −44.2 / −44.3 dB |

- **"At the floor"** means the mode adds nothing measurable to the reference. Its adjacent channel is then below about
  −54 dB, but I can't claim it reaches −60.
- **Adjacent channel limits.**
  - EN 300 113 7.4.3 asks for −60 dB at 12.5 and 25 kHz, with no need to go below −37 dBm.
  - The same figure is used for 6.25 kHz (EN 301 166 and EN 303 405, from the bench notes; I don't have those texts).
  - These standards are for PMR equipment. Amateur equipment is not bound by them, but they are the reference for a
    well-made transmitter.

**DMR timing is right.** Bursts last 28.1 ms, every 60.00 ms. Between bursts the carrier sits at the receiver's floor,
−55 dB or lower.

## 3. Findings

### 3.1 Power amplifier transients (important)

> **Update of 24 December:**
> - **FM:** a long ramp at PTT release (firmware 3e49107e-eu) lowers the peak from −29 to −40 dBc, down into the HackRF's
>   floor.
> - **DMR:** the DAC ramp is not enough, because the power loop is too slow for 1.5 ms.
>
> The whole investigation, with captures, is in [PA-RAMP.md](PA-RAMP.md).

Figures `04b-dmr-transitorios.png`, `04c-dmr-flanco.png`, `00b-fm-transitorios.png` and `00c-fm-flancos.png`.

| Edge | Peak in the adjacent channel | EN 300 113 7.9.4.2 limit (12.5 kHz) |
|---|---|---|
| DMR, end of every burst | −30.8 dBc (median), −29.5 dBc (maximum) | −50 dBc |
| DMR, start of every burst | −41.5 dBc (median) | −50 dBc |
| FM, PTT release | about −30 dBc against the carrier at that moment | −50 dBc |
| FM, PTT press | −42.8 dBc | −50 dBc |

- Power rises from −50 to 0 dB in about 0.25 ms.
- It takes about 0.5 ms to fall, ending in a sharp cut from −32 dB.
- The frequency stays steady through the edges, so the splatter comes from switching the amplitude, not from a
  synthesizer jump.
- The firmware itself says so in `docs/spec/hardware-dm32.md`: "The PA drops at once", switched off 0.3 ms after the last
  symbol (`off_after_us`).
- TS 102 361-1's mask (10.2.3.1.1, figure 10.3) allows 1.5 ms for each ramp. We use a tenth of that.

These peaks are 20 dB above the HackRF's floor, so they are the radio's. The measurement is approximate: I don't have the
transient measuring receiver the standard defines (7.9.3.4). Even so, the distance to the limit is large.

### 3.2 NXDN 4800 without dPMR's transmit filter (fixed, section 7)

Figure `14-comparacion-nxdn48-dpmr.png`.

- dPMR and NXDN 4800 share the physical layer: 2400 symbols/s, ±1050 / ±350 Hz and RRC 0.2.
- dPMR goes through the 2400 symbols/s path with its own filter.
- NXDN didn't take that path because its profile carries the standard's sinc term (`drivers/modem/hrc7000/hrc7000_air.c:72-76`,
  `fsk2400_profile` required `!p->sinc`). So it fell into the chip's 4800 filter, with each symbol sent twice.
- Result: −43 dB against −54 dB.
- The simulation of 19 December gave −68 dB for NXDN 4800 with RRC + sinc.

### 3.3 YSF VW didn't transmit in the EU image (fixed)

**The fault** (firmware 28b17644-eu):
- PTT did nothing. `tx_deny` stayed at `none` with no warning on screen; only `ysf.tx_pcm_fails` rose (two tries).

**The cause.** My first reading was that the EU image lacked the VW path. It wasn't that:
- The VW path and the IMBE vocoder are in the EU image (`eu-ysf-vw.patch`).
- What was missing was handing the vocoder its microphone and speaker audio. Only `radio_p25_init()` did that, and it
  isn't compiled without P25.
- With no audio, `p25VoiceStreaming()` returned false and the call was dropped. VW receive was silent too.

**The fix** (`eu-ysf-vw-init.patch`):
- `radio_sm_init` calls `p25VoiceInit` when there is IMBE without P25.
- The YSF host test builds VW without P25 and checks it. Without the fix it fails just as the radio did.

**On the air** (firmware 2717b36b-eu):
- It transmits, with `tx_pcm_fails=0`.
- dsdccx sees 39 YSF syncs in 4 s.
- The levels are DN's: ±2812 / ±951 Hz, 4.9 % FSK error (figure 08).

### 3.4 DMR: upper adjacent channel above the floor

- DMR's spectrum is asymmetric, with a shoulder between +7 and +10 kHz.
- The upper adjacent channel is at −53 dB net, the lower one at the floor.
- DMR's modulation is made by the chip (HR_C7000), not by our filter.
- Improving it goes through the chip's shaping registers, if it has them, and needs study.

### 3.5 Deviation a little high on the 4800 symbols/s path (fixed, section 7)

- NXDN 9600, YSF and M17 came out 4 to 5 % above nominal; YSF Narrow, 5 to 7 %.
- DMR came out 1.6 % below.
- All within ±10 %.
- The scale starts from a byte calibrated for 1944 Hz (`hrc7000_air.c`, `scale_byte`). Lowering it by 4 % would centre the
  three modes.

### 3.6 Wide FM and APRS

- **The 1750 Hz tone in wide FM** comes out at 1451 Hz, only 1.3 times narrow FM's (1096 Hz), where twice would be
  expected. It breaks no rule.
  - **Reviewed:** it is the ceiling of the chip's tone generator. Its deviation field is already at its maximum (0xFF) in
    wide FM, against 0xC0 in narrow.
  - Going beyond would mean playing the tone as audio samples, as APRS does. 1.45 kHz opens repeaters, so it stays.
- **APRS.** The 3.4 kHz peak (3.8 kHz at 99.9 %) includes the jumps between tones.
  - **Reviewed:** the tones come out at 2.69 kHz (mark) and 2.83 kHz (space). That fits the board's design ("about 3 kHz at
    25 kHz", `aprs.md`) and its own measurement (3.23 kHz). Not changed.
  - It is still true that it exceeds a 12.5 kHz channel's 2.5 kHz: that is APRS's usual deviation.
  - Tones: space at 2199 Hz, mark at about 1240 Hz, 0.5 dB twist.

### 3.7 Harmonics: the same as a type-approved radio's

| | Measured by antenna | EN 300 113 limit (absolute) |
|---|---|---|
| 2nd (866.95 MHz) | about −40 dBc | −36 dBm |
| 3rd (1300.4 MHz) | about −32 dBc | −30 dBm |

- Both rise dB for dB with the HackRF's gain.
- So does a spurious response of the HackRF itself, mixing the fundamental with its oscillator's harmonics.
- Also, both antennas work outside their band and the path isn't calibrated.
- Telling them apart needs a high-pass or notch filter removing the fundamental before the HackRF, or a comparison with
  the FT1D in the same setup.
- If the levels were real they would be high, so it was worth checking.

**Comparison with the FT1D** (24 December, afternoon):
- **Setup:** the DM-32 (L−) and then the Yaesu FT1D (low power), both in the same spot with the same antenna, unmodulated
  FM at 433.475 MHz.
- **Capture:** a loop of 1.2 s captures, the fundamental, the 2nd and the 3rd at two gains each. Only rounds with the
  carrier on throughout count. The fundamental arrived at a similar level from both radios (ADC peaks of 12 and 15).

| dBc, same spot | DM-32UV (L−) | Yaesu FT1D (low) |
|---|---|---|
| 2nd harmonic | −50.2 / −51.5 | −52.5 to −57.3 (median about −55) |
| 3rd harmonic | −61.7 / −62.3 | −58.5 to −69.2 (median about −60) |

![Harmonics: DM-32 against FT1D](27-armonicos-dm32-ft1d.png)

- The DM-32 gives practically the same as a type-approved radio: the 2nd about 4 dB higher, the 3rd about 2 dB lower.
- Both are about as low as the setup can measure (by antenna, uncalibrated, with the HackRF's own spurious responses).
- **There is no sign of a harmonics problem in the DM-32.**
- The morning's −40 / −32 dBc came from the setup. The DM-32 was elsewhere, with the fundamental 16 dB stronger, and the
  HackRF's own distortion grows faster than the signal.
- An absolute measurement against the limits (−36 dBm and −30 dBm) still needs a conducted measurement with an attenuator
  and a filter.

### 3.8 Bench issues, not the radio's

- `radio burst on` puts the radio into transmit, but the tone only starts with a second call, once it is transmitting
  (`radio_sm.c`, `tone_burst`).
- In the VFO, NXDN's rate is set by the VFO variant (NXDN48 or NXDN96 in quick mode), not by `radio nxdn rate=`
  (`radio_nxdn.c:425`).
- `aprs set path ""` fails in the tool, which expects a number.
- dPMR wasn't in quick mode (key 4). **Done** (section 7).

## 4. What could not be checked

- **Adjacent channel down to −60 dB.** The HackRF's floor is about −45 dB in the 8.5 kHz band. It needs an analyzer with
  more range, or an attenuator with a notch filter for the carrier.
- **Absolute power.** Without a power meter the absolute limits (−37 dBm and −27 dBm), which might be the ones that apply at
  L−, can't be applied.
- **Absolute frequency error.** The HackRF's clock isn't calibrated. That the radio and the HackRF agree within 0.2 ppm
  suggests both are right, but doesn't prove it.
- **Spurious emissions and harmonics, in absolute terms.** By antenna, the DM-32 gives the same as the FT1D (section 3.7).
  Comparing them with limits in dBm needs a conducted measurement.
- **CW.** Not transmitted. Here it is tone Morse over FM (MCW, `core/radio/morse.c`), through the same path as the 1750 Hz
  tone. Its spectrum is FM with a tone.
- **P25 and TETRA.** P25 is not in the EU image, and TETRA only receives.

## 5. Improvements proposed, in order

1. **Amplifier ramps.** Tried on 24 December ([PA-RAMP.md](PA-RAMP.md)):
   - **FM:** done. An 8 ms ramp at release lowers the peak from −29 to −40 dBc (`dm32-pa-ramp.patch`).
   - **DMR:** unresolved. The power loop is too slow for a 1.5 ms ramp, and another control is needed.
2. ~~**NXDN 4800 through dPMR's filtered path.**~~ Done: −54.4 dB (section 7).
3. ~~**YSF VW in the EU image.**~~ Done: it transmits (section 3.3).
4. ~~**Deviation scale of the 4800 path.**~~ Done: at nominal (section 7).
5. ~~**APRS.**~~ Reviewed: the tones are as designed (section 3.6). Not changed.
6. ~~**1750 Hz tone in wide FM.**~~ The chip generator's ceiling (section 3.6). Left as is.
7. ~~**Harmonics.**~~ Compared with the FT1D: the same (section 3.7). The conducted measurement for the absolute limits
   remains.

## 6. Incident during the test

In the APRS test the path couldn't be emptied: the tool doesn't accept an empty value. The frame went out with `WIDE1-1`,
on 433.475 MHz, at L−, for 0.67 s. It isn't an APRS frequency, so it shouldn't have reached any digipeater. APRS was left as
it was: EU region, 144.800 and `WIDE1-1`.

## 7. Second round of fixes (firmware dbd1a49a-eu)

Measured on 24 December with the same setup: L−, 433.475 MHz, HackRF about 3 m away. Modes were chosen with quick mode's
key 4, as a user would.

### 7.1 NXDN 4800 through dPMR's filtered path

**The change** (`tx-report-fixes.patch`):
- `fsk2400_profile` no longer requires `!sinc`, so NXDN 4800 takes the 2400 symbols/s path with its RRC.
- It doesn't apply the standard's sinc compensation, so the fit marks it `SHAPE_APPROX`.

| | Before | Now |
|---|---|---|
| Adjacent channel (net) | −43.0 dB | **−54.3 / −54.5 dB** |
| FSK error | 7.0 % | 2.7 % |
| 99 % bandwidth | 4.57 kHz | 3.97 kHz |
| FSW (frame sync) with no errors | 27 of 42 | **48 of 48**, one every 192 symbols (80 ms) |

![NXDN 4800 before and after](24-nxdn-4800-antes-despues.png)

![NXDN 4800 through the filtered path](23-nxdn-4800-filtrado.png)

### 7.2 The DM-32's deviation reference

**The change:**
- `hrc7000_t.dmr_dev_hz` is new: the outer deviation each board's calibrated DMR bytes give.
- The driver started from 1820 Hz, measured on another radio. The DM-32 with RF-A gives 1905 Hz.
- It applies only to the chip's 4FSK path. The Gaussian path (D-STAR) and the 2400 symbols/s one keep theirs.

| Mode | Before | Now | Nominal |
|---|---|---|---|
| NXDN 9600 | ±2530 / ±840 | ±2399 / ±802 | ±2400 / ±800 |
| YSF DN | ±2819 / ±950 | ±2689 / ±908 | ±2700 / ±900 |
| M17 | ±2497 / ±832 | ±2373 / ±804 | ±2400 / ±800 |

### 7.3 dPMR in quick mode (key 4)

**The change:**
- NXDN gets a third VFO variant: dPMR. A dPMR VFO uses the radio-wide addresses (Settings > Modes > dPMR).
- Key 4 cycles NXDN48 → NXDN96 → **dPMR** → YSF.

**On the air:**
- With the code on automatic, PTT was refused with "dPMR: ID or code missing / Settings > Modes > dPMR". The automatic code
  only exists on PMR446 channels (446.003125 to 446.196875 MHz), and there are none on 433.475.
- With the code at 1 it transmits:
  - header with own `01FFFF` (ISF 1) and destination `FFFFFF` (255);
  - **50 CRCs good, 0 bad**;
  - ±1072 / ±354 Hz, 3.0 % FSK error, 4.16 kHz bandwidth, −52 dB in the adjacent channel.

**Better warning and screen** (`dpmr-vfo-hints.patch`, firmware 6da747be-eu):
- The warning says what is missing: "dPMR: no own ID", "dPMR: no destination" or "Auto code: PMR446 only", always with
  "Settings > Modes > dPMR".
- A channel with its own block keeps the generic text, shortened to "dPMR: ID/code missing" to fit.
- The VFO screen shows the radio-wide destination and own ID even when it can't transmit.

**Checked:**
- In the simulator, the three warnings fit on one line at 240x320. The rest of that screen is the simulator's, which
  doesn't imitate the dPMR view.
- On the radio:
  - the VFO comes back in dPMR after a restart and shows "To 255";
  - it transmits as before: 50 of 50 CRCs good, 3.0 % FSK error and −54.5 dB in the adjacent channel.

![The three warnings, in the simulator](25-dpmr-vfo-avisos-sim.png)

![The dPMR VFO on the radio, with the destination](26-dpmr-vfo-destino.png)

## Files

- **Figures.** `00`–`27`, in this folder (file names in Spanish).
- **Tools.** In `herramientas/`:
  - `anal.py`: spectrum over the reference, raw and net adjacent channel, symbol levels and FSK error;
  - `tran.py`: transients in the adjacent channel;
  - `edgeplot.py`: the edges in detail;
  - `cap.sh`: capture during a PTT.
- **Raw measurements.** `medidas/*.json`.

## Figures

| | |
|---|---|
| ![Reference carrier](00-referencia-portadora.png) | ![FM transients](00b-fm-transitorios.png) |
| ![FM edges](00c-fm-flancos.png) | ![FM 12.5 kHz, 1750 Hz tone](01-fm-12k5-tono-1750.png) |
| ![FM 12.5 kHz, CTCSS](02-fm-12k5-ctcss.png) | ![FM 25 kHz, 1750 Hz tone](03-fm-25k-tono-1750.png) |
| ![DMR](04-dmr.png) | ![DMR transients](04b-dmr-transitorios.png) |
| ![DMR edge](04c-dmr-flanco.png) | ![NXDN 4800](05-nxdn-4800.png) |
| ![NXDN 9600](06-nxdn-9600.png) | ![YSF DN](07-ysf-dn.png) |
| ![YSF VW](08-ysf-vw.png) | ![YSF DN Narrow](09-ysf-dn-narrow.png) |
| ![M17](10-m17.png) | ![D-STAR](11-dstar.png) |
| ![dPMR](12-dpmr.png) | ![APRS AFSK](13-aprs-afsk.png) |
| ![NXDN 4800 against dPMR](14-comparacion-nxdn48-dpmr.png) | ![NXDN 4800 filtered](23-nxdn-4800-filtrado.png) |
| ![NXDN 4800 before and after](24-nxdn-4800-antes-despues.png) | ![Harmonics against the FT1D](27-armonicos-dm32-ft1d.png) |
