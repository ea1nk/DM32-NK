#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""Measure a transmission from a HackRF capture (hackrf_transfer -r: int8 I/Q pairs), tuned 100 kHz below the
channel so the HackRF's own carrier leak stays out of it:

    hackrf_transfer -r cap.iq -f 433375000 -s 2000000 -a 0 -l 8 -g 10 -n 12000000
    build/venv/bin/python tools/fork/hackrf_measure.py cap.iq [--offset 100000] [--spacing 6250] [--png out.png]
                                                            [--disc out.raw]

Prints, over the part of the capture where the carrier is on: the carrier's offset from the channel, the 99 %
occupied bandwidth, the power within +-spacing/2, the adjacent channels (power within 0.7 x spacing centered at
+-spacing, as EN 303 405 and EN 301 166 measure it) relative to the channel's, and the frequency deviation
(99th percentile and rms). --png draws the spectrum around the channel; --disc writes the discriminator as 48 kHz s16,
10 counts per Hz, centered on the carrier (what tools/fork/dpmr_rx.py and dsdccx read).

The HackRF's own skirt near a strong carrier sits about 48 dB down at 6.25 kHz: an adjacent channel reading near that
is the instrument's, not the radio's (check with a clean FM carrier, or another radio, on the same set-up).
"""
import argparse
import sys

import numpy as np

FS = 2_000_000


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('capture')
	ap.add_argument('--offset', type=float, default=100_000, help='channel above the tuned frequency, Hz')
	ap.add_argument('--fs', type=float, default=FS)
	ap.add_argument('--spacing', type=float, default=6250, help='channel spacing, Hz (12500 for FM narrow, DMR)')
	ap.add_argument('--png')
	ap.add_argument('--disc')
	ap.add_argument('--title', default='')
	a = ap.parse_args()

	raw = np.fromfile(a.capture, dtype=np.int8).astype(np.float32)
	iq = (raw[0::2] + 1j * raw[1::2]) / 128.0
	n = len(iq)
	if n < a.fs * 0.2:
		sys.exit('capture shorter than 0.2 s')
	# Down to the channel, then to 50 kHz by blocks of 40 (a plain average: its first null is at 50 kHz, far out)
	t = np.arange(n) / a.fs
	bb = iq * np.exp(-2j * np.pi * a.offset * t)
	dec = 40
	m = n // dec
	bb = bb[:m * dec].reshape(m, dec).mean(axis=1)
	fs = a.fs / dec

	# Where the carrier is on: 10 ms blocks over half the strongest
	blk = int(fs * 0.01)
	pw = np.array([np.mean(np.abs(bb[i:i + blk]) ** 2) for i in range(0, len(bb) - blk, blk)])
	on = pw > pw.max() / 2
	if on.sum() < 10:
		sys.exit('no carrier found (less than 100 ms over half the strongest)')
	first, last = np.argmax(on), len(on) - np.argmax(on[::-1])
	# Keep 50 ms off each end: the key-up and key-down transients are measured separately, not here
	sig = bb[(first + 5) * blk:(last - 5) * blk]
	print('carrier on %.2f s (from %.2f to %.2f s)' % (len(sig) / fs, first * 0.01, last * 0.01))

	# Spectrum: Welch, 4096 points (12.2 Hz), Hann, half overlap
	nfft = 4096
	win = np.hanning(nfft)
	segs = [sig[i:i + nfft] * win for i in range(0, len(sig) - nfft, nfft // 2)]
	psd = np.mean([np.abs(np.fft.fftshift(np.fft.fft(s))) ** 2 for s in segs], axis=0)
	f = np.fft.fftshift(np.fft.fftfreq(nfft, 1 / fs))

	# Carrier offset: from the discriminator, the middle of its extremes (the data need not balance)
	ph = np.unwrap(np.angle(sig))
	inst = np.diff(ph) * fs / (2 * np.pi)
	lo, hi = np.percentile(inst, [0.5, 99.5])
	center = (lo + hi) / 2
	dev = inst - center
	print('carrier offset %+.0f Hz' % center)
	print('deviation: 99th percentile %.0f Hz, rms %.0f Hz' % (np.percentile(np.abs(dev), 99), np.sqrt(np.mean(dev ** 2))))

	def band(lo_hz, hi_hz):
		sel = (f >= center + lo_hz) & (f < center + hi_hz)
		return psd[sel].sum()

	total = psd.sum()
	cum = np.cumsum(psd) / total
	obw = f[np.searchsorted(cum, 0.995)] - f[np.searchsorted(cum, 0.005)]
	half = a.spacing / 2
	inside = band(-half, half)
	print('99 %% occupied bandwidth %.2f kHz; %.2f %% of the power within +-%.3f kHz'
	      % (obw / 1000, 100 * inside / total, half / 1000))
	w = 0.7 * a.spacing / 2
	own = band(-w, w)
	for name, s in (('lower', -1), ('upper', 1)):
		adj = band(s * a.spacing - w, s * a.spacing + w)
		print('adjacent %s (%+.2f kHz, %.3f kHz wide): %.1f dB' % (name, s * a.spacing / 1000, 2 * w / 1000,
		                                                            10 * np.log10(adj / own)))

	if a.disc:
		# Back up to 48 kHz by linear interpolation of the 50 kHz discriminator
		tt = np.arange(0, len(dev) / fs, 1 / 48000)
		out = np.interp(tt, np.arange(len(dev)) / fs, dev) * 10
		np.clip(out, -32000, 32000).astype('<i2').tofile(a.disc)
		print('discriminator: %s (%.2f s at 48 kHz, 10 counts per Hz)' % (a.disc, len(out) / 48000))

	if a.png:
		import matplotlib
		matplotlib.use('Agg')
		import matplotlib.pyplot as plt
		ref = psd[(f >= center - w) & (f < center + w)].max()
		fig, ax = plt.subplots(figsize=(9, 4.5), dpi=110)
		ax.plot((f - center) / 1000, 10 * np.log10(psd / ref + 1e-15), lw=0.8, color='#1f5fa8')
		for s in (-1, 1):
			ax.axvspan((s * a.spacing - w) / 1000, (s * a.spacing + w) / 1000, color='#d9822b', alpha=0.15)
		ax.axvspan(-w / 1000, w / 1000, color='#3a9a5b', alpha=0.10)
		ax.set_xlim(-3 * a.spacing / 1000, 3 * a.spacing / 1000)
		ax.set_ylim(-90, 5)
		ax.set_xlabel('kHz from the carrier')
		ax.set_ylabel('dB (12 Hz bins, peak = 0)')
		ax.set_title(a.title or a.capture)
		ax.grid(alpha=0.3)
		fig.tight_layout()
		fig.savefig(a.png)
		print('spectrum: %s' % a.png)


if __name__ == '__main__':
	main()
