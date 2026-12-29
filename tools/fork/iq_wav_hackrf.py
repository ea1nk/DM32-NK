#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""A recorded I/Q WAV (SDR# style: two channels, I and Q, 16 or 24 bits, as the Signal Identification Wiki publishes
its "_IF.wav" captures) as a HackRF transmit file at 2 MS/s, to play a real signal at a radio: the recording is centred
on its own power centroid, resampled, and put 100 kHz above the tuned frequency so the HackRF's carrier leak stays out
of the channel. --scale remodulates the signal with its frequency deviation multiplied, constant envelope, to try a
receiver's tolerance.

    python3 tools/fork/iq_wav_hackrf.py P25-C4FM-VC_IF.wav p25-real.iq [--scale 1.33] [--lead 0.5]
    hackrf_transfer -t p25-real.iq -f 434275000 -s 2000000 -a 0 -x 0    # the signal lands on 434.375 MHz

Checked on 2026-12-29 with sigidwiki's P25 C4FM voice channel recording (24 kHz, 24 bits): the DM-32UV decoded it at
its native deviation, NAC 0x293, 261 voice frames a pass.
"""
import argparse
import sys
import wave

import numpy as np
import scipy.signal as sg

FS = 2_000_000
OFFSET = 100_000


def read_iq_wav(path):
	w = wave.open(path)
	n, fs, ch, width = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
	if ch != 2:
		raise SystemExit('%s: %d channels; an I/Q WAV has two' % (path, ch))
	raw = w.readframes(n)
	if width == 2:
		v = np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768
	elif width == 3:
		a = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
		v = a[:, 0] | a[:, 1] << 8 | a[:, 2] << 16
		v = np.where(v >= 1 << 23, v - (1 << 24), v).astype(np.float64) / (1 << 23)
	else:
		raise SystemExit('%s: %d-bit samples; 16 or 24 expected' % (path, 8 * width))
	return v[0::2] + 1j * v[1::2], fs


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('wav')
	ap.add_argument('out')
	ap.add_argument('--scale', type=float, default=1.0, help='multiply the frequency deviation (remodulated, constant envelope)')
	ap.add_argument('--lead', type=float, default=0.5, help='seconds of nothing before and after')
	a = ap.parse_args()
	iq, fs = read_iq_wav(a.wav)
	n = min(len(iq), fs * 4)
	spec = np.abs(np.fft.fftshift(np.fft.fft(iq[:n] * np.hanning(n)))) ** 2
	f = np.fft.fftshift(np.fft.fftfreq(n, 1 / fs))
	m = spec > spec.max() * 0.01
	fc = (f[m] * spec[m]).sum() / spec[m].sum()
	iq = iq * np.exp(-2j * np.pi * fc / fs * np.arange(len(iq)))
	d = np.angle(iq[1:] * np.conj(iq[:-1]))
	on = np.abs(iq[1:]) > np.median(np.abs(iq)) * 0.5	# where the carrier is: no noise in the figure
	print('%s: %d Hz, %.1f s, centred %.0f Hz off; deviation p5/p95 %.0f/%.0f Hz' % (
		a.wav, fs, len(iq) / fs, fc, *(np.percentile(d[on], (5, 95)) * fs / (2 * np.pi))))
	if a.scale != 1.0:
		iq = np.exp(1j * np.cumsum(d * a.scale))
	g = np.gcd(FS, fs)
	x = sg.resample_poly(iq, FS // g, fs // g)
	x = x / np.abs(x).max()
	lead = np.zeros(int(a.lead * FS), complex)
	x = np.concatenate([lead, x, lead])
	x = x * np.exp(2j * np.pi * OFFSET / FS * np.arange(len(x))) * 0.7
	o = np.empty(2 * len(x), dtype=np.int8)
	o[0::2] = np.round(x.real * 127)
	o[1::2] = np.round(x.imag * 127)
	o.tofile(a.out)
	print('%s: %.2f s at %d S/s, the signal %d Hz above the tuned frequency' % (a.out, len(x) / FS, FS, OFFSET))
	return 0


if __name__ == '__main__':
	sys.exit(main())
