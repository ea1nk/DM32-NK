#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""A simulated campaign, to check analyze.py before the radio: the same bursts (bursts.py), each through noise, a
channel filter, an FM discriminator at 32 kHz (clicks come from it, not from a model of them), an audio roll-off like
the measured one (-4 dB at 9 kHz, -8 at 12) and the radio's scale and offset, in a 1 s ring like the diagnostic
build's. Marked simulated in every file.

  build/venv/bin/python tools/fork/vdl2_forense/simulate.py OUT_BASE [--n 4] [--snr 25] [--channel-khz 7]
"""
import argparse
import datetime
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bursts  # noqa: E402


def lowpass(fc, fs, taps):
	n = np.arange(taps) - (taps - 1) / 2
	h = 2 * fc / fs * np.sinc(2 * fc / fs * n) * np.kaiser(taps, 7)
	return h / h.sum()


def biquad_lp(x, fc, fs, q=0.6):
	w = 2 * np.pi * fc / fs; al = np.sin(w) / (2 * q); c = np.cos(w)
	b = np.array([(1 - c) / 2, 1 - c, (1 - c) / 2]) / (1 + al); a = np.array([1, -2 * c / (1 + al), (1 - al) / (1 + al)])
	y = np.zeros_like(x); x1 = x2 = y1 = y2 = 0.0
	for i, v in enumerate(x):
		o = b[0] * v + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
		x2, x1, y2, y1 = x1, v, y1, o
		y[i] = o
	return y


def capture(iq_path, rng, snr_db, ch_khz):
	raw = np.fromfile(iq_path, np.int8).astype(float)
	z = (raw[0::2] + 1j * raw[1::2]) * np.exp(-2j * np.pi * bursts.OFFSET_HZ * np.arange(len(raw) // 2) / bursts.FS_IQ)
	z = np.convolve(z, np.ones(25) / 25, 'same')[::25]				# 80 kHz
	fs = bursts.FS_IQ / 25
	sig = np.mean(np.abs(z[np.abs(z) > 0.5 * np.abs(z).max()]) ** 2)
	n0 = sig / 10 ** (snr_db / 10) * (fs / (2 * ch_khz * 1e3))			# noise density for snr in the channel
	z = z + np.sqrt(n0 / 2) * (rng.standard_normal(len(z)) + 1j * rng.standard_normal(len(z))) + 0.5
	z = np.convolve(z, lowpass(ch_khz * 1e3, fs, 161), 'same')
	t32 = np.arange(0, len(z) / fs, 1 / bursts.FS_DISC)
	zz = np.interp(t32 * fs, np.arange(len(z)), z.real) + 1j * np.interp(t32 * fs, np.arange(len(z)), z.imag)
	d = np.angle(zz[1:] * np.conj(zz[:-1]))
	d = biquad_lp(d, 9500, bursts.FS_DISC)
	x = -8581 * d - 1590								# the radio's scale and offset (inverted)
	ring = np.full(32768, -1590.0)
	start = 12000 - int(0.2 * bursts.FS_DISC)
	m = min(len(x), 32768 - start)
	ring[start:start + m] = x[:m]
	return np.clip(np.round(ring), -32768, 32767).astype('<i2')


def main():
	ap = argparse.ArgumentParser()
	ap.add_argument('out'); ap.add_argument('--n', type=int, default=4); ap.add_argument('--snr', type=float, default=25)
	ap.add_argument('--channel-khz', type=float, default=7.0)
	a = ap.parse_args()
	cid = 'sim-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
	camp = os.path.join(a.out, cid)
	os.makedirs(os.path.join(camp, 'tx')); os.makedirs(os.path.join(camp, 'rx'))
	rng = np.random.default_rng(1)
	for kind in ('A', 'B'):
		for seed in range(1, a.n + 1):
			m = bursts.build(os.path.join(camp, 'tx'), kind, seed)
			sid = f'{m["id"]}-01'
			cap = capture(os.path.join(camp, 'tx', m['id'] + '.iq'), rng, a.snr, a.channel_khz)
			p = os.path.join(camp, 'rx', sid + '.s16'); cap.tofile(p)
			json.dump({'shot': sid, 'burst': m['id'], 'kind': kind, 'campaign': cid, 'simulated': True,
				   'snr_db': a.snr, 'channel_khz': a.channel_khz, 'fs': bursts.FS_DISC,
				   'sha256': {'capture': hashlib.sha256(open(p, 'rb').read()).hexdigest(), 'tx_iq': m['sha256']['iq']}},
				  open(os.path.join(camp, 'rx', sid + '.json'), 'w'), indent=1)
			print(sid, flush=True)
	print(camp)


if __name__ == '__main__':
	main()
