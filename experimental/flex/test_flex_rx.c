// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Kristijonas Adomaitis and OnAir contributors (the FLEX encoder, from OnAir-SDR's pager_proto.cpp)
// Copyright (c) 2026 EA1NK
// Synthetic FLEX frames of every mode, through a modulator, a noisy channel and an FM discriminator written for this
// test alone, into flex_rx.h.
//   cc -O2 -Wall -Wextra -Werror experimental/flex/test_flex_rx.c -lm -o build/test_flex && build/test_flex [-v]
#include "flex_rx.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

enum { T_TONE, T_NUM, T_ALPHA };
typedef struct { uint32_t cap; int type; const char *text; } page_t;

static int8_t syms1[400], syms2[16384];	// symbol values -3, -1, 1, 3 (positive: the higher frequency)
static unsigned n1, n2, baud2;

static uint32_t encode(uint32_t data21)
{
	uint32_t c = (data21 & 0x1FFFFFu) << 10;
	c |= flex_rem31(c);
	return c << 1 | (uint32_t)__builtin_parity(c);
}

static uint32_t with_check(uint32_t f)
{
	f &= 0x1FFFF0u;
	unsigned s = 0;
	for (unsigned i = 4; i < 20; i += 4)
		s += f >> i & 0xFu;
	s += f >> 20 & 1u;
	return f | ((0xFu - s) & 0xFu);
}

// One phase's 2816 bits (OnAir-SDR's flexPhaseBits, short addresses)
static void phase_bits(const page_t *pages, unsigned n, uint8_t bits[FLEX_BITS])
{
	static const char num[] = "0123456789 U -][";
	uint32_t f[FLEX_WORDS] = { 0 };
	if (n) {
		unsigned voff = 1 + n, next = voff + n;
		f[0] = with_check(voff << 10);
		for (unsigned k = 0; k < n; k++) {
			const page_t *p = &pages[k];
			f[1 + k] = p->cap + 0x8000u;
			unsigned vi = voff + k;
			uint32_t vec;
			if (p->type == T_NUM) {
				uint8_t b[200];
				unsigned nb = 2;
				b[0] = b[1] = 0;
				for (const char *c = p->text; *c; c++) {
					unsigned d = (unsigned)(strchr(num, *c) - num);
					for (unsigned i = 0; i < 4; i++)
						b[nb++] = d >> i & 1u;
				}
				unsigned words = (nb + 20) / 21;
				while (nb + 4 <= words * 21)
					for (unsigned i = 0; i < 4; i++)
						b[nb++] = 12u >> i & 1u;
				for (unsigned w = 0; w < words; w++)
					for (unsigned i = 0; i < 21; i++)
						if (w * 21 + i < nb && b[w * 21 + i])
							f[next + w] |= 1u << i;
				vec = 3u << 4 | next << 7 | (words - 1) << 14;
				next += words;
			} else if (p->type == T_ALPHA) {
				unsigned nc = (unsigned)strlen(p->text), words = 1 + ((nc > 2 ? nc - 2 : 0) + 2) / 3, len = 1 + words;
#define AT(i) ((i) < nc ? (uint32_t)(p->text[i] & 0x7F) : 3u)
				f[next] = 3u << 11;	// header: a complete message
				f[next + 1] = AT(0) << 7 | AT(1) << 14;
				for (unsigned w = 1; w < words; w++) {
					unsigned c0 = 2 + 3 * (w - 1);
					f[next + 1 + w] = AT(c0) | AT(c0 + 1) << 7 | AT(c0 + 2) << 14;
				}
#undef AT
				vec = 5u << 4 | next << 7 | len << 14;
				next += len;
			} else {
				vec = 2u << 4 | 1u << 7;	// tone only
			}
			f[vi] = with_check(vec);
		}
	}
	for (unsigned blk = 0; blk < 11; blk++)
		for (unsigned w = 0; w < 8; w++) {
			uint32_t W = encode(flex_rev21(f[blk * 8 + w]));
			for (unsigned j = 0; j < 32; j++)
				bits[blk * 256 + j * 8 + w] = W >> (31 - j) & 1u;
		}
}

