// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
// POCSAG transmitter (ITU-R M.584-2 Annex 1): one or more pages to a number (RIC) with a function, as 32-bit code words
// (BCH(31,21) and even parity), in batches of a sync word and eight frames of two words, each address in the frame its
// number's three low bits choose, idle words where there is nothing to send, the preamble of 576 reversals ahead and
// an idle word last. Then the words as bits, most significant first, and the bits as a 2-level NRZ baseband (a 0 is the
// higher frequency, +deviation; a 1 the lower) with rounded edges, at any sample rate and bit rate. Integers only, no
// state outside pocsag_tx_t. The receiver's side is pocsag_rx.h
#ifndef POCSAG_TX_H
#define POCSAG_TX_H

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#define POCSAG_TX_SYNC		0x7cd215d8u
#define POCSAG_TX_IDLE		0x7a89c197u
#define POCSAG_TX_PREAMBLE	18u	// words of reversals: 576 bits, a batch and a word
#define POCSAG_TX_WORDS		96u	// payload words without the sync words: 80 alphanumeric characters are 28 words
#define POCSAG_TX_RIC_MAX	0x1fffffu	// 21 bits
#define POCSAG_TX_TEXT_MAX	(POCSAG_TX_WORDS * 20u / 7u)

enum { POCSAG_FN_A, POCSAG_FN_B, POCSAG_FN_C, POCSAG_FN_D };	// A is numeric, D alphanumeric (2.1, 2.2)

typedef struct {
	uint32_t words[POCSAG_TX_WORDS];	// the batches' payload, 16 a batch; the sync words go in when sent
	uint16_t n;		// words filled
	uint16_t at;		// sending: the next word, POCSAG_TX_PREAMBLE + n with the sync words counted is the end
	uint16_t sent;		// words sent, the preamble and sync words counted
	uint8_t bit;		// the next bit of the word being sent, 0 first
	uint32_t cur;		// the word being sent
	bool done;
	// the baseband
	uint32_t rate, fs;	// bit/s and samples/s
	uint32_t phase;		// the bit clock, in samples/s
	int level, target, dev;	// the current, the wanted and the full-deviation level, in the modem's counts
	uint8_t edge;		// the edge's time constant: level moves (target - level) >> edge a sample
} pocsag_tx_t;

// 21 bits to a code word: BCH(31,21) with x^10 + x^9 + x^8 + x^6 + x^5 + x^3 + 1, then the even parity bit (1.4)
static inline uint32_t pocsag_tx_code(uint32_t w)
{
	uint32_t r = w << 11, v = r;
	for (int i = 31; i > 10; i--)
		if (v >> i & 1u)
			v ^= 0xed200000u >> (31 - i);
	r |= v;
	return r | (uint32_t)__builtin_parity(r);
}

static inline void pocsag_tx_reset(pocsag_tx_t *t)
{
	memset(t, 0, sizeof *t);
}

static inline bool pocsag_tx_put(pocsag_tx_t *t, uint32_t w)
{
	if (t->n >= POCSAG_TX_WORDS)
		return false;
	t->words[t->n++] = w;
	return true;
}

// A page added to the transmission: the address in its frame of the current or the next batch (idle words up to it),
// then the text as message words. A numeric function (0, A) takes the numeric set (2.1: digits, space, hyphen, U,
// brackets; any other character becomes a space); the others take 7-bit characters, a byte over 127 becomes '?'. False
// (and nothing added): the number over 21 bits, or no room; the text is cut to what fits
static inline bool pocsag_tx_page(pocsag_tx_t *t, uint32_t ric, unsigned fn, const char *text)
{
	static const char numeric[] = "0123456789*U -)(";
	if (ric > POCSAG_TX_RIC_MAX || fn > 3)
		return false;
	unsigned width = fn == POCSAG_FN_A ? 4 : 7, len = (unsigned)strlen(text), frame = (ric & 7u) * 2u;
	unsigned words = (len * width + 19u) / 20u, slot = t->n % 16u, lead = frame >= slot ? frame - slot : 16u - slot + frame;
	unsigned room = POCSAG_TX_WORDS - t->n;
	if (room < lead + 1u)
		return false;
	if (room - lead - 1u < words) {		// the text cut to the words that fit
		words = room - lead - 1u;
		len = words * 20u / width;
	}
	uint16_t keep = t->n;
	for (unsigned i = 0; i < lead; i++)
		pocsag_tx_put(t, POCSAG_TX_IDLE);
	pocsag_tx_put(t, pocsag_tx_code((ric >> 3) << 2 | fn));
	uint32_t data = 0;
	unsigned k = 0, total = len * width;
	for (unsigned i = 0; i < total || k; i++) {
		unsigned c = 0;	// the fill: null characters, which may be partial (2.2); spaces in the numeric set
		if (i < total) {
			c = (unsigned char)text[i / width];
			if (width == 4) {
				const char *p = c ? strchr(numeric, (int)c) : NULL;
				c = p ? (unsigned)(p - numeric) : 12u;
			} else if (c > 127u) {
				c = '?';
			}
		} else if (width == 4) {
			c = 12;
		}
		data = data << 1 | (c >> (i % width) & 1u);	// each character's bit 1 first (2.1, 2.2)
		if (++k == 20) {
			if (!pocsag_tx_put(t, 1u << 20 | data)) {
				t->n = keep;
				return false;
			}
			t->words[t->n - 1] = pocsag_tx_code(t->words[t->n - 1]);
			data = k = 0;
		}
	}
	return true;
}

