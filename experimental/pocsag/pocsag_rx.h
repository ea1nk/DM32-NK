// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
// POCSAG (ITU-R M.584) at 512, 1200 and 2400 bit/s, either way up, from the FM discriminator at 32 kHz. The code words
// are checked and repaired by the Phase 2 build's decoder (data_rx.h). Ahead of it, each rate has the average of one
// bit's samples, so noise counts for less; and a word past repair costs its own characters ("?"), not the message.
#ifndef POCSAG_RX_H
#define POCSAG_RX_H

#include "data_rx.h"

#define POCSAG_SYNC	0x7cd215d8u
#define POCSAG_IDLE	0x7a89c197u
#define POCSAG_HIST	16u	// the last samples at 8 kHz, a power of two: one bit of 512 bit/s

typedef struct {
	uint32_t word;
	int phase;		// in the bit, 0 - 7999: a bit ends at 8000
	int32_t sum;		// the last bit's samples together
	bool last;
} pocsag_clock_t;

typedef struct {
	data_text_t last, work;	// "NNNNNNN Fr text": the number, the function A - D, the rate 5, 1 or 2
	pocsag_clock_t clock[3];
	int16_t hist[POCSAG_HIST];
	int32_t dc, acc;	// dc: the middle level, 1/256
	uint8_t at, part;
	uint8_t lock, slot, bits, value, used, width;
	bool inverted, addressed, broken;
	uint16_t good, bad;	// messages whole, and with words past repair or cut short
	uint8_t words, lost;	// the message's words, and those past repair
	bool torn;
} pocsag_rx_t;

static inline void pocsag_reset(pocsag_rx_t *r)
{
	uint16_t good = r->good, bad = r->bad;
	data_text_t last = r->last;
	memset(r, 0, sizeof *r);
	r->last = last;
	r->good = good;
	r->bad = bad;
}

static inline void pocsag_end(pocsag_rx_t *r)
{
	if (!r->addressed)
		return;
	r->addressed = false;
	if (r->lost * 2u > r->words)	// more than half of it past repair: nothing to read, or noise
		return;
	if (r->torn)
		r->bad++;
	else
		r->good++;
	dr_publish(&r->last, &r->work);
}

static inline void pocsag_word(pocsag_rx_t *r, uint32_t w, unsigned rate)
{
	if (r->slot == 16) {
		r->slot = 0;
		if (!dr_repair(&w) || w != POCSAG_SYNC) {	// the transmission is over, or lost
			r->lock = 0;
			pocsag_end(r);
		}
		return;
	}
	unsigned slot = r->slot++;
	uint32_t heard = w;
	bool ok = dr_repair(&w);
	// Noise passes as a word with two bits repaired one time in four: an address may have one
	if (ok && !(w >> 31) && __builtin_popcount(w ^ heard) > 1 && w != POCSAG_IDLE)
		ok = false;
	if (ok && !(w >> 31)) {		// an address, or idle: the message before it is complete
		pocsag_end(r);
		if (w == POCSAG_IDLE)
			return;
		uint32_t number = (w >> 13) * 8u + slot / 2u;
		unsigned fn = (w >> 11) & 3u;
		r->addressed = true;
		r->torn = r->broken = false;
		r->words = r->lost = 0;
		r->width = fn == 0 ? 4 : 7;
		r->value = r->used = r->work.len = 0;
		for (uint32_t div = 1000000; div; div /= 10)
			dr_put(&r->work, '0' + number / div % 10u);
		dr_put(&r->work, ' ');
		dr_put(&r->work, 'A' + fn);
		dr_put(&r->work, rate == 512u ? '5' : rate == 1200u ? '1' : '2');
		dr_put(&r->work, ' ');
		return;
	}
	if (!r->addressed)
		return;
	r->torn |= !ok;
	r->words += r->words < 255u;
	r->lost += !ok && r->lost < 255u;
	for (int i = 30; i >= 11; i--) {
		r->value |= (uint8_t)((w >> i & 1u) << r->used++);
		r->broken |= !ok;
		if (r->used < r->width)
			continue;
		if (r->broken)
			dr_put(&r->work, '?');
		else if (r->width == 4)
			dr_put(&r->work, "0123456789*U -)("[r->value]);
		else if (r->value && r->value != 4 && r->value != 3)	// the fill and the end marks
			dr_put(&r->work, r->value);
		r->used = r->value = 0;
		r->broken = false;
	}
}

// One discriminator sample at 32 kHz
static inline void pocsag_sample(pocsag_rx_t *r, int x)
{
	static const uint16_t baud[3] = { 512, 1200, 2400 };
	static const uint8_t len[3] = { 15, 6, 3 };	// samples at 8 kHz averaged: just under a bit
	r->acc += x;
	if (++r->part < 4u)
		return;
	x = r->acc / 4;
	r->acc = r->part = 0;
	// The middle level follows quickly while looking for a start and slowly in a message, whose bits may lean to a side
	r->dc += (x * 256 - r->dc) >> (r->lock ? 11 : 8);
	for (unsigned i = 0; i < 3; i++) {
		pocsag_clock_t *c = &r->clock[i];
		c->sum += x - r->hist[(r->at + POCSAG_HIST - len[i]) % POCSAG_HIST];
		if (r->lock && r->lock != i + 1u)
			continue;
		bool high = c->sum > (r->dc >> 8) * len[i];
		unsigned rate = baud[i];
		if (high != c->last) {	// the average crosses the middle half a bit after an edge
			int e = c->phase - 4000;
			c->phase -= (e > 4000 ? e - 8000 : e < -4000 ? e + 8000 : e) / (r->lock ? 16 : 6);
		}
		c->last = high;
		c->phase += (int)rate;
		if (c->phase < 8000)
			continue;
		c->phase -= 8000;
		c->word = c->word << 1 | high;
		if (!r->lock) {
			uint32_t diff = c->word ^ POCSAG_SYNC;
			bool inverted = __builtin_popcount(diff) > 16;
			if (__builtin_popcount(inverted ? ~diff : diff) > 1)
				continue;
			r->inverted = inverted;
			r->lock = (uint8_t)(i + 1u);
			r->bits = r->slot = 0;
			r->addressed = false;
		} else if (++r->bits == 32) {
			r->bits = 0;
			pocsag_word(r, r->inverted ? ~c->word : c->word, rate);
		}
	}
	r->hist[r->at] = (int16_t)x;
	r->at = (uint8_t)((r->at + 1u) % POCSAG_HIST);
}

#endif
