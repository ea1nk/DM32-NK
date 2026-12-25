// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
// POCSAG (ITU-R M.584) at 512, 1200 and 2400 bit/s, either way up, from the FM discriminator at 32 kHz. The code words
// are checked and repaired by the Phase 2 build's decoder (data_rx.h). Ahead of it, each rate has the average of one
// bit's samples, so noise counts for less; and a word past repair costs its own characters ("?"), not the message.
// A word BCH can't repair gets a second try from how sure each bit was (soft repair, as OnAir-SDR's pager receiver does
// it, GPL-3.0); and a message heard again has its lost characters taken from the other copy.
#ifndef POCSAG_RX_H
#define POCSAG_RX_H

#include "data_rx.h"

#define POCSAG_SYNC	0x7cd215d8u
#define POCSAG_IDLE	0x7a89c197u
#define POCSAG_HIST	16u	// the last samples at 8 kHz, a power of two: one bit of 512 bit/s
#define POCSAG_SOFT_BITS	6u	// soft repair: the least sure bits it may flip, up to three of them
#define POCSAG_COPY_SAMPLES	(120u * 8000u)	// a copy of a message within 2 min (samples at 8 kHz) is the same message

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
	uint16_t rel[32];	// how sure each bit of the word coming in was: its distance from the middle level
	int32_t margin;		// the usual distance of a bit, 1/16
	uint16_t soft, copies;	// words the soft repair saved, and characters taken from another copy
	uint32_t age;		// samples at 8 kHz since the last message published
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
	// The same message again (its number, function, rate and length, within 2 min, and every character both copies
	// have alike): the characters one copy lost come from the other, and a copy that adds nothing is not listed again.
	// Two messages to one number differ somewhere and are left apart. Not a tone page: each one is an alert
	bool agree = r->age < POCSAG_COPY_SAMPLES && r->last.len == r->work.len && r->work.len > 11u &&
		     !memcmp(r->last.s, r->work.s, 11);
	unsigned known = 0;
	for (unsigned i = 11; agree && i < r->work.len; i++)
		if (r->work.s[i] != '?' && r->last.s[i] != '?') {
			known++;
			agree = r->work.s[i] == r->last.s[i];
		}
	if (agree && known > 0) {
		bool same = true, torn = false;
		for (unsigned i = 11; i < r->work.len; i++) {
			if (r->work.s[i] == '?' && r->last.s[i] != '?') {
				r->work.s[i] = r->last.s[i];
				r->copies++;
			}
			same &= r->work.s[i] == r->last.s[i];
			torn |= r->work.s[i] == '?';
		}
		if (same)
			return;
		r->torn = torn;
	}
	if (r->torn)
		r->bad++;
	else
		r->good++;
	r->age = 0;
	dr_publish(&r->last, &r->work);
}

// Soft repair of a word BCH could not repair (a Chase decoder): each choice of up to three of its least sure bits is
// flipped and the word repaired again; of the words found, the one whose changed bits were least sure wins. No bit as
// sure as 0.6 of the usual margin may change, so noise is not turned into a word
static inline bool pocsag_soft(uint32_t *w, const uint16_t rel[32], int32_t margin)
{
	uint32_t limit = (uint32_t)(margin > 0 ? margin : 0) * 6u / 160u;	// 0.6 of the margin (kept in 1/16)
	uint8_t pick[POCSAG_SOFT_BITS];
	unsigned n = 0;
	for (unsigned k = 0; k < 32; k++) {	// the least sure bits under the limit, least sure first
		if (rel[k] >= limit)
			continue;
		unsigned at = n < POCSAG_SOFT_BITS ? n++ : POCSAG_SOFT_BITS;
		while (at > 0 && rel[pick[at - 1]] > rel[k]) {
			if (at < POCSAG_SOFT_BITS)
				pick[at] = pick[at - 1];
			at--;
		}
		if (at < POCSAG_SOFT_BITS)
			pick[at] = (uint8_t)k;
	}
	uint32_t best = 0, cost = UINT32_MAX;
	for (unsigned m = 1; m < (1u << n); m++) {
		if (__builtin_popcount(m) > 3)
			continue;
		uint32_t t = *w;
		for (unsigned j = 0; j < n; j++)
			if (m >> j & 1u)
				t ^= 1u << (31u - pick[j]);	// bit k came k-th: the word's bit 31 - k
		if (!dr_repair(&t))
			continue;
		uint32_t c = 0, diff = t ^ *w;
		for (unsigned k = 0; k < 32 && c != UINT32_MAX; k++)
			if (diff >> (31u - k) & 1u)
				c = rel[k] < limit ? c + rel[k] : UINT32_MAX;
		if (c < cost) {
			cost = c;
			best = t;
		}
	}
	if (cost == UINT32_MAX)
		return false;
	*w = best;
	return true;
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
	if (!ok && r->addressed) {	// a message's word: try again from how sure each bit was; never for an address
		uint32_t t = heard;
		if (pocsag_soft(&t, r->rel, r->margin) && (t >> 31)) {
			w = t;
			ok = true;
			r->soft++;
		}
	}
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
	if (r->age < POCSAG_COPY_SAMPLES)
		r->age++;
	for (unsigned i = 0; i < 3; i++) {
		pocsag_clock_t *c = &r->clock[i];
		c->sum += x - r->hist[(r->at + POCSAG_HIST - len[i]) % POCSAG_HIST];
		if (r->lock && r->lock != i + 1u)
			continue;
		int32_t d = c->sum - (r->dc >> 8) * len[i];
		bool high = d > 0;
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
		} else {
			uint32_t m = (uint32_t)(d < 0 ? -d : d) / len[i];	// how sure this bit is
			r->rel[r->bits] = (uint16_t)(m > 65535u ? 65535u : m);
			r->margin += ((int32_t)m * 16 - r->margin) >> 6;
			if (++r->bits == 32) {
				r->bits = 0;
				pocsag_word(r, r->inverted ? ~c->word : c->word, rate);
			}
		}
	}
	r->hist[r->at] = (int16_t)x;
	r->at = (uint8_t)((r->at + 1u) % POCSAG_HIST);
}

#endif
