// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Kristijonas Adomaitis and OnAir contributors (the FLEX layout, from OnAir-SDR's pager receiver)
// Copyright (c) 2026 EA1NK (this decoder, in integers, from the FM discriminator at 32 kHz)
// FLEX paging (Motorola's; no free specification exists: the layout is OnAir-SDR's, which follows the public descriptions
// and was checked there against real recordings): 1600/2, 3200/2, 3200/4 and 6400/4.
//
// A frame: sync 1 at 1600 baud, two levels (dotting, bit sync, the mode's code A, the marker 0xA6C6AAAA, code A and the
// marker's first half complemented), the frame information word (FIW, cycle and frame), sync 2 at the data rate, then 11
// blocks of 8 code words per phase (1, 2 or 4 phases interleaved symbol by symbol; with four levels the sign is one bit
// and the inner levels a second bit of 1). A code word is POCSAG's BCH(31,21), the 21 bits reversed. Sync bits: a 1 is
// the lower frequency; the FIW and the data go out the other way (a data 1 is the higher frequency).
//
// Pages come out one at a time (flex_page) as "CAPCODE Fm text": the capcode, F, the mode 1-4 (1600/2, 3200/2, 3200/4,
// 6400/4), and the text (numeric digits, characters, nothing for a tone page). Integers only, no state outside flex_rx_t
#ifndef FLEX_RX_H
#define FLEX_RX_H

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#define FLEX_MARKER	0xA6C6AAAAu
#define FLEX_WORDS	88u		// code words of one phase: 11 blocks of 8
#define FLEX_BITS	(FLEX_WORDS * 32u)
#define FLEX_TEXT	241u		// as data_text_t and RADIO_ACARS_TEXT
#define FLEX_RATE	16000u		// the working rate: the 32 kHz discriminator, two samples at a time

typedef struct {
	char s[FLEX_TEXT];
	uint8_t len;
	uint32_t sequence;
} flex_text_t;

typedef struct {
	// Bit clock of sync 1 and the FIW (1600 baud) and of the data (its baud), as POCSAG's: a phase in 16000 parts
	int32_t phase, sum, dc, amp;	// sum: the samples of the symbol so far; dc: the middle, 1/256; amp: the outer level, 1/16
	int32_t drift;			// in the data: how far the middle has moved since sync 2, from the decisions (1/16)
	int32_t prev;			// the first of the two samples added (32 bits: two strong samples overflow 16)
	uint8_t part, n;		// half samples, samples in the symbol
	uint8_t state, mode;		// FLEX_S_*, the mode (0-3) of the frame
	bool inverted, prev_high;
	uint64_t window;		// the last 64 sync bits
	uint32_t word;
	uint16_t count;			// bits or symbols of the current stage
	uint8_t cycle, frame;
	uint8_t data[4][FLEX_BITS / 8];	// the phases' transmitted bits, as they came
	// Decoding, one page at a time
	uint32_t f[FLEX_WORDS];		// the phase being read: its words, repaired and reversed (bit 21 set: past repair)
	uint8_t ph, phases, ai, vi, voff;
	bool reading;
	flex_text_t last;		// the page published last
	uint16_t good, bad;		// pages whole, and with a word past repair
	uint16_t frames;		// frames whose FIW passed
} flex_rx_t;

enum { FLEX_S_HUNT, FLEX_S_TAIL, FLEX_S_FIW, FLEX_S_SYNC2, FLEX_S_DATA };

// The modes: code A, baud, levels, phases
static const struct { uint16_t code, baud; uint8_t levels, phases; } flex_modes[5] = {
	{ 0x870C, 1600, 2, 1 }, { 0x7B18, 3200, 2, 2 }, { 0xB068, 1600, 4, 2 }, { 0xDEA0, 3200, 4, 4 },
	{ 0x4C7C, 3200, 4, 4 },	// a second code for 6400/4 some transmitters use
};

