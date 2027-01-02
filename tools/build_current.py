#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 lyra XE1POC
"""Build the DM-32UV firmware: RadioFoundry at a pinned public commit plus the patches in integration/current (the DM32
fork: mode row with AM, extended RX, digital monitor on P25/NXDN, AES-256 for P25/NXDN). Never opens a radio and never
fetches the AMBE codec.

    python3 tools/build_current.py [--tree build/current] [--cross PREFIX] [--jobs N]
                                   [--lang zh fr] [--default-lang zh]

The image is TREE/build/dm32/rfoundry_dm32.bin; package it with TREE/tools/release.py.
"""
import argparse
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import shlex

ROOT = Path(__file__).resolve().parents[1]
PIN = 'e89121e97a314f0ddd0475f848713ba10710d7db'
UPSTREAM = 'https://github.com/RadioFoundry/RadioFoundry.git'
PATCH_DIR = ROOT / 'integration/current'
VARIANT_DIR = ROOT / 'integration/variants'
RELEASE_VARIANTS = ('full', 'multimode', 'dmr-fm')
SIGNAL_MODULES = {'monitor-scan': 'MONITOR_SCAN', 'cw': 'CW'}
OPTIONAL_MODULES = {
	'aprs': 'APRS', 'dstar': 'DSTAR', 'm17': 'M17', 'mdc1200': 'MDC1200',
	'nxdn': 'NXDN', 'p25': 'P25', 'rssi-graph': 'RSSI_GRAPH', 'ysf': 'YSF',
	**SIGNAL_MODULES, 'satellite': 'SATELLITE_TLE',
}
EXPERIMENTAL_MODULES = {'monitor-scan': 'MONITOR_SCAN', 'cw': 'CW', 'satellite': 'SATELLITE_TLE'}
# UI catalogs that have a CONFIG_LANG_<CODE> switch. English is always built in and needs no switch.
LANGUAGES = {'es': 'ES', 'it': 'IT', 'fr': 'FR', 'zh': 'ZH'}
LANGUAGE_CODES = ('en', *LANGUAGES)


def language_codes(value):
	"""One --lang word: a code or several codes separated by commas or spaces."""
	codes = [code for code in value.replace(',', ' ').split() if code]
	if not codes:
		raise argparse.ArgumentTypeError('expected a language code: ' + ', '.join(LANGUAGE_CODES))
	unknown = [code for code in codes if code not in LANGUAGE_CODES]
	if unknown:
		raise argparse.ArgumentTypeError('unknown language %s: choose from %s'
		                                 % (', '.join(unknown), ', '.join(LANGUAGE_CODES)))
	return codes


PATCHES = (
	'base.patch', 'channel-aes-ysf.patch', 'vfo-rx-bands.patch', 'ysf-tx-pcm.patch',
	'ysf-vfo-identity.patch',
	'vfo-digital.patch',
	'dmr-motorola-privacy.patch',
	'digital-repeater-interop.patch',
	'ysf-dn-narrow.patch',
	'ysf-group-dest.patch',
	'ysf-callsign-fich.patch',
	'fast-scan.patch',
	'unified-tx-splash.patch',
	'radiofoundry-660-audio-fifo.patch',
	# MDC-1200 ID on FM channels (the firmware, then the web editor); off unless CONFIG_MDC1200=y
	'mdc1200-ptt-id.patch',
	'mdc1200-decode.patch',
	'mdc1200-editor.patch',
	# Per-channel FM squelch, including an explicit always-open level 0
	'channel-squelch.patch',
	# Bulk Edit RX Only: apply to every selected row and close without a false Boolean error
	'rxonly-bulk-edit.patch',
	# Bulk Edit: keep Field and Value in labelled form rows, not underneath their selectors
	'bulk-edit-dialog.patch',
	# Quick menu: NAC/RAN/DG-ID and talk group/destination selectors on P25, NXDN and YSF channels
	'quick-digital-selectors.patch',
	# Host tests: the VFO AES flows need CONFIG_AIR_AES (the NoColor build has no air modes)
	'nocolor-aes-flows.patch',
	# DMR: channel-local recent activity, TX hang time, and correct burst-F PI for ARC4/AES late entry
	'dmr-activity-hang-late-entry.patch',
	# Tools: independent, persistent zone-scan dwell; FM 50 ms, digital at least 75 ms
	'zone-scan-speed.patch',
	# DMR scan: discard an unsynchronized carrier after 450 ms; valid sync keeps full late-entry time
	'dmr-scan-probe-speed.patch',
	# Air band AM: use stock's AM audio gain instead of FM's word, and restore FM on exit
	'am-airband-af-gain.patch',
	# P25: alternate the IMBE frame-sync bit through LDU1/LDU2, before FEC and AES
	'p25-imbe-sync.patch',
	# Zone scan: empty digital channels advance after 50 ms; signal probes stay unchanged
	'zone-digital-scan-50ms.patch',
	# Zone scan: 25 ms settle and empty-channel dwell; VFO and dual watch keep their timing
	'zone-scan-25ms.patch',
	# P25/YSF VW: calibrate the software IMBE microphone input to the reference encoder's level
	'p25-tx-voice-level.patch',
	# RadioFoundry #856: dual-watch DMR row fits the full color code beside the PTT pill
	'radiofoundry-856-dual-watch.patch',
	# NXDN dual watch: retain independent digital-monitor latches across same-mode retunes
	'nxdn-dual-monitor.patch',
	# YSF: receive the call's actual AMBE/IMBE mode and restore the configured TX voice path
	'ysf-cross-dt-rx.patch',
	# NXDN96: admit trunked RTCH voice; keep DMon on the selected channel and report its real state
	'nxdn-trunked-dmon.patch',
	# FD6818: clear the FM receive sub-audio on entering DMR; a toned FM channel left it keyed on every digital TX
	'digital-tx-subaudio-off.patch',
	# Codec 2 (LGPL-2.1, 3200 bit/s files only) and M17 stream voice as a per-channel mode; --no-m17 leaves it out
	'codec2-vendor.patch',
	'm17-mode.patch',
	# M17 TX: integer Codec 2 3200 analysis; reference floating-point RX and the 15 ms guard stay in place
	'm17-fixed-tx.patch',
	# DM-32UV: experimental FM RX through 1120 MHz, nine-digit GHz VFO entry, always RX-only
	'dm32-rx-1120.patch',
	# DM-32UV: optional extended RX in Tools, off until the owner enables it and persistent across restarts
	'dm32-rx-tools.patch',
	# CPS CSV: keep conventional NXDN channels as NXDN (rate, RAN and squelch), not FM
	'nxdn-csv-mode.patch',
	# P25 TX (and YSF VW, same voice path): 4:1 soft limiter above a 3/4-scale knee instead of hard clipping
	'p25-tx-limiter.patch',
	# User guide: the ninth VFO digit for GHz RX, and the Tools > RX past bands gate that refuses it while Off
	'vfo-ghz-entry-doc.patch',
	# RX past bands: every mode there (VFO and channels), and GHz channel records with a 0xA/0xB marker nibble
	'rx-ext-ghz-channels.patch',
	# NXDN48/NXDN96 Type-C trunking: follow voice grants, register and request calls on TX-enabled channels
	'nxdn-trunking.patch',
	# The APRS preset uses a new ID so saved Custom settings remain compatible.
	'aprs-brazil.patch',
	# Preserve Fusion channel settings in CSV and use the same deviation rule as the radio.
	'ysf-csv-mode.patch',
	'ysf-cps-deviation.patch',
	'ysf-csv-interop.patch',
	# Restore the selected channel's digital monitor before starting its modem.
	'dual-vfo-monitor.patch',
	'dual-air-monitor.patch',
	'dual-watch-dwell.patch',
	'battery-voltage.patch',
	'scan-carrier-and-persistence.patch',
	'broadcast-fm-scan.patch',
	'gps-position-format.patch',
	'dual-dmr-idle-activity.patch',
	'voice-privacy-indicators.patch',
	'large-channel-name.patch',
	'nxdn-800-diagnostics.patch',
	'issue76-dual-digital-busy.patch',
	'issue63-zone-dwell-observability.patch',
	'issue66-nxdn-dual-monitor-tests.patch',
	'issue26-gps-motion-freshness.patch',
	'issue75-aprs-brazil-menu.patch',
	'issue69-preserve-fusion-mode.patch',
	'issue51-voice-privacy-lock.patch',
	'issue54-ui-settings.patch',
	'issue54-startup-image.patch',
	'issue32-spanish-name-option.patch',
	'issue24-broadcast-fm-vfo.patch',
	'issue53-aes-bulk.patch',
	'issue61-p25-talkgroup.patch',
	'issue33-dmr-dial.patch',
	'issue50-tone-search.patch',
	'issue53-home-display.patch',
	'issue47-dmr-aes128.patch',
	'issue53-lrrp-position.patch',
	'issue61-p25-des.patch',
	'issue53-flasher-startup.patch',
	'issue41-nxdn-scrambler.patch',
	'issue61-des-combined-dropdown.patch',
	'issue53-clear-voice.patch',
	'issue53-zh-glyphs.patch',
	'issue76-dual-preserve-decoded-voice.patch',
	'issue29-p25-rx-wrap.patch',
	'remaining-user-features.patch',
	'dm32-ram-defaults.patch',
	'tier3-codeplug-rx.patch',
	'optional-access-pins.patch',
	# DM-32UV issue regressions: keep scan scheduling responsive and refresh FM, GPS and YSF receive state.
	'issue85-scan-watchdog.patch',
	'issue82-fm-squelch.patch',
	'issue81-gps-session.patch',
	'issue79-ysf-caller.patch',
	'issue80-display-cps.patch',
	'low-band-nfm.patch',
	'air-fm-capture-handoff.patch',
	'hrc7000-air-copy-recovery.patch',
	'dm32-tools-menu.patch',
	'issue79-ysf-channel-deviation.patch',
	'dm32-vfo-broadcast.patch',
	'ysf-caller-crc.patch',
)


def run(*args, cwd=None):
	command = [str(a) for a in args]
	if args[:2] == ('git', 'apply'):
		# The build tree is checked out with LF. Some overlay patches have CRLF in the repository.
		patch = Path(args[-1]).read_bytes().replace(b'\r\n', b'\n')
		subprocess.run([*command[:-1], '-'], input=patch, cwd=cwd, check=True)
	else:
		subprocess.run(command, cwd=cwd, check=True)


