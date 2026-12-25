// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Kristijonas Adomaitis and OnAir contributors (the batch builder, from OnAir-SDR's test_avroad_ermes.cpp)
// Copyright (c) 2026 EA1NK
// ERMES: the specification's code word examples, then simulated batches through a modulator, a noisy channel and an FM
// discriminator written for this test alone, into ermes_rx.h
//   cc -O2 -Wall -Wextra -Werror experimental/ermes/test_ermes_rx.c -lm -o build/test_ermes && build/test_ermes [-v]
#include "ermes_rx.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static uint32_t encode(uint32_t m)
{
	uint32_t w = (m & 0x3FFFFu) << 12;
	return w | ermes_rem(w);
}

static uint32_t words[1200];
static unsigned nwords;

static void push(uint32_t w) { words[nwords++] = w; }

typedef struct { uint32_t addr; unsigned cat; uint32_t data[40]; unsigned n; } msg_t;

static void alpha(msg_t *m, const char *t)
{
	uint8_t b[400];
	unsigned n = 0;
	for (; *t; t++)
		for (int i = 6; i >= 0; i--)
			b[n++] = (uint8_t)(*t >> i & 1);
	for (unsigned i = 0; i == 0 || n % 18u; i++)	// an EOM, then EOMs and a partial one to the word's end (5.5.4)
		b[n++] = 0x11u >> (6u - i % 7u) & 1u;
	m->n = 0;
	for (unsigned i = 0; i + 18 <= n; i += 18) {
		uint32_t v = 0;
		for (unsigned k = 0; k < 18; k++)
			v = v << 1 | b[i + k];
		m->data[m->n++] = v;
	}
}

static void digits(msg_t *m, const char *t)
{
	uint8_t b[400];
	unsigned n = 0;
	for (; *t; t++)
	{
		static const char set[] = "0123456789/ U-.%";	// ETS 300 133-2 table B.1
		unsigned v = (unsigned)(strchr(set, *t) - set);
		for (int i = 3; i >= 0; i--)
			b[n++] = (uint8_t)(v >> i & 1);
	}
	while (n % 18u)		// filled with spaces (1011)
		b[n] = n % 4u != 1u, n++;
	m->n = 0;
	for (unsigned i = 0; i + 18 <= n; i += 18) {
		uint32_t v = 0;
		for (unsigned k = 0; k < 18; k++)
			v = v << 1 | b[i + k];
		m->data[m->n++] = v;
	}
}

static int damage = -1;	// a message partition word (0: the first delimiter) sent past repair: three bits wrong

// One batch from its message partition's words (OnAir-SDR's builder): country 40, operator 2, area 5. ssn: its
// subsequence; total: 154 words, or 190 for a subsequence's last batch. Added to the words already built
static void batch_words(unsigned batchno, unsigned ssn, unsigned total, const uint32_t *addrs, unsigned na,
			const uint32_t *mw, unsigned n)
{
	unsigned start = nwords;
	push(ERMES_PREAMBLE);
	push(ERMES_SYNC);
	push(encode(40u << 11 | 2u << 8 | 5u << 2));
	push(encode(12u << 7 | ssn << 4 | batchno));
	push(encode(3u << 11 | 18u << 6 | 21u << 1));
	for (unsigned i = 0; i < na; i++)
		push(encode(addrs[i]));
	unsigned J = 9 - (4 + na) % 9;
	for (unsigned i = 0; i < J; i++)
		push(ERMES_APT);
	uint32_t m[200];
	unsigned nmw = 0;
	for (unsigned i = 0; i < n; i++)
		m[nmw++] = mw[i];
	if (damage >= 0)
		m[damage] ^= 7u << 13;
	while (nwords - start + nmw < total)
		m[nmw++] = ERMES_DELIM;
	while (nwords - start + nmw > total)
		nmw--;
	for (unsigned b = 0; b + 9 <= nmw; b += 9) {	// nine by thirty, by column
		uint32_t tx[9] = { 0 };
		unsigned k = 0;
		for (unsigned col = 0; col < 30; col++)
			for (unsigned row = 0; row < 9; row++, k++)
				if (m[b + row] >> (29 - col) & 1u)
					tx[k / 30] |= 1u << (29 - k % 30);
		for (unsigned i = 0; i < 9; i++)
			push(tx[i]);
	}
}