// A frame of mode m (0-3) with the pages spread over its phases
static void frame(unsigned m, const page_t *pages, unsigned n, unsigned cycle, unsigned fr)
{
	static uint8_t ph[4][FLEX_BITS];
	const unsigned phases = flex_modes[m].phases, levels = flex_modes[m].levels;
	page_t per[4][8];
	unsigned cnt[4] = { 0 };
	for (unsigned k = 0; k < n; k++)
		per[k % phases][cnt[k % phases]++] = pages[k];
	for (unsigned p = 0; p < phases; p++)
		phase_bits(per[p], cnt[p], ph[p]);
	n1 = 0;
#define BIT2(b) (syms1[n1++] = (int8_t)((b) ? -3 : 3))	// sync: a 1 is the lower frequency
	for (unsigned i = 0; i < 96; i++) BIT2(~i & 1u);
	for (int i = 15; i >= 0; i--) BIT2(flex_modes[m].code >> i & 1u);
	for (int i = 31; i >= 0; i--) BIT2(FLEX_MARKER >> i & 1u);
	for (int i = 15; i >= 0; i--) BIT2((uint16_t)~flex_modes[m].code >> i & 1u);
	for (int i = 15; i >= 0; i--) BIT2((uint16_t)~(FLEX_MARKER >> 16) >> i & 1u);
	uint32_t fiw = with_check(cycle << 4 | fr << 8);
	uint32_t W = encode(flex_rev21(fiw));
	for (int i = 31; i >= 0; i--) BIT2(!(W >> i & 1u));
#undef BIT2
	baud2 = flex_modes[m].baud;
	n2 = 0;
	for (unsigned i = 0; i < baud2 * 25 / 1000; i++)
		syms2[n2++] = (int8_t)(i & 1u ? 3 : -3);
#define LEV2(b) ((int8_t)((b) ? 3 : -3))
#define LEV4(a, b) ((int8_t)((a) ? ((b) ? 1 : 3) : ((b) ? -1 : -3)))
	for (unsigned i = 0; i < FLEX_BITS; i++) {
		if (levels == 2) {
			syms2[n2++] = LEV2(ph[0][i]);
			if (phases == 2)
				syms2[n2++] = LEV2(ph[1][i]);
		} else {
			syms2[n2++] = LEV4(ph[0][i], ph[1][i]);
			if (phases == 4)
				syms2[n2++] = LEV4(ph[2][i], ph[3][i]);
		}
	}
	for (unsigned i = 0; i < 40; i++)
		syms2[n2++] = 0;
}

static double gauss(void)
{
	double u = (rand() + 1.0) / (RAND_MAX + 2.0), v = rand() / (double)RAND_MAX;
	return sqrt(-2 * log(u)) * cos(2 * M_PI * v);
}

static flex_rx_t rx;
static double gain = 1.6;	// discriminator counts per hertz; 4.5 gives the levels of a strong signal on the radio
static double follow;	// the radio's FM path pulling its middle toward a long run: the part it moves every 16 ms, 0 none
static char got[16][FLEX_TEXT];
static unsigned ngot;

// cn: carrier to noise in 25 kHz, dB. sign: -1 the radio's discriminator the other way up. offset: Hz
static void receive(int sign, double cn, double offset)
{
	enum { FS = 96000, TAPS = 61 };
	static double h[TAPS], z[TAPS][2];
	if (h[TAPS / 2] == 0) {
		double sum = 0;
		for (int i = 0; i < TAPS; i++) {	// the channel filter: 10 kHz each side
			double t = i - TAPS / 2, w = 2 * 10000.0 / FS;
			sum += h[i] = (t == 0 ? w : sin(M_PI * w * t) / (M_PI * t)) * (0.54 + 0.46 * cos(2 * M_PI * t / (TAPS - 1)));
		}
		for (int i = 0; i < TAPS; i++) h[i] /= sum;
	}
	memset(&rx, 0, sizeof rx);
	ngot = 0;
	double noise = sqrt(0.5 * pow(10, -cn / 10) * FS / 25000), phase = 0, f = 0, li = 1, lq = 0, mid = 0, acc = 0;
	unsigned nacc = 0;
	double t1 = (double)n1 * FS / 1600, total = t1 + (double)n2 * FS / baud2;
	int lead = FS / 10;
	for (int t = -lead; t < (int)total + FS / 10; t++) {
		double want = 0;
		if (t >= 0 && t < t1)
			want = syms1[(int)(t * 1600.0 / FS)] * 1600.0;
		else if (t >= t1 && t < total)
			want = syms2[(int)((t - t1) * baud2 / FS)] * 1600.0;
		f += (want - f) * 0.3;
		phase += 2 * M_PI * (f + offset) / FS;
		int k = ((t % TAPS) + TAPS) % TAPS;
		bool on = t >= 0 && t < total;
		z[k][0] = (on ? cos(phase) : 0) + noise * gauss();
		z[k][1] = (on ? sin(phase) : 0) + noise * gauss();
		if ((t + lead) % 3)
			continue;
		double i0 = 0, q0 = 0;
		for (int i = 0; i < TAPS; i++) {
			i0 += h[i] * z[(k - i + TAPS) % TAPS][0];
			q0 += h[i] * z[(k - i + TAPS) % TAPS][1];
		}
		double d = sign * atan2(q0 * li - i0 * lq, i0 * li + q0 * lq) * 32000 / (2 * M_PI) * gain;
		li = i0;
		lq = q0;
		if (follow > 0) {	// in steps, as the radio does
			acc += d;
			if (++nacc == 512) {
				mid += (acc / nacc - mid) * follow;
				acc = 0;
				nacc = 0;
			}
			d -= mid;
		}
		int16_t s = (int16_t)(d > 32767 ? 32767 : d < -32768 ? -32768 : d);
		if (flex_sample(&rx, s) && ngot < 16)
			strcpy(got[ngot++], rx.last.s);
	}
	for (unsigned i = 0; i < 400 && ngot < 16; i++)	// the pages still waiting
		if (flex_sample(&rx, 0))
			strcpy(got[ngot++], rx.last.s);
}

