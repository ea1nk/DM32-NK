// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Copyright (c) 2026 EA1NK (the ACARS frame, its addresses, noise and the checks)
// Synthetic VDL2 bursts (the burst builder of the Phase 2 build's data_rx test): an aircraft's ACARS to a ground
// station, raised-cosine D8PSK taken through an ideal FM discriminator at 32 kHz, with and without noise.
//   cc -O2 -I. experimental/vdl2/test_vdl2_rx.c -lm -o test_vdl2 && ./test_vdl2 [out.raw]
#include "vdl2_rx.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static unsigned char stream[8192];
static unsigned size;
static void bit(unsigned b) { assert(size < sizeof stream); stream[size++] = b & 1; }
static void lsb(unsigned w, unsigned n) { while (n--) { bit(w); w >>= 1; } }

static void avlc_byte(unsigned char c, unsigned *ones)
{
	for (int k = 0; k < 8; ++k) {
		unsigned b = (c >> k) & 1;
		bit(b);
		*ones = b ? *ones + 1 : 0;
		if (*ones == 5) {
			bit(0);
			*ones = 0;
		}
	}
}

// Four address octets for a 27-bit address (the inverse of vdl2_address), status bit and the last octet's extension
static void address(uint8_t *o, uint32_t a, unsigned status, unsigned last)
{
	memset(o, 0, 4);
	for (unsigned j = 1; j <= 27; ++j)
		o[3u - (j - 1) / 7u] |= (uint8_t)(((a >> (j - 1)) & 1u) << (7u - (j - 1) % 7u));
	o[0] |= (uint8_t)(status << 1);
	o[3] |= (uint8_t)last;
}

static uint16_t check(uint16_t crc, unsigned c) { return vdl2_crc(crc, (uint8_t)c); }

static double gauss(void)
{
	double u = (rand() + 1.0) / (RAND_MAX + 2.0), v = (rand() + 1.0) / (RAND_MAX + 2.0);
	return sqrt(-2 * log(u)) * cos(2 * 3.141592653589793 * v);
}

static int last_end;	// symbols of the last burst built; its envelope is ii[], qq[] in burst()
static double *last_i, *last_q;
static vdl2_rx_t rx;
static int16_t pcm[400000];
static unsigned npcm;

// One burst of frame (len octets) as 32 kHz discriminator samples into pcm; snr_db 0: no noise
static void burst(const uint8_t *frame, unsigned len, double snr_db, int delay)
{
	unsigned crc = 0xffff, ones = 0;
	size = 0;
	lsb(0x7e, 8);
	for (unsigned j = 0; j < len; ++j) {
		crc = check(crc, frame[j]);
		avlc_byte(frame[j], &ones);
	}
	crc ^= 0xffff;
	avlc_byte(crc & 0xff, &ones);
	avlc_byte(crc >> 8, &ones);
	lsb(0x7e, 8);
	unsigned n = (size + 7) / 8;
	unsigned char data[500] = {0};
	for (unsigned i = 0; i < size; ++i)
		data[i / 8] |= stream[i] << (i % 8);
	unsigned head = size << 3;
	size = 0;
	lsb(head, 20);
	unsigned masks[] = {0xfff00, 0xff0fc, 0xf0ce3, 0xccadb, 0xaa796};
	for (int j = 0; j < 5; ++j)
		bit(__builtin_parity(head & masks[j]));
	for (unsigned i = 0; i < n && i < 249; ++i) {
		lsb(data[i], 8);
		if (i + 249 < n)
			lsb(data[i + 249], 8);
	}
	lsb(0, 24);
	int reg[15] = {1,1,0,1,0,0,1,0,1,0,1,1,0,0,1};
	for (unsigned j = 0; j < size; ++j) {
		int pn = reg[0] ^ reg[14];
		for (int i = 14; i; --i)
			reg[i] = reg[i - 1];
		stream[j] ^= reg[0] = pn;
	}
	static int steps[4096];
	static const int start[16] = {0,3,2,-4,0,1,-2,4,1,-1,2,-3,-2,-3,-1,3};
	static const int decode[] = {0,1,3,2,-1,-2,4,-3};
	memcpy(steps, start, sizeof start);
	for (unsigned j = 0; j + 2 < size; j += 3)
		steps[16 + j / 3] = decode[4 * stream[j] + 2 * stream[j + 1] + stream[j + 2]];
	const double pi = 3.141592653589793;
	static double ii[4096], qq[4096];
	last_i = ii;
	last_q = qq;
	double prev = 0;
	int rot = 0, end = 16 + (int)size / 3;
	for (int j = 0; j < end; j++) {
		rot += steps[j];
		ii[j] = cos(rot * pi / 4);
		qq[j] = sin(rot * pi / 4);
	}
	last_end = end;
	double sigma = snr_db > 0 ? sqrt(0.5 / pow(10, snr_db / 10)) : 0;
	for (int k = delay; k < end * 64; k += 21) {
		double t = k / 64.0, re = 0, im = 0;
		for (int j = (int)t - 8; j <= (int)t + 8; ++j) {
			if (j < 0 || j >= end)
				continue;
			double d = t - j;
			double w = d == 0 ? 1 : sin(pi * d) / (pi * d) * cos(0.6 * pi * d) / (1 - 1.44 * d * d);
			re += w * ii[j];
			im += w * qq[j];
		}
		re += sigma * gauss();
		im += sigma * gauss();
		double now = atan2(im, re);
		double phase = remainder(now - prev, 2 * pi);
		if (k != delay && npcm < sizeof pcm / sizeof *pcm)
			pcm[npcm++] = (int16_t)(3000 * 64 / 21 * phase / (pi / 4) + 310);
		prev = now;
	}
	for (int k = 0; k < 400 && npcm < sizeof pcm / sizeof *pcm; k++)	// a gap between bursts
		pcm[npcm++] = (int16_t)(sigma > 0 ? 3000 * 64 / 21 * gauss() * 0.3 : 310);
}

