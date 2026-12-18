// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
//   cc -O2 -Wall -Wextra -Werror -Iexperimental/data-rx experimental/acars/test_acars_rx.c -lm -o build/test_acars && build/test_acars [-v]
#pragma GCC diagnostic ignored "-Wunused-function"
#include "acars_rx.h"
#include "dm32_audio.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static acars_rx_t rx;
static data_rx_t old;
static uint8_t bits[2048];
static unsigned n;

static uint16_t put(uint16_t crc, unsigned c, unsigned k)
{
	for (; k; k--, c >>= 1) {
		bits[n++] = c & 1u;
		crc = (crc ^ c) & 1u ? (crc >> 1) ^ 0x8408u : crc >> 1;
	}
	return crc;
}

static double gauss(void)
{
	double u = (rand() + 1.0) / (RAND_MAX + 2.0), v = rand() / (double)RAND_MAX;
	return sqrt(-2 * log(u)) * cos(2 * M_PI * v);
}

// One block with its tones turned by angle, from that fraction of a sample, in noise of that deviation
static void block(const char *text, double angle, double late, double level, double noise, unsigned damage)
{
	n = 0;
	for (unsigned i = 0; i < 128; i++)
		put(0, 1, 1);
	put(0, 0x011616, 24);
	uint16_t crc = 0;
	for (; *text; text++)
		crc = put(crc, (uint8_t)*text | (__builtin_parity((uint8_t)*text) ? 0u : 0x80u), 8);
	put(0, crc ^ damage, 16);
	put(0, 0x7f, 8);
	for (unsigned i = 0; i < 16; i++)
		put(0, 1, 1);
	memset(&rx, 0, sizeof rx);
	acars_reset(&rx);
	memset(&old, 0, sizeof old);
	data_reset(&old, DATA_ACARS);
	double phase = 0, t = -late * 0.3;
	unsigned at = 0;
	while (at < n) {
		int16_t x = (int16_t)lrint(level * sin(phase + angle) + noise * gauss());
		acars_sample(&rx, x);
		data_feed(&old, &x, 1);
		for (unsigned i = 0; i < 100 && at < n; i++) {
			phase += 2 * M_PI * (bits[at] == (at ? bits[at - 1] : 1) ? 2400 : 1200) / 800000;
			t += 0.003;
			if (t >= 1) {
				t -= 1;
				at++;
			}
		}
	}
}

static void radio(const int16_t *audio)
{
	memset(&rx, 0, sizeof rx);
	acars_reset(&rx);
	for (unsigned i = 0; i < 1024u * 10u; i++)
		acars_sample(&rx, audio[i % 1024u]);
	assert(rx.last.sequence >= 8 && !strcmp(rx.last.s, ".EC-TST Q0 "));
}

int main(int argc, char **argv)
{
	(void)argv;
	static const char text[] = "2.N1234A!H1A\002TEST MESSAGE\003";
	radio(dm32_audio);
	radio(dm32_audio_strong);
	for (int a = 0; a < 24; a++)	// any phase, any instant, from a whisper to full scale
		for (int late = 0; late < 10; late++)
			for (double level = 60; level < 33000; level *= 8.15) {
				block(text, a * M_PI / 12, late / 10.0, level, 0, 0);
				assert(rx.last.sequence == 1 && !strcmp(rx.last.s, ".N1234A H1 TEST MESSAGE"));
			}
	block(text, 0, 0, 8000, 0, 0x10);
	assert(!rx.last.sequence);
	srand(1);
	for (int snr = 4; snr <= 14; snr += 2) {
		unsigned ok = 0, before = 0;
		for (unsigned i = 0; i < 200; i++) {
			block(text, 2.1, rand() / (double)RAND_MAX, 8000, 8000 / sqrt(2) / pow(10, snr / 20.0), 0);
			ok += rx.last.sequence;
			before += old.last.sequence;
		}
		if (argc > 1)
			printf("S/N %2d dB in 4 kHz: %3u %%, data_rx.h %3u %%\n", snr, ok / 2, before / 2);
		assert(snr < 12 || ok >= 190);
	}
	memset(&rx, 0, sizeof rx);
	acars_reset(&rx);
	for (unsigned i = 0; i < 8000u * 600u; i++)
		acars_sample(&rx, (int16_t)(3000 * gauss()));
	assert(!rx.last.sequence);
	puts("ACARS: passed");
	return 0;
}
