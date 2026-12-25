# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""tran.py CAP --spacing HZ [--png OUT] [--title T]: adjacent channel transient power (EN 300 113 7.9.3.3, roughly):
the capture filtered to each adjacent channel (EN 300 113 receiver width), power envelope over 0.1 ms, relative to the
carrier's power through the same filter tuned to the channel. Reports the steady level (median while the carrier is on)
and the peak (at the keyups and keydowns, and TDMA slot edges)."""
import argparse
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('cap'); ap.add_argument('--spacing', type=float, default=12500); ap.add_argument('--png')
ap.add_argument('--title', default=''); ap.add_argument('--offset', type=float, default=100000)
ap.add_argument('--zoom', type=float, default=0, help='plot only this many ms around the first keyup')
a = ap.parse_args()
FS = 2e6; DEC = 10; fs = FS / DEC
bw = {6250: 4250, 12500: 8500, 25000: 16000}.get(int(a.spacing), 0.68 * a.spacing)
raw = np.fromfile(a.cap, np.int8).astype(np.float32)
iq = (raw[0::2] + 1j * raw[1::2]) / 128
n = len(iq) // DEC * DEC
bb = (iq[:n] * np.exp(-2j * np.pi * a.offset * np.arange(n) / FS)).reshape(-1, DEC).mean(axis=1)
# lowpass, +-bw/2, windowed sinc
L = 801
t = np.arange(L) - L // 2
h = np.sinc(t * bw / fs) * np.hamming(L) * bw / fs
sm = int(fs * 1e-4)


def chan(f0):
	x = np.convolve(bb * np.exp(-2j * np.pi * f0 * np.arange(len(bb)) / fs), h, mode='same')
	return np.convolve(np.abs(x) ** 2, np.ones(sm) / sm, mode='same')


c0 = chan(0)
top = np.percentile(c0, 99)
on = c0 > top * 1e-3
lo, hi = chan(-a.spacing), chan(a.spacing)
db = lambda x: 10 * np.log10(x / top + 1e-15)
res = {}
for name, x in (('lower', lo), ('upper', hi)):
	steady = np.median(x[on])
	res[name] = (db(steady), db(x.max()), np.argmax(x) / fs)
	print('%s: steady %.1f dBc, peak %.1f dBc at %.3f s' % (name, db(steady), db(x.max()), np.argmax(x) / fs))
off = ~np.convolve(on, np.ones(int(fs * 0.005)), mode='same').astype(bool)
print('instrument floor with the carrier off: %.1f dBc' % db(np.median(hi[off])) if off.any() else '')
if a.png:
	import matplotlib
	matplotlib.use('Agg')
	import matplotlib.pyplot as plt
	tt = np.arange(len(c0)) / fs
	sel = slice(None)
	if a.zoom:
		k = np.argmax(on)
		sel = slice(max(0, k - int(fs * a.zoom / 4000)), k + int(fs * a.zoom * 3 / 4000))
	fig, ax = plt.subplots(figsize=(10, 4.2), dpi=110)
	ax.plot(tt[sel] * 1000, db(c0[sel]), color='#3a9a5b', lw=0.8, label='canal propio')
	ax.plot(tt[sel] * 1000, db(lo[sel]), color='#d9822b', lw=0.7, label='adyacente inferior')
	ax.plot(tt[sel] * 1000, db(hi[sel]), color='#8a3ab9', lw=0.7, label='adyacente superior')
	lim = -50 if a.spacing <= 12500 else -60
	ax.axhline(lim, color='red', ls='--', lw=0.8, label='límite EN 300 113 7.9.4.2 (%d dBc)' % lim)
	ax.set_ylim(-80, 5); ax.set_xlabel('ms'); ax.set_ylabel('dBc (ventana de 0,1 ms)')
	ax.set_title(a.title); ax.grid(alpha=0.3); ax.legend(fontsize=8, loc='lower center', ncol=4)
	fig.tight_layout(); fig.savefig(a.png)