static inline void flex_reset(flex_rx_t *r)
{
	flex_text_t last = r->last;
	uint16_t good = r->good, bad = r->bad, frames = r->frames;
	memset(r, 0, sizeof *r);
	r->last = last;
	r->good = good;
	r->bad = bad;
	r->frames = frames;
}

// ---- The code word: POCSAG's BCH(31,21) and its parity. True: repaired (two wrong bits at most); data: the 21 bits
static inline uint32_t flex_rem31(uint32_t c)
{
	for (int i = 30; i >= 10; i--)
		if (c >> i & 1u)
			c ^= 0x769u << (i - 10);
	return c & 0x3FFu;
}

static inline bool flex_correct(uint32_t w, uint32_t *data)
{
	uint32_t c = w >> 1, s = flex_rem31(c);
	unsigned n = 0;
	if (s) {
		bool found = false;
		for (unsigned i = 0; i < 31 && !found; i++) {
			uint32_t si = flex_rem31(1u << i);
			if (si == s) {
				c ^= 1u << i;
				n = 1;
				found = true;
			}
			for (unsigned j = i + 1; j < 31 && !found; j++)
				if ((si ^ flex_rem31(1u << j)) == s) {
					c ^= (1u << i) | (1u << j);
					n = 2;
					found = true;
				}
		}
		if (!found)
			return false;
	}
	if ((w & 1u) != (uint32_t)__builtin_parity(c))
		n++;
	if (n > 2)
		return false;
	*data = c >> 10;
	return true;
}

static inline uint32_t flex_rev21(uint32_t v)
{
	uint32_t r = 0;
	for (unsigned i = 0; i < 21; i++)
		r |= (v >> i & 1u) << (20 - i);
	return r;
}

// The 4-bit check of the FIW, the block information word and the vector words: the nibbles and bit 20 sum to 0xF
static inline bool flex_check(uint32_t f)
{
	unsigned s = 0;
	for (unsigned i = 0; i < 20; i += 4)
		s += f >> i & 0xFu;
	return ((s + (f >> 20 & 1u)) & 0xFu) == 0xFu;
}

// ---- Text
static inline void flex_put(flex_text_t *t, char c)
{
	if (t->len < FLEX_TEXT - 1u) {
		t->s[t->len++] = c;
		t->s[t->len] = 0;
	}
}

static inline void flex_number(flex_text_t *t, uint32_t v)
{
	char d[10];
	unsigned n = 0;
	do d[n++] = (char)('0' + v % 10u); while ((v /= 10u) && n < 10u);
	while (n < 7u)
		d[n++] = '0';
	while (n)
		flex_put(t, d[--n]);
}

static inline bool flex_bit(const flex_rx_t *r, unsigned ph, unsigned i)
{
	return r->data[ph][i / 8u] >> (i % 8u) & 1u;
}

// The phase ph's words: de-interleaved 8 ways per block, repaired and reversed. False: no block information word
static inline bool flex_open(flex_rx_t *r, unsigned ph)
{
	for (unsigned blk = 0; blk < 11; blk++)
		for (unsigned w = 0; w < 8; w++) {
			uint32_t word = 0, d;
			for (unsigned j = 0; j < 32; j++)
				word = word << 1 | flex_bit(r, ph, blk * 256u + j * 8u + w);
			r->f[blk * 8u + w] = flex_correct(word, &d) ? flex_rev21(d) : 1u << 21;
		}
	uint32_t biw = r->f[0];
	if ((biw >> 21) || biw == 0 || biw == 0x1FFFFFu || !flex_check(biw))
		return false;
	r->ai = (uint8_t)((biw >> 8 & 3u) + 1u);
	r->voff = (uint8_t)(biw >> 10 & 0x3Fu);
	r->vi = r->voff;
	return r->voff >= r->ai && r->voff < FLEX_WORDS;
}

static inline bool flex_bad(uint32_t f) { return f >> 21; }