def out(*args, cwd=None):
	return subprocess.check_output([str(a) for a in args], cwd=cwd, text=True).strip()


def prepare(tree, dstar=False, data_rx=False):
	if not (tree / '.git').exists():
		tree.mkdir(parents=True, exist_ok=True)
		if any(tree.iterdir()):
			raise SystemExit(f'{tree} is not empty: choose a separate build tree')
		run('git', 'init', '-q', tree)
		run('git', 'config', 'core.autocrlf', 'false', cwd=tree)
		run('git', 'remote', 'add', 'origin', UPSTREAM, cwd=tree)
		run('git', 'fetch', '-q', '--depth=1', 'origin', PIN, cwd=tree)
		run('git', 'checkout', '-q', '--detach', PIN, cwd=tree)
	# Always from the pin: a tree left by an earlier build is reset, so the image is the patch's and nothing else
	if out('git', 'rev-parse', 'HEAD', cwd=tree) != PIN:
		raise SystemExit('%s is not at %s: remove it and build again' % (tree, PIN))
	run('git', 'reset', '-q', '--hard', PIN, cwd=tree)
	run('git', 'clean', '-q', '-fdx', '-e', 'build/', cwd=tree)
	for patch in PATCHES:
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-mode.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-channels.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-hotspot-routing.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-channel-editor.patch', cwd=tree)
		shutil.copytree(ROOT / 'src/dstar', tree / 'core/dstar')
	# This patch introduces the shared per-profile fit threshold consumed by
	# M17 and P25. It adds no D-STAR sources or enabled modes to lean builds.
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-gmsk-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'rssi-graph.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-delay-monitor-fields.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-roger.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-monitor-roger-tests.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-preset-stacks.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'mbe-q15-speed.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-voice-deadline.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-ysf-label.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-ysf-voice.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-ysf-quick-data-type.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-scan-limits-and-digital-sweep.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-fast-empty-scan.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'low-band-fm-bandwidth.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-quick-width.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-bench-tx-1p25m.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-am-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-auto-vfo-deviation.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-satcom-rx-memories.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'release-decode-captures.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'release-mmdvm-captures.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'release-decode-dstar.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'issue108-dstar-mic-gain.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue105-channel-tx-contact.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-mdc-roger.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'signaling-tones.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue117-tx-mic-gain.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-color-startup-image.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'issue117-dstar-mic-gain-tests-docs.patch', cwd=tree)
	for name in RELEASE_VARIANTS[1:]:
		shutil.copyfile(VARIANT_DIR / (name + '.mk'), tree / 'config/variants' / (name + '.mk'))
	run('git', 'apply', '--binary', PATCH_DIR / 'issue120-module-config.patch', cwd=tree)
	for header in ('monitor_cw.h', 'monitor_session.h'):
		shutil.copyfile(ROOT / 'experimental/monitor-cw' / header, tree / 'core/radio' / header)
	for patch in ('monitor-scan-runtime.patch', 'issue120-cw-envelope.patch', 'issue120-monitor-cw-ui.patch',
	              'monitor-scan-air-validation.patch'):
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-kiss-tnc-afsk.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-scan-call-replay.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue121-aprs-dual-watch.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue119-tier3-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-tms-text-prefix.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue118-m17-voice-deadline.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue117-mic-gain-range.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'issue117-dstar-gain-range-test.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-fm-rx-squelch.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue130-scan-digital-monitor.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'issue133-dstar-pcm-preamp.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nearby-repeaters-aprs-frame.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-scope-waterfall.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'gps-list-mixed-rx.patch', cwd=tree)
	shutil.copyfile(ROOT / 'experimental/sonde/imet.h', tree / 'core/aprs/imet.h')
	shutil.copyfile(ROOT / 'experimental/data-rx/data_rx.h', tree / 'core/radio/data_rx.h')
	if not data_rx:
		shutil.copyfile(ROOT / 'experimental/acars/acars_rx.h', tree / 'core/radio/acars_rx.h')
		shutil.copyfile(ROOT / 'experimental/ais/ais_rx.h', tree / 'core/radio/ais_rx.h')
		shutil.copyfile(ROOT / 'experimental/vdl2/vdl2_rx.h', tree / 'core/radio/vdl2_rx.h')
		shutil.copyfile(ROOT / 'experimental/flex/flex_rx.h', tree / 'core/radio/flex_rx.h')
		shutil.copyfile(ROOT / 'experimental/ermes/ermes_rx.h', tree / 'core/radio/ermes_rx.h')
		shutil.copyfile(ROOT / 'experimental/pocsag/pocsag_rx.h', tree / 'core/radio/pocsag_rx.h')
		shutil.copyfile(ROOT / 'experimental/pocsag/pocsag_tx.h', tree / 'core/radio/pocsag_tx.h')
	run('git', 'apply', '--binary', PATCH_DIR / 'imet-sonde-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue127-131-139-dmr.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue125-pin-migration.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'zone-priority-caller-display.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-channel-number.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ui-zone-scratch.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-tx-destination.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-rx-id48.patch', cwd=tree)
	run('python3', ROOT / 'tools/adapt_portrait_ui.py', tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue-fixes-nov29.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'satellite-tracking.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'monitor-dmr-control.patch', cwd=tree)
	# P25/NXDN: contact names for the called group; a late-entered trunked call keeps its grant's group; an NXDN
	# channel with no contact calls all (#155, #156)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue155-156-air-talk-names.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue159-radio-regressions.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'issue159-dstar-integration-tests.patch', cwd=tree)
	# Digital RX level "Auto": a gain for quiet decoded voice (DMR, NXDN, YSF, P25, M17, D-STAR)
	run('git', 'apply', '--binary', PATCH_DIR / 'digital-rx-auto-level.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', '--unidiff-zero', PATCH_DIR / 'issue159-chinese-translations.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-wiresx.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'dmr-crc-diagnostics.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'm17-fixed-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn48-hotspot-interop.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue155-nxdn-rx-list.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-mdc-ptt-default.patch', cwd=tree)
	# Dual watch: the selected VFO keeps its manual AM RX in the UI while the receiver is on the other channel (#166)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue166-dual-watch-vfo-am.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vox-talkaround-nxdn-ran-only.patch', cwd=tree)
	# Keep live caller and destination names visible in monitored and Large Text Home layouts (#174).
	run('git', 'apply', '--binary', PATCH_DIR / 'issue174-home-caller.patch', cwd=tree)
	# Show M17 RX metadata, preserve scan stops, and expose D-STAR DV slow-data settings.
	run('git', 'apply', '--binary', PATCH_DIR / 'issue187-m17-rx-metadata.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-dstar-am-ui.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-slow-data-tests.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-dstar-translations.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'monitor-dmr-voice-without-lc.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-trunk-rx-groups.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'm17-hotspot-voice.patch', cwd=tree)
	# Retain received D-STAR text/positions and expose monitor toggle / scan skip on short or held keys.
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-rx-side-keys.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-rx-integration-tests.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'remove-diagnostic-logging.patch', cwd=tree)
	# Optional, persistent Classic visual style; no factory assets or codec material.
	run('git', 'apply', '--binary', PATCH_DIR / 'classic-ui.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'classic-ui-multimode-followup.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'tools-visible-shortcuts.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'dec02-radio-cps.patch', cwd=tree)
	# M17 RX: the high-fidelity integer Codec 2 3200 decoder (CONFIG_M17_HIFI_DEC, on with M17), not the fixed-point
	# spectral synthesis: 18 dB SNR against the floating-point decoder instead of 5 to 6, full level, 19 KB more flash
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'm17-codec2-hifi-decoder.patch', cwd=tree)
	# Debug link view section m17: the call heard, Codec 2's encode and decode times, the voice path counters
	run('git', 'apply', '--binary', PATCH_DIR / 'm17-debug-view.patch', cwd=tree)
	# MMDVM hotspot as an M17 modem (CONFIG_HOTSPOT_M17): host-coded frames on air, raw frames up, no FEC in the radio.
	# Its screen: M17, the CAN and the last call from each LSF; RX locks only on an LSF or a confirmed stream sync
	run('git', 'apply', '--binary', PATCH_DIR / 'hotspot-m17.patch', cwd=tree)
	# M17 '#' addresses: "#PARROT" is 40^9 plus base-40 of the up to 8 characters after the '#', sent and shown
	run('git', 'apply', '--binary', PATCH_DIR / 'm17-hash-address.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-dtmf-gnss-home-frequency.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-gps-bds-default.patch', cwd=tree)
	# RadioFoundry 108d464b (Spencer Fowler N4NQV): admit fast simplex replies.
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-simplex-echo.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-rx-iq-readback.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'dec04-dm32-issue-fixes.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dec04-dstar-callsign.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'compact-last-heard-callsigns.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'codeplug-general-identity.patch', cwd=tree)
	# Key editor contributed by javibri in #241, adapted to the current settings layout.
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-key-types.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-monitor-default.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'vfo-key-types-es.patch', cwd=tree)
	# Manual Type-C grants table contributed by javibri in #251.
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-trunk-table.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-trunk-table-es.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'home-monitor-ysf-cps.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'digital-speaker-eq.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'clone-roger-mode.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-return-ysf-frame-total.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-dtmf-mic.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C0', PATCH_DIR / 'ysf-auto-channel-deviation.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C0', PATCH_DIR / 'ysf-hotspot-deviation.patch', cwd=tree)
	# Orange text on black across Home and menus, compatible with older saved preferences.
	run('git', 'apply', '--binary', PATCH_DIR / 'black-orange-theme.patch', cwd=tree)
	# Optional D-STAR microphone tone, preserving the existing sound at Normal.
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-tx-eq.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C0', PATCH_DIR / 'ysf-hotspot-channel.patch', cwd=tree)
	# Privacy editor contributed on DM-32 issue 262.
	run('git', 'apply', '--binary', PATCH_DIR / 'channel-privacy-keys.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'channel-privacy-keys-es.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dec05-radio-fixes.patch', cwd=tree)
	# Tier III owns the system ID, granted slot and access; never send a conventional repeater wake-up.
	run('git', 'apply', '--binary', PATCH_DIR / 'tier3-grant-parameters.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'tier3-access-alignment.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'tier3-send-completion.patch', cwd=tree)
	# Scan every enabled receive band, including analog-only ranges, while keeping the selected VFO mode.
	run('git', 'apply', '--binary', PATCH_DIR / 'scanner-all-rx-bands.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-scan-full-range.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'frequency-scan-morse-ui.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'signal-tools-defaults.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'signal-tools-docs.patch', cwd=tree)
	# Morse listens to received FM audio independently of APRS, with explicit RF-envelope fallback.
	for patch in ('morse-fm-rx-platform.patch', 'morse-audio-dsp.patch',
	              'morse-audio-receive.patch', 'morse-rx-source-ui.patch', 'morse-request-test.patch'):
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-station-info.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-voice-start.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'auto-digital.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / ('auto-digital-dstar.patch' if dstar else 'auto-digital-nodstar.patch'), cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'auto-mappings.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-gps-beacon.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-fm-noise-scale.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dual-am-ysf-dgid.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-grant-diagnostics.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-trunk-scrambler-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'morse-send-key-tone.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-rx-mute.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'monitor-analog-listen.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'squelch-default-quick-menu.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dtmf-sidetone.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-hotspot-rx-padding.patch', cwd=tree)
	# P25 Phase 1: receive Motorola patch grants through the configured talkgroup filter.
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-motorola-patch-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-defer-keyed-rx-status.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'cps-bulk-dmr-privacy.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'cps-protected-backup.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-ignore-stale-voice-terminator.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-encrypted-voice-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-fm-dmr-setup.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'encrypted-scan-late-entry.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'adaptive-zone-scan.patch', cwd=tree)
	# DMR: only digital monitor hears every talkgroup; a leftover FM monitor latch no longer does (#289)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-hear-all-fm-monitor-latch.patch', cwd=tree)
	# DMR: an EMB privacy bit no longer mutes a clear call whose LC decoded, and burst F's reverse channel is not
	# privacy (#321)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-emb-pi-call-privacy.patch', cwd=tree)
	# DTMF: no speaker copy of a digit where the sidetone reaches the transmitter and over-deviates it (#311, #326)
	run('git', 'apply', '--binary', PATCH_DIR / 'dtmf-sidetone-off-air.patch', cwd=tree)
	# YSF: DG-ID up and down as side key functions (#307)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-dgid-side-keys.patch', cwd=tree)
	# Dual watch: what the Left/Right (P1/P2) keys do by default and when assigned to the zone functions (#308)
	run('git', 'apply', '--binary', PATCH_DIR / 'dual-watch-zone-key-docs.patch', cwd=tree)
	# Stock codeplug import: DCS words are BCD nibbles, not a decimal number (#338)
	run('git', 'apply', '--binary', PATCH_DIR / 'stock-dcs-bcd.patch', cwd=tree)
	# DMR without an AES engine (DMR + FM preset): refuse AES and Enhanced Privacy channels with the mode reason (#338)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-aes-not-in-build.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-zone-scan-lists.patch', cwd=tree)
	# The scan lists' tab count builds in every host test, with the board macro unset
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-zone-scan-lists-host-build.patch', cwd=tree)
	# DMR: once an LC names a call only its privacy option and a PI header decide; the EMB PI bit is not privacy (#321)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-emb-pi-named-call.patch', cwd=tree)
	# VFO: manual AM on every receivable frequency and the 25/8.33 kHz airband step setting (#346, #347)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-am-rx-and-airband-step.patch', cwd=tree)
	# Zone scan: dwell on the control channel of a P25 trunked channel (#324)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-trunk-zone-scan.patch', cwd=tree)
	# The graphics tests link radio_am.c, which now calls radio_bcast_band
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-am-rx-gfx-link.patch', cwd=tree)
	# AUTO acquisition and the adaptive empty-stop path shared by VFO and zone scans
	run('git', 'apply', '--binary', PATCH_DIR / 'auto-scan-acquisition.patch', cwd=tree)
	# DM32's hardware-assisted FM frequency and tone capture
	run('git', 'apply', '--binary', PATCH_DIR / 'frequency-copy.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'fd6818-dcs-copy.patch', cwd=tree)
	# Home names the last P25 and NXDN call, a scan says SCAN not DMon (#363); the channel editor offers dPMR (#362)
	run('git', 'apply', '--binary', PATCH_DIR / 'ui-air-last-heard-scan-word-dpmr.patch', cwd=tree)
	# APRS AFSK twist: a board's 1200 Hz tone gain over 2200 Hz; the DM-32 sent 2200 Hz 3.5 dB louder (measured off air)
	run('git', 'apply', '--binary', PATCH_DIR / 'afsk-twist.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-tx-gmsk.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-rfb-interop.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-rfa-2100.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-audio.patch', cwd=tree)
		# Jeff Gustafson's D-STAR TX audio update, jeffgus/DM32-nxdn-p25 b50da3a8.
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-voice-tone.patch', cwd=tree)
		for header in ('voice_mic.h', 'micagc.h', 'miclimit.h'):
			shutil.copyfile(ROOT / 'src/voice_mic' / header, tree / 'core/dsp' / header)
	run('git', 'apply', '--binary', PATCH_DIR / 'talkaround-key-vfo-home.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'battery-poll.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-trunk-display.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-skip-unknown.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'submodule', 'update', '--init', '--depth=1', 'third_party/FreeRTOS-Kernel', cwd=tree)


def check_monitor_cw():
	"""Run portable RX scan and Morse tests using a native compiler, not C-SKY."""
	root = ROOT / 'experimental/monitor-cw'
	with tempfile.TemporaryDirectory(prefix='dm32-monitor-cw-') as tmp:
		binary = Path(tmp) / 'monitor-cw-test'
		run(*shlex.split(os.environ.get('HOSTCC', 'cc')), '-std=c11',
		    '-Wall', '-Wextra', '-Werror', '-pedantic', '-Os',
		    root / 'test.c', '-o', binary)
		run(binary)
	with tempfile.TemporaryDirectory(prefix='dm32-imet-') as tmp:
		binary = Path(tmp) / 'imet-test'
		run(*shlex.split(os.environ.get('HOSTCC', 'cc')), '-std=c11',
		    '-Wall', '-Wextra', '-Werror', '-pedantic', '-Os',
		    ROOT / 'experimental/sonde/test_imet.c', '-lm', '-o', binary)
		run(binary)
	with tempfile.TemporaryDirectory(prefix='dm-data-rx-') as tmp:
		binary = Path(tmp) / 'data-rx-test'
		run(*shlex.split(os.environ.get('HOSTCC', 'cc')), '-std=c11',
		    '-Wall', '-Wextra', '-Werror', '-pedantic', '-Os',
		    ROOT / 'experimental/data-rx/test_data_rx.c', '-lm', '-o', binary)
		run(binary)


# Spanish for strings a patch adds after the last sync (the image is English and Spanish): added to es.po if missing,
# then tools/i18n.py --sync puts them in place
ES_EXTRA = {
	('ACT_ROW_EDIT_CONTACT', 'Edit contact'): 'Editar contacto',
	('ACT_ROW_DELETE_SURE', 'Sure? OK deletes'): '¿Seguro? OK borra',
	('ACT_ROW_DELETE_CONTACT', 'Delete contact'): 'Borrar contacto',
	('ACT_TOAST_CONTACT_DELETED', 'Contact deleted'): 'Contacto borrado',
	('CONTACT_ROW_FILTER', 'Filter'): 'Filtrar',
}


def es_extra(tree):
	po = tree / 'core/ui/lang/es.po'
	if not po.exists():
		return	# a tree not checked out (the build script's own tests run it with git mocked)
	text = po.read_text(encoding='utf-8')
	add = ''.join(f'\nmsgctxt "{key}"\nmsgid "{en}"\nmsgstr "{es}"\n' for (key, en), es in ES_EXTRA.items()
		      if f'msgctxt "{key}"' not in text)
	if add:
		po.write_text(text.rstrip('\n') + '\n' + add, encoding='utf-8')


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('--tree', type=Path,
	                help='dedicated build directory (must be empty on first use)')
	ap.add_argument('--cross', default=os.environ.get('CROSS', str(ROOT / 'toolchain/bin/csky-elf-')))
	ap.add_argument('--extension', action='append', default=[], choices=(
		'units', 'saver', 'p25-gps', 'p25-alias', 'dstar-gps', 'ysf-gps', 'm17-gps', 'caller-details', 'networks',
		'repeaters'),
		help='opt-in feature for a custom image, repeatable within the same family')
	ap.add_argument('--lto', action='store_true', help='enable link-time optimization for the firmware image')
	ap.add_argument('--jobs', type=int, default=min(os.cpu_count() or 2, 8))
	ap.add_argument('--variant', choices=RELEASE_VARIANTS, default='full', help='firmware preset')
	ap.add_argument('--without', action='append', choices=OPTIONAL_MODULES, default=[], metavar='MODULE',
	                help='omit a module (repeatable): ' + ', '.join(OPTIONAL_MODULES))
	ap.add_argument('--with', dest='with_modules', action='append', choices=EXPERIMENTAL_MODULES, default=[],
	                metavar='EXPERIMENTAL_MODULE',
	                help='enable a module (repeatable; Frequency Scan and Morse are already on): ' + ', '.join(EXPERIMENTAL_MODULES))
	ap.add_argument('--lang', action='append', nargs='+', type=language_codes, default=[], metavar='CODE',
	                help='select the UI languages to compile (comma or space separated, repeatable): '
	                + ', '.join(LANGUAGE_CODES) + '. English is always built; without --lang the tree defaults apply')
	ap.add_argument('--default-lang', choices=LANGUAGE_CODES, default=None, metavar='CODE',
	                help='the language the radio starts in (default: en): ' + ', '.join(LANGUAGE_CODES)
	                + '; its catalog is built in even without --lang')
	ap.add_argument('--dstar', action=argparse.BooleanOptionalAction, default=True,
	                help='build experimental D-STAR DV for the VFO and stored channels (RF unverified)')
	ap.add_argument('--voice-agc', action=argparse.BooleanOptionalAction, default=None,
	                help='include the Mic AGC option for M17 and D-STAR (default on DM32 when either mode is built)')
	ap.add_argument('--dstar-tx-gmsk', action='store_true',
	                help='use the experimental Gaussian D-STAR transmitter through the modem FM sample RAM')
	ap.add_argument('--no-m17', action='store_true', help='build with CONFIG_M17=n (M17 voice; Codec 2 real time on the MCU unverified)')
	ap.add_argument('--no-mdc1200', action='store_true', help='build with CONFIG_MDC1200=n (MDC-1200 ID on FM channels)')
	ap.add_argument('--weak-uhf-rx', action=argparse.BooleanOptionalAction, default=True,
	                help='experimental adaptive receive gain on 600-900 MHz (default on)')
	ap.add_argument('--vdl2-capture', action='store_true',
	                help='diagnostic: keep the discriminator around the first VDL2 burst for the debug link (not for releases)')
	ap.add_argument('--p25-phase2', action='store_true',
	                help='enable experimental P25 Phase 2 trunked voice')
	ap.add_argument('--p25-phase2-calibration', type=Path, metavar='FILE',
	                help='override the measured Phase 2 TX profiles in targets/dm32-p25-phase2-tx.json')
	extended = ap.add_mutually_exclusive_group()
	extended.add_argument('--extended-tx', action='store_true',
	                      help='experimental multimode RX/TX, 200-350 MHz, in a separate build directory')
	extended.add_argument('--extended-fm', action='store_true',
	                help='experimental manual narrow FM, 200-350 MHz, in a separate build directory')
	ap.add_argument('--bench-tx-1p25m', action='store_true',
	                help='write the 220–230 MHz bench build with a separate name and output directory')
	ap.add_argument('--lcd-gap-ns', type=int, metavar='NS',
	                help='least time between two LCD bus bytes (default 0: no wait; the first driver\'s wait was 404 ns)')
	ap.add_argument('--monitor-cw-tests-only', action='store_true',
	                help='run native Monitor Scan/CW regression tests without fetching or building firmware')
	ap.add_argument('--tetra', action='store_true', help='experimental receive-only TETRA, English and Spanish')
	ap.add_argument('--tetra-board', choices=('dm32', 'dm1801pro'), default='dm32',
	                help='select the handheld for --tetra')
	ap.add_argument('--eu', action='store_true',
	                help='this fork\'s European image: TETRA receive instead of P25, everything else as the normal build')
	ap.add_argument('--universal', action='store_true',
	                help='the all-in-one image: the EU image with P25 kept, every voice mode in one image. Experimental: '
	                     'the flash is nearly full (under 100 bytes to spare), so a later change may not fit')
	args = ap.parse_args()
	if args.universal:
		args.eu = True	# the EU patches and profile, P25 put back below
		if args.tree is None:
			args.tree = ROOT / 'build' / 'universal'
	if args.eu:
		if (args.tetra or args.p25_phase2 or args.variant != 'full' or args.with_modules or args.without or
		    args.extended_fm or args.extended_tx or args.bench_tx_1p25m):
			ap.error('--eu is its own profile: the normal build with TETRA receive in place of P25 (no experimental '
			         'transmit profile: their band tables differ from the one its patches expect)')
		if args.tree is None:
			args.tree = ROOT / 'build' / 'eu'
	if args.tetra_board != 'dm32' and not args.tetra:
		ap.error('--tetra-board requires --tetra')
	if args.tetra:
		if (args.variant != 'full' or args.extended_fm or args.extended_tx or args.bench_tx_1p25m or
		    args.p25_phase2 or args.with_modules or args.without or not args.dstar or args.no_m17 or
		    args.no_mdc1200 or args.dstar_tx_gmsk or args.lang or args.default_lang or args.extension):
			ap.error('--tetra is a separate multimode RX profile')
		if args.tree is None:
			args.tree = ROOT / 'build' / ('tetra' if args.tetra_board == 'dm32' else 'tetra-' + args.tetra_board)
	if (args.extended_fm or args.extended_tx) and args.bench_tx_1p25m:
		ap.error('select only one experimental TX profile')
	if args.p25_phase2_calibration and not args.p25_phase2:
		ap.error('--p25-phase2-calibration requires --p25-phase2')
	if args.p25_phase2 and 'p25' in args.without:
		ap.error('--p25-phase2 requires P25')
	if set(args.without) & set(args.with_modules):
		ap.error('the same module cannot be both enabled and disabled')
	check_monitor_cw()
	if args.monitor_cw_tests_only:
		return
	disabled = set(args.without)
	if not args.dstar or args.variant != 'full' or 'p25' in disabled:
		disabled.add('dstar')
	if 'satellite' in args.with_modules:
		disabled.update(('dstar', 'm17'))
	if args.no_m17 or args.variant != 'full' or {'p25', 'nxdn', 'ysf'} <= disabled:
		disabled.add('m17')
	if args.no_mdc1200 or 'aprs' in disabled:
		disabled.add('mdc1200')
	dstar = 'dstar' not in disabled
	# POCSAG transmit rides on D-STAR's FM sample path (CONFIG_DSTAR_TX_GMSK) and on APRS receive's memory, and
	# config/features.mk switches it off by itself without them: say so, since nothing else does (docs/pocsag-tx.md)
	if 'cw' not in disabled and (not dstar or 'aprs' in disabled):
		cause = ('--without aprs takes APRS receive' if 'aprs' in disabled else
		         '--no-dstar takes D-STAR' if not args.dstar else
		         '--variant %s has no D-STAR' % args.variant if args.variant != 'full' else
		         '--with satellite takes D-STAR' if 'satellite' in args.with_modules else
		         '--without p25 takes D-STAR along')
		print('build_current: POCSAG transmit is left out of this image: it needs D-STAR\'s FM sample path and APRS '
		      'receive, and %s (the pager still receives)' % cause, file=sys.stderr)
	if args.voice_agc and (args.tetra_board != 'dm32' or (not dstar and 'm17' in disabled)):
		ap.error('--voice-agc needs DM32 with M17 or D-STAR')
	if args.dstar_tx_gmsk and not dstar:
		ap.error('--dstar-tx-gmsk requires the full build with D-STAR enabled')
	build_tree = 'p25-phase2' if args.p25_phase2 else 'current'
	if args.dstar_tx_gmsk:
		build_tree += '-dstar-gmsk'
	tree = (args.tree or ROOT / 'build' / build_tree).resolve()
	# Release presets share the same prepared source tree; CONFIG_DSTAR selects what is compiled.
	# --lang selects the catalogs to compile; English is always built. The start language is English unless
	# --default-lang names another one, whose catalog is then built in too.
	languages = {LANGUAGES[code] for group in args.lang for codes in group for code in codes if code in LANGUAGES}
	default_lang = args.default_lang or 'en'
	if default_lang != 'en':
		languages.add(LANGUAGES[default_lang])
	extra = set(args.extension)
	caller = extra & {'p25-gps', 'p25-alias', 'dstar-gps', 'ysf-gps', 'm17-gps', 'caller-details'}
	directory = extra & {'networks', 'repeaters'}
	if sum((bool(caller), bool(directory), 'units' in extra)) > 1:
		ap.error('caller metadata, networks/repeaters and display units use separate source overlays')
	for feature in sorted(caller):
		if feature.split('-')[0] in disabled:
			ap.error('--extension %s needs its digital mode enabled' % feature)
	prepare(tree, dstar=True, data_rx=args.p25_phase2)
	if args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-phase2.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-phase2-rx-acquisition.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-phase2-follow-clock.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-phase2-sync-fade.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-phase2-display-test.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-retry-voice-tap.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-phase2-factory-tx.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-phase2-build-budget.patch', cwd=tree)
		calibration = args.p25_phase2_calibration
		default_calibration = ROOT / 'targets' / 'dm32-p25-phase2-tx.json'
		if calibration is None and default_calibration.is_file():
			calibration = default_calibration
		if calibration is not None:
			from p25_phase2_profiles import write_profiles
			try:
				write_profiles(tree, 'dm32', calibration)
			except (KeyError, OSError, TypeError, ValueError) as error:
				ap.error(f'P25 Phase 2 TX calibration {calibration}: {error}')
	if args.weak_uhf_rx:
		run('git', 'apply', '--binary', PATCH_DIR / 'weak-uhf-rx.patch', cwd=tree)
	for patch in ('ui-bubble-palettes.patch', 'startup-cat.patch', 'ui-bubble-light-pink.patch'):
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'zone-history-reception.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-retry-rx-open.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-passive-type-d.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'broadcast-rds.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'codec2-share-q15-rom.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'reject-erased-modulation.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'rfkv-tag-continuation.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-vw-mic-start.patch', cwd=tree)
	# FM: reject isolated noise spikes on DM32 and hold a new dual-watch reply before the next peek.
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-rx-continuity.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'broadcast-key-dpmr446.patch', cwd=tree)
	run('git', 'apply', '-C1', '--directory=site', ROOT / 'integration/cps/dpmr446.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'night-shift-green.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ui-bubble-channels.patch', cwd=tree)
	# WIRES-X acquisition and reply handling on YSF channels and the VFO
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-wiresx-reply.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-wiresx-soft-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'update-cat.patch', cwd=tree)
	run('git', 'apply', '-C1', PATCH_DIR / 'p25-adp.patch', cwd=tree)
	if args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-sync-entry.patch', cwd=tree)
	for patch in ('m17-rx-recovery.patch', 'scan-and-fm.patch'):
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-simulcast.patch', cwd=tree)
	if args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-phase2-rx-tracking.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dtmf-memory-quick-power.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'radio-feedback-and-alias.patch', cwd=tree)
	if args.weak_uhf_rx:
		run('git', 'apply', '--binary', PATCH_DIR / 'upper-uhf-headroom.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'fd6818-dcs-turnoff.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-airband-unmute.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dcs-qualified-release.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'capacity-plus.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'air-grid-dtmf.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'easy-controls.patch', cwd=tree)
	# The board registry step reads each board's make variables without this build's CONFIG_ values, so an extension
	# whose mode another board lacks (--extension p25-gps) no longer fails a check on that board
	run('git', 'apply', '--binary', PATCH_DIR / 'registry-make-env.patch', cwd=tree)
	# Keep all existing styles and use the supported size optimization on full images.
	for patch in ('factory-centered-scroll.patch', 'factory-centered-scroll-tests.patch'):
		run('git', 'apply', '--binary', '-C1', PATCH_DIR / patch, cwd=tree)
	# GPS: MGRS beside UTM as a Position format, from the same WGS 84 projection
	run('git', 'apply', '--binary', PATCH_DIR / 'gps-mgrs.patch', cwd=tree)
	# Optional overlays are independent of the shipped presets. Keep explicit selections
	# and fail the build on overflow rather than switching off an existing mode.
	if 'saver' in extra:
		for patch in ('battery-saver-ratios.patch', 'battery-saver-long-ratios.patch', 'dm32-saver-listen.patch'):
			run('git', 'apply', '--binary', '-C1', PATCH_DIR / patch, cwd=tree)
	if caller:
		for patch in ('p25-caller-position.patch', 'p25-soft-id.patch', 'p25-soft-id-tx.patch',
		              'dstar-caller-position.patch', 'ysf-caller-position.patch', 'm17-caller-position.patch'):
			run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
		# Tools > Caller details (CONFIG_CALLER_DETAILS): the last station heard in any mode, with what the caller
		# switches chosen read of it
		run('git', 'apply', '--binary', PATCH_DIR / 'caller-details.patch', cwd=tree)
	if directory:
		for patch in ('repeater-networks.patch', 'repeater-list.patch'):
			run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	if 'units' in extra:
		run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'units-setting.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'radio-issues-dec14.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'factory-centered-scroll-ci.patch', cwd=tree)
	# P1 / P2 on Home step past the last zone to the VFO, the GPS pages and the APRS stations heard
	run('git', 'apply', '--binary', PATCH_DIR / 'fast-keys-home.patch', cwd=tree)
	# APRS: the beacon symbol and comment set on the radio
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-symbol-comment.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'my-radio-digital-identity.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'squelch-level-one.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-room-memory.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-trunk-manual-hold.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'wiresx-status-confirmation.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-wiresx-directory.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-wiresx-reply-diagnostics.patch', cwd=tree)
	# WIRES-X: byte 4 of a reply is the sender's model code; a Yaesu node's '5' means linked (a repeater's node, on air)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-wiresx-model-code.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-wiresx-long-reply.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-scrambler-refresh.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'rename-contact.patch', cwd=tree)
	if not args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'dm32-ysf-budget.patch', cwd=tree)
	# NXDN and dPMR: the receive filter their standards give (root raised cosine and inverse sinc) in the soft modem
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-rx-filter.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-rfb-bt55.patch', cwd=tree)
	if args.extended_fm or args.extended_tx:
		run('git', 'apply', '--binary', PATCH_DIR / 'extended-fm.patch', cwd=tree)
	if args.extended_tx:
		run('git', 'apply', '--binary', PATCH_DIR / 'extended-tx.patch', cwd=tree)
	if args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'data-rx.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'pocsag-ric.patch', cwd=tree)
	# --- This fork's patches, after upstream's ---
	# Visual styles Classic Refined and Cards: the Factory Classic layout on panels with a badge per mode
	run('git', 'apply', '--binary', PATCH_DIR / 'panel-styles.patch', cwd=tree)
	# DM-32UV display (upstream PR #212 by HenriVSL): LCD bus wait on the cycle counter with the palette lookup inside
	# it, transfer timing in the debug link and diagnostics, CHIP_REG chip 1 to try a shorter wait on the radio
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-lcd-bus-timing.patch', cwd=tree)
	# Gap 0: plain stores, no cycle counter read per byte (about half the transfer time at gap 0 with it)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-lcd-fast-path.patch', cwd=tree)
	# Code review of the Dec 7 sync: Mute packets moved off the YSF position bit, AUTO keeps the receiver through alerts
	# and resumes after a retune, its mappings saved as a storage job, the detected mode on Home for an AUTO memory,
	# the channel editor's RX only restored past AUTO
	run('git', 'apply', '--binary', PATCH_DIR / 'review-fixes-dec07.patch', cwd=tree)
	# Start-up and modem task stacks, 64 bytes each: the fork's patches take them just past what stack-check allows
	run('git', 'apply', '--binary', PATCH_DIR / 'task-stacks.patch', cwd=tree)
	# The start-up task's deepest path without the settings copy on it: more of its stack free
	run('git', 'apply', '--binary', PATCH_DIR / 'start-identity-stack.patch', cwd=tree)
	# UTM / MGRS and the iMet coordinates in integers: nothing else links double and its libm, about 8 KB of flash
	run('git', 'apply', '--binary', PATCH_DIR / 'gps-integer-math.patch', cwd=tree)
	# The 64-bit divisions in one assembly body for the four: smaller than libgcc's and no slower in any case
	run('git', 'apply', '--binary', PATCH_DIR / 'div64.patch', cwd=tree)
	# Broadcast FM: traffic news (TA, and EON to the station that has it) and the PTY 31 alarm in RDS, accented text
	run('git', 'apply', '--binary', PATCH_DIR / 'rds-alerts.patch', cwd=tree)
	# Broadcast FM: alternative frequencies (AF), the program type, the other station's name, and its screen laid out anew
	run('git', 'apply', '--binary', PATCH_DIR / 'rds-af.patch', cwd=tree)
	# ACARS alone of the Phase 2 build's data RX, which brings its own: aircraft messages on the airband, the last eight
	if not args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'acars-rx.patch', cwd=tree)
		# AIS: the ships heard on the two marine data channels, from the discriminator at 32 kHz
		run('git', 'apply', '--binary', PATCH_DIR / 'ais-rx.patch', cwd=tree)
	# Classic Refined and Cards alone among the visual styles, and the start screen without the photo: 42 KB of flash.
	# CONFIG_UI_STYLES_ALL=y brings the others back
	run('git', 'apply', '--binary', PATCH_DIR / 'styles-two.patch', cwd=tree)
	# Recent on every digital mode, with the radio's own calls (upstream PR #515 by jeffgus)
	run('git', 'apply', '--binary', PATCH_DIR / 'recent-all-modes.patch', cwd=tree)
	# Answers to a DMR position request in the Position format (upstream PR #526 by DISKONNECTD-DEV)
	run('git', 'apply', '--binary', PATCH_DIR / 'lrrp-position-format.patch', cwd=tree)
	# From RadioFoundry, merged there after the pin: the hotspot's power at RF level 100 % is the radio's own (#1032) and
	# changes after a transmission, not during it, unkeyed first (#789, #835)
	run('git', 'apply', '--binary', PATCH_DIR / 'rf-hotspot-power.patch', cwd=tree)
	# From RadioFoundry: DMR and busy channel fixes #943 and #1372, APRS #1504 (merged there after the pin), the DMR slot
	# kept when an interrupt is lost #1898 and PTT over a digital channel on a satellite pass #1636 (open)
	run('git', 'apply', '--binary', PATCH_DIR / 'rf-fixes-dec18.patch', cwd=tree)
	# POCSAG: pager messages, from the same capture as AIS, kept and shown as ACARS's
	if not args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'pocsag-rx.patch', cwd=tree)
	# dPMR: who calls whom, the channel code and emergency calls, from the voice frames' control channel
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-calls.patch', cwd=tree)
	# M17: the text and position sent with the voice. P25 and NXDN: emergency calls. YSF: the repeater a call comes through
	run('git', 'apply', '--binary', PATCH_DIR / 'call-details.patch', cwd=tree)
	# AUTO: the home screen shows the call it holds as that mode's own does; M17's last text stays after the call
	run('git', 'apply', '--binary', PATCH_DIR / 'auto-live-call.patch', cwd=tree)
	# AUTO on DMR: who calls, whom, color code and slot
	run('git', 'apply', '--binary', PATCH_DIR / 'auto-dmr-call.patch', cwd=tree)
	# YSF: text messages from Yaesu radios (Group Monitor) in Messages, beside DMR's and APRS's
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-messages.patch', cwd=tree)
	# YSF: answers to text messages from Yaesu radios
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-text-reply.patch', cwd=tree)
	# YSF: new messages to Yaesu radios, and the acknowledgment of those for this one
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-text-compose.patch', cwd=tree)
	# dPMR: the Mode 1 voice frames, addresses and channel codes to send, from ETSI TS 102 490 (PTT not wired yet)
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-tx.patch', cwd=tree)
	# dPMR: the channel's parameter block (addresses, channel code, groups) and which calls a channel plays
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-channel.patch', cwd=tree)
	# dPMR: the channel editor's rows for it (addressing, channel code, own address, destination)
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-editor.patch', cwd=tree)
	# dPMR: copyright and AGPL-3.0-only notices in the files the patches above change, and the license's text
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-license.patch', cwd=tree)
	# dPMR: a new channel keeps its block too
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-new-channel.patch', cwd=tree)
	# dPMR: PTT (CONFIG_DPMR_TX)
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-ptt.patch', cwd=tree)
	# dPMR: read a channel again when its tag is written after its record
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-reload.patch', cwd=tree)
	# dPMR: no codeplug read at every poll (it starved the screen and the watchdog restarted the radio)
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-own-id-poll.patch', cwd=tree)
	# dPMR: the channel's own fields in Quick settings and Recent
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-quick.patch', cwd=tree)
	# dPMR: its own root raised cosine at 2400 symbols/s through the FM sample RAM, not each symbol twice through the
	# chip's 4800 filter (the adjacent channel was -40 dB)
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-tx-filter.patch', cwd=tree)
	# NXDN: our position after the voice, as Icom radios send it (a data call carrying an NMEA RMC sentence), when
	# Settings > Location > Send in NXDN calls is on (lyra's PR #586 by kc2vrj, placed on this fork's patches)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-gps-tx.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	# Pack the final generated UI assets, without dropping languages or visual styles.
	run('python3', ROOT / 'tools/pack_ui_assets.py', tree, cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'lossless-ui-decode.patch', cwd=tree)
	# The version is this repository's commit, the time its commit time: the patched tree is never committed
	if args.tetra:
		patches = ['tetra-rx.patch', 'tetra-es.patch', 'tetra-channels.patch']
		if args.tetra_board == 'dm1801pro':
			patches.append('tetra-dm1801pro.patch')
		for patch in patches:
			run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
		run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	if args.eu:
		# lyra's TETRA receive (tetra-rx, tetra-es, tetra-channels, GPL-3.0-or-later) placed on this fork's patches
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-nk.patch', cwd=tree)
		# D-STAR needs the MBE voice core, which M17 brings too, not P25's IMBE decoder
		run('git', 'apply', '--binary', PATCH_DIR / 'eu-dstar-mbe.patch', cwd=tree)
		# TETRA's access assignment: Reed-Muller (30,14) by syndrome, three errors corrected (the vote missed one in five)
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-aach-rm.patch', cwd=tree)
		# TETRA search every 12.5 kHz: carriers 12.5 kHz off the 25 kHz raster were tried off center and never found
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-scan-raster.patch', cwd=tree)
		# TETRA search bands 380-385 (the emergency uplink: direct mode, terminals) and 380-390 MHz
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-bands-380.patch', cwd=tree)
		# The TETRA memories and state at 0x2100/0x2110: 0x2000 is the startup image's key (lyra's fix for #602), older
		# records read and moved
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-mem-keys.patch', cwd=tree)
		# TETRA search bands 440-450 and 450-460 MHz: with 460-470, the whole 440-470 (as lyra's, #584)
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-bands-440.patch', cwd=tree)
		# A new TMO carrier gets fresh timing and frequency acquisition, also after another TMO cell (lyra's #625)
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-reacquire.patch', cwd=tree)
		# The search's 380-400 MHz bands also with RX past bands off: TETRA's emergency band, receive only, which the RF
		# chip tunes (channels there already worked; the search hid its bands and refused to tune them)
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-search-380-rx.patch', cwd=tree)
		run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	# Apply after the optional mode overlays. Default follows M17/D-STAR in config/features.mk
	# so direct make, release manifests and the mode presets all see the same audio path.
	if args.tetra_board == 'dm32':
		run('git', 'apply', '--binary', PATCH_DIR / 'voice-mic-agc.patch', cwd=tree)
	if args.eu:
		# YSF's full rate (VW) without P25: IMBE on with YSF, and P25's voice queue built alone
		run('git', 'apply', '--binary', PATCH_DIR / 'eu-ysf-vw.patch', cwd=tree)
	# DM-32UV, classic RF section: DMR receive AF bias 0x0728 on UHF (a burst's last symbols came out a level low) and the
	# FD6818's DMR TX DC filter at 120 Hz (RadioFoundry PR #2127 by sfowlr, draft, placed on this fork's patches)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-dmr-edges.patch', cwd=tree)
	# VDL2: VDL Mode 2 on the airband from the discriminator at 32 kHz, the ACARS it carries kept and shown as ACARS's
	# (Signal tools > VDL2, 1-4 the European channels). Its decoder is experimental/vdl2/vdl2_rx.h
	if not args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'vdl2-rx.patch', cwd=tree)
		# On the air band FM channels receive AM; VDL2 asks for the FM discriminator while it listens
		run('git', 'apply', '--binary', PATCH_DIR / 'vdl2-airband-fm.patch', cwd=tree)
		if args.vdl2_capture:
			# Diagnostic only: the discriminator around a VDL2 burst, read with tools/fork/vdl2_capture.py
			run('git', 'apply', '--binary', PATCH_DIR / 'vdl2-capture.patch', cwd=tree)
	# YSF Group Monitor: the Yaesu radios heard, with distance and bearing (Messages > Group Monitor), and AMS: transmit
	# in the data type heard last on the channel (Settings > Connections)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-gm-ams.patch', cwd=tree)
	# AMS: a data type chosen by hand in Quick wins over the one AMS took
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-ams-quick.patch', cwd=tree)
	# Our Group Monitor beacon every 15-19 s, with the position when there is one (Settings > Connections, off by default)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-gm-beacon.patch', cwd=tree)
	# Pagers: FLEX and ERMES beside POCSAG on its screen (keys 1-3), their pages in its list
	if not args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'pager-flex-ermes.patch', cwd=tree)
	# The data receivers' 32 kHz audio clock outlives the flasher's warm start: the usual one back at start-up
	run('git', 'apply', '--binary', PATCH_DIR / 'data-clock-warm-start.patch', cwd=tree)
	# From RadioFoundry after our pin: one copy of 7 small functions (#2186: about 700 bytes); from its field fixes
	# (#2171) the 12.5 kHz filter in DMR, NOR block protection cleared at start-up, an embedded LC emergency confirmed
	# by the next one and a direct start with no slot on our own timing; from #2146, digital monitor kept through an
	# FM APRS beacon. The filter rule leaves FM, AUTO and TETRA their stored width
	run('git', 'apply', '--binary', PATCH_DIR / 'rf-backport-2186-2171-2146.patch', cwd=tree)
	# Its 12.5 kHz receive filter at tune: the EU image's line already holds TETRA's
	run('git', 'apply', '--binary', PATCH_DIR / ('rf-dmr-filter-tune-eu.patch' if args.eu else 'rf-dmr-filter-tune.patch'),
	    cwd=tree)
	# RadioFoundry #2209 (a small strstr on the HR_C7000: 1.6 KB of flash) and the screen half of #2214 (rows hashed
	# in groups of four: about 960 B of RAM). #2214's settings half needs upstream changes this pin lacks
	run('git', 'apply', '--binary', PATCH_DIR / 'rf-backport-2209-2214.patch', cwd=tree)
	# From lyra's repository, still open there: #613 (bit-exact space savings: Codec 2 and D-STAR tables built at start-up)
	# and #564 (edit, delete and filter contacts on the radio, by solmorth)
	# (the EU image's: its key handler reads the view for TETRA first, so the guard against no view goes before it)
	run('git', 'apply', '--binary', PATCH_DIR / ('space-opt-p0-eu.patch' if args.eu else 'space-opt-p0.patch'), cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'contact-edit-delete-filter.patch', cwd=tree)
	es_extra(tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	# Settings by mode (Settings > Modes): each mode's rows and identity on its own page, the radio-wide dPMR addresses
	# and code, MYCALL named as such. Last: it carries its catalog entries in Spanish
	run('git', 'apply', '--binary', PATCH_DIR / 'ui-settings-modes.patch', cwd=tree)
	# FM's PA ramps (DM-32UV): the key-down cut at once put about -30 dBc into the adjacent channels (EN 300 113 7.9.4.2
	# asks for -50). The power loop is too slow for a DMR burst's ramp region; FM has the time. Op 37 tunes them
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-pa-ramp.patch', cwd=tree)
	# From the TX report of 2026-12-24: NXDN 4800 through dPMR's filtered 2400 symbols/s path (-43 dB adjacent through the
	# chip's), the DM-32's DMR deviation reference for the chip's 4FSK (NXDN 9600, YSF, M17 came out 4-5 % high), and dPMR
	# as NXDN's third VFO variant in Quick > Mode (on the radio-wide addresses)
	run('git', 'apply', '--binary', PATCH_DIR / ('tx-report-fixes-eu.patch' if args.eu else 'tx-report-fixes.patch'), cwd=tree)
	# A dPMR VFO that can't transmit says what it lacks (own ID, destination, or a code off the dPMR446 channels), and its
	# screen shows the radio-wide destination and own ID even then
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-vfo-hints.patch', cwd=tree)
	# D-STAR's received header flag 1 (JARL STD 6.0 4.1.1): a repeater's answer and an emergency call as messages, EMR, BK
	# and the repeater on the call's line, the header's routing in the debug view
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-header-flags.patch', cwd=tree)
	# D-STAR quick reply (Icom's RX->CS): URCALL to the last caller from Quick > D-STAR RX or the Call back key
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-quick-reply.patch', cwd=tree)
	# D-STAR calls heard (the ID-92's RX history): the last 10 calls in Quick > D-STAR RX, a call's header and text, Reply
	run('git', 'apply', '--binary', PATCH_DIR / ('dstar-call-log-eu.patch' if args.eu else 'dstar-call-log.patch'), cwd=tree)
	# D-STAR TX message memories (the ID-92's): five in Modes > D-STAR > TX message, the one in use where the CPS reads it
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-message-memories.patch', cwd=tree)
	# D-STAR RX's Station: the last caller also without text or position, OK on it turns quick reply off again
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-rx-station.patch', cwd=tree)
	# D-STAR: our calls' emergency and break-in flags (STD 6.0 4.1.1) from Modes > D-STAR, RAM only
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-tx-emr-bk.patch', cwd=tree)
	# D-STAR FM detection (Icom's DV auto detect): an FM signal on a D-STAR channel heard in FM until it ends
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-fm-detect.patch', cwd=tree)
	# D-STAR automatic reply (the ID-92's): a call to us answered with our message, flag 1 result 110
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-auto-reply.patch', cwd=tree)
	# FM detection's line also while the FM signal is received (it said Receiving's tones there)
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-fm-detect-rx.patch', cwd=tree)
	# The radio's clock (lyra's RTC work, 4b267dd, without its D-STAR Link screen): set from the GPS, the local time on
	# Home's status strip, Settings > Display > UTC offset
	run('git', 'apply', '--binary', PATCH_DIR / ('rtc-clock-eu.patch' if args.eu else 'rtc-clock.patch'), cwd=tree)
	# YSF DG-ID squelch as a Yaesu FT1D does it: a DG-ID 00 call isn't played on another DG-ID (checked on the air)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-dgid-ft1d.patch', cwd=tree)
	# The clock shown only with a plausible date (2026 on): a never-set RTC showed a wrong time before the GPS fix
	run('git', 'apply', '--binary', PATCH_DIR / 'rtc-clock-sane.patch', cwd=tree)
	# D-STAR digital squelch (the ID-92's DSQL and CSQL, JARL 6.5's code block) and pocket beep, in Modes > D-STAR
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-dsql-csql.patch', cwd=tree)
	# The CSQL calls as bench signals (radioCoreTestDstar DIR): tested on the radio with the HackRF, 2026-12-25
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-csql-bench.patch', cwd=tree)
	# Smart Navigation (CONFIG_SMART_NAV, on in both published images): compass to a station, a ship or a Backtrack point
	run('git', 'apply', '--binary', PATCH_DIR / ('smart-nav-eu.patch' if args.eu else 'smart-nav.patch'), cwd=tree)
	# NXDN data calls received (TS 1-B 5): UDCH decoded, the packet with its Message CRC; Icom's position to the station
	# list. Our position's data call gets its Message CRC and the right packet information
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-data-rx.patch', cwd=tree)
	# A station heard over NXDN says NXDN in the station list, not DMR
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-data-label.patch', cwd=tree)
	# NXDN status calls (CONFIG_NXDN_STATUS, on in both published images): radio check and status heard, answered and sent; our data
	# call's frames as UDCH, its release as FACCH2 (TS 1-B figure 4.2-1)
	run('git', 'apply', '--binary', PATCH_DIR / ('nxdn-status-eu.patch' if args.eu else 'nxdn-status.patch'), cwd=tree)
	# Unit to check took no value: a settings row's int16_t bound read 65519 as -17. A bound that doesn't fit now fails the
	# build; the unit's range comes from set_range
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-status-unit.patch', cwd=tree)
	# NXDN call alert (the paging status) and emergency statuses; text messages as data calls alone, in the Messages list
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-alert-text.patch', cwd=tree)
	# Messages: New DMR message (a contact, then Message) and D-STAR's TX message beside the other ways to write
	run('git', 'apply', '--binary', PATCH_DIR / 'messages-new-rows.patch', cwd=tree)
	# M17: our text in the LSF's META (Modes > M17 > TX text), its blocks cycled; NXDN's composer asks for a unit
	run('git', 'apply', '--binary', PATCH_DIR / 'm17-text-tx.patch', cwd=tree)
	# Modes > FM: the channel's RX and TX tones for now (CTCSS, DCS), as Quick > Tone
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-tones-menu.patch', cwd=tree)
	# Modes > FM: CTCSS and DCS rows apart (typed as the channel editor does), the channel's width and talkaround for now;
	# the main UI files drop jump tables (about 1.1 KB, UI only: voice code untouched) so the normal image keeps room
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-width-talkaround.patch', cwd=tree)
	if not (args.extended_fm or args.extended_tx or args.bench_tx_1p25m):
		# 220-230 MHz receive only: no FM transmit there outside the bench builds (no factory rating; DAB in Europe)
		run('git', 'apply', '--binary', PATCH_DIR / 'no-bench-tx.patch', cwd=tree)
	if args.eu:
		# YSF VW without P25: the IMBE voice queue gets its audio at start-up (a VW PTT gave up with nothing said), and
		# the YSF host test builds and checks VW that way
		run('git', 'apply', '--binary', PATCH_DIR / 'eu-ysf-vw-init.patch', cwd=tree)
	# The UI task 32 words deeper in the P25 + NXDN + YSF images: Smart Navigation and the NXDN status calls are in the
	# normal image too (the EU image's own stacks are larger already)
	run('git', 'apply', '--binary', PATCH_DIR / 'ui-stack-full.patch', cwd=tree)
	# RadioFoundry fixes after the pin, adapted (2026-12-25): #2166 and #2252's "settings stay ahead of a later PTT" (a
	# settings change that found the request queue full is kept, and taken in before the next request); #2259's PTT
	# check after a burst list (its held-PTT over keyed at once); #904 (each DMR over leads with the voice LC; the
	# superframe count no longer saturates); #2252's HR_C7000 abort once and the SPI NOR wait for an erase at probe
	run('git', 'apply', '--binary', PATCH_DIR / 'rf-backport-2166-2259-904-2252.patch', cwd=tree)
	# The start-up and PC Loader screen as DM32-NK's: radio waves, the name, "Based on RadioFoundry and donttellmeimcute's
	# work"; About says "DM32-NK (based on RadioFoundry)". RadioFoundry's FORKING.md asks a fork for its own name
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-nk-splash.patch', cwd=tree)
	# EA1NK among the maintainers on the About page, so bug reports in this line reach it (FORKING.md)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-nk-about.patch', cwd=tree)
	# RadioFoundry #2276: a DMR voice call that stopped without its terminator leaves state in the HR_C7000; the receiver's
	# restart after it resets the chip's protocol layer, so the next call doesn't join late and lose its start
	run('git', 'apply', '--binary', PATCH_DIR / 'rf-backport-2276.patch', cwd=tree)
	# P25 C4FM transmit with the standard's pulse (raised cosine 0.2 and the inverse sinc shaper) through the FM sample
	# path dPMR uses, 4800 symbols/s at 8 kHz; the chip's 4FSK path sent it with the DMR pulse (tools/fork/gen_tx2400.py
	# --p25 makes hrc7000_tx4800.inc)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-tx-filter.patch', cwd=tree)
	if args.eu:
		# TETRA short data (EN 300 392-2 14.7.1.10/11, clause 29): statuses and text messages heard in clear on a network
		# go to the Messages list, with the sender's and the destination's numbers; receive only (tetra_sds.c)
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-sds.patch', cwd=tree)
		# ... and in direct mode (EN 300 396-3 9.5.15, 9.5.16, 8.5.4): DM-SDS in a DMAC-SYNC, or begun there and carried
		# on in DMAC-FRAG and DMAC-END in timeslot 1
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-sds-dmo.patch', cwd=tree)
		# TETRA's 380-400 MHz as a receive-only band of the board: with RX past bands off, rx() refused it, so a stored
		# TETRA channel there never started (the search's band list alone let it through, not the tuning)
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-band-380-rx.patch', cwd=tree)
	# POCSAG pages sent from the radio (ITU-R M.584-2; docs/pocsag-tx.md): the encoder is experimental/pocsag/pocsag_tx.h
	# (copied above), the page goes out through the air interface's FM sample path with the board in its digital mode;
	# pages to our number reach Messages and are answered there; Settings > Modes > POCSAG. Last: it touches Messages,
	# the Modes pages and the HR_C7000 driver as every patch before it left them. Not tried on the air yet
	# The EU image's Messages (tetra-sds.patch) and its test tree differ: its own copy of the patch
	if not args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / ('pocsag-tx-eu.patch' if args.eu else 'pocsag-tx.patch'), cwd=tree)
		# The UI simulators' ui_svc_pocsag_text whatever RADIO_POCSAG_TX is: ui_menus.c names it behind a constant
		# condition, so an unoptimized host build (uiFlowTest, tetraSim) failed to link without it
		run('git', 'apply', '--binary', PATCH_DIR / 'ui-sim-pocsag-stub.patch', cwd=tree)
		run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	# Task stacks sized to make stack-check's deepest paths plus about 300 bytes (2026-12-29): the audio, GPS, input and
	# RF burst tasks and the interrupt stack in both images, the radio, UI and modem tasks in the EU image, and the
	# RTOS heap smaller by the same bytes: 3.2 KB of RAM back on the normal image, 4.2 KB on the EU one
	# Measured on the full normal and EU images only: the other profiles keep the stacks they had
	if not (args.tetra or args.p25_phase2 or args.with_modules or args.without or args.variant != 'full'):
		run('git', 'apply', '--binary', PATCH_DIR / 'dm32-stack-trim.patch', cwd=tree)
	# Pair-coded language tables (tools/i18n.py bpe_table, core/ui/i18n.c): about 40 % less flash for the catalogs, 11 KB
	# each for English and Spanish; tr() expands into a 1 KB arena the UI task empties every turn (lang_frame), toasts
	# copy their text, the host tests poison the arena to catch text kept past its turn (2026-12-29)
	run('git', 'apply', '--binary', PATCH_DIR / 'i18n-pairs.patch', cwd=tree)
	# The debug link's format strings pair-coded the same way (tools/dlstr.py writes coded copies of core/debuglink/*.c for
	# the build, dl_vfmt expands as it prints): 8.5 KB less flash, no RAM; the sources and the host tests unchanged
	run('git', 'apply', '--binary', PATCH_DIR / 'dl-pairs.patch', cwd=tree)
	# The TETRA receiver's statistics (radio_tetra_stats: voice frames decoded, the audio queue, CPU share, its stack) in
	# the debug link's core view, to see on the radio what tetraDmoTest sees on the PC (2026-12-29)
	run('git', 'apply', '--binary', PATCH_DIR / 'tetra-stats-view.patch', cwd=tree)
	# GPS > Status: the fix word on its own line and, on a tall panel, the locator on the line below, instead of both on
	# one line where "3D fijado" ran under the locator (seen on the radio, 2026-12-30)
	run('git', 'apply', '--binary', PATCH_DIR / 'gps-status-lines.patch', cwd=tree)
	# CONFIG_VDL2: VDL Mode 2 reception behind its own switch, off in every image (below)
	run('git', 'apply', '--binary', PATCH_DIR / 'vdl2-switch.patch', cwd=tree)
	if args.eu:
		# Direct mode through a gateway (EN 300 396-5): a call asked of the gateway (DM-GSETUP: who, to whom, group or
		# not, the caller's true TSI), its connection and end (DM-GCONNECT, DM-GRELEASE), and messages longer than a
		# burst on a gateway channel put together, short data with a gateway's addressing too. Last: it touches the
		# TETRA screen and the catalogs as every patch before it left them
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-dmo-gateway.patch', cwd=tree)
		# radio_tetra_stats under the receiver's lock, and the direct mode's counters in it (review, 2026-12-30)
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-stats-lock.patch', cwd=tree)
	# Tools > APRS > Digipeater: off, fill-in (WIDE1-1) or wide (WIDE2-N too), the engine's own digipeater
	# (aprs_igate.c, docs/spec/aprs.md 9) that no menu could turn on; off by default. After the gateway: both add to
	# the catalogs
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-digi-menu.patch', cwd=tree)
	# FM squelch at level 1: one noise count between opening and closing, where the board's level-1 margin used up the
	# whole hysteresis and a strong carrier chattered (lyra's fix for DM32-nxdn-p25 issue #648)
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-squelch-l1-gap.patch', cwd=tree)
	# DM32-NK's own codeplug keys move from 0x000C-0x0011, which lyra's options took meanwhile (startup tone, splash
	# seconds, hide clock, FM busy, TMO cell lock, quick messages), to their own block 0x3000-0x30FF; values at the old
	# keys move once at start-up when they have DM32-NK's layout (codeplug_nk_migrate, docs/spec/codeplug-settings.md)
	run('git', 'apply', '--binary', PATCH_DIR / 'nk-key-range.patch', cwd=tree)
	# RadioFoundry #2368: the name cache holds the five names one DMR view shows, so digital monitor beside a call on the
	# other slot no longer reads the contact list on every view change (watchdog restarts on a slow flash bus)
	run('git', 'apply', '--binary', PATCH_DIR / 'rf-backport-2368.patch', cwd=tree)
	# RadioFoundry #2472: HR_C7000, a direct-mode reply 25 to 125 ms after our key-up is heard (the receive slot sync is
	# released as the last burst goes on air); its gotcha note goes to docs/spec/gotchas.md, a single file here
	run('git', 'apply', '--binary', PATCH_DIR / 'rf-backport-2472.patch', cwd=tree)
	# TETRA TMO cell lock (the images with TETRA): Tools > TETRA > Lock cell keeps the receiver on its cell, retrying it
	# after a loss instead of roaming to neighbors or the main carrier; at once, kept in DM32-NK's key 0x3006. The
	# follower's logic and its test are lyra's tetra-cell-lock (her CPS-only setting at 0x0010); the menu row, the live
	# switch and the key are ours
	if args.eu:
		run('git', 'apply', '--binary', PATCH_DIR / 'tetra-cell-lock-nk.patch', cwd=tree)
	# dPMR dial: digits typed on a dPMR channel give Find's "Call dPMR" row, a Common ID (ISF) or the rightmost digits of
	# a CSF address with the rest our own (TS 102 490 annex A.3.4.1.2, abbreviated dialling); OK makes it what PTT calls
	# as a temporary change (Back or another channel undoes it)
	run('git', 'apply', '--binary', PATCH_DIR / 'dpmr-dial.patch', cwd=tree)
	# MDC-1200 (DM32-NK issue 2): the ID heard shows on every Home style (only the plain one drew it), the FM VFO and
	# channels without an MDC ID type decode too with Settings > Modes > FM > MDC decode (bit 2 of rs_fm_mdc_when), and
	# the radio-wide unit ID is typed and shown in hex, as the channel's and as other radios show it
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-mdc-show-decode.patch', cwd=tree)
	# MDC-1200 on 12.5 kHz goes out at the 25 kHz level: the modulator halves the deviation there already, so halving
	# the level as well left the ID at 0.68 kHz peak (measured; 2.7 kHz on 25 kHz)
	run('git', 'apply', '--binary', PATCH_DIR / 'mdc-tx-level.patch', cwd=tree)
	# Flash the image doesn't need: drawing code for displays this radio doesn't have, sb_str(b, tr(x)) and
	# ui_toast(tr(x)) in one call, and memset with 0 (docs/sizes-2027-01-01.md)
	run('git', 'apply', '--binary', PATCH_DIR / 'flash-trim.patch', cwd=tree)
	run(sys.executable, ROOT / 'tools/fold_text_calls.py', tree)
	# Letters packed after a similar one (an accented letter after the plain one), as tools/pack_ui_assets.py left them
	run('git', 'apply', '--binary', PATCH_DIR / 'font-bases.patch', cwd=tree)
	# The caller's name in a P25 call's low speed data (Motorola's Soft ID, which MMDVMHost sends too): shown where the
	# contacts have no name for the ID, and ours sent where the channel's Talker alias asks. From p25-soft-id.patch and
	# p25-soft-id-tx.patch, without their own call line; the caller extensions bring those whole
	if not caller:
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-name.patch', cwd=tree)
		# The caller's position in the link control, on Home as a YSF caller's, and ours sent with Settings > Modes > P25 >
		# Send my position (off by default). The receive side is p25-caller-position.patch's
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-position.patch', cwd=tree)
	# P25 transmit: p25-tx-filter.patch's peaks were past what the chip's FM sample path takes, and came out as zero (up
	# to four wrong symbols in each frame sync). Smaller samples and larger modulation bytes, as POCSAG's; RF-B goes back
	# to the chip's 4FSK path. Its lines are beside pocsag-tx.patch's, which the Phase 2 build leaves out
	if not args.p25_phase2:
		run('git', 'apply', '--binary', PATCH_DIR / 'p25-tx-peaks.patch', cwd=tree)
		# Call alert and radio check on a conventional P25 channel: heard, answered where Settings > Modes > P25 asks
		# (off by default), and sent to the unit set there. docs/spec/p25.md 4.3
		if not caller:
			run('git', 'apply', '--binary', PATCH_DIR / 'p25-call-alert.patch', cwd=tree)
			# The emergency key on a conventional P25 channel: the alarm, and our calls with the emergency bit until it is
			# held again. docs/spec/p25.md 4.4
			# Its hunk at radio_sm_request keeps one line of context: the body begins differently with and without TETRA
			run('git', 'apply', '--binary', PATCH_DIR / 'p25-emergency.patch', cwd=tree)
			# Text messages on a conventional P25 channel, in DMR's text format and in the Messages list. docs/spec/p25.md 4.6
			# One line of context in the files where its neighbors are TETRA's in some trees
			run('git', 'apply', '--binary', PATCH_DIR / 'p25-text.patch', cwd=tree)
			# The soft modem's offset follows the symbols between syncs: a long P25 packet has only one
			run('git', 'apply', '--binary', PATCH_DIR / 'softmodem-offset-track.patch', cwd=tree)
	# The emergency key (DMR, P25) acts with the screen's light off too: any other key only lights it
	run('git', 'apply', '--binary', PATCH_DIR / 'emergency-key-dark.patch', cwd=tree)
	# The emergency key and a P25 text while a signal scan, an AUTO channel or TETRA has the receiver: refused aloud, and our
	# P25 emergency ends there too
	if not args.p25_phase2 and not caller:
		run('git', 'apply', '--binary', PATCH_DIR / 'emergency-rx-only.patch', cwd=tree)
	version = out('git', 'rev-parse', '--short=8', 'HEAD', cwd=ROOT)
	git_time = out('git', 'log', '-1', '--format=%ct', 'HEAD', cwd=ROOT)
	p25_phase2_options = ()
	if args.p25_phase2:
		version += '-p25p2'
		p25_phase2_options = ('CONFIG_P25=y', 'CONFIG_P25_TRUNK=y', 'CONFIG_DMR_REPLAY=n', 'CONFIG_AIR_RAW=n')
	if args.dstar_tx_gmsk:
		# The CPS firmware-version field carries at most 15 characters.
		version = version[:7] + '-p2gmsk' if args.p25_phase2 else version + '-gmsk'
	# Reserve more main RAM for the private D-STAR build while keeping the host link and APRS enabled.
	dstar_options = ('CONFIG_NET_HTTP=n', 'CONFIG_SFR=n') if dstar or 'satellite' in args.with_modules or args.p25_phase2 else ()
	variant = ('VARIANT=' + args.variant,) if args.variant != 'full' else ()
	bench_options = ()
	if args.bench_tx_1p25m:
		variant_suffix = '' if args.variant == 'full' else '-' + args.variant
		bench_options = (f'BUILD=build/dm32{variant_suffix}-bench-1p25m',)
		version += '-bench-1p25m'
	extended_options = ()
	if args.extended_fm or args.extended_tx:
		variant_suffix = '' if args.variant == 'full' else '-' + args.variant
		profile = 'tx' if args.extended_tx else 'fm'
		extended_options = (f'BUILD=build/dm32{variant_suffix}-ext-{profile}',)
		version = version[:11] + '-x' + profile
	custom = (args.without or args.with_modules or not args.dstar or args.no_m17 or args.no_mdc1200 or bench_options
	          or args.p25_phase2 or args.dstar_tx_gmsk or args.lang or args.default_lang or args.lto or extra)
	preset = 'custom' if custom else args.variant
	options = {name: 'n' for key, name in OPTIONAL_MODULES.items() if key in disabled}
	options['M17'] = 'n' if 'm17' in disabled else 'y'
	options['MDC1200'] = 'n' if 'mdc1200' in disabled else 'y'
	options['DSTAR'] = 'y' if dstar else 'n'
	if args.voice_agc is not None and args.tetra_board == 'dm32':
		options['VOICE_MIC_AGC'] = 'y' if args.voice_agc else 'n'
	# --lang is a selection: the languages it does not name are left out, so several catalogs share the flash.
	# Without it, the tree's own defaults apply; --default-lang only adds its catalog and the start switch.
	if args.lang:
		options.update({f'LANG_{code}': 'y' if code in languages else 'n' for code in LANGUAGES.values()})
	elif languages:
		options.update({f'LANG_{code}': 'y' for code in sorted(languages)})
	if args.default_lang:
		options.update({f'LANG_DEFAULT_{code}': 'y' if code == LANGUAGES.get(default_lang) else 'n'
		                for code in LANGUAGES.values()})
	if args.dstar_tx_gmsk:
		options['DSTAR_TX_GMSK'] = 'y'
	options.update({name: 'y' if key in args.with_modules or (key in SIGNAL_MODULES and key not in disabled)
	                else 'n' for key, name in EXPERIMENTAL_MODULES.items()})
	if args.lcd_gap_ns is not None:
		if not 0 <= args.lcd_gap_ns <= 100000:
			raise SystemExit('--lcd-gap-ns: 0 to 100000')
		options['DM32_LCD_GAP_NS'] = str(args.lcd_gap_ns)
	# The published image and the EU one differ only in P25 against TETRA (the owner's choice, 2026-12-25): Smart
	# Navigation and the NXDN status calls in both, satellite tracking in neither (it only predicts passes: it does not
	# correct the Doppler on both receivers). --with satellite and the custom/Phase 2 configurations stay independent
	if preset == 'full':
		options.update(SATELLITE_TLE='n', SMART_NAV='y', NXDN_STATUS='y')
	# VDL2 out of every image (the owner's choice, 2026-12-29): beside an airport it decoded nothing, as
	# docs/vdl2-limits.md explains; its decoder and tools stay in the tree (on again only for --vdl2-capture's diagnostic)
	options['VDL2'] = 'y' if args.vdl2_capture else 'n'
	for feature in sorted(caller):
		options[feature.upper().replace('-', '_')] = 'y'
	if 'units' in extra:
		options['UNITS'] = 'y'
	if 'networks' in extra:
		options['DMR_NETWORKS'] = 'y'
	if 'repeaters' in extra:
		options['REPEATER_LIST'] = 'y'
	# LTO_3P: FreeRTOS and the other third-party code in the link-time optimization too (1.4 KB less flash on the EU
	# image, 2026-12-29; the platform marks what its port's assembly reaches)
	lto_options = ('LTO=1', 'LTO_3P=1') if args.lto or args.variant == 'full' else ()
	if args.tetra:
		# Leave the codec region untouched and keep every voice mode in this profile.
		version += '-tetra'
		preset = 'custom'
		options.update(TETRA='y', NET_PPP='n', DMR_IP_GATEWAY='n', SATELLITE_TLE='n',
		               LANG_ES='y', LANG_DEFAULT_ES='y')
		if args.tetra_board == 'dm1801pro':
			options.update(UI_KAWAII='n', MONITOR_SCAN='n', CW='n')
	if args.eu:
		# P25 is not used in Europe: its flash goes to TETRA receive. Satellite tracking is left out too, to make room
		# for Group Monitor and the pagers (2026-12-22, the owner's choice). DMR and the rest stay
		version += '-universal' if args.universal else '-eu'
		preset = 'custom'
		# Smart Navigation (2026-12-25): the compass and Backtrack, in the EU image's spare flash first
		options.update(P25='y' if args.universal else 'n', TETRA='y', SATELLITE_TLE='n', SMART_NAV='y', NXDN_STATUS='y')
	run('make', '-j%d' % args.jobs, 'BOARD=' + args.tetra_board, 'CROSS=' + args.cross, 'GITVERSION=' + version,
	    'GITDIRTY=', 'RFOUNDRY_GIT_TIME=' + git_time, 'RFOUNDRY_PRESET=' + preset, *variant, *bench_options, *extended_options, *lto_options,
	    *(f'CONFIG_{name}={value}' for name, value in options.items()), *dstar_options, *p25_phase2_options, 'all', 'stack-check', cwd=tree)


if __name__ == '__main__':
	main()