// The transmission closed: the batch filled with idle words, and one more batch of them when the last word was not idle
// (1.2: the last word of a transmission is an idle word, and it ends the message). False: no page in it
static inline bool pocsag_tx_close(pocsag_tx_t *t)
{
	if (t->n == 0)
		return false;
	if (t->words[t->n - 1] != POCSAG_TX_IDLE && t->n % 16u == 0 && !pocsag_tx_put(t, POCSAG_TX_IDLE))
		t->words[t->n - 1] = POCSAG_TX_IDLE;	// no room for another batch: the last message word gives way
	while (t->n % 16u)
		pocsag_tx_put(t, POCSAG_TX_IDLE);
	return true;
}

// The next bit to send, most significant first; -1 once the transmission is over
static inline int pocsag_tx_bit(pocsag_tx_t *t)
{
	if (t->done)
		return -1;
	if (t->bit == 0) {
		if (t->sent < POCSAG_TX_PREAMBLE) {
			t->cur = 0xaaaaaaaau;
		} else if (t->at >= t->n) {
			t->done = true;
			return -1;
		} else {
			unsigned k = (unsigned)(t->sent - POCSAG_TX_PREAMBLE) % 17u;	// a batch sent is 17 words
			t->cur = k == 0 ? POCSAG_TX_SYNC : t->words[t->at++];
		}
		t->sent++;
	}
	int b = (int)(t->cur >> (31u - t->bit) & 1u);
	t->bit = (uint8_t)((t->bit + 1u) % 32u);
	return b;
}

// The baseband set up: rate bit/s at fs samples/s, dev the level of the full deviation (4.5 kHz) in the modem's counts.
// The edges take about a quarter of a bit
static inline void pocsag_tx_start(pocsag_tx_t *t, uint32_t rate, uint32_t fs, int dev)
{
	t->rate = rate;
	t->fs = fs;
	t->dev = dev;
	t->phase = fs;		// the first sample takes the first bit
	t->level = t->target = 0;
	unsigned spb = fs / rate;
	t->edge = spb >= 32u ? 3 : spb >= 12u ? 2 : spb >= 6u ? 1 : 0;
	t->at = t->sent = t->bit = 0;
	t->done = false;
}

// Baseband samples into out; the count written, under n once the bits are over (the level then eases back to zero)
static inline unsigned pocsag_tx_fill(pocsag_tx_t *t, int16_t *out, unsigned n)
{
	unsigned i = 0;
	for (; i < n; i++) {
		t->phase += t->rate;
		if (t->phase >= t->fs) {
			t->phase -= t->fs;
			int b = pocsag_tx_bit(t);
			if (b < 0) {
				if (t->level == 0)
					break;
				t->target = 0;
			} else {
				t->target = b ? -t->dev : t->dev;
			}
		}
		t->level += (t->target - t->level) >> t->edge;
		if (t->edge && t->target != t->level && (t->target - t->level) >> t->edge == 0)
			t->level = t->target;
		out[i] = (int16_t)t->level;
	}
	return i;
}

// The whole transmission's samples, for a caller that wants the count first: the words' bits plus the edges' tail
static inline uint32_t pocsag_tx_samples(const pocsag_tx_t *t)
{
	uint32_t words = POCSAG_TX_PREAMBLE + t->n + (t->n + 15u) / 16u;
	return (uint32_t)((uint64_t)words * 32u * t->fs / t->rate) + t->fs / 100u;
}

#endif
