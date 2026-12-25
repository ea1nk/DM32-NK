#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""Read a dPMR capture (48 kHz s16 frequency deviation, as sdrplay_fm.c writes it) from the clauses of ETSI TS 102 490:
finds the frame syncs, says how clean the symbols are and prints every field as received, checks and all.

    python3 tools/fork/dpmr_rx.py capture.raw
"""
import array
import math
import sys

SPS, ALPHA, SPAN = 20, 0.2, 4
LEVEL = {0x1: 3, 0x0: 1, 0x2: -1, 0x3: -3}
DIBIT = {v: k for k, v in LEVEL.items()}
SYNCS = {'FS1': (0x57FF5F75D577, 24), 'FS2': (0x5FF77D, 12), 'FS3': (0x7DDFF5, 12)}
SYNDROME = (14, 7, 10, 5, 11, 12, 6, 3, 8, 4, 2, 1)


def rrc(t):
	if abs(t) < 1e-9:
		return 1 - ALPHA + 4 * ALPHA / math.pi
	if abs(abs(t) - 1 / (4 * ALPHA)) < 1e-9:
		a = math.pi / (4 * ALPHA)
		return ALPHA / math.sqrt(2) * ((1 + 2 / math.pi) * math.sin(a) + (1 - 2 / math.pi) * math.cos(a))
	return (math.sin(math.pi * t * (1 - ALPHA)) + 4 * ALPHA * t * math.cos(math.pi * t * (1 + ALPHA))) / \
		(math.pi * t * (1 - (4 * ALPHA * t) ** 2))


def matched(x, step=2):
	taps = [rrc((i - SPAN * SPS) / SPS) for i in range(0, 2 * SPAN * SPS + 1)]
	gain = sum(taps)
	out = [0.0] * len(x)
	for i in range(0, len(x) - len(taps), step):
		window = x[i:i + len(taps)]
		if any(window):
			out[i + SPAN * SPS] = sum(a * b for a, b in zip(window, taps)) / gain
	return out


def fit(y, at, ref):
	"""Level (gain, offset) of the symbols at `at` against the reference levels, and the rms error in levels"""
	got = [y[at + i * SPS] for i in range(len(ref))]
	n = len(ref)
	mr, mg = sum(ref) / n, sum(got) / n
	gain = sum((r - mr) * (g - mg) for r, g in zip(ref, got)) / sum((r - mr) ** 2 for r in ref)
	offset = mg - gain * mr
	if gain <= 0:
		return None
	err = math.sqrt(sum(((g - offset) / gain - r) ** 2 for r, g in zip(ref, got)) / n)
	return err, gain, offset


def find(y):
	hits = []
	for name, (word, n) in SYNCS.items():
		ref = [LEVEL[word >> (2 * (n - 1 - i)) & 3] for i in range(n)]
		limit = 0.55 if n == 24 else 0.45
		for at in range(0, len(y) - n * SPS, 2):
			if y[at] == 0:
				continue
			f = fit(y, at, ref)
			if f and f[0] < limit and f[1] > 80:
				hits.append((f[0], at, name, f[1], f[2], n))
	hits.sort()
	kept = []
	for h in hits:
		if all(abs(h[1] - k[1]) > 12 * SPS for k in kept):
			kept.append(h)
	return sorted(kept, key=lambda h: h[1])


def symbols(y, at, first, count, gain, offset):
	bits, errs = '', []
	for i in range(first, first + count):
		p = at + i * SPS
		if p >= len(y):
			return None, None
		v = (y[p] - offset) / gain
		level = min((-3, -1, 1, 3), key=lambda l: abs(l - v))
		errs.append(abs(level - v))
		bits += format(DIBIT[level], '02b')
	return bits, math.sqrt(sum(e * e for e in errs) / len(errs))


def descramble(bits):
	s, out = [1] * 9, ''
	for d in bits:
		out += str(int(d) ^ s[0])
		s = s[1:] + [s[0] ^ s[4]]
	return out


def crc(bits, width, poly):
	reg = 0
	for b in bits:
		top = (reg >> (width - 1)) ^ int(b)
		reg = (reg << 1) & ((1 << width) - 1)
		if top:
			reg ^= poly
	return reg


def decode(bits, words, width, poly):
	"""De-scramble, de-interleave, correct and check: the data bits, Hamming corrections (or -1), CRC good"""
	plain = descramble(bits)
	data, fixed = '', 0
	for w in range(words):
		word = int(''.join(plain[w + words * i] for i in range(12)), 2)
		err = 0
		for j in range(12):
			if word & (0x800 >> j):
				err ^= SYNDROME[j]
		if err:
			if err in SYNDROME and fixed >= 0:
				word ^= 0x800 >> SYNDROME.index(err)
				fixed += 1
			else:
				fixed = -1
		data += format(word >> 4, '08b')
	n = words * 8 - width
	return data[:n], fixed, crc(data[:n], width, poly) == int(data[n:], 2)


def code(bits):
	return '%06X' % int(bits, 2)


def main():
	raw = array.array('h', open(sys.argv[1], 'rb').read())
	y = matched(raw)
	hits = find(y)
	print('%d syncs' % len(hits))
	for err, at, name, gain, offset, n in hits:
		head = 't=%6.2f %s sync err %.2f dev %4.0f Hz' % (at / SPS / 2400, name, err, 3 * gain / 10)
		if name == 'FS1':
			body, noise = symbols(y, at, 24, 60 + 12 + 60, gain, offset)
			if body is None:
				continue
			print('%s  symbols err %.2f  channel code %s' % (head, noise, code(body[120:144])))
			for tag, part in (('HI0', body[:120]), ('HI1', body[144:])):
				d, fixed, ok = decode(part, 10, 8, 0x07)
				print('   %s type %s called %06X own %06X mode %s ver %s format %s res %s info %s | fixed %d crc %s' % (
					tag, d[:4], int(d[4:28], 2), int(d[28:52], 2), d[52:55], d[55:57], d[57:59], d[59:61], d[61:72],
					fixed, 'ok' if ok else 'BAD'))
		elif name == 'FS2':
			# the frame with the sync and the one after it, which starts with the channel code
			for k, start in enumerate((0, 192)):
				body, noise = symbols(y, at, start + 12, 36, gain, offset)
				head2, _ = symbols(y, at, start, 12, gain, offset)
				if body is None:
					continue
				d, fixed, ok = decode(body, 6, 7, 0x09)
				what = 'code ' + code(head2) if k else ''
				print('%s  frame %s half %03X mode %s ver %s format %s res %s sld %s | symbols err %.2f fixed %d crc %s %s' % (
					head if not k else ' ' * len(head), d[:2], int(d[2:14], 2), d[14:17], d[17:19], d[19:21], d[21:23],
					'%05X' % int(d[23:41], 2), noise, fixed, 'ok' if ok else 'BAD', what))
		else:
			body, noise = symbols(y, at, 12, 36, gain, offset)
			if body:
				print('%s  end blocks %09X %09X' % (head, int(descramble(body[:36]), 2), int(descramble(body[36:]), 2)))


if __name__ == '__main__':
	main()
