// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Kristijonas Adomaitis and OnAir contributors (ERMES as OnAir-SDR's decoder reads it)
// Copyright (c) 2026 EA1NK (this decoder, in integers, from the FM discriminator at 32 kHz)
// ERMES paging (ETSI ETS 300 133-4): 4-level FM at 3125 baud (+-4687.5 and +-1562.5 Hz, Gray coded), 169.4-169.8 MHz in
// 25 kHz channels. A batch: preamble and sync (30 bits each), the system information (SI, SI, SSI), the addresses up to
// the APT terminator and a code block boundary, then the messages in code blocks of nine 30-bit words interleaved by
// column, a delimiter word between messages; 154 code words a batch (190 for the last one of a subsequence). A code word
// is BCH(30,18) and corrects two wrong bits.
//
// No ERMES network is known to be on the air any more: OnAir-SDR's and this decoder are checked with simulated batches
// only. Messages come out one at a time (r->last) as "ADDRESS E text": the 22-bit address, E, and the text (digits,
// characters, nothing for a tone message). Integers only, no state outside ermes_rx_t
#ifndef ERMES_RX_H
#define ERMES_RX_H

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#define ERMES_PREAMBLE	0x08888888u	// 001000100010001000100010001000
#define ERMES_SYNC	0x2288282Au	// 100010100010000010100000101010 (ETS 300 133-4 5.2, SW1)
#define ERMES_APT	0x24E188E4u	// 100100111000011000100011100100
#define ERMES_DELIM	0x3579FBBBu	// 110101011110011111101110111011
#define ERMES_TEXT	241u		// as data_text_t and RADIO_ACARS_TEXT
#define ERMES_BAUD	3125u
#define ERMES_RATE	32000u

typedef struct {
	char s[ERMES_TEXT];
	uint8_t len;
	uint32_t sequence;
} ermes_text_t;

typedef struct {
	int32_t phase, sum, dc, amp;	// the symbol clock (32000 parts), the symbol's samples, the middle (1/256), the outer level (1/16)
	int32_t hdc;			// hunting: a quickly moving middle, for the clock only (1/256)
	int32_t drift;			// in a batch: how far the middle has moved since the preamble, from the decisions (1/16)
	uint8_t n;
	bool prev_high, inverted, active;
	uint64_t window;		// hunting: the last 30 symbols, 2 bits each
	int32_t level[30];		// and their values
	uint8_t at;
	uint32_t cur;			// the word coming in
	uint8_t nsym, stage, mstate, cat, total, blocks, row, nblk;
	uint8_t words, bad;		// words of the batch so far (preamble and sync count), damaged addresses
	uint8_t cbits;			// bits of the character or digit being read
	uint8_t unk;			// of the bits still to read, how many came in a word past repair
	bool cunk;			// the character being read has one of them
	bool apt;
	uint32_t blk[9];		// a code block: as received, then its nine words
	uint32_t hdr0, addr;
	ermes_text_t work, last;	// the message being read, and the one published last
	uint16_t batches, good, bad_msgs;
	uint8_t bno;			// the batch's type, from its system information (0 A ... 15 P)
	uint8_t ssn1, long1;		// the last batch's subsequence + 1, and the type + 1 of a subsequence's last batch (190
					// words; 0: not seen yet, P as on channel 1): it moves with the channel (4.1 fig. 3)
	bool carry;			// a message ran to the batch's end: it goes on after the next batch's addresses (10.5)
	bool dropped, flush;		// no next batch came for it; a long message's part waiting to be published
	uint16_t gap;			// symbols hunted since the batch with carry ended
	uint8_t msgno, eb, ait1;	// the message's number, external bit, and additional information type + 1 (0: none)
	uint8_t aiw, aifn;		// words of OPID and AIF after the header (5.5.2), and those read
	uint64_t aif;			// their bits
	uint16_t link, counted;		// long message: bits still to come as this part began (10.4), and the bits read in it
	uint8_t tbits;			// transparent data: bits of the hex digit being read
	ermes_text_t part;		// long message: the text so far, while its next part is awaited
	uint32_t part_addr, part_age;	// whose, and symbols since its last part
	uint8_t part_no, part_cat;
	bool part_on, part_bad;
} ermes_rx_t;