static bool has(const char *want)
{
	for (unsigned i = 0; i < ngot; i++)
		if (!strcmp(got[i], want))
			return true;
	return false;
}

int main(int argc, char **argv)
{
	(void)argv;
	static const page_t pages[] = {
		{ 1234567, T_ALPHA, "EA1NK: FLEX test page, 73" },
		{ 2002, T_NUM, "0123456789" },
		{ 777777, T_TONE, "" },
		{ 1100000, T_ALPHA, "Second page in another phase" },
	};
	uint32_t d;
	assert(flex_correct(encode(0x12345), &d) && d == 0x12345);
	assert(flex_correct(encode(0x12345) ^ 0x802u, &d) && d == 0x12345);
	assert(!flex_correct(encode(0x12345) ^ 0xE0u, &d));
	assert(flex_check(with_check(0x2A3B0)));
	for (unsigned m = 0; m < 4; m++)
		for (int sign = -1; sign <= 1; sign += 2) {
			frame(m, pages, 4, 3, 77);
			receive(sign, 30, 400);
			char w[4][80];
			snprintf(w[0], 80, "1234567 F%u EA1NK: FLEX test page, 73", m + 1);
			snprintf(w[1], 80, "0002002 F%u 0123456789", m + 1);
			snprintf(w[2], 80, "0777777 F%u ", m + 1);
			snprintf(w[3], 80, "1100000 F%u Second page in another phase", m + 1);
			if (argc > 1 || !(has(w[0]) && has(w[1]) && has(w[2]) && has(w[3]))) {
				printf("mode %u sign %d: %u pages, %u frames\n", m + 1, sign, ngot, rx.frames);
				for (unsigned i = 0; i < ngot; i++)
					printf("  '%s'\n", got[i]);
			}
			assert(rx.frames == 1 && rx.cycle == 3 && rx.frame == 77);
			assert(has(w[0]) && has(w[1]) && has(w[2]) && has(w[3]) && ngot == 4 && rx.bad == 0);
		}
	gain = 4.5;	// a strong signal (+-21600, as the radio gave): two of its samples overflow 16 bits (2026-12-23)
	for (unsigned m = 0; m < 4; m++) {
		frame(m, pages, 4, 3, 77);
		receive(1, 30, 0);
		assert(ngot == 4 && rx.bad == 0);
	}
	gain = 1.6;
	// The radio's middle follows a long run of one level: at 3200/4 the -3 of the empty words came within reach of -1,
	// and the levels after a run one step high, until the middle was followed from wider decisions (2026-12-23). Not
	// 6400/4: this model also moves its outer level, which real signals (the radio's and two recordings) don't
	follow = 0.6;
	for (unsigned m = 0; m < 3; m++) {
		frame(m, pages, 4, 3, 77);
		receive(-1, 30, 0);
		if (argc > 1)
			printf("middle following, mode %u: %u pages, %u damaged\n", m + 1, ngot, rx.bad);
		assert(ngot == 4 && rx.bad == 0);
	}
	follow = 0;
	srand(1);
	for (unsigned m = 0; m < 4; m++)
		for (int cn = 4; cn <= 20; cn += 4) {
			unsigned ok = 0;
			for (unsigned i = 0; i < 10; i++) {
				frame(m, pages, 4, 0, 1);
				receive(1, cn, 300);
				char w[80];
				snprintf(w, 80, "1234567 F%u EA1NK: FLEX test page, 73", m + 1);
				ok += has(w);
			}
			if (argc > 1)
				printf("mode %u, C/N %2d dB: %3u %%\n", m + 1, cn, ok * 10);
			assert(cn < 20 || ok >= 9);
		}
	memset(&rx, 0, sizeof rx);
	unsigned false_pages = 0;
	for (unsigned i = 0; i < 32000u * 300u; i++)
		false_pages += flex_sample(&rx, (int)(6000 * gauss()));
	assert(false_pages == 0);
	printf("FLEX: passed (state %zu bytes, %u frames and no page out of 5 min of noise)\n", sizeof rx, rx.frames);
	return 0;
}