// The next page of the frame into r->last; false when there are no more
static inline bool flex_page(flex_rx_t *r)
{
	static const char digits[17] = "0123456789 U -][";
	while (r->reading) {
		if (r->ai >= r->voff || r->vi >= FLEX_WORDS) {	// this phase is done: the next one
			if (++r->ph >= r->phases)
				r->reading = false;
			else if (!flex_open(r, r->ph))
				r->ai = r->voff = 0;
			continue;
		}
		uint32_t a = r->f[r->ai];
		if (flex_bad(a) || a == 0 || a == 0x1FFFFFu) {
			r->ai++;
			r->vi++;
			continue;
		}
		bool lng = a < 0x8001u || a > 0x1E0000u;
		unsigned used = lng ? 2u : 1u;
		uint32_t cap = a - 0x8000u;
		if (lng) {	// two address words and two vector words
			if (r->ai + 1u >= r->voff || flex_bad(r->f[r->ai + 1u])) {
				r->ai += 2;
				r->vi += 2;
				continue;
			}
			cap = a + ((r->f[r->ai + 1u] ^ 0x1FFFFFu) << 15) + 0x1F9000u;
		}
		unsigned j = r->vi;
		r->ai += used;
		r->vi += used;
		uint32_t viw = r->f[j];
		if (flex_bad(viw) || !flex_check(viw))
			continue;	// a vector word that fails its check is not one
		bool has2 = lng && j + 1u < FLEX_WORDS && !flex_bad(r->f[j + 1u]);
		uint32_t viw2 = has2 ? r->f[j + 1u] : 0;
		unsigned type = viw >> 4 & 7u, start = viw >> 7 & 0x7Fu;
		bool damaged = false;
		flex_text_t t = { .len = 0 };
		flex_number(&t, cap);
		flex_put(&t, ' ');
		flex_put(&t, 'F');
		flex_put(&t, (char)('1' + r->mode));
		flex_put(&t, ' ');
		if (type == 2) {		// tone, or a short numeric page (3 digits, 5 more with a long address)
			if ((viw >> 7 & 3u) == 0) {
				for (unsigned sh = 9; sh <= 17; sh += 4)
					if ((viw >> sh & 0xFu) != 12u)
						flex_put(&t, digits[viw >> sh & 0xFu]);
				for (unsigned sh = 0; has2 && sh <= 16; sh += 4)
					if ((viw2 >> sh & 0xFu) != 12u)
						flex_put(&t, digits[viw2 >> sh & 0xFu]);
			}
		} else if (type == 5) {		// alphanumeric: a header word, then three 7-bit characters a word
			unsigned len = viw >> 14 & 0x7Fu;
			if (len < 1u || start >= FLEX_WORDS || (lng && len < 2u))
				continue;
			uint32_t hdr = lng ? viw2 : r->f[start];
			bool hok = lng ? has2 : !flex_bad(hdr);
			unsigned t1 = lng ? start : start + 1u, t2 = lng ? start + len - 2u : start + len - 1u;
			if (t2 >= FLEX_WORDS)
				t2 = FLEX_WORDS - 1u;
			damaged |= !hok;
			unsigned frag = hok ? hdr >> 11 & 3u : 3u;
			for (unsigned w = t1; w <= t2; w++) {
				uint32_t x = r->f[w];
				if (flex_bad(x)) {
					damaged = true;
					flex_put(&t, '?');
					continue;
				}
				for (unsigned k = (w == t1 && frag == 3u) ? 1u : 0u; k < 3; k++) {
					unsigned c = x >> (7u * k) & 0x7Fu;
					if ((c >= 0x20u && c < 0x7Fu) || c == 10u || c == 13u)
						flex_put(&t, c == 10u || c == 13u ? ' ' : (char)c);
				}
			}
		} else if (type == 3 || type == 4 || type == 7) {	// numeric: 4-bit digits across the words
			unsigned cnt = (viw >> 14 & 7u) + 1u, skip = type == 7 ? 10u : 2u, d = 0, nd = 0;
			for (unsigned k = 0; k < cnt; k++) {
				uint32_t x;
				if (lng && k == 0) {
					if (!has2) {
						damaged = true;
						continue;
					}
					x = viw2;
				} else {
					unsigned w = start + k - (lng ? 1u : 0u);
					if (w >= FLEX_WORDS || flex_bad(r->f[w])) {
						damaged = true;
						flex_put(&t, '?');
						continue;
					}
					x = r->f[w];
				}
				for (unsigned b = 0; b < 21; b++) {
					if (skip) {
						skip--;
						continue;
					}
					d |= (x >> b & 1u) << nd;
					if (++nd == 4u) {
						if (d != 12u)
							flex_put(&t, digits[d]);
						d = nd = 0;
					}
				}
			}
			while (t.len && t.s[t.len - 1u] == ' ')
				t.s[--t.len] = 0;
		} else if (type == 0) {
			flex_put(&t, '#');	// secure: not shown
		} else {
			continue;		// binary data and short instructions: their layout is not public
		}
		if (damaged)
			r->bad++;
		else
			r->good++;
		t.sequence = r->last.sequence + 1u;
		r->last = t;
		return true;
	}
	return false;
}

