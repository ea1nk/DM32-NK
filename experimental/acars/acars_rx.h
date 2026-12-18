// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
// ACARS from the receiver's AM audio at 8 kHz: 2400 bit/s MSK, 2400 Hz for a bit like the one before, 1200 Hz for a change.
// The blocks are read by the Phase 2 build's decoder (data_rx.h). Its tone detection, which takes a difference of samples
// for the quadrature, doesn't stand the phase the radio's own audio filters turn the signal by (some 120 degrees, measured
// on a DM-32UV): here the audio goes through a real quadrature filter, centered on 1800 Hz, and each bit is told by the
// phase it gained since exactly one bit before.
#ifndef ACARS_RX_H
#define ACARS_RX_H

#include "data_rx.h"

#define ACARS_TAPS	7u

typedef struct {
	data_text_t last, work;
	dr_acars_t a;		// its lanes, lock and checks; xi, xq hold the late filter's last outputs
	int16_t x[ACARS_TAPS];
	uint8_t at;
} acars_rx_t;

static inline void acars_reset(acars_rx_t *r)
{
	memset(&r->a, 0, sizeof r->a);
	memset(r->x, 0, sizeof r->x);
	r->at = 0;
	r->work.len = 0;
	for (unsigned i = 0; i < 5; i++)
		r->a.lane[i].phase = (int)(2u * i);
}

// The bits, their five possible clocks and the start of a block, from the detector's output: as in dr_acars_sample
static inline void acars_soft(dr_acars_t *a, int dot, data_text_t *t, data_text_t *out)
{
	for (unsigned i = 0; i < 5; ++i) {
		dr_msk_t *m = &a->lane[i];
		// The five phases are staggered by 2/10 of a bit.
		m->phase += 3;
		if (m->phase < 10)
			continue;
		m->phase -= 10;
		int soft = (3 - m->phase) * dot + m->phase * a->soft;
		m->quality += (unsigned)(soft < 0 ? -soft : soft) - (m->quality >> 4);
		unsigned bit = (m->shift >> 31) ^ (soft < 0);
		m->shift = (m->shift >> 1) | (bit << 31);
		uint32_t sync = m->shift >> 8;
		if (!a->bytes && !a->bits && (sync == 0x011616 || sync == 0xfee9e9) &&
		    (!a->lock || m->quality > a->lane[a->lock - 1].quality)) {
			if (sync != 0x011616)
				m->shift = ~m->shift;
			a->lock = i + 1;
			a->crc = t->len = a->bcs = 0;
		} else if (a->lock == i + 1 && ++a->bits == 8) {
			a->bits = 0;
			dr_acars_byte(a, m->shift >> 24, t, out);
			if (!a->lock)
				a->bytes = 0;
		}
	}
	a->soft = dot;
}

static inline void acars_sample(acars_rx_t *r, int16_t x)
{
	// A 7-sample raised cosine times cos and sin of 1800 Hz, then the same a third of a sample later: with the three
	// samples kept, that one is a bit (10/3 samples) behind
	static const int16_t tap[4][ACARS_TAPS] = {
		{ -6, -95, 33, 256, 33, -95, -6 },
		{ 11, -31, -205, 0, 205, 31, -11 },
		{ 0, -63, -54, 223, 137, -97, -28 },
		{ 1, 10, -166, -114, 189, 97, -20 },
	};
	dr_acars_t *a = &r->a;
	r->x[r->at] = x;
	int out[4];
	for (unsigned f = 0; f < 4; f++) {
		int32_t sum = 0;
		for (unsigned k = 0, i = r->at; k < ACARS_TAPS; k++, i = i ? i - 1u : ACARS_TAPS - 1u)
			sum += r->x[i] * tap[f][k];
		out[f] = sum >> 12;	// 14 bits
	}
	r->at = (uint8_t)((r->at + 1u) % ACARS_TAPS);
	int dot = (out[0] * a->xi[a->pos] >> 3) + (out[1] * a->xq[a->pos] >> 3);
	a->xi[a->pos] = (int16_t)out[2];
	a->xq[a->pos] = (int16_t)out[3];
	a->pos = (a->pos + 1) % 3;
	acars_soft(a, dot, &r->work, &r->last);
}

#endif