static inline void ermes_reset(ermes_rx_t *r)
{
	ermes_text_t last = r->last;
	uint16_t batches = r->batches, good = r->good, bad = r->bad_msgs;
	memset(r, 0, sizeof *r);
	r->last = last;
	r->batches = batches;
	r->good = good;
	r->bad_msgs = bad;
}

// ---- BCH(30,18): x^12 + x^11 + x^9 + x^7 + x^6 + x^3 + x^2 + 1
static inline uint32_t ermes_rem(uint32_t w)
{
	for (int i = 29; i >= 12; i--)
		if (w >> i & 1u)
			w ^= 0x1ACDu << (i - 12);
	return w & 0xFFFu;
}

static inline bool ermes_decode(uint32_t w, uint32_t *info)
{
	uint32_t s = ermes_rem(w);
	if (s) {
		bool found = false;
		for (unsigned i = 0; i < 30 && !found; i++) {
			uint32_t si = ermes_rem(1u << i);
			if (si == s) {
				w ^= 1u << i;
				found = true;
			}
			for (unsigned j = i + 1; j < 30 && !found; j++)
				if ((si ^ ermes_rem(1u << j)) == s) {
					w ^= (1u << i) | (1u << j);
					found = true;
				}
		}
		if (!found)
			return false;
	}
	*info = w >> 12;
	return true;
}

static inline void ermes_put(ermes_text_t *t, char c)
{
	if (t->len < ERMES_TEXT - 1u) {
		t->s[t->len++] = c;
		t->s[t->len] = 0;
	}
}

// ---- Messages
static inline void ermes_start(ermes_rx_t *r)
{
	r->work.len = 0;
	r->work.s[0] = 0;
	char d[8];
	uint32_t v = r->addr;
	for (int i = 6; i >= 0; i--, v /= 10u)
		d[i] = (char)('0' + v % 10u);
	for (unsigned i = 0; i < 7; i++)
		ermes_put(&r->work, d[i]);
	ermes_put(&r->work, ' ');
	ermes_put(&r->work, 'E');
	ermes_put(&r->work, ' ');
}

// ETS 300 133-2 table B.3, the GSM 7-bit alphabet, in the radio's Latin-1: '?' for the Greek letters and ESCAPE, a
// space for LF and CR. 0x11 (DC1) ends a message and isn't looked up
static const uint8_t ermes_alpha_low[32] = {
	'@', 0xA3, '$', 0xA5, 0xE8, 0xE9, 0xF9, 0xEC, 0xF2, 0xE7, ' ', 0xD8, 0xF8, ' ', 0xC5, 0xE5,
	'?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', 0xC6, 0xE6, 0xDF, 0xC9,
};

static inline char ermes_alpha(unsigned v)
{
	if (v < 32u)
		return (char)ermes_alpha_low[v];
	switch (v) {
	case 0x24: return (char)0xA4;	// currency sign
	case 0x40: return (char)0xA1;	// inverted exclamation mark
	case 0x5B: return (char)0xC4;
	case 0x5C: return (char)0xD6;
	case 0x5D: return (char)0xD1;
	case 0x5E: return (char)0xDC;
	case 0x5F: return (char)0xA7;	// section sign
	case 0x60: return (char)0xBF;	// inverted question mark
	case 0x7B: return (char)0xE4;
	case 0x7C: return (char)0xF6;
	case 0x7D: return (char)0xF1;
	case 0x7E: return (char)0xFC;
	case 0x7F: return (char)0xE0;
	default: return (char)v;
	}
}

