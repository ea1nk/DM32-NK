// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
// The POCSAG transmitter against the receiver: pages built by pocsag_tx.h, sent as its baseband through a modulator, a
// noisy channel and an FM discriminator (the receiver test's), read back by pocsag_rx.h and compared with what was sent.
//   cc -O2 -Wall -Wextra -Werror -Iexperimental/data-rx experimental/pocsag/test_pocsag_tx.c -lm -o build/test_pocsag_tx && build/test_pocsag_tx
#pragma GCC diagnostic ignored "-Wunused-function"
#include "pocsag_rx.h"
#include "pocsag_tx.h"
#include <assert.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

static pocsag_tx_t tx;
static pocsag_rx_t rx;
static char heard[8][300];
static unsigned nheard;

static double gauss(void)
{
	double u = (rand() + 1.0) / (RAND_MAX + 2.0), v = rand() / (double)RAND_MAX;
	return sqrt(-2 * log(u)) * cos(2 * M_PI * v);
}

// The transmitter's baseband at fs (its counts: dev = 1000 is 4.5 kHz), modulated at 96 kHz, through noise (cn dB in
// 25 kHz) and a 9 kHz channel filter to a discriminator at 32 kHz, into the receiver. Every message published is kept
static void over_the_air(unsigned fs, double cn, double offset)
{
	enum { FS = 96000, TAPS = 61 };
	static double h[TAPS], z[TAPS][2];
	static int16_t bb[200000];
	if (h[TAPS / 2] == 0) {
		double sum = 0;
		for (int i = 0; i < TAPS; i++) {
			double t = i - TAPS / 2, w = 2 * 9000.0 / FS;
			sum += h[i] = (t == 0 ? w : sin(M_PI * w * t) / (M_PI * t)) * (0.54 + 0.46 * cos(2 * M_PI * t / (TAPS - 1)));
		}
		for (int i = 0; i < TAPS; i++) h[i] /= sum;
	}
	unsigned n = pocsag_tx_fill(&tx, bb, sizeof bb / sizeof *bb);
	assert(n < sizeof bb / sizeof *bb && n <= pocsag_tx_samples(&tx));
	memset(&rx, 0, sizeof rx);
	nheard = 0;
	double noise = sqrt(0.5 * pow(10, -cn / 10) * FS / 25000), phase = 0, li = 1, lq = 0;
	int lead = FS / 20, total = (int)((uint64_t)n * FS / fs) + FS / 10;
	data_text_t last = { 0 };
	for (int t = -lead; t < total; t++) {
		int k0 = t < 0 ? -1 : (int)((uint64_t)t * fs / FS);
		bool on = k0 >= 0 && k0 < (int)n;
		double f = on ? bb[k0] * 4.5 : 0;	// counts to Hz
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
		pocsag_sample(&rx, (int16_t)(d > 32767 ? 32767 : d < -32768 ? -32768 : d));
		if (rx.last.len && (rx.last.len != last.len || memcmp(rx.last.s, last.s, rx.last.len))) {
			last = rx.last;
			if (nheard < 8)
				snprintf(heard[nheard], sizeof heard[0], "%.*s", (int)last.len, last.s);
			nheard++;
		}
	}
}

static void expect(unsigned i, uint32_t ric, unsigned fn, unsigned rate, const char *text)
{
	char want[300];
	snprintf(want, sizeof want, "%07u %c%c %s", ric, 'A' + fn, rate == 512 ? '5' : rate == 1200 ? '1' : '2', text);
	if (i < nheard)	// a numeric page's last word is filled with spaces (2.1): not compared
		for (size_t n = strlen(heard[i]); n && heard[i][n - 1] == ' '; n--)
			heard[i][n - 1] = 0;
	if (i >= nheard || strcmp(heard[i], want))
		printf("want '%s'\n got  '%s' (%u heard)\n", want, i < nheard ? heard[i] : "", nheard);
	assert(i < nheard && !strcmp(heard[i], want));
}

