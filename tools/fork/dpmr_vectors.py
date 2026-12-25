#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""Reference bit streams for dPMR Mode 1 voice, for tests/host/dpmrAirTest.c.

Written from the tables of ETSI TS 102 490 V1.9.1 as strings of bits, apart from the C encoder, so that a slip in one
of the two shows. Both read the same text: this does not replace a check against another radio.

    python3 tools/fork/dpmr_vectors.py
"""

PREAMBLE = '01011111' * 9			# 6.1.6
FS1 = 0x57FF5F75D577				# 6.1.1
FS2 = 0x5FF77D						# 6.1.2
FS3 = 0x7DDFF5						# 6.1.3
# Table 7.1, the four parity bits of each identity row
PARITY = ('1110', '0111', '1010', '0101', '1011', '1100', '0110', '0011')


def bits(value, n):
	return format(value, '0%db' % n)


def crc(data, width, poly):			# 7.2, register cleared at the start
	reg = [0] * width
	for d in data:
		top = reg[0] ^ int(d)
		reg = reg[1:] + [0]
		if top:
			for i, p in enumerate(bits(poly, width)):
				reg[i] ^= int(p)
	return ''.join(map(str, reg))


def hamming(byte):					# 7.3
	parity = [0, 0, 0, 0]
	for b, row in zip(byte, PARITY):
		if b == '1':
			parity = [p ^ int(r) for p, r in zip(parity, row)]
	return byte + ''.join(map(str, parity))


def interleave(words):				# 7.5: the words are the columns, read out row by row
	return ''.join(w[row] for row in range(12) for w in words)


def scramble(data):					# 7.4, figure 3: S1 is the output, S1 + S5 the input of S9
	s = [1] * 9						# s[0] = S1 ... s[8] = S9
	out = ''
	for d in data:
		out += str(int(d) ^ s[0])
		s = s[1:] + [s[0] ^ s[4]]
	return out


def blocks(data):
	return [hamming(data[i:i + 8]) for i in range(0, len(data), 8)]


def header(called, own, code, comm_format):		# 5.2, 9.5
	hi = bits(0, 4) + bits(called, 24) + bits(own, 24) + bits(0, 3) + bits(0, 2) + bits(comm_format, 2) + \
		bits(0, 2) + bits(0, 11)
	coded = scramble(interleave(blocks(hi + crc(hi, 8, 0x07))))
	return PREAMBLE + bits(FS1, 48) + coded + bits(code, 24) + coded


def frame(fn, called, own, code, comm_format, voice):		# 5.1, 9.1
	address = called if fn < 2 else own
	half = address >> 12 if fn % 2 == 0 else address & 0xFFF
	cch = bits(fn, 2) + bits(half, 12) + bits(0, 3) + bits(0, 2) + bits(comm_format, 2) + bits(0, 2) + bits(0, 18)
	coded = scramble(interleave(blocks(cch + crc(cch, 7, 0x09))))
	return bits(FS2 if fn % 2 == 0 else code, 24) + coded + voice


def end():							# 5.3, 9.6: no ACK, no wait, the reserved bits cleared
	data = bits(0, 17)
	block = scramble(''.join(blocks(data + crc(data, 7, 0x09))))
	return bits(FS3, 24) + block + block


def voice(seed):					# four 72-bit vocoder blocks of any content
	return ''.join(bits((seed + 17 * i) & 0xFF, 8) for i in range(36))


def c_array(name, stream):
	data = [int(stream[i:i + 8], 2) for i in range(0, len(stream), 8)]
	print('static const uint8_t %s[%d] = {' % (name, len(data)))
	for i in range(0, len(data), 12):
		print('\t' + ' '.join('0x%02X,' % b for b in data[i:i + 12]))
	print('};')


if __name__ == '__main__':
	# CSF: 1234567 calls 468956*, channel code 48 (446.003125 MHz, group B)
	c_array('ref_header_csf', header(0x68BF08, 0x1B91FD, 0xF75757, 1))
	for n in range(4):
		c_array('ref_frame%d_csf' % n, frame(n, 0x68BF08, 0x1B91FD, 0xF75757, 1, voice(n * 36)))
	# ISF: Common ID 5 calls all, channel code 1
	c_array('ref_header_all', header(0xFFFFFF, 0x05FFFF, 0x577577, 0))
	c_array('ref_end', end())
