// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
// Synthetic pages, through a modulator, a noisy channel and an FM discriminator written for this test alone.
//   cc -O2 -Wall -Wextra -Werror -Iexperimental/data-rx experimental/pocsag/test_pocsag_rx.c -lm -o build/test_pocsag && build/test_pocsag [-v]
#pragma GCC diagnostic ignored "-Wunused-function"
#include "pocsag_rx.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static uint8_t bits[16384], weakb[16384];	// weakb: bits sent wrong, with a small deviation (a fade, interference)
static unsigned nbits;
static int weak_hit = -1;		// the message word whose weak_mask bits are sent so
static uint32_t weak_mask;
static bool keep_rx;			// receive() goes on with the decoder as it is (a second copy of a message)
static pocsag_rx_t rx;
static data_rx_t old;

static void put(uint32_t w) { for (int i = 31; i >= 0; i--) bits[nbits++] = w >> i & 1u; }

static uint32_t code(uint32_t w)	// 21 bits to a code word: BCH(31,21) and the parity
{
	uint32_t r = w << 11, v = r;
	for (int i = 31; i > 10; i--)
		if (v >> i & 1u)
			v ^= 0xed200000u >> (31 - i);
	r |= v;
	return r | (uint32_t)__builtin_parity(r);
}

// One page. flips: bits inverted in the message word of that index (hit)
static void page(uint32_t number, unsigned fn, const char *text, int hit, uint32_t flips)
{
	uint32_t words[200];
	unsigned n = 0, k = 0, width = fn == 0 ? 4 : 7, start = (number & 7u) * 2u;
	uint32_t data = 0;
	for (; n < start; n++)
		words[n] = POCSAG_IDLE;
	words[n++] = code((number >> 3) << 2 | fn);
	unsigned total = (unsigned)strlen(text) * width, first = n;
	for (unsigned i = 0; i < total || k; i++) {
		unsigned c = i < total ? (unsigned char)text[i / width] : width == 4 ? 12 : 0;
		if (width == 4 && i < total) c = (unsigned)(strchr("0123456789*U -)(", (int)c) - "0123456789*U -)(");
		data = data << 1 | (c >> (i % width) & 1u);
		if (++k == 20) {
			words[n] = code(1u << 20 | data);
			if ((int)(n - first) == hit) words[n] ^= flips;
			n++;
			data = k = 0;
		}
	}
	do words[n++] = POCSAG_IDLE; while (n % 16u);
	memset(weakb, 0, sizeof weakb);
	if (weak_hit >= 0) {
		unsigned at = 576 + 32 * ((first + (unsigned)weak_hit) / 16u + 1u) + 32 * (first + (unsigned)weak_hit);
		for (unsigned b = 0; b < 32; b++)
			weakb[at + b] = weak_mask >> (31 - b) & 1u;
	}
	nbits = 0;
	for (unsigned i = 0; i < 576; i++) bits[nbits++] = ~i & 1u;
	for (unsigned i = 0; i < n; i++) {
		if (i % 16u == 0) put(POCSAG_SYNC);
		put(words[i]);
	}
}

static double gauss(void)
{
	double u = (rand() + 1.0) / (RAND_MAX + 2.0), v = rand() / (double)RAND_MAX;
	return sqrt(-2 * log(u)) * cos(2 * M_PI * v);
}

// cn: carrier to noise in 25 kHz, dB. dev: Hz, negative the other way up
static void receive(double rate, double dev, double cn, double offset)
{
	enum { FS = 96000, TAPS = 61 };
	static double h[TAPS], z[TAPS][2];
	if (h[TAPS / 2] == 0) {
		double sum = 0;
		for (int i = 0; i < TAPS; i++) {	// the channel filter: 9 kHz each side
			double t = i - TAPS / 2, w = 2 * 9000.0 / FS;
			sum += h[i] = (t == 0 ? w : sin(M_PI * w * t) / (M_PI * t)) * (0.54 + 0.46 * cos(2 * M_PI * t / (TAPS - 1)));
		}
		for (int i = 0; i < TAPS; i++) h[i] /= sum;
	}
	if (!keep_rx)
		memset(&rx, 0, sizeof rx);
	memset(&old, 0, sizeof old);
	data_reset(&old, DATA_POCSAG);
	double noise = sqrt(0.5 * pow(10, -cn / 10) * FS / 25000), phase = 0, f = 0, li = 1, lq = 0, acc = 0;
	int part = 0, total = (int)((nbits + 60) * FS / rate), lead = FS / 20;
	for (int t = -lead; t < total; t++) {
		int b = t < 0 ? -1 : (int)(t * rate / FS);
		bool on = b >= 0 && b < (int)nbits;
		double want = on ? (bits[b] ? -dev : dev) : 0;
		if (on && weakb[b])
			want *= -0.15;		// the wrong way, and only just
		f += (want - f) * 0.25;	// a transmitter's rounded edges
		phase += 2 * M_PI * (f + offset) / FS;
		int k = ((t % TAPS) + TAPS) % TAPS;
		z[k][0] = (on ? cos(phase) : 0) + noise * gauss();
		z[k][1] = (on ? sin(phase) : 0) + noise * gauss();
		if ((t + lead) % 3)
			continue;
		double i0 = 0, q0 = 0;
		for (int i = 0; i < TAPS; i++) {
			i0 += h[i] * z[(k - i + TAPS) % TAPS][0];
			q0 += h[i] * z[(k - i + TAPS) % TAPS][1];
		}
		double d = atan2(q0 * li - i0 * lq, i0 * li + q0 * lq) * 32000 / (2 * M_PI) * 1.6;
		li = i0; lq = q0;
		int16_t s = (int16_t)(d > 32767 ? 32767 : d < -32768 ? -32768 : d);
		pocsag_sample(&rx, s);
		acc += s;
		if (++part == 4) {	// data_rx.h at its 8 kHz
			int16_t m = (int16_t)(acc / 4);
			data_feed(&old, &m, 1);
			acc = part = 0;
		}
	}
}