int main(void)
{
	static const unsigned rates[] = { 512, 1200, 2400 }, fss[] = { 8000, 24000, 32000 };
	static const char text[] = "EA1NK: prueba POCSAG TX 1234, un mensaje largo con varias palabras de codigo. 73";
	assert(pocsag_tx_code(POCSAG_TX_IDLE >> 11) == POCSAG_TX_IDLE && pocsag_tx_code(POCSAG_TX_SYNC >> 11) == POCSAG_TX_SYNC);
	// The words of one page: the address in its frame, idle words before it, the batch filled, an idle word last
	pocsag_tx_reset(&tx);
	assert(pocsag_tx_page(&tx, 1234567, POCSAG_FN_D, "Hola") && pocsag_tx_close(&tx));
	assert(tx.words[14] == pocsag_tx_code((1234567u >> 3) << 2 | 3) && tx.words[13] == POCSAG_TX_IDLE);	// frame 7
	assert((tx.words[15] >> 31) && (tx.words[16] >> 31));	// "Hola" is 28 bits: two words, the second into the next batch
	assert(tx.n == 32 && tx.words[17] == POCSAG_TX_IDLE && tx.words[31] == POCSAG_TX_IDLE);
	// Limits
	pocsag_tx_reset(&tx);
	assert(!pocsag_tx_page(&tx, POCSAG_TX_RIC_MAX + 1, POCSAG_FN_D, "x") && !pocsag_tx_page(&tx, 1, 4, "x") && !pocsag_tx_close(&tx));
	assert(pocsag_tx_page(&tx, 7, POCSAG_FN_D, "") && tx.n == 15 && tx.words[14] == pocsag_tx_code(0 << 2 | 3));	// a tone page
	// A long text is cut to the room: the page still goes
	{
		char big[400];
		memset(big, 'x', sizeof big - 1);
		big[sizeof big - 1] = 0;
		pocsag_tx_reset(&tx);
		assert(pocsag_tx_page(&tx, 8, POCSAG_FN_D, big) && pocsag_tx_close(&tx) && tx.n == POCSAG_TX_WORDS);
		assert(tx.words[POCSAG_TX_WORDS - 1] == POCSAG_TX_IDLE);
	}
	// The bit stream: 576 reversals, the sync word, then the words
	pocsag_tx_reset(&tx);
	assert(pocsag_tx_page(&tx, 8, POCSAG_FN_A, "1") && pocsag_tx_close(&tx));
	pocsag_tx_start(&tx, 1200, 24000, 1000);
	for (unsigned i = 0; i < 576; i++)
		assert(pocsag_tx_bit(&tx) == (int)(~i & 1u));
	uint32_t w = 0;
	for (unsigned i = 0; i < 32; i++)
		w = w << 1 | (uint32_t)pocsag_tx_bit(&tx);
	assert(w == POCSAG_TX_SYNC);
	for (unsigned j = 0; j < 16; j++) {
		w = 0;
		for (unsigned i = 0; i < 32; i++)
			w = w << 1 | (uint32_t)pocsag_tx_bit(&tx);
		assert(w == tx.words[j]);
	}
	assert(pocsag_tx_bit(&tx) == -1);
	// Over the air: each rate at each sample rate, two pages in one transmission (alphanumeric and numeric), off frequency
	for (unsigned k = 0; k < 3; k++)
		for (unsigned f = 0; f < 3; f++) {
			pocsag_tx_reset(&tx);
			assert(pocsag_tx_page(&tx, 2000123 + k, POCSAG_FN_D, text));
			assert(pocsag_tx_page(&tx, 8, POCSAG_FN_A, "27193 (5-U)"));
			assert(pocsag_tx_close(&tx));
			pocsag_tx_start(&tx, rates[k], fss[f], 1000);
			over_the_air(fss[f], 35, f == 1 ? 1000 : 0);
			expect(0, 2000123 + k, POCSAG_FN_D, rates[k], text);
			expect(1, 8, POCSAG_FN_A, rates[k], "27193 (5-U)");
			assert(nheard == 2);
		}
	// Characters outside 7 bits become '?'; a function B page reads as text too
	pocsag_tx_reset(&tx);
	assert(pocsag_tx_page(&tx, 15, POCSAG_FN_B, "Ma\xc3\xb1" "ana") && pocsag_tx_close(&tx));
	pocsag_tx_start(&tx, 1200, 24000, 1000);
	over_the_air(24000, 35, 0);
	expect(0, 15, POCSAG_FN_B, 1200, "Ma??ana");
	// Weak signal at 1200 bit/s: still read at 12 dB
	pocsag_tx_reset(&tx);
	assert(pocsag_tx_page(&tx, 2000123, POCSAG_FN_D, text) && pocsag_tx_close(&tx));
	pocsag_tx_start(&tx, 1200, 24000, 1000);
	srand(3);
	over_the_air(24000, 12, 0);
	expect(0, 2000123, POCSAG_FN_D, 1200, text);
	printf("transmitter storage %zu bytes\n", sizeof tx);
	puts("POCSAG TX OK");
	return 0;
}
