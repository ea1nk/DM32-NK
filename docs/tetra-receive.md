# TETRA receive · DM-32UV, EU image

**English** · [Español](tetra-rx.md)

Install DM32-NK's **EU image** with the [flasher](https://donttellmeimcute.github.io/dm32-web-cps-flasher/flash/). Save
your radio's full backup before writing. The published image doesn't carry ETSI's voice tables: without them it receives
the signalling, the groups and the cells, but not the voice. To add them on your computer, put the EU image (`.bin` and
`.json`), `tetra_tables.py` and `tetra_voice.py` from the release and ETSI's ZIP (`en_30039502v010303p0.zip`), not
unzipped, in one folder, run `python3 tetra_voice.py` and flash what it leaves in `con-voz/`. It is for your own radio
only: don't share that image.

In **VFO → Quick settings → 4 (Mode)** choose **TETRA TMO** for a network or **TETRA DMO** for direct mode. You can change
frequency, go back to FM and save channels from the radio's editor. In Quick settings, key **5** opens the TETRA tool on
the selected frequency (on the home screen, 5 starts typing a frequency). With OK you can search, filter groups or save up
to 16 tool memories. # shows more information. Leaving takes you back to the channel or the VFO.

In the [CPS](https://donttellmeimcute.github.io/dm32-web-cps-flasher/codeplug/), open **Channels → TETRA**, add the name
and the RX frequency, choose **TETRA TMO** or **TETRA DMO** and add the channel to a zone. CSV files use the same names.
The profile announces TETRA when it connects. Channels can be prepared without the radio too. To use them on the radio,
install the EU image.

The codeplug identifiers are 12 for TMO and 13 for DMO. They use a tag with no parameters and a receive-only DMR base
record with no offset. TETRA channels are left out of conventional scan and dual watch. To look for carriers, use the
TETRA tool.

The EU image only receives TETRA: it blocks PTT during the session and mutes encrypted traffic. It is the normal image
with TETRA in place of P25; everything else is the same. The published firmware carries neither ETSI's tables nor the
AMBE codec. Languages: English and Spanish. [Why it can't transmit TETRA](tetra-tx-limits.md).

On a network (TMO) and in direct mode (DMO), **short data messages (SDS)** sent in clear go to **Messages**: texts (simple text and SDS-TL text,
in the 7-bit alphabet, Latin-1 or UCS-2) and pre-coded statuses (D-STATUS or DM-SDS: "Status 32770"; 0 shows as "Emergency"). Each
one carries the sender's ISSI, the number it went to and "(TETRA)"; a text keeps its first 80 characters. They can't be answered: the radio only receives and
acknowledges nothing to the network. Texts and emergencies give a notice like other messages; other statuses are only listed. With the group
filter, only SDS to the marked groups arrive and, with private calls on, those their members send or receive; without
the filter, all arrive. The same message repeated within a minute is kept once, and with the inbox full an SDS only takes
the place of another TETRA one or of one already read: it never pushes out an unread message of yours, and a status
never pushes out an unread text or emergency. Encrypted messages,
delivery reports and other applications' data (location, for example) are not shown. In direct mode the DM-SDS UDATA and DATA are read,
short or fragmented (fragmented ones without a repeater or gateway); one missing a fragment is not shown. With a DMO gateway, SDS with the gateway's addressing (area, external number) are
read too, and so are the calls a radio asks of the gateway: the screen shows the group or number called and "Gateway, from"
whoever asked, until the voice starts; if the gateway doesn't answer within 4 s, or ends it, it goes.

<img src="capturas/en/tetra-gateway.png" width="240" alt="A call asked of a DMO gateway: the group called and who asked"> <img src="capturas/en/tetra-gateway-sds.png" width="240" alt="A TETRA status in Messages">


## Building and tests

With this repository's C-SKY toolchain:

```sh
sh tools/fork/package_eu.sh                 # the EU image, in build/release-local/eu/
make -C build/eu/tests/host run-tetra check-tetra-ui
python3 build/eu/tools/tetra_tables.py --self-test
```

The receiver uses the HR_C7000's 32 kHz discriminator output and the FD6818's wide filter. The search covers ten bands
from 380 to 470 MHz, every 12.5 kHz; those below 400 MHz also with **RX past bands** off (receive only), as are stored TETRA channels and the VFO from 380 to 400 MHz. The tool's
memories and state are in the RFKV keys 0x2100–0x210f and 0x2110 (0x2000 is the start-up image's). To free RAM, the
receiver borrows the vocoder's window only during the session. When it ends it hands the modem back and restores the
clock.

Tested on a real TMO cell (signalling, groups, cell search and voice with the tables) and with generated signals in TMO
and DMO. The host tests use generated signals.
