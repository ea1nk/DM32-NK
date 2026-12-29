#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""A TETRA direct-mode group call for a HackRF, to check the EU image's TETRA receiver and its voice over the air: the
call tests/host/tetraDmoTest.c builds (ALICE 7654321 to group 1234567, frames of made-up speech, TX ceased), its bits
and its ramps dumped by a copy of that test, then pi/4-DQPSK (EN 300 392-2 5.3, 5.6: 18 ksymbol/s, root raised cosine
0.35) at 2 MS/s, 100 kHz above the tuned frequency so the HackRF's carrier leak stays out of the channel.

    python3 tools/fork/tetra_dmo_hackrf.py --tree build/eu dmo.iq [--frames 60]
    hackrf_transfer -t dmo.iq -f 434275000 -s 2000000 -a 0 -x 0      # the call is on 434.375 MHz, lowest gain

The radio: VFO > Quick settings > 4 Mode > TETRA DMO on 434.375 MHz; the call shows with its group and caller, and the
debug link's core view counts what the vocoder played (tetra.voice_frames, tetra.audio_blocks). The speech is random
bits: what comes out of the speaker is noise, which is enough to see the ACELP decoder run. --tree is a prepared build
tree with TETRA (tools/build_current.py --eu); the test is compiled there with the host compiler.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import scipy.signal as sg

STEP = np.array([np.pi / 4, 3 * np.pi / 4, -np.pi / 4, -3 * np.pi / 4])	# tetraSignal.h's dibit map
SPS, SPAN, ALPHA = 16, 8, 0.35		# 288 kHz, as the test's modulator, then 125/18 to 2 MHz

DUMP_MAIN = r'''
int main(int argc, char **argv)
{
	unsigned frames = argc > 1 ? (unsigned)atoi(argv[1]) : 60;
	clear();
	at = 4;	// a frame of nothing first
	call(alice, frames, TX_CEASED);
	FILE *fb = fopen(argv[2], "w"), *fa = fopen(argv[3], "w");
	for (unsigned i = 0; i < at * 510; i++)
		fputc('0' + bits[i], fb);
	for (unsigned i = 0; i < at * 255; i++)
		fputc(amp[i] > 0 ? '1' : '0', fa);
	fclose(fb);
	fclose(fa);
	printf("dmo: %u timeslots, %u speech timeslots\n", at, n_spoken);
	return 0;
}
'''


def rrc(t):
	if abs(t) < 1e-9:
		return 1 - ALPHA + 4 * ALPHA / np.pi
	if abs(abs(4 * ALPHA * t) - 1) < 1e-9:
		return ALPHA / np.sqrt(2) * ((1 + 2 / np.pi) * np.sin(np.pi / 4 / ALPHA) + (1 - 2 / np.pi) * np.cos(np.pi / 4 / ALPHA))
	return (np.sin(np.pi * t * (1 - ALPHA)) + 4 * ALPHA * t * np.cos(np.pi * t * (1 + ALPHA))) / (np.pi * t * (1 - 16 * ALPHA * ALPHA * t * t))


def dump_call(tree, frames, out_dir):
	"""tetraDmoTest.c with the dump main in place of its own: (bits file, amplitude file)"""
	host = os.path.join(tree, 'tests/host')
	src = open(os.path.join(host, 'tetraDmoTest.c'), encoding='utf-8').read()
	main_at = src.index('int main(void)')
	dump = os.path.join(host, 'tetraDmoDump.c')
	with open(dump, 'w', encoding='utf-8') as f:
		f.write(src[:main_at] + DUMP_MAIN)
	try:
		cmd = subprocess.run(['make', '-B', '-n', 'tetraDmoTest'], cwd=host, capture_output=True, text=True, check=True).stdout
		line = next(l for l in cmd.splitlines() if 'tetraDmoTest.c' in l)
		line = line.replace('tetraDmoTest.c', 'tetraDmoDump.c').replace('-o tetraDmoTest', '-o tetraDmoDump') + ' -Wno-unused-function'
		subprocess.run(line, shell=True, cwd=host, check=True)
		bits, amp = os.path.join(out_dir, 'dmo_bits.txt'), os.path.join(out_dir, 'dmo_amp.txt')
		print(subprocess.run(['./tetraDmoDump', str(frames), bits, amp], cwd=host, capture_output=True, text=True, check=True).stdout.strip())
	finally:
		for f in (dump, os.path.join(host, 'tetraDmoDump')):
			if os.path.exists(f):
				os.remove(f)
	return bits, amp


def modulate(bits_path, amp_path, out, lead_s):
	bits = np.frombuffer(open(bits_path, 'rb').read().strip(), dtype=np.uint8) - 48
	amp = (np.frombuffer(open(amp_path, 'rb').read().strip(), dtype=np.uint8) - 48).astype(float)
	d = bits[0::2] * 2 + bits[1::2]
	sym = np.exp(1j * np.cumsum(STEP[d])) * amp		# the ramps: no carrier outside a burst
	h = np.array([rrc(x) for x in (np.arange(2 * SPAN * SPS + 1) - SPAN * SPS) / SPS])
	up = np.zeros(len(sym) * SPS, complex)
	up[::SPS] = sym
	x = np.convolve(up, h)[SPAN * SPS:-SPAN * SPS]
	x = sg.resample_poly(x, 125, 18)
	x /= np.abs(x).max()
	lead = np.zeros(int(lead_s * 2e6), complex)
	x = np.concatenate([lead, x, lead])
	x = x * np.exp(2j * np.pi * 100e3 / 2e6 * np.arange(len(x))) * 0.7
	o = np.empty(2 * len(x), dtype=np.int8)
	o[0::2] = np.round(x.real * 127)
	o[1::2] = np.round(x.imag * 127)
	o.tofile(out)
	print('%s: %d symbols, %.2f s of call, %.2f s in all, %d %% keyed' % (out, len(sym), len(sym) / 18000, len(x) / 2e6, 100 * amp.mean()))


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('out', help='the HackRF transmit file (int8 I/Q, 2 MS/s)')
	ap.add_argument('--tree', default='build/eu', help='a prepared build tree with TETRA (default build/eu)')
	ap.add_argument('--frames', type=int, default=60, help='frames of speech (56.7 ms each, default 60)')
	ap.add_argument('--lead', type=float, default=0.5, help='seconds of nothing before and after')
	a = ap.parse_args()
	with tempfile.TemporaryDirectory() as tmp:
		bits, amp = dump_call(a.tree, a.frames, tmp)
		modulate(bits, amp, a.out, a.lead)
	return 0


if __name__ == '__main__':
	sys.exit(main())