// A message's words, header first (fig. 10): eb, aii and vif as sent, then the OPID and AIF words, then its data
static unsigned msg_words(const msg_t *g, unsigned msgno, unsigned eb, unsigned aii, unsigned vif,
			  const uint32_t *extra, unsigned nx, uint32_t *out)
{
	unsigned n = 0;
	out[n++] = encode(g->addr >> 4);
	out[n++] = encode((g->addr & 0xFu) << 14 | msgno << 9 | eb << 8 | aii << 7 | vif);
	for (unsigned i = 0; i < nx; i++)
		out[n++] = encode(extra[i]);
	for (unsigned i = 0; i < g->n; i++)
		out[n++] = encode(g->data[i]);
	return n;
}

// One batch of messages, each between delimiters, in subsequence 3
static void batch(unsigned batchno, const uint32_t *addrs, unsigned na, const msg_t *msgs, unsigned nm)
{
	uint32_t m[200];
	unsigned nmw = 0;
	m[nmw++] = ERMES_DELIM;
	for (unsigned k = 0; k < nm; k++) {
		nmw += msg_words(&msgs[k], 1, 0, 0, msgs[k].cat << 4, NULL, 0, m + nmw);	// the VIF: category in bits 5-4
		m[nmw++] = ERMES_DELIM;
	}
	nwords = 0;
	batch_words(batchno, 3, batchno == 15 ? 190 : 154, addrs, na, m, nmw);
}

static double gauss(void)
{
	double u = (rand() + 1.0) / (RAND_MAX + 2.0), v = rand() / (double)RAND_MAX;
	return sqrt(-2 * log(u)) * cos(2 * M_PI * v);
}

static ermes_rx_t rx;
static double follow;	// the radio's FM path pulling its middle toward a long run: the part it moves every 16 ms, 0 none
static char got[16][ERMES_TEXT];
static unsigned ngot;