// The 18 bits of a message word into the text, by its category: 1 numeric (4-bit digits, table B.1), 2 alphanumeric
// (7 bits, table B.3). A word past repair goes in as 18 unknown bits, so the characters after it keep their place
static inline void ermes_data(ermes_rx_t *r, uint32_t info)
{
	static const char digit[16] = { '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '/', ' ', 'U', '-', '.', '%' };
	if (r->cat == 1) {	// the digits run across the words: hdr0 carries the bits of one not yet complete
		for (int b = 17; b >= 0; b--) {
			r->hdr0 = r->hdr0 << 1 | (info >> b & 1u);	// hdr0 doubles as the bit carry here
			if (r->unk) {
				r->unk--;
				r->cunk = true;
			}
			if (++r->cbits == 4u) {
				ermes_put(&r->work, r->cunk ? '?' : digit[r->hdr0 & 0xFu]);
				r->counted += 4;
				r->cbits = 0;
				r->cunk = false;
			}
		}
	} else if (r->cat == 2) {
		for (int b = 17; b >= 0; b--) {
			r->hdr0 = r->hdr0 << 1 | (info >> b & 1u);
			if (r->unk) {
				r->unk--;
				r->cunk = true;
			}
			if (++r->cbits == 7u) {
				unsigned v = r->hdr0 & 0x7Fu;
				if (r->cunk)
					ermes_put(&r->work, '?');
				else if (v == 0x11u)	// end of message
					r->cat = 4;
				else
					ermes_put(&r->work, ermes_alpha(v));
				if (r->cat == 2)
					r->counted += 7;
				r->cbits = 0;
				r->cunk = false;
				if (r->cat != 2)
					break;
			}
		}
	} else if (r->cat == 3) {	// transparent data: in hexadecimal; its end (a one, then zeros) taken off at the end
		for (int b = 17; b >= 0; b--) {
			r->hdr0 = r->hdr0 << 1 | (info >> b & 1u);
			if (r->unk) {
				r->unk--;
				r->cunk = true;
			}
			r->counted++;
			if (++r->tbits == 4u) {
				ermes_put(&r->work, r->cunk ? '?' : "0123456789ABCDEF"[r->hdr0 & 0xFu]);
				r->tbits = 0;
				r->cunk = false;
			}
		}
	}
}

// A long message's part, published as it is: its next part did not come
static inline bool ermes_flush(ermes_rx_t *r)
{
	r->flush = false;
	if (!r->part_on)
		return false;
	r->part_on = false;
	r->bad_msgs++;
	r->part.sequence = r->last.sequence + 1u;
	r->last = r->part;
	return true;
}

// The message data begins. A long message's later part goes on from the text of the parts before it
static inline void ermes_begin(ermes_rx_t *r)
{
	r->hdr0 = 0;
	r->cbits = 0;
	r->tbits = 0;
	r->unk = 0;
	r->cunk = false;
	r->counted = 0;
	r->mstate = 2;
	if (r->ait1 == 2u || r->ait1 == 6u) {	// a later part (AIT 001, 101)
		if (r->part_on && r->part_addr == r->addr && r->part_no == r->msgno) {
			r->work = r->part;
			r->cat = r->part_cat;
		} else {			// its first part was not heard
			ermes_put(&r->work, '.');
			ermes_put(&r->work, '.');
			r->part_bad = true;
		}
	} else if (r->ait1 == 1u || r->ait1 == 7u) {	// a first part: an older one of the same receiver goes out
		if (r->part_on && r->part_addr == r->addr)
			r->flush = true;
	}
}

// A delimiter: the message read so far is finished. True: published
static inline bool ermes_end(ermes_rx_t *r)
{
	bool done = r->mstate == 2 || r->mstate == 3;	// 4: its header was past repair, nothing to show
	if (done) {
		if (r->cat == 1)	// the fill at the end: spaces (B.1's 1011, 5.5.4)
			while (r->work.len > 10u && r->work.s[r->work.len - 1u] == ' ')
				r->work.s[--r->work.len] = 0;
		if (r->cat == 3) {	// transparent data: the zeros after its end, then the one that marks it
			if (r->tbits) {	// the bits of a last, unfinished hex digit, as if zeros followed
				ermes_put(&r->work, "0123456789ABCDEF"[(r->hdr0 << (4u - r->tbits)) & 0xFu]);
				r->tbits = 0;
			}
			while (r->work.len > 10u && r->work.s[r->work.len - 1u] == '0')
				r->work.s[--r->work.len] = 0;
			char *c = &r->work.s[r->work.len - 1u];
			if (r->work.len > 10u && *c != '?') {
				unsigned v = (unsigned)(*c <= '9' ? *c - '0' : *c - 'A' + 10);
				v &= v - 1u;
				*c = "0123456789ABCDEF"[v];
				if (!v)
					r->work.s[--r->work.len] = 0;
			}
		}
		bool long_msg = r->ait1 == 1u || r->ait1 == 2u || r->ait1 == 6u || r->ait1 == 7u;
		if (long_msg && r->link > r->counted) {	// more parts to come: kept until the last (10.4)
			r->part = r->work;
			r->part_addr = r->addr;
			r->part_no = r->msgno;
			r->part_cat = r->cat == 4u ? 2u : r->cat;	// 4: alphanumeric after its EOM
			r->part_bad |= r->mstate == 3;
			r->part_on = true;
			r->part_age = 0;
			r->mstate = 0;
			return false;
		}
		if (long_msg)
			r->part_on = false;
		if (r->mstate == 3 || (long_msg && r->part_bad))
			r->bad_msgs++;
		else
			r->good++;
		if (long_msg)
			r->part_bad = false;
		r->work.sequence = r->last.sequence + 1u;
		r->last = r->work;
	}
	r->mstate = 0;
	return done;
}

// The next word of the code block in hand. True: a message was published
static inline bool ermes_row(ermes_rx_t *r)
{
	uint32_t c = r->blk[r->row++], info;
	if (__builtin_popcount(c ^ ERMES_DELIM) <= 2)
		return ermes_end(r);
	if (r->mstate == 4)		// a damaged header: the rest of this message is skipped
		return false;
	if (!ermes_decode(c, &info)) {
		if (r->mstate == 5) {
			r->mstate = 4;	// its OPID or AIF past repair: not shown
		} else if (r->mstate >= 2) {
			r->mstate = 3;	// published with what came, counted damaged; the rest still read
			r->unk = 18;
			ermes_data(r, 0);
		} else {
			r->mstate = 4;
		}
		return false;
	}
	if (r->mstate == 0) {
		r->hdr0 = info;
		r->mstate = 1;
	} else if (r->mstate == 1) {	// the header (fig. 10): local address, message number, EB, AII, VIF
		r->addr = (r->hdr0 << 4 | info >> 14) & 0x3FFFFFu;
		r->msgno = (uint8_t)(info >> 9 & 31u);
		r->eb = (uint8_t)(info >> 8 & 1u);
		int aif = 0;			// the AIF's bits; -1: nothing a display shows
		r->ait1 = 0;
		if (!(info >> 7 & 1u)) {
			r->cat = (uint8_t)(info >> 4 & 3u);	// the VIF (fig. 11): paging category in bits 5-4
		} else {
			unsigned ait = info >> 4 & 7u, ain = info & 15u;
			r->ait1 = (uint8_t)(ait + 1u);
			aif = ait == 0u || ait == 1u ? 18 : ait == 5u || ait == 6u ? 25 :	// long messages (5.5.1.2.1)
			      ait == 4u && ain == 2u ? 11 : -1;	// a character set (5.5.1.2.3); programming, CTAP: not shown
		}
		if (aif < 0) {
			r->mstate = 4;
			return false;
		}
		ermes_start(r);
		r->aiw = (uint8_t)((13u * r->eb + (unsigned)aif + 17u) / 18u);	// padded to whole words (5.5.2)
		r->aifn = 0;
		r->aif = 0;
		if (r->aiw)
			r->mstate = 5;
		else
			ermes_begin(r);
	} else if (r->mstate == 5) {	// the OPID and AIF: the category, and for a long message its link counter
		r->aif = r->aif << 18 | info;
		if (++r->aifn == r->aiw) {
			unsigned bits = 18u * r->aiw, off = 13u * r->eb;
			if (r->ait1)
				r->cat = (uint8_t)(r->aif >> (bits - off - (r->ait1 == 5u ? 11u : 2u)) & 3u);
			bool long_msg = r->ait1 == 1u || r->ait1 == 2u || r->ait1 == 6u || r->ait1 == 7u;
			r->link = long_msg ? (uint16_t)(r->aif >> (bits - off - 18u) & 0xFFFFu) : 0;
			ermes_begin(r);
		}
	} else {			// 2, or 3 after a word past repair
		ermes_data(r, info);
	}
	return false;
}

// ---- The batch, word by word
static inline void ermes_fail(ermes_rx_t *r)
{
	r->active = false;
	r->window = 0;
}

static inline void ermes_word(ermes_rx_t *r, uint32_t w)
{
	uint32_t info;
	r->words++;
	if (r->stage == 0) {		// SI, SI, SSI: the last one says whether this is a subsequence's last batch
		if (!ermes_decode(w, &info)) {
			ermes_fail(r);
			return;
		}
		if (r->words == 5u) {
			r->total = (uint8_t)(r->bno == (r->long1 ? r->long1 - 1u : 15u) ? 190u : 154u);
			r->stage = 1;
			r->apt = false;
			r->bad = 0;
		} else if (r->words == 4u) {	// SI 2 (fig. 5): FSI, cycle, subsequence (3 bits), batch type (4 bits)
			unsigned ssn = info >> 4 & 7u;
			r->bno = (uint8_t)(info & 0xFu);
			if (r->ssn1 && ssn + 1u != r->ssn1)	// a new subsequence: the type before this one was its last
				r->long1 = (uint8_t)(((r->bno + 15u) & 15u) + 1u);
			r->ssn1 = (uint8_t)(ssn + 1u);
		}
		return;
	}
	if (r->stage == 1) {		// addresses, then terminators up to a code block boundary
		if (__builtin_popcount(w ^ ERMES_APT) <= 2)
			r->apt = true;
		if (r->apt) {
			if ((r->words - 1u) % 9u == 0) {
				r->stage = 2;
				r->batches++;
				r->blocks = (uint8_t)((r->total - r->words) / 9u);
				r->nblk = 0;
				// Every message starts after a delimiter (5.5.5): a partition that doesn't belongs to a message whose
				// start was missed, skipped up to its delimiter (4)
				if (!r->carry)
					r->mstate = 4;
				r->carry = false;
				if (!r->blocks)
					ermes_fail(r);
			}
			return;
		}
		if (!ermes_decode(w, &info) && ++r->bad > 4u + r->words / 16u)	// 13 of 139 addresses at most
			ermes_fail(r);
		else if (r->words >= 145u)
			ermes_fail(r);
		return;
	}
	r->blk[r->nblk++] = w;		// a code block: nine words, interleaved by column
	if (r->nblk < 9u)
		return;
	uint32_t m[9] = { 0 };
	unsigned k = 0;
	for (unsigned i = 0; i < 9; i++)
		for (int b = 29; b >= 0; b--, k++)
			m[k % 9u] |= (r->blk[i] >> b & 1u) << (29u - k / 9u);
	memcpy(r->blk, m, sizeof m);
	r->row = 0;
	r->nblk = 0;
	if (--r->blocks == 0)
		r->active = false;	// the batch's last block, read before the next hunt
	r->stage = 3;			// its rows are read one at a time (ermes_sample)
}

// A symbol's value against the middle: its two bits (Gray: +outer 10, +inner 11, -inner 01, -outer 00)
static inline unsigned ermes_bits2(const ermes_rx_t *r, int32_t v)
{
	int32_t edge = r->amp * 2 / 3 / 16;
	if (v > 0)
		return v > edge ? 2u : 3u;
	return v < -edge ? 0u : 1u;
}

static inline void ermes_symbol(ermes_rx_t *r, int32_t level)
{
	if (r->part_on && ++r->part_age > 120u * ERMES_BAUD)	// a long message's next part: two minutes at most
		r->flush = true;
	if (r->active) {
		// The radio's FM path moves its middle on a long run of one level (many small addresses are mostly 00): each
		// decision within half a step of its level says where the middle went, as FLEX's receiver does
		int32_t v = (r->inverted ? -level : level) - r->drift / 16, outer = r->amp / 16;
		unsigned bits = ermes_bits2(r, v);
		int32_t want = (bits & 2u ? 1 : -1) * ((bits == 2u || bits == 0u) ? outer : outer / 3), e = v - want;
		if ((e < 0 ? -e : e) < outer / 3) {
			r->drift += e;
			if (r->drift > outer * 16)
				r->drift = outer * 16;
			else if (r->drift < -outer * 16)
				r->drift = -outer * 16;
		}
		r->cur = r->cur << 2 | bits;
		if (++r->nsym == 15u) {
			r->nsym = 0;
			uint32_t w = r->cur & 0x3FFFFFFFu;
			r->cur = 0;
			ermes_word(r, w);
		}
		return;
	}
	if (r->carry && ++r->gap > 2u * 190u * 15u) {	// no next batch for the message that ran on
		r->carry = false;
		r->dropped = true;
	}
	r->level[r->at] = level;
	r->at = (uint8_t)((r->at + 1u) % 30u);
	// The preamble's outer symbols (eight low, seven high) give the middle and the outer level; then all 30 symbols of
	// preamble and sync are compared, either way up
	int32_t mean = 0, mag = 0;
	for (unsigned i = 0; i < 15; i++)
		mean += r->level[(r->at + i) % 30u];
	mean = mean / 15;
	for (unsigned i = 0; i < 15; i++) {	// the preamble's symbols are all outer ones: their size is the outer level
		int32_t v = r->level[(r->at + i) % 30u] - mean;
		mag += v < 0 ? -v : v;
	}
	mag /= 15;
	if (mag < 200)
		return;
	static const uint64_t want = (uint64_t)ERMES_PREAMBLE << 30 | ERMES_SYNC;
	for (int sense = 0; sense < 2; sense++) {
		int32_t dc = mean + (sense ? -1 : 1) * mag / 15;	// the preamble's mean sits a fifteenth of the outer level low
		unsigned errs = 0;
		ermes_rx_t probe = { .amp = mag * 16 };
		for (unsigned i = 0; i < 30 && errs <= 2u; i++) {
			int32_t v = r->level[(r->at + i) % 30u] - dc;
			if (ermes_bits2(&probe, sense ? -v : v) != (unsigned)(want >> (2u * (29u - i)) & 3u))
				errs++;
		}
		if (errs <= 2u) {
			r->inverted = sense;
			r->dc = dc * 256;
			r->drift = 0;
			r->amp = probe.amp;
			r->active = true;
			r->stage = 0;
			r->words = 2;
			r->nsym = 0;
			r->cur = 0;
			if (!r->carry)
				r->mstate = 0;
			return;
		}
	}
}

// One discriminator sample at 32 kHz. True: a message is waiting in r->last
static inline bool ermes_sample(ermes_rx_t *r, int x)
{
	if (r->flush && ermes_flush(r))
		return true;
	if (r->dropped) {		// what came of the message that ran on, published damaged
		r->dropped = false;
		if (r->mstate == 2 || r->mstate == 3) {
			r->mstate = 3;
			r->link = 0;
			if (ermes_end(r))
				return true;
		}
		r->mstate = 0;
	}
	if (r->stage == 3) {		// the rows of the code block in hand, one message at a time
		while (r->row < 9u)
			if (ermes_row(r))
				return true;
		r->stage = r->active ? 2 : 0;
		if (!r->active) {	// the batch is over: a message without its closing delimiter goes on in the next
			r->carry = r->mstate != 0;
			r->gap = 0;
		}
	}
	// Hunting, the symbols are kept as they come (the preamble then gives the middle) and the clock uses a quickly
	// moving middle (a carrier offset moves the crossings); in a batch the middle stays as the preamble set it
	r->hdc += (x * 256 - r->hdc) >> 7;
	int32_t v = r->active ? x - (r->dc >> 8) : x;
	unsigned span = ERMES_RATE / ERMES_BAUD;	// 10.24 samples a symbol
	unsigned pos = (unsigned)r->phase * span / ERMES_RATE;
	if (pos >= span / 5u && pos < span - span / 5u) {
		r->sum += v;
		r->n++;
	}
	bool high = (r->active ? v : x - (r->hdc >> 8)) > 0;
	if (high != r->prev_high) {	// the zero crossings fall where the phase wraps
		int32_t e = r->phase > (int32_t)ERMES_RATE / 2 ? r->phase - (int32_t)ERMES_RATE : r->phase;
		r->phase -= e / (r->active ? 24 : 4);
	}
	r->prev_high = high;
	r->phase += (int32_t)ERMES_BAUD;
	if (r->phase < (int32_t)ERMES_RATE)
		return false;
	r->phase -= (int32_t)ERMES_RATE;
	int32_t level = r->n ? r->sum / r->n : v;
	r->sum = 0;
	r->n = 0;
	ermes_symbol(r, level);
	return false;
}

#endif