// ---- The receiver
static inline unsigned flex_baud(const flex_rx_t *r)
{
	return r->state >= FLEX_S_SYNC2 ? flex_modes[r->mode].baud : 1600u;
}

// A symbol: hard bits into the stage it belongs to. level: the symbol's value against the middle
static inline void flex_symbol(flex_rx_t *r, int32_t level)
{
	bool high = level > 0;
	switch (r->state) {
	case FLEX_S_HUNT: {
		r->window = r->window << 1 | (uint64_t)!high;	// sync: a 1 is the lower frequency
		for (unsigned m = 0; m < 5; m++) {
			uint64_t want = (uint64_t)flex_modes[m].code << 48 | (uint64_t)FLEX_MARKER << 16 |
					(uint16_t)~flex_modes[m].code;
			unsigned d = (unsigned)__builtin_popcountll(r->window ^ want);
			if (d <= 4u || d >= 60u) {
				r->inverted = d >= 60u;
				r->mode = (uint8_t)(m == 4 ? 3 : m);
				r->state = FLEX_S_TAIL;
				r->count = 0;
				return;
			}
		}
		return;
	}
	case FLEX_S_TAIL:	// the marker's first half complemented
		if (++r->count == 16u) {
			r->state = FLEX_S_FIW;
			r->count = 0;
			r->word = 0;
		}
		return;
	case FLEX_S_FIW: {
		bool bit = r->inverted ? !high : high;	// the data sense: a 1 is the higher frequency
		r->word = r->word << 1 | bit;
		if (++r->count < 32u)
			return;
		uint32_t d;
		if (!flex_correct(r->word, &d) || !flex_check(flex_rev21(d))) {
			r->state = FLEX_S_HUNT;
			r->window = 0;
			return;
		}
		uint32_t fiw = flex_rev21(d);
		r->cycle = (uint8_t)(fiw >> 4 & 15u);
		r->frame = (uint8_t)(fiw >> 8 & 127u);
		r->frames++;
		r->state = FLEX_S_SYNC2;
		r->count = 0;
		r->phase = 0;
		return;
	}
	case FLEX_S_SYNC2:	// dotting at the data rate, 25 ms: the outer level for four levels
		if (++r->count >= flex_modes[r->mode].baud / 40u) {
			r->state = FLEX_S_DATA;
			r->count = 0;
			r->drift = 0;
			memset(r->data, 0, sizeof r->data);
		}
		return;
	default: {
		const unsigned levels = flex_modes[r->mode].levels, phases = flex_modes[r->mode].phases;
		// The radio's FM path moves its middle slowly (a staircase over tens of ms, to the middle in a long run of one
		// symbol): each decision says where the symbol should have been, and the middle follows the difference
		int32_t v = (r->inverted ? -level : level) - r->drift / 16;
		bool a = v > 0, b = false;	// four levels: the sign, then whether it is an inner level
		int32_t outer = r->amp / 16;
		if (levels == 4) {
			int32_t mag = v < 0 ? -v : v;
			b = mag * 16 < r->amp * 2 / 3;
		}
		int32_t want = (a ? 1 : -1) * (b ? outer / 3 : outer), e = v - want;
		// A sixteenth of the difference a symbol, from sure decisions only (a wrong one would drag the middle further
		// the wrong way): within half the outer level, and never more than half of it. Four levels: within half a
		// step (a third of the outer level), and never more than the whole of it, as a long run of -3 (empty words) can
		// move the radio's middle that far; measured on the radio at 3200/4, a sixth stopped following there and the
		// levels after the run came out one step high
		if ((e < 0 ? -e : e) < outer / (levels == 4 ? 3 : 2)) {
			int32_t bound = outer * (levels == 4 ? 16 : 8);
			r->drift += e;
			if (r->drift > bound)
				r->drift = bound;
			else if (r->drift < -bound)
				r->drift = -bound;
		}
		unsigned pos = r->count;	// symbols so far
		unsigned per = phases / (levels == 4 ? 2u : 1u);	// symbols a bit time of every phase takes
		unsigned bitno = pos / per, first = (pos % per) * (levels == 4 ? 2u : 1u);
		if (bitno < FLEX_BITS) {
			r->data[first][bitno / 8u] |= (uint8_t)(a << (bitno % 8u));
			if (levels == 4)
				r->data[first + 1u][bitno / 8u] |= (uint8_t)(b << (bitno % 8u));
		}
		if (++r->count >= FLEX_BITS * per) {	// the frame is in: its pages, then hunt again
			r->state = FLEX_S_HUNT;
			r->window = 0;
			r->phases = (uint8_t)phases;
			r->ph = 0;
			r->reading = true;
			if (!flex_open(r, 0))
				r->ai = r->voff = 0;
		}
		return;
	}
	}
}