static unsigned frame_acars(uint8_t *f, uint32_t icao, const char *reg, const char *label, const char *text)
{
	unsigned n = 0;
	address(f, 4u << 24 | 0x123456u, 0, 0);		// to a ground station (ICAO-administered)
	address(f + 4, 1u << 24 | icao, 0, 1);		// from the aircraft, a command
	n = 8;
	f[n++] = 0x03;					// UI
	f[n++] = 0xFF; f[n++] = 0xFF; f[n++] = 0x01;	// ACARS in AVLC
	f[n++] = '2';					// mode
	for (unsigned i = 0; i < 7; i++)
		f[n++] = (uint8_t)reg[i];
	f[n++] = 0x15;					// NAK
	f[n++] = (uint8_t)label[0];
	f[n++] = (uint8_t)label[1];
	f[n++] = 'D';					// block identifier
	f[n++] = 0x02;
	for (const char *c = text; *c; c++)
		f[n++] = (uint8_t)*c;
	f[n++] = 0x03;
	return n;
}

static unsigned decoded, right;

static void run(void)
{
	vdl2_frame_t fr = { 0 };	// printed below also when vdl2_read refused the frame
	char text[VDL2_TEXT] = "";
	for (unsigned i = 0; i < npcm; i++) {
		if (!vdl2_sample(&rx, pcm[i]))
			continue;
		decoded++;
		if (vdl2_read(rx.frame, rx.len, &fr) && fr.src == 0x3443C5 && fr.src_type == 1 && fr.dst_type == 4 &&
		    fr.dst == 0x123456 && !fr.ground && !fr.response && vdl2_acars(&fr, text) &&
		    !strcmp(text, ".EC-MLD H1 POS N4252.8W00826.1"))
			right++;
		else
			printf("wrong: src %06X type %u dst %06X text '%s'\n", fr.src, fr.src_type, fr.dst, text);
	}
}

int main(int argc, char **argv)
{
	uint8_t f[200];
	unsigned len = frame_acars(f, 0x3443C5, ".EC-MLD", "H1", "POS N4252.8W00826.1");
	uint8_t o[4];
	bool st;
	address(o, 1u << 24 | 0xABCDEF, 1, 1);
	assert(vdl2_address(o, &st) == (1u << 24 | 0xABCDEF) && st && (o[3] & 1));

	printf("decoder storage %zu bytes\n", sizeof rx);
	for (int delay = 0; delay < 21; delay += 2) {	// clean, at the timings within a sample (as data_rx's test)
		vdl2_reset(&rx);
		npcm = decoded = right = 0;
		burst(f, len, 0, delay);
		run();
		if (right != 1) { fprintf(stderr, "delay %d: decoded %u right %u\n", delay, decoded, right); return 1; }
	}
	puts("clean: every timing decoded");
	for (double snr = 30; snr >= 14; snr -= 2) {
		unsigned tries = 40, total = 0;
		srand(7);
		vdl2_reset(&rx);
		npcm = decoded = right = 0;
		for (unsigned k = 0; k < tries; k++)
			burst(f, len, snr, (int)(k * 13 % 21));
		run();
		total = right;
		printf("SNR %4.0f dB: %2u of %u frames\n", snr, total, tries);
	}
	if (argc > 2 && !strcmp(argv[1], "--iq")) {	// HackRF int8 I/Q at 2 MS/s, the channel 100 kHz up, four bursts
		FILE *o3 = fopen(argv[2], "wb");
		const double pi = 3.141592653589793, fs = 2e6;
		for (unsigned k = 0; k < 4; k++) {
			for (unsigned g = 0; g < 600000; g++) {		// 0.3 s without a carrier
				putc(0, o3);
				putc(0, o3);
			}
			npcm = 0;
			burst(f, len, 0, 0);
			unsigned n = (unsigned)(last_end / 10500.0 * fs);
			for (unsigned m = 0; m < n; m++) {
				double t = m * 10500.0 / fs, re = 0, im = 0;
				for (int j = (int)t - 8; j <= (int)t + 8; ++j) {
					if (j < 0 || j >= last_end)
						continue;
					double d = t - j;
					double w = d == 0 ? 1 : sin(pi * d) / (pi * d) * cos(0.6 * pi * d) / (1 - 1.44 * d * d);
					re += w * last_i[j];
					im += w * last_q[j];
				}
				double ph = 2 * pi * 100e3 * m / fs, c = cos(ph), sn = sin(ph);
				double x = (re * c - im * sn) * 90, y = (re * sn + im * c) * 90;
				putc((int)(signed char)lrint(x < -127 ? -127 : x > 127 ? 127 : x), o3);
				putc((int)(signed char)lrint(y < -127 ? -127 : y > 127 ? 127 : y), o3);
			}
		}
		fclose(o3);
		puts("I/Q written");
		return 0;
	}
	if (argc > 1) {		// a 32 kHz discriminator file of clean bursts, for other tools
		vdl2_reset(&rx);
		npcm = 0;
		for (unsigned k = 0; k < 4; k++)
			burst(f, len, 0, 0);
		FILE *o2 = fopen(argv[1], "wb");
		if (o2 == NULL || fwrite(pcm, 2, npcm, o2) != npcm) {
			fprintf(stderr, "can't write %s\n", argv[1]);
			return 1;
		}
		fclose(o2);
	}
	puts("VDL2 OK");
	return 0;
}