int main(int argc, char **argv)
{
	(void)argv;
	static const double rates[] = { 512, 1200, 2400 };
	static const char text[] = "EA1NK: DAPNET test 1234, a longer message with several code words. 73";
	assert(code(0x7a89c197u >> 11) == POCSAG_IDLE);
	for (unsigned k = 0; k < 3; k++)	// each rate, either way up, off frequency
		for (int sign = -1; sign <= 1; sign += 2)
			for (int off = -1000; off <= 1000; off += 1000) {
				char want[300];
				page(2000123 + k, 3, text, -1, 0);
				receive(rates[k], sign * 4500.0, 35, off);
				snprintf(want, sizeof want, "%07u D%c %s", 2000123 + k, "512"[k], text);
				if (strcmp(rx.last.s, want)) printf("%g %d %d: '%s'\n", rates[k], sign, off, rx.last.s);
				assert(!strcmp(rx.last.s, want) && rx.good == 1 && rx.bad == 0);
				page(8, 0, "27193 (5-U)", -1, 0);
				receive(rates[k], sign * 4500.0, 35, off);
				snprintf(want, sizeof want, "0000008 A%c 27193 (5-U)", "512"[k]);
				assert(!strncmp(rx.last.s, want, strlen(want)));
			}
	page(77, 3, text, 2, 0x00500000);	// two bits wrong: repaired
	receive(1200, 4500, 35, 0);
	assert(strstr(rx.last.s, text) && rx.good == 1);
	page(77, 3, text, 2, 0x00d50800);	// past repair: its characters alone
	receive(1200, 4500, 35, 0);
	assert(rx.bad == 1 && !strncmp(rx.last.s, "0000077 D1 EA1NK", 16) && strchr(rx.last.s, '?') && strstr(rx.last.s, "several code words. 73"));
	assert(!old.last.sequence);	// data_rx.h drops it whole
	weak_hit = 3;			// three weak wrong bits in a word: past BCH, repaired from how sure each bit was
	weak_mask = 0x10040100u;
	page(77, 3, text, -1, 0);
	receive(1200, 4500, 35, 0);
	assert(strstr(rx.last.s, text) && rx.good == 1 && rx.soft >= 1);
	weak_hit = -1;
	page(77, 3, text, 2, 0x00d50800);	// two copies, each past repair in another word: one message, whole
	receive(1200, 4500, 35, 0);
	assert(rx.bad == 1 && strchr(rx.last.s, '?'));
	keep_rx = true;
	page(77, 3, text, 5, 0x00d50800);
	receive(1200, 4500, 35, 0);
	assert(strstr(rx.last.s, text) && rx.good == 1 && rx.copies > 0);
	uint32_t seq = rx.last.sequence;
	page(77, 3, text, -1, 0);		// and a third, whole: nothing new, not listed again
	receive(1200, 4500, 35, 0);
	assert(rx.last.sequence == seq);
	// Another message to the same number, as long, with a word past repair: it differs where both are read, so
	// nothing of the first one fills it (it did before 2026-12-23)
	char other[160];
	strcpy(other, text);
	for (unsigned i = 0; other[i]; i++)
		if (other[i] >= 'A' && other[i] <= 'Z')
			other[i] = (char)('Z' - (other[i] - 'A'));
	uint32_t copies = rx.copies;
	page(77, 3, other, 2, 0x00d50800);
	receive(1200, 4500, 35, 0);
	assert(rx.last.sequence != seq && strchr(rx.last.s, '?') && rx.copies == copies && !strstr(rx.last.s, text));
	keep_rx = false;
	page(9, 3, "", -1, 0);		// a tone page
	receive(1200, 4500, 35, 0);
	assert(!strcmp(rx.last.s, "0000009 D1 ") && rx.good == 1);
	srand(1);
	for (unsigned k = 0; k < 3; k++)
		for (int cn = argc > 1 ? -4 : 2; cn <= 12; cn += 2) {
			unsigned ok = 0, was = 0, chars = 0, right = 0;
			for (unsigned i = 0; i < 40; i++) {
				page(2000123, 3, text, -1, 0);
				receive(rates[k], 4500, cn, 300);
				ok += rx.good == 1 && strstr(rx.last.s, text) != NULL;
				was += strstr(old.last.s, text) != NULL;
				// The characters that came through right, a lost message counting as none
				for (unsigned j = 0; j < sizeof text - 1; j++, chars++)
					right += rx.last.sequence && strlen(rx.last.s) == 11 + sizeof text - 1 && rx.last.s[11 + j] == text[j];
				rx.last.sequence = 0;
			}
			if (argc > 1)
				printf("%4g bit/s, C/N %2d dB: %3u %% whole, %3u %% of the characters, data_rx.h %3u %%\n", rates[k], cn,
				       ok * 5 / 2, right * 100 / chars, was * 5 / 2);
			assert(cn < 12 || ok >= 38);
		}
	memset(&rx, 0, sizeof rx);
	for (unsigned i = 0; i < 32000u * 600u; i++)
		pocsag_sample(&rx, (int)(6000 * gauss()));
	assert(rx.last.sequence == 0);
	printf("POCSAG: passed (state %zu bytes, %u messages out of 10 min of noise)\n", sizeof rx, rx.good + rx.bad);
	return 0;
}
