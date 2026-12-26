#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""VDL2 discriminator capture campaign: N bursts of kind A and N of kind B (bursts.py), one burst per capture.

Needs the diagnostic build (tools/build_current.py --vdl2-capture) on the radio, its ELF, and the HackRF by antenna.
The radio only receives. Each shot: the VDL2 screen is reopened (that arms the 1 s ring), the burst is sent at a fixed
attenuation, the ring is read once it stops. A campaign directory is new each run; nothing in it is ever overwritten:

  <campaign>/tx/<burst>.{iq,ideal.s16,json}      what was sent (bursts.py)
  <campaign>/rx/<shot>.s16                       the ring, int16 LE at 32 kHz, in time order
  <campaign>/rx/<shot>.json                      shot metadata: burst, time, HackRF settings, chip registers, hashes
  <campaign>/campaign.json                       the run's settings and the list of shots

  build/venv/bin/python tools/fork/vdl2_forense/campaign.py --port /dev/cu.usbserial-2130 [--n 8] [--atten 10]
"""
import argparse
import datetime
import hashlib
import json
import os
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'build/current/tools'))
import bursts  # noqa: E402
from rfoundry_debug import DebugLink, PRESS  # noqa: E402

PY = os.path.join(ROOT, 'build/venv/bin/python')
DBG = os.path.join(ROOT, 'build/current/tools/rfoundry_debug.py')
NM = os.path.join(ROOT, 'toolchain/bin/csky-elf-nm')
REGS = (0x43, 0x44, 0x48, 0x73)		# the RF chip's receive filter, demodulator gain, audio gain and AFC as read back


def sha(path):
	return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def cli(port, *args):
	return subprocess.run([PY, DBG, '--port', port, '--timeout', '3', *args], capture_output=True, text=True).stdout


def view(port):
	out = {}
	for line in cli(port, 'view').splitlines():
		k, _, v = line.partition('=')
		out[k] = v
	return out


def symbol(elf, name):
	for line in subprocess.run([NM, elf], capture_output=True, text=True, check=True).stdout.splitlines():
		p = line.split()
		if len(p) == 3 and p[2] == name:
			return int(p[0], 16)
	sys.exit(f'{name} not in {elf}: not a --vdl2-capture build')


def cap_state(link, addr):
	return struct.unpack('<5I', link.dump(addr, 20))	# buf, len, pos, left, bursts


def to_vdl2(port, freq_mhz):
	cli(port, 'radio', 'vfo')
	time.sleep(0.5)
	cli(port, 'radio', 'freq', freq_mhz)
	time.sleep(0.4)
	if view(port).get('ui.screen') != 'vdl2':
		for _ in range(4):
			cli(port, 'key', 'back')
			time.sleep(0.4)
		for k in ('quick', 'context', 'down', 'down', 'down', 'ok'):
			cli(port, 'key', k)
			time.sleep(0.5)
		time.sleep(1.0)
	if view(port).get('ui.screen') != 'vdl2':
		sys.exit('could not open Signal tools > VDL2')


def shot(a, addr, campaign, meta, n):
	sid = f'{meta["id"]}-{n:02d}'
	out_s16 = os.path.join(campaign, 'rx', sid + '.s16')
	out_json = os.path.join(campaign, 'rx', sid + '.json')
	for p in (out_s16, out_json):
		if os.path.exists(p):
			sys.exit(f'{p} exists: never overwritten')
	with DebugLink(a.port, 3.0) as link:
		link.key('back', PRESS)
		time.sleep(0.6)
		link.key('ok', PRESS)
		time.sleep(1.2)
		buf, length, pos, left, nb = cap_state(link, addr)
		if left != 0xFFFFFFFF:
			return sid, 'not armed'
		regs = {f'0x{r:02X}': f'0x{link.chip_reg(0, r):04X}' for r in REGS}
	v = view(a.port)
	tx = ['hackrf_transfer', '-t', os.path.join(campaign, 'tx', meta['id'] + '.iq'),
	      '-f', str(int(a.freq_hz - bursts.OFFSET_HZ)), '-s', str(int(bursts.FS_IQ)), '-a', '0', '-x', str(a.atten)]
	t_tx = datetime.datetime.now(datetime.timezone.utc).isoformat()
	r = subprocess.run(tx, capture_output=True, text=True)
	with DebugLink(a.port, 3.0) as link:
		for _ in range(30):
			buf, length, pos, left, nb = cap_state(link, addr)
			if left == 0:
				break
			time.sleep(0.1)
		if left != 0:
			return sid, f'not stopped (bursts {nb})'
		raw = link.dump(buf, length * 2)
	k = len(raw) // 2
	pcm = struct.unpack(f'<{k}h', raw)
	pcm = pcm[pos:] + pcm[:pos]
	with open(out_s16, 'wb') as f:
		f.write(struct.pack(f'<{k}h', *pcm))
	info = {
		'shot': sid, 'burst': meta['id'], 'kind': meta['kind'], 'campaign': os.path.basename(campaign),
		'time_tx_utc': t_tx, 'hackrf': tx, 'hackrf_rc': r.returncode, 'atten_x': a.atten, 'freq_hz': a.freq_hz,
		'fs': bursts.FS_DISC, 'samples': k, 'bursts_detected': nb, 'chip_regs_before_tx': regs,
		'radio': {x: v.get(x) for x in ('git', 'mode', 'rx_hz', 'rssi_dbm', 'ui.screen')},
		'sha256': {'capture': sha(out_s16), 'tx_iq': meta['sha256']['iq'], 'tx_json': sha(os.path.join(campaign, 'tx', meta['id'] + '.json'))},
		'simulated': False,
	}
	with open(out_json, 'w') as f:
		json.dump(info, f, indent=1)
	return sid, 'ok' if nb == 1 else f'ok, but {nb} detections (analyze.py rejects it)'


def main():
	ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
	ap.add_argument('--port', required=True)
	ap.add_argument('--elf', default=os.path.join(ROOT, 'build/release-local/diag/diag.elf'))
	ap.add_argument('--n', type=int, default=8)
	ap.add_argument('--atten', type=int, default=10, help='hackrf_transfer -x, fixed for the campaign (<= 20 by antenna)')
	ap.add_argument('--freq', default='434.375')
	ap.add_argument('--out', default=os.path.join(ROOT, 'build/release-local/capturas/vdl2-forense'))
	a = ap.parse_args()
	if a.atten > 20:
		sys.exit('--atten above 20 is not used over the air')
	a.freq_hz = float(a.freq) * 1e6
	addr = symbol(a.elf, 'vdl2_cap')
	cid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
	campaign = os.path.join(a.out, cid)
	if os.path.exists(campaign):
		sys.exit(f'{campaign} exists')
	os.makedirs(os.path.join(campaign, 'tx'))
	os.makedirs(os.path.join(campaign, 'rx'))
	metas = [bursts.build(os.path.join(campaign, 'tx'), kind, seed) for kind in ('A', 'B') for seed in range(1, a.n + 1)]
	ver = cli(a.port, 'version')
	to_vdl2(a.port, a.freq)
	log = {'campaign': cid, 'port': a.port, 'elf': a.elf, 'elf_sha256': sha(a.elf), 'atten_x': a.atten,
	       'freq_hz': a.freq_hz, 'n': a.n, 'radio_version': ver, 'shots': []}
	order = [m for pair in zip(metas[:a.n], metas[a.n:]) for m in pair]	# A and B interleaved: drift hits both alike
	for i, m in enumerate(order):
		sid, st = shot(a, addr, campaign, m, 1)
		log['shots'].append({'shot': sid, 'status': st})
		print(f'{i + 1:2d}/{len(order)} {sid}: {st}', flush=True)
	with open(os.path.join(campaign, 'campaign.json'), 'w') as f:
		json.dump(log, f, indent=1)
	print(campaign)


if __name__ == '__main__':
	main()