static void receive(int sign, double cn, double offset)
{
	enum { FS = 96000, TAPS = 61 };
	static const double level[4] = { -4687.5, -1562.5, 4687.5, 1562.5 };	// 00, 01, 10, 11
	static double h[TAPS], z[TAPS][2];
	if (h[TAPS / 2] == 0) {
		double sum = 0;
		for (int i = 0; i < TAPS; i++) {
			double t = i - TAPS / 2, w = 2 * 10000.0 / FS;
			sum += h[i] = (t == 0 ? w : sin(M_PI * w * t) / (M_PI * t)) * (0.54 + 0.46 * cos(2 * M_PI * t / (TAPS - 1)));
		}
		for (int i = 0; i < TAPS; i++) h[i] /= sum;
	}
	memset(&rx, 0, sizeof rx);
	ngot = 0;
	double noise = sqrt(0.5 * pow(10, -cn / 10) * FS / 25000), phase = 0, f = 0, li = 1, lq = 0, mid = 0, acc = 0;
	unsigned nacc = 0;
	double total = (double)nwords * 15 * FS / ERMES_BAUD;
	int lead = FS / 10;
	for (int t = -lead; t < (int)total + FS / 5; t++) {
		double want = 0;
		if (t >= 0 && t < total) {
			unsigned s = (unsigned)(t * (double)ERMES_BAUD / FS);
			want = level[words[s / 15] >> (28 - 2 * (s % 15)) & 3u];
		}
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
		double d = sign * atan2(q0 * li - i0 * lq, i0 * li + q0 * lq) * 32000 / (2 * M_PI) * 1.6;
		li = i0;
		lq = q0;
		if (follow > 0) {	// in steps, as the radio does (FLEX's test has the same model)
			acc += d;
			if (++nacc == 512) {
				mid += (acc / nacc - mid) * follow;
				acc = 0;
				nacc = 0;
			}
			d -= mid;
		}
		int16_t s = (int16_t)(d > 32767 ? 32767 : d < -32768 ? -32768 : d);
		if (ermes_sample(&rx, s) && ngot < 16)
			strcpy(got[ngot++], rx.last.s);
	}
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
	uint32_t info;
	assert(encode(1) == 0x1ACDu);			// the specification's examples
	assert(encode(0x3FFFF) == 0x3FFFFC4Bu);
	assert(ermes_decode(encode(0x12345) ^ (1u << 3) ^ (1u << 20), &info) && info == 0x12345);
	assert(!ermes_decode(encode(0x12345) ^ (1u << 3) ^ (1u << 20) ^ (1u << 28), &info));
	static const uint32_t addrs[] = { 1000, 200, 30 };
	msg_t m[2] = { { .addr = 0x2ABCD5 & 0x3FFFFF, .cat = 2 }, { .addr = 0x123454, .cat = 1 } };
	alpha(&m[0], "HELLO WORLD from ERMES \x7D");	// 0x7D: n with tilde in table B.3, Latin-1 0xF1 on the radio
	digits(&m[1], "0123-456/7.8%U90");
	char w0[80], w1[80];
	snprintf(w0, 80, "%07u E HELLO WORLD from ERMES \xF1", m[0].addr);
	snprintf(w1, 80, "%07u E 0123-456/7.8%%U90", m[1].addr);
	for (int sign = -1; sign <= 1; sign += 2)
		for (int off = -1500; off <= 1500; off += 1500) {
			batch(4, addrs, 3, m, 2);
			receive(sign, 30, off);
			if (argc > 1 || !(has(w0) && has(w1))) {
				printf("sign %d offset %d: %u batches, %u messages\n", sign, off, rx.batches, ngot);
				for (unsigned i = 0; i < ngot; i++)
					printf("  '%s'\n", got[i]);
			}
			assert(rx.batches == 1 && has(w0) && has(w1) && ngot == 2 && rx.bad_msgs == 0);
		}
	// A word past repair in the middle of a message: its characters show as '?', the ones after it are read
	damage = 4;
	batch(4, addrs, 3, m, 2);
	damage = -1;
	receive(1, 30, 0);
	char wd[80];
	snprintf(wd, 80, "%07u E HE????WORLD from ERMES \xF1", m[0].addr);
	if (argc > 1 || !has(wd))
		for (unsigned i = 0; i < ngot; i++)
			printf("damaged: '%s'\n", got[i]);
	assert(has(wd) && has(w1) && rx.bad_msgs == 1);
	static uint32_t many[139];	// initial addresses that leave one code block of message partition
	for (unsigned i = 0; i < 139; i++)
		many[i] = 5000u + i;
	uint32_t mw[200], ex[2];
	unsigned n;
	char w[ERMES_TEXT + 20];
	// A message carried on in the next batch (10.5): no delimiter between its parts, the second right after the
	// next batch's addresses
	msg_t c = { .addr = 0x0ABCDEu, .cat = 2 };
	alpha(&c, "RUNS INTO THE NEXT BATCH");
	n = 0;
	mw[n++] = ERMES_DELIM;
	n += msg_words(&c, 1, 0, 0, 2u << 4, NULL, 0, mw + n);
	mw[n++] = ERMES_DELIM;
	nwords = 0;
	batch_words(4, 3, 154, many, 139, mw, 9);		// its first eight words
	batch_words(5, 3, 154, many, 139, mw + 9, n - 9);	// the rest
	receive(1, 30, 0);
	snprintf(w, sizeof w, "%07u E RUNS INTO THE NEXT BATCH", c.addr);
	if (argc > 1 || !has(w))
		for (unsigned i = 0; i < ngot; i++)
			printf("carried on: '%s'\n", got[i]);
	assert(rx.batches == 2 && has(w) && ngot == 1 && rx.bad_msgs == 0);
	// The same through a path that moves its middle on long runs (the 139 small addresses are mostly one level): the
	// radio lost the first of these batches, until the middle was followed in the batch (2026-12-23)
	follow = 0.4;
	nwords = 0;
	batch_words(4, 3, 154, many, 139, mw, 9);
	batch_words(5, 3, 154, many, 139, mw + 9, n - 9);
	receive(1, 30, 0);
	follow = 0;
	if (argc > 1 || !has(w))
		printf("carried on, middle moving: %u batches, %u messages\n", rx.batches, ngot);
	assert(rx.batches == 2 && has(w) && ngot == 1);
	// Its first part missed (the radio lost that batch): the second is not taken for a message of its own
	nwords = 0;
	batch_words(5, 3, 154, many, 139, mw + 9, n - 9);
	receive(1, 30, 0);
	if (argc > 1 || ngot)
		for (unsigned i = 0; i < ngot; i++)
			printf("second part alone: '%s'\n", got[i]);
	assert(rx.batches == 1 && ngot == 0);
	// A long message in two parts (10.4): the AIF's category and link counter, the bits still to come; one page
	msg_t p1 = { .addr = 0x01F00Du, .cat = 2 }, p2 = p1;
	alpha(&p1, "PART ONE ");
	alpha(&p2, "AND TWO");
	n = 0;
	mw[n++] = ERMES_DELIM;
	ex[0] = 2u << 16 | (9u + 7u) * 7u;		// alphanumeric, 112 bits in all
	n += msg_words(&p1, 3, 0, 1, 0u << 4 | 8u, ex, 1, mw + n);	// AIT 000, first part, AIN 1000
	mw[n++] = ERMES_DELIM;
	n += msg_words(&m[1], 1, 0, 0, 1u << 4, NULL, 0, mw + n);	// another receiver's between them
	mw[n++] = ERMES_DELIM;
	ex[0] = 2u << 16 | 7u * 7u;			// the 49 bits left
	n += msg_words(&p2, 3, 0, 1, 1u << 4 | 8u, ex, 1, mw + n);	// AIT 001, the next part
	mw[n++] = ERMES_DELIM;
	nwords = 0;
	batch_words(4, 3, 154, addrs, 3, mw, n);
	receive(1, 30, 0);
	snprintf(w, sizeof w, "%07u E PART ONE AND TWO", p1.addr);
	if (argc > 1 || !has(w))
		for (unsigned i = 0; i < ngot; i++)
			printf("long: '%s'\n", got[i]);
	assert(has(w) && has(w1) && ngot == 2 && rx.bad_msgs == 0);
	// An external receiver (EB): the operator identity (13 bits, padded to a word) before the text; and transparent
	// data, in hexadecimal without its end marker
	msg_t e = { .addr = 0x00BEEFu, .cat = 2 }, t = { .addr = 0x00CAFEu, .cat = 3 };
	alpha(&e, "FROM ANOTHER NETWORK");
	t.data[0] = 0xDEADu << 2 | 2u;		// 16 bits of data, then a one and zeros
	t.n = 1;
	n = 0;
	mw[n++] = ERMES_DELIM;
	ex[0] = 0x1234u << 5;
	n += msg_words(&e, 1, 1, 0, 2u << 4, ex, 1, mw + n);
	mw[n++] = ERMES_DELIM;
	n += msg_words(&t, 1, 0, 0, 3u << 4, NULL, 0, mw + n);
	mw[n++] = ERMES_DELIM;
	nwords = 0;
	batch_words(4, 3, 154, addrs, 3, mw, n);
	receive(1, 30, 0);
	char wt[80];
	snprintf(w, sizeof w, "%07u E FROM ANOTHER NETWORK", e.addr);
	snprintf(wt, sizeof wt, "%07u E DEAD", t.addr);
	if (argc > 1 || !has(w) || !has(wt))
		for (unsigned i = 0; i < ngot; i++)
			printf("external, transparent: '%s'\n", got[i]);
	assert(has(w) && has(wt) && ngot == 2);
	// The long batch on another channel (4.1 fig. 3): on channel 3 a subsequence ends with O. Its message in the
	// last code blocks is read once a change of subsequence has shown which type is the last
	n = 0;
	for (unsigned i = 0; i < 9; i++)
		mw[n++] = ERMES_DELIM;
	n += msg_words(&m[1], 1, 0, 0, 1u << 4, NULL, 0, mw + n);
	mw[n++] = ERMES_DELIM;
	nwords = 0;
	batch_words(14, 1, 190, many, 139, mw, n);	// O, the last of subsequence 1: not known yet, read as 154
	batch_words(15, 2, 154, many, 139, mw, 9);	// P begins subsequence 2: O is the last type
	batch_words(14, 2, 190, many, 139, mw, n);	// O again: 190 words, its message read
	receive(1, 30, 0);
	if (argc > 1 || ngot != 1)
		for (unsigned i = 0; i < ngot; i++)
			printf("long batch: '%s'\n", got[i]);
	assert(has(w1) && ngot == 1);
	batch(15, addrs, 0, m, 0);	// a subsequence's last batch, 190 words, nothing in it
	receive(1, 30, 0);
	assert(rx.batches == 1 && ngot == 0);
	srand(1);
	for (int cn = 6; cn <= 22; cn += 4) {
		unsigned ok = 0;
		for (unsigned i = 0; i < 10; i++) {
			batch(4, addrs, 3, m, 2);
			receive(1, cn, 300);
			ok += has(w0);
		}
		if (argc > 1)
			printf("C/N %2d dB: %3u %%\n", cn, ok * 10);
		assert(cn < 22 || ok >= 9);
	}
	memset(&rx, 0, sizeof rx);
	unsigned false_msgs = 0;
	for (unsigned i = 0; i < 32000u * 300u; i++)
		false_msgs += ermes_sample(&rx, (int)(6000 * gauss()));
	assert(false_msgs == 0);
	printf("ERMES: passed (state %zu bytes, %u batches and no message out of 5 min of noise)\n", sizeof rx, rx.batches);
	return 0;
}
