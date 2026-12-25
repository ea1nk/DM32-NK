#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""Check the dPMR encoder against a decoder that is not ours: dsdccx (DSDcc), run as a program. Nothing is transmitted:
the frames are modulated into discriminator audio (4FSK, 2400 symbols/s, RRC 0.2, 48 kHz) and read back from a file.

dsdccx starts from the header, so this covers the header's coding, the addresses in it, the channel code in the header
and in the superframes, and that it follows the superframes. It does not show the addresses of the voice frames.
The header carries its information twice: one copy read is a pass (its demodulator misses one now and then).

    python3 tools/fork/dpmr_dsdccx.py		# needs dsdccx and a patched build/current
"""
import array
import math
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tempfile

CORE = pathlib.Path(__file__).resolve().parents[2] / 'build/current/core'
SUPERFRAMES = 8
GEN = r'''
#include <stdio.h>
#include <stdlib.h>
#include "nxdn/dpmr_air.h"
int main(int argc, char **argv)
{
	(void)argc;
	dpmr_tx_t t = { .own = dpmr_b2_address(argv[1]), .dst = dpmr_b2_address(argv[2]), .code = (uint8_t)atoi(argv[3]) };
	uint8_t voice[4][DPMR_VOICE_BYTES], b[DPMR_FRAME_BYTES];

	srand(7);
	dpmr_tx_header(&t, b);
	fwrite(b, 1, DPMR_HEADER_BYTES, stdout);
	for (int sf = 0; sf < %d; sf++)
		for (uint8_t fn = 0; fn < 4; fn++) {
			for (int i = 0; i < 36; i++)		// varied, as speech is: a constant level loses the decoder
				voice[i / 9][i %% 9] = (uint8_t)(rand() >> 7);
			dpmr_tx_frame(&t, fn, (const uint8_t (*)[DPMR_VOICE_BYTES])voice, b);
			fwrite(b, 1, DPMR_FRAME_BYTES, stdout);
		}
	dpmr_tx_end(b);
	fwrite(b, 1, DPMR_END_BYTES, stdout);
	printf("|%%06X %%06X %%u", (unsigned)t.dst, (unsigned)t.own, (unsigned)dpmr_code12(t.code));
	return 0;
}
''' % SUPERFRAMES


def modulate(data):
	sps, alpha, span = 20, 0.2, 8

	def rrc(t):
		if abs(t) < 1e-9:
			return 1 - alpha + 4 * alpha / math.pi
		if abs(abs(t) - 1 / (4 * alpha)) < 1e-9:
			a = math.pi / (4 * alpha)
			return alpha / math.sqrt(2) * ((1 + 2 / math.pi) * math.sin(a) + (1 - 2 / math.pi) * math.cos(a))
		return (math.sin(math.pi * t * (1 - alpha)) + 4 * alpha * t * math.cos(math.pi * t * (1 + alpha))) / \
			(math.pi * t * (1 - (4 * alpha * t) ** 2))

	levels = (1, 3, -1, -3)			# dibits 00, 01, 10, 11
	symbols = [levels[b >> s & 3] for b in data for s in (6, 4, 2, 0)]
	taps = [rrc((i - span * sps) / sps) for i in range(2 * span * sps + 1)]
	wave = [0.0] * (len(symbols) * sps + len(taps))
	for n, symbol in enumerate(symbols):
		for i, tap in enumerate(taps):
			wave[n * sps + i] += symbol * tap
	noise = random.Random(1)
	idle = [0.0] * 24000
	return array.array('h', (int(max(-32000, min(32000, v * 3000 + noise.gauss(0, 60))))
				 for v in idle + wave + idle)).tobytes()


def main():
	if shutil.which('dsdccx') is None:
		sys.exit('dsdccx not found')
	failed = 0
	with tempfile.TemporaryDirectory() as d:
		d = pathlib.Path(d)
		(d / 'gen.c').write_text(GEN)
		subprocess.run(['cc', '-Wall', '-I', CORE, '-o', d / 'gen', d / 'gen.c', CORE / 'nxdn/dpmr_air.c'], check=True)
		for own, dst, code in (('1234567', '7654321', 48), ('1234567', '468956*', 1), ('2141234', '999****', 27)):
			out = subprocess.run([d / 'gen', own, dst, str(code)], check=True, capture_output=True).stdout
			data, expect = out.rsplit(b'|', 1)
			called, caller, pattern = expect.decode().split()
			(d / 'air.raw').write_bytes(modulate(data))
			subprocess.run(['dsdccx', '-fm', '-i', d / 'air.raw', '-o', '/dev/null', '-v', '2', '-L', d / 'log.txt'],
				       check=True, capture_output=True)
			log = (d / 'log.txt').read_text(errors='replace')
			header = 'CID: %s OID: %s M: 0 F: 01' % (called.lstrip('0'), caller.lstrip('0'))
			codes = set(re.findall(r'processColourCode: (\d+)', log))
			superframes = log.count('processSuperFrame: start')
			ok = header in log and codes == {pattern} and superframes == SUPERFRAMES and \
				'extensive sync' not in log
			failed += not ok
			print('%s %s -> %s code %d: header %s (%d of 2 copies), channel code %s, %d of %d superframes' % (
				'ok  ' if ok else 'FAIL', own, dst, code, 'read' if header in log else 'not read', log.count(header),
				'/'.join(sorted(codes)) or '-', superframes, SUPERFRAMES))
	return 1 if failed else 0


if __name__ == '__main__':
	sys.exit(main())
