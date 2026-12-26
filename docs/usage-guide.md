# Usage guide

**English** · [Español](guia.md)

How to use the firmware's features. What this line adds, installing and building are in the [README](../README.md).

- [Motorola Capacity Plus · experimental](#motorola-capacity-plus--experimental)
- [Holding a talkgroup in P25T](#holding-a-talkgroup-in-p25t)
- [P25 reception on simulcast networks](#p25-reception-on-simulcast-networks)
- [FM audio continuity](#fm-audio-continuity)
- [Talk Around and direct access to the VFO](#talk-around-and-direct-access-to-the-vfo)
- [Codeplug editor for the DM-32UV and DM-36](#codeplug-editor-for-the-dm-32uv-and-dm-36)
- [Programming with CHIRP](#programming-with-chirp)
- [Satellite tracking](#satellite-tracking)
- [RSSI graph](#rssi-graph)
- [Frequency Scan and Morse included](#frequency-scan-and-morse-included)
- [Hotspots, repeaters and other radios](#hotspots-repeaters-and-other-radios)
- [Experimental D-STAR DV](#experimental-d-star-dv)
- [Optional PINs on the DM-32UV](#optional-pins-on-the-dm-32uv)
- [AUTO digital reception](#auto-digital-reception)

## Motorola Capacity Plus · experimental

The editor reuses the **DMR Tier III** page to store a single-site **Capacity Plus** system. Each system keeps its own
settings. This option follows group calls and lets you try PTT on your own or authorized networks. Over-the-air
interoperability still waits for a test with a real repeater.

1. Create a new system and turn on **Motorola Capacity Plus** in its radio section. Turn off ETSI group dialing. Don't
   use Tier III roaming or registration.
2. Add one row per repeater with its physical LCN (1–8), receive frequency and color code. Mark at least one row as
   control. The radio looks for the rest channel on the programmed frequencies and follows its changes.
3. Link the channel to the system, choose a group contact (1–255) and set up the receive group list. Try receive only
   first.
4. To try transmitting, program the ID your administrator assigned (1–65535) and each repeater's TX frequency. Enable TX
   in the system and the channel, and **Allow group PTT on Capacity Plus**. Wait for a recent announcement of a free rest
   channel. If a call is already up, release PTT and wait for another announcement.

Synthetic frames, simulated audio, slot selection and the PTT lock have been tested. Left out of this version: Linked
Capacity Plus, restricted access (RAS), private calls, data, emergency, and keying into a call in progress. Keep a copy
of the codeplug and use a matching firmware and editor.

## Holding a talkgroup in P25T

On the home screen, hold **9** while you hear a P25T group call. You'll see **HOLD TG** and the group number. Zone scan
pauses and the radio follows the group's replies even when the system assigns another voice frequency. It works without
zone scan too.

Hold **9** again, even between calls, to release the group and resume scanning if it was on. Changing channel also
clears it. It is a temporary receive setting: the PTT destination, the affiliation and the codeplug stay as they are.
**No active TG** means you need to wait for a group call to hold it.

## P25 reception on simulcast networks

The experimental echo compensation is on in the P25 Phase 1 receiver, on conventional channels as well as on trunked
systems' control channel and FDMA voice. No codeplug change is needed. The modem estimates the effect of neighboring
symbols during sync and applies the correction only when it lowers the error. It drops those coefficients when sync is
lost or the frequency changes.

Tested with discriminator audio at 8 kHz and simulated echoes. The modem's input has no I/Q samples, so this improvement
has limits against heavy LSM distortion. It still needs checking on real networks. Transmit is unchanged.

## FM audio continuity

The DM-32UV confirms a loss of signal over two readings before closing FM audio, also with fast squelch closing. A single
noise spike no longer cuts the voice. Dual watch also keeps an FM reply that starts just before it checks the other
channel. The regressions are reproduced and checked in software; confirmation on the radio is still pending.
[Details and receive test](fm-rx-continuity.md).

## Talk Around and direct access to the VFO

In **Settings → Keys** you can assign **Direct mode (Talk Around)** to a programmable key's short or long press. On a
conventional FM or DMR channel with an offset, it transmits on the receive frequency. Press the key again to get the
offset back.

Hold **Back** to go to the VFO you already have set up on the radio. A short press still steps back through the menus.

### Broadcast FM and dPMR446 frequencies

In **Settings → Keys**, choose **Broadcast FM** for a short or long press. From the home screen, use the key to listen,
turn the knob to tune and use the key again to return to the previous channel or VFO. It starts at 88.1 MHz and
remembers the station until the radio is switched off.

In **RX** type **446003125**, press **OK**, choose **dPMR** and hold **OK** to save. This version's dPMR and AUTO
memories and editor keep the six decimals. In the VFO, use **AUTO** to receive dPMR. To transmit (experimental), set the
channel's own ID, destination and code and clear "RX only"; this radio is not approved for dPMR446. The FD6818 driver
uses 10 Hz steps. Without a reference correction, program 446.003130 MHz for that nominal center.

## Codeplug editor for the DM-32UV and DM-36

On the DM-36, open the codeplug BIN or its open-firmware backup ZIP. Check the channel type and the NAC before writing.
To check the result, read the radio again and look at the control channel if you use trunked P25.

Program channels and contacts with the [web codeplug editor](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/)
in Chrome or Edge. Switch the radio on normally, connect the two-pin programming cable, close any flasher or program that
uses the port and choose the cable's serial port. This line stays compatible with it.

- **Trunked P25.** Each RX list takes up to 64 talkgroups. The first 32 are also stored in the format shared with the
  other modes.
- **P25 through a hotspot.** If the SDR measures the P25 carrier 500 Hz above the programmed frequency, choose
  `P25 TX offset` and try −500 Hz. It starts at 0 Hz and only affects the P25 transmitter.
- **DMR.** The channel setting `CRC rejects` has three states. `Unchecked` accepts voice call headers and late entries
  with a bad CRC.
- **Key protection.** The CPS read PIN leaves out the traffic keys and the Basic indexes. To review or edit your keys,
  grant access in `Settings → My radio → Unlock or relock programming` and read the radio again. When a protected backup
  goes back to the same radio, the firmware keeps the installed keys.
- **NRFB 01.050.** The base detects the RF-B variant and the flasher recognizes its codec. This version also carries
  RadioFoundry's fixes for AM on RF-B and for the APRS audio path.

**Digital receive level.** Open **Settings → Sound → Digital RX level → Auto level** to even out loud and weak voices in
DMR, P25, NXDN, YSF, M17 and D-STAR. It starts at **Off (0 dB)**.

### D-STAR transmit tone and the black/orange theme

In **Settings → Talk & listen → D-STAR TX tone**, **Treble** cuts the deep lows and brings the voice forward. It is the
new default. If you had **Normal** before, choose **Normal** again to bypass the equalizer. **Low cut** and **Bright**
keep their setting. The change is saved and applies at the next PTT press.

Adapted from [Jeff Gustafson's (jeffgus) D-STAR audio](https://github.com/jeffgus/DM32-nxdn-p25/releases/tag/v2026.12.13-b50da3a8).
D-STAR's digital preamplifier uses +30 dB with a peak limiter. **Mic gain** still sets the level. The encoder brings out
the voice's harmonics when it tells speech from background noise. The quality of this change still waits for listening
on a real receiver.

In **Settings → Display → Theme → Night Shift Green**, text and indicators show in green on black. Changing theme brings
back the custom colors.

In **Settings → Display → Theme → Black/orange**, the screen uses a black background with orange text and numbers, menus
included. The theme works with the existing display styles and keeps the custom colors for when you choose another theme.

### The VFO from P1 and P2

On the home screen, **P1** and **P2** (pressed or held) step through the zones and, past the last one, reach the **VFO**.
**P2** from the last zone or **P1** from the first opens it, and the next press goes back to the first or the last zone.
In the VFO, type the frequency as usual: one between 88 and 108 MHz plays on the broadcast FM receiver. In
**Settings > Keys**, P1 and P2 at their default show as **Prev zone/VFO** and **Next zone/VFO**. Keys assigned to **Next
zone** or **Prev zone** still step through the zones only. Tested on a real DM-32UV.

Past the VFO, P1 and P2 make two more stops, only when they are in use: the **GPS pages** if GPS is on, and the **APRS
stations heard** if automatic beacons are on or a station has been heard. From those screens, P1 and P2 carry on and go
back to the zones.

### Copying settings between two DM-32UVs

With both radios switched on normally, use their programming cable and close the CPS before opening the port. The
profile covers VOX, scan, key tones, timers, transmit inhibit and battery saving. Each radio keeps its identity and its
calibration. To copy channels, contacts and zones, use the codeplug editor.

From a copy of the repository, install pyserial and run the following, with your radios' ports. Download
[rfoundry_debug.py](https://raw.githubusercontent.com/RadioFoundry/RadioFoundry/e89121e9/tools/rfoundry_debug.py) and
save it next to `tools/clone_settings.py`, or pass `--client-dir PATH` if you keep it elsewhere.

```sh
python -m pip install pyserial
python tools/clone_settings.py export settings.json --port COM4
python tools/clone_settings.py import settings.json --port COM5
```

The import reads the settings back when it finishes. If the cable drops, run the import again to complete what is left.

### Logging a receive fault on the DM-32UV

Use the same cable and `rfoundry_debug.py` client as above. Select the affected channel on the radio, start the capture
and reproduce the fault as usual. For DMR simplex or through a repeater:

```sh
python tools/capture_rx.py dmr reception.jsonl --port COM4
```

For C4FM or FM, change `dmr` to `ysf` or `fm`. The file keeps the RF revision when the firmware reports it, the
frequencies and the counters before, during and after the fault. A DMR capture tells a signal with no decoded calls from
calls dropped for their CC or TS. A YSF capture includes the gaps in the transmit symbol delivery. Attach the file to the
issue and note when the fault happened.

### Large codeplugs on the DM-32UV

The web editor can spread the RFKV settings over two 4 KiB sectors. The second one holds only per-channel mode tags;
systems and keys stay in the main sector. The usable combined capacity reaches 8,160 bytes, depending on the record
sizes.

Save a full backup before programming. Use a firmware and editor that support continuation and full cable access. Large
files can be saved and opened offline. A firmware that doesn't report support can't take them from the editor. To change
the channel tags of an extended file, use the editor. Once extended, reduce the file to one sector before going back to
an older version.

The first extra sector is at `0xF000`. To change its records, the editor alternates with `0xD000` and stops if the space
holds someone else's data. It checks the new block before changing the main sector's link at `0xE000`. Recovery from a
disconnect protects the RFKV settings. The rest of the codeplug is programmed in independent blocks.

## Programming with CHIRP

The community shares a beta driver for [PocketCHIRP](https://pocketchirp.com) and
[desktop CHIRP](https://chirpmyradio.com).

- **Latest driver (6 December 2026):** [`pc_dm32uv_multimode.py`](https://github.com/user-attachments/files/35927113/pc_dm32uv_multimode.py),
  posted by @mjwgeek in [issue #152](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/269). It fixes reading the
  codeplug bytes with desktop CHIRP's current API. The PocketCHIRP update is pending publication by its author.
- **Earlier version:** [the driver with the name fix](https://github.com/donttellmeimcute/DM32-nxdn-p25/issues/116#issuecomment-7207860534),
  prepared with firmware `8ec4a85d`.

In desktop CHIRP, enable developer mode (Help → Developer Mode) and load the Python file with File → Load Module. Look
for the **PC-DM-32UV Multimode** model. The driver's byte reading was checked with desktop CHIRP 6d04bd6; the test did not
include reading from or writing to a physical radio. Keep a copy of the codeplug and try reading first, before writing to
the radio.

## Satellite tracking

The two images of this line (normal and EU) don't carry satellite tracking: it only predicted passes, without correcting
the Doppler on both receivers, and its room went to Smart Navigation and the NXDN status calls. To use it, build with
`python3 tools/build_current.py --with satellite` (it leaves out M17 and D-STAR) or install RadioFoundry's
**P25 + NXDN + YSF + Satellite** image. P25 Phase 2 has no TLE service. If you see `command 0x26: status 4`, check the
version in the [flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/flash/).

Switch the radio on normally, close the CPS and use the
[TLE updater](https://donttellmeimcute.github.io/dm32-web-cps-flasher/satellite/). The upload replaces every installed
satellite and profile. When it finishes, open **Tools → Satellite**. The calculation uses the GPS position and UTC time,
or a fixed position and a valid time reference.

## RSSI graph

Open **Menu → Tools → RSSI graph** to see the level in dBm of the tuned frequency, even with the squelch closed.
**Up/Down** changes the window between 2, 5, 10, 20 and 30 seconds. **OK** switches between a fixed scale (−150 to
−30 dBm) and an automatic one. The fixed scale keeps its reference while you turn a directional antenna. Gaps mean a
receiver reading was missed.

## Frequency Scan and Morse included

The VFO scan covers every active RX band. With **RX past bands** **On** and no saved limits, the DM-32UV's table covers
**16–1120 MHz**. It is on by default; an explicit choice of **Off** is kept when updating. Hold **OK** on **Scan low** or
**Scan high** to clear an earlier limit. The sweep keeps the selected mode when leaving AM or broadcast FM. Sensitivity
and lock above 740 MHz still wait for a physical measurement; the extended range is experimental.

**Frequency Scan** offers **Band → All RX bands**, uses RSSI to decide when to try the decoders and keeps the radio in
receive only. You can stop on a result, listen to it and save the frequency as an RX Only channel. From the VFO, open the
quick menu and press **#** to open **Signals → Frequency Scan**. Choose **Digital** to look for DMR, NXDN, YSF and the
other digital modes in the build.

The Morse tool decodes tones on a continuous FM carrier with **RX source → FM audio**, the default source. It takes tones
from **400 to 1000 Hz**; set **Speed** to the sender's, between **5 and 40 WPM**. The speed is not detected
automatically. Choose **RF envelope** for a carrier that keys on and off with the dots and dashes. It also lets you
practice on the speaker with text, CQ, the callsign and 73, and send Morse tones over FM on purpose. **Both images carry
both tools**, in **Tools** and **Quick → Signals**. They also show up when you search for them by name on the home
screen. Tests on the board are still pending.

Frequency Scan searches by steps and by RSSI level, holds a signal to listen to it and lets you save it. The frequency
shown is the receiver's tuning: not an instant wideband counter nor a distance meter. A narrow band shortens the time to
come back to each frequency. The audio source and the envelope source are chosen explicitly. The fix has not been tried
on a physical DM-32UV. See the [Morse receive procedure](cw-envelope.md) and the
[set-up, checks and RF limits](monitor-scan-cw.md).

Menus rendered by the firmware's simulator:

![Frequency Scan](ui/frequency-scan.png) ![Morse](ui/morse.png)

## Hotspots, repeaters and other radios

The **TX** NAC/RAN must match the other station's; Pi-Star uses NAC 293 and RAN 1. NXDN 4800 is Icom's "VN" (6.25 kHz).
If the hotspot needs an offset of a few hundred Hz, correct the radio in **Settings › Advanced › Freq trim**.

The radio also works as an M17 hotspot for an MMDVMHost with M17 and M17Gateway: the host encodes the frames and the
radio only transmits them and returns what it receives. A DM-32UV with a broken power switch or no speaker makes a
dedicated DMR or M17 hotspot: see [docs/radio-as-hotspot.md](radio-as-hotspot.md) (a jumper between the **BAT** and
**SW** pads of the main board).

To change the group without editing the codeplug, open **Quick menu › TG** on the P25 or NXDN channel and enter the ID
with the keypad or the arrows; on YSF, **Quick menu › Dest** edits the destination callsign. **Quick menu › Code**
changes the NAC, RAN or DG-ID depending on the mode. These values are temporary; use **Save channel** to keep them.

### Update screen

When the firmware enters **PC Loader**, the DM32-NK screen shows, the same as at start-up, with the connection state and
how to leave. The installed version draws it. The factory loader is untouched.

### Transmit bands

The published images transmit only in the factory bands, 136–174 MHz and 400–480 MHz. The 220–230 MHz band is receive
only.

## Experimental D-STAR DV

The DM-32UV RF-A uses the new GMSK transmit profile of ±2100 counts from the test file. The RF-B profile keeps its level
of ±1900 counts. Both revisions are detected at start-up.

Choose **D-STAR** in **Channels → Edit channel → Mode** and hold **OK** to save. In the VFO it can be chosen in **Quick
menu → Mode**. In the [web CPS](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/), open a channel,
choose **D-STAR** in **Mode** and write the codeplug. For NXDN, the editor's **Speed** option chooses 4800 or 9600
bit/s.

Set your callsign in **Settings → My radio → Radio name**. For an external hotspot, set `RPT1` and `RPT2` on the CPS's
D-STAR channel. If it is simplex, put the same frequency in RX and TX. See
[how to set up D-STAR and test the echo](dstar-experimental.md#external-hotspot).

## Optional PINs on the DM-32UV

In **Settings → My radio** you can turn on each protection on its own. Both start off.

- **Start-up PIN.** Choose four digits. The radio asks for them before it starts working normally. If you already used a
  six-digit PIN, it still works after updating; when you change it, the new one has four digits.
- **CPS read PIN.** Choose six digits. When you press **Read from radio** in the compatible web editor, enter them on the
  computer. Changing or removing this PIN asks for the current one on the radio. To write, or to use an old CPS with the
  protection on, unlock programming from the radio.

## AUTO digital reception

Select **AUTO** in the VFO mode tile or the memory channel editor, then tune to a digital voice or control frequency.
AUTO probes the decoders included in the installed build. In **Tools → Frequency Scan**, the held signal shows the
detected mode, signaling identifiers and the control or voice frequency when available. **Save RX Only** stores the
frequency as an AUTO memory. Add that memory through the zone editor.

AUTO uses the radio's receive-only interlock. The DMR Tier III follower can use a matching programmed control channel and
its logical channel table. It can also follow an absolute frequency grant. P25 Phase 1 uses its identifier tables. NXDN
Type-C uses site broadcasts where frequency assignments are available. An unresolved grant stays on the control
frequency. A saved AUTO memory reacquires the system when selected. PTT and subscriber access are disabled while AUTO
owns the receiver.

The host simulator exercises invalid control CRCs, an unlisted talkgroup, a missing mapping, an absolute grant on another
frequency, PTT during a call, loss of signal, and return to the original VFO. Phase 2 TDMA voice is unavailable in this
decoder. Field checks are still needed for acquisition time, weak signals, audio and grant following on each board and
modem revision. A single receiver probes modes sequentially and may miss short transmissions.

### Entering a missing grant channel

Open **Tools → Frequency Scan** while AUTO is receiving a control channel, then select **Missing channel**. In **Map
channel**, press OK, enter the voice frequency in MHz and press OK again. The radio stores up to eight receive mappings
per control frequency, keyed by protocol and by the complete grant channel number. Selecting the same control frequency
in the VFO or a saved AUTO memory uses the same entries. Existing programmed plans and broadcast identifiers still work.
P25 overrides are for Phase 1 FDMA. An advertised TDMA grant remains unsupported.

### Reception, identification and alerts

- **DMR.** In **Settings → Talk & listen → DMR alias format** choose 7-bit ASCII, 8-bit ISO (default), UTF-8 or UTF-16BE.
  Turn on sending text in the channel's slot. The radio name is still the alias's source.
- **D-STAR.** The MY callsign comes from the codeplug's general name. If that field holds no valid callsign, the name
  stored in the radio is used. Leading spaces, APRS SSIDs and /P or /M suffixes are accepted. Check the callsign before
  transmitting.
- **FM.** With the talk permit tone on, Default plays the chirp before transmitting. Releasing PTT during the tone cancels
  the transmission. The channel's mute preferences are respected.
- **Bars and LED.** Bars that are off use the theme's background. Digital activity with enough signal and little noise can
  light the green LED before voice is decoded. The RSSI graph's readings are kept.
- **PL and DCS.** Audio is muted after four readings in a row without the set tone. If the chip keeps the detection
  through a phase change, the closing can still be heard.
- **700–900 MHz.** The experimental path can apply the maximum receive gain on revision A too, with a weak signal. It
  reverts when the synthesizer loses lock. The extra gain can raise the noise. Sensitivity still needs measuring with an
  RF generator.
- **Shared CPS.** On DM36 Tier III systems with compatible firmware, turn on **ETSI group dialing (DM36)** only for
  networks that use that numbering, such as dmrtc. Existing systems keep direct identifiers.

### Options for custom DM32 builds

The usual profile keeps its modes and languages. `tools/build_current.py --lto` asks for link-time optimization.
Choosing languages is optional. The Monitor key lets you hear APRS with the speaker muted, without opening transmit
while scanning. The AFSK modulation evens out the level difference between the tones on the DM32.

Use `--extension NAME` to try extra features. Within each group the option can be repeated. The three groups change
shared files and are built separately.

- `p25-gps`, `p25-alias`, `dstar-gps`, `ysf-gps` and `m17-gps` show information received from the station. Sending a Soft
  ID on P25 needs Talker alias on in the conventional channel.
- `caller-details` adds **Tools → Caller details**: the last station heard in any mode, with what the options above read
  from it.
- `networks` and `repeaters` let you define networks and look for repeaters. The Link action can start a short
  transmission. Check the destination and your channel's authorization before using it.
- `units` lets you choose metric or imperial units.

`--extension saver` lengthens the FM battery-saving intervals. It doesn't change the saved value. Extra features need
flash and RAM. If a combination doesn't fit, the build fails without removing other modes automatically. These extras are
tested in simulation; tests on the radio are missing.

Thanks to jeffgus, na7q, Arielfoever and ea1nk for their contributions.
