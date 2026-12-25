#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""Read what the bench firmware (experimental/txprof.patch) recorded after the last PTT and say who used the CPU.
Only reads: key the radio first, let go, then run it.

    python3 tools/fork/txprof.py /dev/cu.usbserial-XXXX build/diagnostico/rfoundry_dm32.elf [label]
"""
import collections
import pathlib
import struct
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'build/current/tools'))
import rfoundry_debug as d  # noqa: E402

TASKS, BUCKETS, DRAWS, SAMPLES, STEP, CYC_MS = 14, 35, 40, 1750, 2, 84000
CROSS = str(ROOT / 'toolchain/bin/csky-elf-')


def symbols(elf):
	out = subprocess.run([CROSS + 'nm', '-n', elf], check=True, capture_output=True, text=True).stdout
	syms = [(int(a, 16), n) for a, t, n in (x.split() for x in out.splitlines() if len(x.split()) == 3) if t in 'tT']
	base = next(int(x.split()[0], 16) for x in out.splitlines() if x.endswith(' txprof'))
	return syms, base


def name_of(syms, pc):
	lo, hi = 0, len(syms)
	while lo < hi:
		m = (lo + hi) // 2
		lo, hi = (m + 1, hi) if syms[m][0] <= pc else (lo, m)
	return syms[lo - 1][1].split('.')[0] if lo else hex(pc)


def main():
	syms, base = symbols(sys.argv[2])
	size = 16 + TASKS * 8 + BUCKETS * 12 + DRAWS * 8 + 4 + SAMPLES * 4
	link = d.DebugLink(sys.argv[1])
	raw = b''
	while len(raw) < size:
		raw += link.read_mem(base + len(raw), min(512, size - len(raw)))
	(pathlib.Path('/tmp') if len(sys.argv) < 5 else pathlib.Path(sys.argv[4])).joinpath('txprof-last.bin').write_bytes(raw)
	magic, runs, ticks, _ = struct.unpack_from('<4I', raw)
	if magic != 0x31505854:
		sys.exit('no record: not this firmware, or no PTT since it started')
	at = 16 + TASKS * 4
	names = [raw[at + 4 * i:at + 4 * i + 4].split(b'\0')[0].decode() for i in range(TASKS)]
	at += TASKS * 4
	b = [struct.unpack_from('<IIHH', raw, at + 12 * i) for i in range(BUCKETS)]
	at += BUCKETS * 12
	draws = [struct.unpack_from('<4H', raw, at + 8 * i) for i in range(DRAWS)]
	at += DRAWS * 8
	nd, = struct.unpack_from('<I', raw, at)
	s = struct.unpack_from('<%dI' % SAMPLES, raw, at + 4)[:min(SAMPLES, ticks // STEP)]
	who = [names[x >> 28] for x in s]
	print('== %s: run %d, %d ms' % (sys.argv[3] if len(sys.argv) > 3 else '', runs, len(s) * STEP))
	print('CPU by task:', '  '.join('%s %.0f%%' % (n, 100 * c / len(s)) for n, c in collections.Counter(who).most_common()))
	best = run = end = 0
	for i, n in enumerate(who):
		run = 0 if n == 'IDLE' else run + 1
		if run > best:
			best, end = run, i
	print('longest without idle: %d ms, from %d to %d ms after PTT' % (best * STEP, (end - best + 1) * STEP, end * STEP))
	print('each 100 ms: share of the samples | interrupts, queue fill: ms (times)')
	for k in range(0, len(s) * STEP // 100):
		c = collections.Counter(who[k * 50:k * 50 + 50])
		print('%5d  %-58s irq %4.1f (%d)  fill %5.1f (%d)' % (k * 100, ' '.join('%s:%d' % (n, 2 * v) for n, v in c.most_common(6)),
			b[k][0] / CYC_MS, b[k][2], b[k][1] / CYC_MS, b[k][3]))
	for task in [n for n, _ in collections.Counter(who).most_common(5) if n != 'IDLE']:
		f = collections.Counter(name_of(syms, x & 0x0FFFFFFF) for x, n in zip(s, who) if n == task)
		print('%s: %s' % (task, ', '.join('%s %.1f%%' % (n, 100 * c / len(s)) for n, c in f.most_common(9))))
	print('%d draws, at+draw+flush ms: %s' % (nd, ' '.join('%d+%d+%d' % x[:3] for x in draws[:min(nd, DRAWS)])))


if __name__ == '__main__':
	main()
