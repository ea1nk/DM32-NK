#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""Transmit pulse tables for the 2400 symbols/s 4FSK modes at 8 kHz (drivers/modem/hrc7000/hrc7000_tx2400.inc).

dPMR (ETSI TS 102 490 12.2.2): root raised cosine, roll-off 0.2. NXDN at 4800 bit/s (TS 1-A 3.4): that and a sinc
shaper, a 1-symbol average. Ten phases (3 symbols are 10 samples), 12 symbols long, with a Kaiser window (beta 3).
Each phase adds up to 1: a run of outer symbols sits at the outer deviation.

    python3 tools/fork/gen_tx2400.py > hrc7000_tx2400.inc
"""
import math

TAPS, PHASES, ALPHA, BETA = 12, 10, 0.2, 3.0
# Counts for the 1050 Hz outer deviation on RF-A. D-STAR's table assumes 2100 counts for 1200 Hz; on the air a DM-32UV
# (RF-A) sent 789 Hz for the 1838 counts that gave (HackRF and tools/fork/dpmr_rx.py, 2026-12-21), so the scale is the
# measured one
OUTER = 1838 * 1050 / 789
UNIT = OUTER / 3 * 65536		# Q16, for symbols -3, -1, 1, 3


def rrc(t):
	a = ALPHA
	if abs(t) < 1e-9:
		return 1 - a + 4 * a / math.pi
	if abs(abs(t) - 1 / (4 * a)) < 1e-9:
		p = math.pi / (4 * a)
		return a / math.sqrt(2) * ((1 + 2 / math.pi) * math.sin(p) + (1 - 2 / math.pi) * math.cos(p))
	return (math.sin(math.pi * t * (1 - a)) + 4 * a * t * math.cos(math.pi * t * (1 + a))) / \
		(math.pi * t * (1 - (4 * a * t) ** 2))


def pulse(t, sinc):
	if not sinc:
		return rrc(t)
	n = 200					# the average over one symbol, Simpson's rule
	return sum((1 if i in (0, n) else 4 if i % 2 else 2) * rrc(t - 0.5 + i / n) for i in range(n + 1)) / (3 * n)


def i0(x):
	s = term = 1.0
	for k in range(1, 30):
		term *= (x / 2 / k) ** 2
		s += term
	return s


def table(sinc):
	rows = []
	for p in range(PHASES):
		row = []
		for k in range(TAPS):
			t = k + p / PHASES - TAPS / 2
			row.append(pulse(t, sinc) * i0(BETA * math.sqrt(max(0, 1 - (t / (TAPS / 2 + 0.05)) ** 2))) / i0(BETA))
		rows.append([v / sum(row) for v in row])
	return rows


if __name__ == '__main__':
	print('// SPDX-License-Identifier: AGPL-3.0-only\n// Copyright (c) 2026 EA1NK')
	print('// From tools/fork/gen_tx2400.py: 2400 symbols/s pulses at 8 kHz, Q16 counts for a symbol of 1 on RF-A')
	print('#define TX2400_TAPS\t%du\n#define TX2400_PHASES\t%du' % (TAPS, PHASES))
	for name, sinc in (('dpmr', False), ('nxdn', True)):
		print('static const int32_t tx2400_%s[TX2400_PHASES][TX2400_TAPS] = {' % name)
		for row in table(sinc):
			print('\t{ ' + ', '.join(str(round(v * UNIT)) for v in row) + ' },')
		print('};')