// One discriminator sample at 32 kHz. True: a page is waiting in r->last (call again with flex_page for the next)
static inline bool flex_sample(flex_rx_t *r, int x)
{
	if (r->reading && flex_page(r))
		return true;
	r->prev += x;
	if (++r->part < 2u)
		return false;
	x = r->prev / 2;
	r->prev = 0;
	r->part = 0;
	// The middle follows quickly while hunting and on sync 2's dotting, and stays put in the data: a phase's empty words
	// are long runs of one symbol, which would drag it
	if (r->state != FLEX_S_DATA)
		r->dc += (x * 256 - r->dc) >> (r->state == FLEX_S_HUNT || r->state == FLEX_S_SYNC2 ? 8 : 12);
	int32_t v = x - (r->dc >> 8);
	unsigned baud = flex_baud(r);
	unsigned span = FLEX_RATE / baud;	// samples a symbol takes: 10 or 5
	// The symbol's edges are where the phase wraps, its decision at the end: a change of rate (sync 2) falls on an edge.
	// Only the middle samples count (the edges are the neighbors')
	unsigned at = (unsigned)r->phase * span / FLEX_RATE;
	if (at >= span / 5u && at < span - span / 5u) {
		r->sum += v;
		r->n++;
	}
	// The clock follows the zero crossings: they should fall where the phase wraps
	bool high = v > 0;
	if (high != r->prev_high) {
		int32_t e = r->phase > (int32_t)FLEX_RATE / 2 ? r->phase - (int32_t)FLEX_RATE : r->phase;
		r->phase -= e / (r->state == FLEX_S_HUNT ? 4 : 8);
	}
	r->prev_high = high;
	r->phase += (int32_t)baud;
	if (r->phase < (int32_t)FLEX_RATE)
		return false;
	r->phase -= (int32_t)FLEX_RATE;
	int32_t level = r->n ? r->sum / r->n : v;
	r->sum = 0;
	r->n = 0;
	if (r->state == FLEX_S_SYNC2 || (r->state == FLEX_S_HUNT && level))	// the outer level, from the dotting
		r->amp += ((level < 0 ? -level : level) * 16 - r->amp) >> 4;
	flex_symbol(r, level);
	return false;
}

#endif
