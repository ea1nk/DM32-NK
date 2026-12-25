#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""Make a HackRF transmit file of a dPMR call from the encoder, to check a radio's reception over the air. It only
writes the file; hackrf_transfer sends it, on a frequency and at a power you are allowed to use:

    python3 tools/fork/dpmr_hackrf.py call.iq 1234567 7654321 48
    python3 tools/fork/dpmr_hackrf.py call.iq isf:1 isf:5,isf:6,isf:255 1	# Common IDs, one call to each
    hackrf_transfer -t call.iq -f 433375000 -s 2000000 -a 0 -x 20		# the call is 100 kHz up: 433.475 MHz

Needs a patched build/current. The call is sent --times times with silence (no carrier) between.
"""
import argparse
import array
import math
import pathlib
import subprocess
import tempfile

import dpmr_dsdccx as ref

FS = 2000000
OFFSET = 100000		# from the tuned frequency, clear of the carrier leak


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('out')
	ap.add_argument('own')
	ap.add_argument('called', help='one, or several separated by commas: a call to each, in turn')
	ap.add_argument('code', type=int)
	ap.add_argument('--times', type=int, default=8)
	ap.add_argument('--gap', type=float, default=2.0, help='seconds between calls')
	args = ap.parse_args()
	# Speech of silence, so the radio that receives it stays quiet
	source = ref.GEN.replace('voice[i / 9][i %% 9] = (uint8_t)(rand() >> 7);'.replace('%%', '%'),
				 'voice[i / 9][i % 9] = "\\xB9\\xE8\\x81\\x52\\x61\\x73\\x00\\x2A\\x6B"[i % 9];')
	assert source != ref.GEN
	# An address is the seven CSF characters, or isf:N for a Common ID
	source = source.replace('int main(', 'static uint32_t address(const char *s)\n{\n\treturn strncmp(s, "isf:", 4) == 0 ? '
				'dpmr_isf_address((uint8_t)atoi(s + 4)) : dpmr_b2_address(s);\n}\n\nint main(')
	source = source.replace('dpmr_b2_address(argv[1])', 'address(argv[1])').replace('dpmr_b2_address(argv[2])', 'address(argv[2])')
	source = source.replace('#include <stdio.h>\n', '#include <stdio.h>\n#include <string.h>\n')
	with tempfile.TemporaryDirectory() as d:
		d = pathlib.Path(d)
		(d / 'gen.c').write_text(source)
		subprocess.run(['cc', '-I', ref.CORE, '-o', d / 'gen', d / 'gen.c', ref.CORE / 'nxdn/dpmr_air.c'], check=True)
		calls = [subprocess.run([d / 'gen', args.own, called, str(args.code)], check=True,
					capture_output=True).stdout.rsplit(b'|', 1)[0] for called in args.called.split(',')]
	table = [(int(round(100 * math.cos(2 * math.pi * i / 4096))), int(round(100 * math.sin(2 * math.pi * i / 4096))))
		 for i in range(4096)]
	bursts = []
	for data in calls:
		audio = array.array('h', ref.modulate(data))[24000:-24000]	# 3000 counts are one level, 350 Hz
		burst, phase = array.array('b'), 0.0
		for n in range(int(len(audio) * FS / 48000) - int(FS / 48000) - 1):
			at = n * 48000 / FS
			i = int(at)
			level = (audio[i] + (audio[i + 1] - audio[i]) * (at - i)) / 3000
			phase += (OFFSET + 350 * level) / FS
			burst.extend(table[int(phase * 4096) & 4095])
		bursts.append(burst.tobytes())
	with open(args.out, 'wb') as out:
		silence = bytes(2 * int(args.gap * FS))
		for _ in range(args.times):
			for burst in bursts:
				out.write(silence)
				out.write(burst)
	print('%s: %d rounds of %d calls' % (args.out, args.times, len(bursts)))


if __name__ == '__main__':
	main()
