#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""Make a HackRF transmit file from a symbol capture of the radio's own simulated TX (one symbol per byte, the dibit map
of air-interface.md: 01 +3, 00 +1, 10 -1, 11 -3), to check a radio's reception over the air. It only writes the file;
hackrf_transfer sends it, on a frequency and at a power you are allowed to use.

The captures come from the host tests: radioCoreTestAirInterop and radioCoreTestDstar write ysf vw.bin, dn.bin,
vd1.bin, nxdn48.bin, p25.bin and dstar.bin into the directory given.

    python3 tools/fork/air_hackrf.py ysf vw.bin vw.iq [--times 4]
    python3 tools/fork/air_hackrf.py dstar dstar.bin dstar.iq
    hackrf_transfer -t vw.iq -f 433375000 -s 2000000 -a 0 -x 10      # the call is 100 kHz up: 433.475 MHz

Shapes: 4800-symbol 4FSK modes through a root raised cosine 0.2; D-STAR as GMSK, BT 0.5. Each call is sent --times
times with a gap of no carrier between.
"""
import argparse
import math

import numpy as np

FS = 2_000_000
OFFSET = 100_000		# from the tuned frequency, clear of the HackRF's carrier leak
MODES = {			# symbol rate, outer deviation in Hz, shape
	'ysf': (4800, 2700, 'rrc'),
	'ysf-narrow': (4800, 1800, 'rrc'),
	'p25': (4800, 1800, 'rrc'),
	'nxdn96': (4800, 2400, 'rrc'),
	'nxdn48': (2400, 1050, 'rrc'),
	'dmr': (4800, 1944, 'rrc'),
	'dstar': (4800, 1200, 'gmsk'),
}
LEVEL = {1: 3.0, 0: 1.0, 2: -1.0, 3: -3.0, 4: 0.0}	# 4: DMR's other timeslot, sent as a bare carrier


def rrc(t, a=0.2):
	if abs(t) < 1e-9:
		return 1 - a + 4 * a / math.pi
	if abs(abs(t) - 1 / (4 * a)) < 1e-9:
		p = math.pi / (4 * a)
		return a / math.sqrt(2) * ((1 + 2 / math.pi) * math.sin(p) + (1 - 2 / math.pi) * math.cos(p))
	return (math.sin(math.pi * t * (1 - a)) + 4 * a * t * math.cos(math.pi * t * (1 + a))) / \
		(math.pi * t * (1 - (4 * a * t) ** 2))


def frequency(symbols, rate, dev, shape):
	"""Frequency in Hz at 48 kHz per symbol rate step: 20 (4800) or 40 (2400) samples a symbol"""
	sps = 96000 // rate
	fs = rate * sps
	if shape == 'gmsk':
		bits = np.repeat([1.0 if s == 1 else -1.0 for s in symbols], sps)
		bt, span = 0.5, 4
		t = np.arange(-span * sps, span * sps + 1) / sps
		sigma = math.sqrt(math.log(2)) / (2 * math.pi * bt)
		g = np.exp(-t ** 2 / (2 * sigma ** 2))
		g /= g.sum()
		return np.convolve(bits, g, mode='full') * dev, fs
	imp = np.zeros(len(symbols) * sps)
	imp[::sps] = [LEVEL[s] for s in symbols]
	span = 8
	h = np.array([rrc((i - span * sps) / sps) for i in range(2 * span * sps + 1)])
	h /= h.sum() / sps		# a run of one level sits at that level
	return np.convolve(imp, h, mode='full') * dev / 3.0, fs


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('mode', choices=sorted(MODES))
	ap.add_argument('capture')
	ap.add_argument('out')
	ap.add_argument('--times', type=int, default=4)
	ap.add_argument('--gap', type=float, default=0.8, help='seconds of no carrier between calls')
	a = ap.parse_args()

	rate, dev, shape = MODES[a.mode]
	symbols = list(open(a.capture, 'rb').read())
	if not set(symbols) <= {0, 1, 2, 3, 4}:
		raise SystemExit('a capture holds one symbol, 0 to 3 (4: an idle timeslot), a byte')
	f, fs = frequency(symbols, rate, dev, shape)
	n = int(len(f) * FS / fs)
	t = np.arange(n) / FS
	fi = np.interp(t, np.arange(len(f)) / fs, f) + OFFSET
	phase = 2 * np.pi * np.cumsum(fi) / FS
	call = np.empty(2 * n, dtype=np.int8)
	call[0::2] = np.round(np.cos(phase) * 110).astype(np.int8)
	call[1::2] = np.round(np.sin(phase) * 110).astype(np.int8)
	gap = np.zeros(2 * int(a.gap * FS), dtype=np.int8)
	with open(a.out, 'wb') as out:
		for _ in range(a.times):
			out.write(gap.tobytes())
			out.write(call.tobytes())
		out.write(gap.tobytes())
	print('%s: %d symbols, %.2f s a call, %d calls, %.1f MB' %
	      (a.out, len(symbols), n / FS, a.times, (2 * n + len(gap)) * a.times / 1e6))


if __name__ == '__main__':
	main()
