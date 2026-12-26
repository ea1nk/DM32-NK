#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""Controlled VDL2 bursts for the discriminator forensics: a burst the radio detects (the 16 sync steps and a header
whose length and code check, as experimental/vdl2/vdl2_rx.h reads them), then a step sequence we choose.

  A: no 180 degree step, only 0, +-45, +-90, +-135 (steps 0, +-1, +-2, +-3)
  B: half uniform over all eight steps, half 180 degree steps (+-4) each between short steps (0, +-1)

For each burst it writes, never over an existing file:
  <id>.iq        HackRF int8 I/Q at 2 MS/s, the channel 100 kHz above the tuning (send with -f F-100000)
  <id>.ideal.f32 the ideal FM discriminator at 32 kHz, float32 (the decoder's scale: 3000*64/21 per 45 degrees, +310;
                 int16 can't hold it: a 180 degree peak passes 32767)
  <id>.json      the step vector, seed, sample instants and the files' SHA-256

  python3 bursts.py OUTDIR KIND SEED [ID]     KIND: A or B
"""
import hashlib
import json
import math
import os
import sys

import numpy as np

SYM_RATE = 10500.0
FS_DISC = 32000.0			# 10500 * 64 / 21: the decoder's sample rate
FS_IQ = 2e6
OFFSET_HZ = 100e3
AMP = 90.0				# int8 I/Q amplitude
ALPHA = 0.6				# raised cosine on I/Q (ETSI EN 301 841-2)
UNIT = 3000 * 64 / 21			# discriminator counts per 45 degrees (test_vdl2_rx.c)
DC = 310
START = [0, 3, 2, -4, 0, 1, -2, 4, 1, -1, 2, -3, -2, -3, -1, 3]	# the sync: 16 steps
DECODE = [0, 1, 3, 2, -1, -2, 4, -3]	# three bits (b0 b1 b2) to a step, as the decoder's Gray table
MASKS = [0xfff00, 0xff0fc, 0xf0ce3, 0xccadb, 0xaa796]
PN0 = [1, 1, 0, 1, 0, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1]
N_CTRL = 300				# controlled steps after the header
TAIL = 12				# zero steps after them


def header_steps(nbits):
	"""The header (length nbits, its 5 parity bits) and 2 zero data bits, scrambled: 9 steps (test_vdl2_rx.c burst())"""
	head = nbits << 3
	bits = [(head >> i) & 1 for i in range(20)]
	bits += [bin(head & m).count('1') & 1 for m in MASKS]
	bits += [0, 0]
	reg = PN0[:]
	out = []
	for b in bits:
		pn = reg[0] ^ reg[14]
		reg = [pn] + reg[:14]
		out.append(b ^ pn)
	return [DECODE[4 * out[j] + 2 * out[j + 1] + out[j + 2]] for j in range(0, 27, 3)]


def controlled(kind, rng):
	if kind == 'A':
		return [int(x) for x in rng.integers(-3, 4, N_CTRL)]
	half = N_CTRL // 2
	steps = [int(x) for x in rng.integers(-3, 5, half)]	# -3..4: all eight (4 is 180 degrees)
	while len(steps) < N_CTRL:
		steps += [int(rng.integers(-1, 2)), int(rng.choice([-4, 4])), int(rng.integers(-1, 2)), int(rng.integers(-1, 2))]
	return steps[:N_CTRL]


def envelope(steps, t):
	"""I/Q at times t (symbols) from the steps' constellation points through the raised cosine"""
	rot = np.cumsum(steps)
	pts = np.exp(1j * rot * np.pi / 4)
	out = np.zeros(len(t), complex)
	for j in range(len(steps)):
		d = t - j
		near = np.abs(d) <= 8
		dd = d[near]
		with np.errstate(divide='ignore', invalid='ignore'):
			w = np.where(dd == 0, 1.0, np.sin(np.pi * dd) / (np.pi * dd))
			den = 1 - (2 * ALPHA * dd) ** 2
			rc = np.where(np.abs(den) < 1e-9, np.pi / 4, np.cos(ALPHA * np.pi * dd) / np.where(np.abs(den) < 1e-9, 1, den))
		out[near] += w * rc * pts[j]
	return out


def ideal_disc(steps):
	"""The ideal discriminator at 32 kHz without its DC, in the decoder's counts, as floats"""
	n = len(steps)
	t = np.arange(0, (n - 1) * 64, 21) / 64.0
	z = envelope(steps, t)
	return UNIT * np.angle(z[1:] * np.conj(z[:-1])) / (np.pi / 4)


def build(outdir, kind, seed, bid=None):
	kind = kind.upper()
	if kind not in ('A', 'B'):
		sys.exit('KIND is A or B')
	bid = bid or f'{kind}{seed:03d}'
	paths = {x: os.path.join(outdir, bid + x) for x in ('.iq', '.ideal.f32', '.json')}
	for p in paths.values():
		if os.path.exists(p):
			sys.exit(f'{p} exists: never overwritten')
	rng = np.random.default_rng(seed)
	ctrl = controlled(kind, rng)
	steps = START + header_steps(3 * N_CTRL) + ctrl + [0] * TAIL
	n = len(steps)
	first_ctrl = len(START) + 9
	# The discriminator the decoder would see, noise-free, at 32 kHz (21/64 of a symbol a sample)
	ideal = (ideal_disc(steps) + DC).astype('<f4')
	# The same envelope at 2 MS/s, 100 kHz up, after 0.2 s of silence and before 0.6 s more
	ti = np.arange(0, (n - 1) / SYM_RATE, 1 / FS_IQ) * SYM_RATE
	zi = envelope(steps, ti) * np.exp(2j * np.pi * OFFSET_HZ * np.arange(len(ti)) / FS_IQ)
	zi = np.concatenate([np.zeros(int(0.2 * FS_IQ)), zi, np.zeros(int(0.6 * FS_IQ))])
	iq = np.empty(2 * len(zi), np.int8)
	iq[0::2] = np.clip(np.round(zi.real * AMP), -127, 127)
	iq[1::2] = np.clip(np.round(zi.imag * AMP), -127, 127)
	os.makedirs(outdir, exist_ok=True)
	iq.tofile(paths['.iq'])
	ideal.tofile(paths['.ideal.f32'])
	sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
	meta = {
		'id': bid, 'kind': kind, 'seed': seed, 'steps': steps, 'first_controlled': first_ctrl,
		'n_controlled': N_CTRL, 'sym_rate': SYM_RATE, 'fs_disc': FS_DISC, 'fs_iq': FS_IQ, 'offset_hz': OFFSET_HZ,
		'alpha': ALPHA, 'iq_amp': AMP, 'disc_unit_per_45deg': UNIT, 'disc_dc': DC,
		'ideal_t0_symbols': 10.5 / 64.0, 'ideal_step_symbols': 21 / 64.0,	# disc sample k centered at (k + 0.5) * 21 / 64
		'sha256': {'iq': sha(paths['.iq']), 'ideal': sha(paths['.ideal.f32'])},
	}
	with open(paths['.json'], 'w') as f:
		json.dump(meta, f, indent=1)
	return meta


if __name__ == '__main__':
	if len(sys.argv) < 4:
		sys.exit(__doc__)
	m = build(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else None)
	c = m['steps'][m['first_controlled']:m['first_controlled'] + m['n_controlled']]
	print(m['id'], 'steps', len(m['steps']), '| 180 degree steps in the controlled part:', sum(abs(s) == 4 for s in c))
