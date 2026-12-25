// SPDX-License-Identifier: MIT
// Copyright (c) 2026 The RadioFoundry Authors
// Copyright (c) 2026 EA1NK (the AVLC frame kept whole, its addresses, and ACARS read from it)
// VDL Mode 2 reception from the FM discriminator at 32 kHz: D8PSK at 10.5 ksymbol/s, the header and its code, the
// interleaving, the scrambler and AVLC frames with their FCS (the demodulation is the Phase 2 build's, data_rx.h).
// A frame is then read as ETSI EN 301 841-2 5.2.4 lays it out: two 27-bit addresses (a type and a 24-bit ICAO or ground
// address) with their status bits, the control octet and the information field. ACARS carried in AVLC (the field
// starting 0xFF 0xFF 0x01) comes out as the ACARS screen keeps it: "ADDRESS LB text". No Reed-Solomon yet: a block with
// one bit wrong fails its FCS. Integers only, no state outside vdl2_rx_t
#ifndef VDL2_RX_H
#define VDL2_RX_H

#include <stdbool.h>
#include <stdint.h>
#include <string.h>

#define VDL2_RATE	32000u
#define VDL2_FRAME_MAX	255u	// an AVLC frame without its flags and FCS, as kept
#define VDL2_TEXT	241u	// as data_text_t and RADIO_ACARS_TEXT

typedef struct {
	int16_t hist[15];
	int sum;
	uint8_t pos, phase;
} vdl2_lane_t;

typedef struct {
	vdl2_lane_t lane[6];
	int gain, offset, error;
	uint32_t header;
	uint16_t pn, length, count;
	uint8_t lock, hbits;
	uint8_t raw[498];		// two 249-octet systematic rows; the parity octets come after all data
	uint8_t frame[VDL2_FRAME_MAX];	// the last good AVLC frame, flags and FCS removed
	uint16_t len;			// its octets, 0 none waiting
	uint16_t good, bad;		// frames with a right FCS, and blocks whose frames all failed
} vdl2_rx_t;

typedef struct {
	uint32_t src, dst;		// 24-bit addresses
	uint8_t src_type, dst_type;	// 1 aircraft, 4 and 5 ground station, 7 broadcast
	bool ground, response;		// the A/G and C/R status bits
	uint8_t control;
	const uint8_t *info;
	uint16_t info_len;
} vdl2_frame_t;

static inline int vdl2_abs(int x) { return x < 0 ? -x : x; }

static inline uint16_t vdl2_crc(uint16_t v, uint8_t b)
{
	v ^= b;
	for (unsigned i = 0; i < 8; ++i)
		v = (uint16_t)((v >> 1) ^ ((v & 1) ? 0x8408 : 0));
	return v;
}

static inline void vdl2_reset(vdl2_rx_t *r)
{
	memset(r, 0, sizeof *r);
	for (unsigned i = 0; i < 6; ++i)
		r->lane[i].phase = (uint8_t)(10 * i);
}

// Six symbol clocks searched at once: a fit of gain, polarity and offset on the training sequence's known steps
static void vdl2_train(vdl2_rx_t *v, vdl2_lane_t *p, unsigned lane)
{
	static const int8_t steps[15] = {3,2,4,0,1,-2,4,1,-1,2,-3,-2,-3,-1,3};
	int sum = 0, xy = 0;
	for (int i = 0; i < 15; ++i) {
		if (steps[i] == 4)
			continue;
		int x = p->hist[(p->pos + i) % 15];
		sum += x;
		xy += x * steps[i];
	}
	int gain = xy / 56, dc = sum / 13, unit = vdl2_abs(gain);
	if (unit < 12)
		return;
	int error = 0;
	for (int i = 0; i < 15; ++i) {
		int x = p->hist[(p->pos + i) % 15] - dc;
		error += steps[i] == 4 ? vdl2_abs(vdl2_abs(x) - 4 * unit) : vdl2_abs(x - steps[i] * gain);
		if (error > 6 * unit)
			return;
	}
	error = 256 * error / unit;
	if (v->lock && error >= v->error)
		return;
	v->lock = (uint8_t)(lane + 1);
	v->gain = gain;
	v->offset = dc;
	v->error = error;
	v->header = v->count = v->length = 0;
	v->pn = 0x6959;
}

// The header's length, its one error corrected (ICAO Annex 10 Vol III 6.4.3)
static bool vdl2_header(vdl2_rx_t *v)
{
	static const uint8_t columns[] = {12,28,18,10,26,6,14,30,17,25,21,13,3,19,11,27,7,23,15,31,1,2,4,8,16};
	unsigned syn = 0;
	for (unsigned i = 0; i < 25; ++i)
		if ((v->header >> i) & 1)
			syn ^= columns[i];
	if (syn) {
		unsigned i = 0;
		while (i < 25 && columns[i] != syn)
			++i;
		if (i == 25)
			return false;
		v->header ^= 1u << i;
	}
	unsigned length = (v->header >> 3) & 0x1ffff;
	if ((v->header & 7) || length < 104 || length > sizeof v->raw * 8)
		return false;
	v->length = (uint16_t)length;
	return true;
}

// The flag-delimited frames of a block, destuffed; the first with a right FCS is kept. True: one was
static bool vdl2_avlc(vdl2_rx_t *v)
{
	uint8_t window = 0, byte = 0, ones = 0, bits = 0, buf[VDL2_FRAME_MAX + 2];
	unsigned bytes = 0, since = 0;
	uint16_t crc = 0xffff;
	bool in = false, any = false;
	for (unsigned i = 0; i < v->length; ++i) {
		unsigned bit = (v->raw[i / 8] >> (i % 8)) & 1;
		unsigned old = window & 1;
		window = (uint8_t)((window >> 1) | (bit << 7));
		if (in && ++since > 8) {
			if (!old && ones == 5) {
				ones = 0;
			} else {
				ones = old ? ones + 1 : 0;
				if (ones > 5)
					in = false;
				byte = (uint8_t)((byte >> 1) | (old << 7));
				if (++bits == 8) {
					bits = 0;
					crc = vdl2_crc(crc, byte);
					if (bytes < sizeof buf)
						buf[bytes] = byte;
					++bytes;
				}
			}
		}
		if (window != 0x7e || i < 7)
			continue;
		if (in && !bits && bytes >= 11 && bytes <= sizeof buf && crc == 0xf0b8 && !any) {
			v->len = (uint16_t)(bytes - 2);
			memcpy(v->frame, buf, v->len);
			any = true;
		}
		in = true;
		since = bytes = bits = ones = 0;
		crc = 0xffff;
	}
	return any;
}

// One symbol: its three bits descrambled into the header, then the block. True: the block ended with a frame kept
static bool vdl2_symbol(vdl2_rx_t *v, int value)
{
	bool kept = false;
	int x = value - v->offset;
	if (v->gain < 0)
		x = -x;
	int unit = vdl2_abs(v->gain);
	int step = (vdl2_abs(x) + unit / 2) / unit;
	if (step > 4)
		step = 4;	// a deep amplitude null can make a half turn overshoot; no step exceeds half a turn
	if (x < 0)
		step = -step;
	unsigned index = (unsigned)step & 7;
	unsigned gray = index ^ (index >> 1);
	for (int i = 2; i >= 0; --i) {
		unsigned pn = (v->pn ^ (v->pn >> 14)) & 1;
		v->pn = (uint16_t)((v->pn >> 1) | (pn << 14));
		unsigned bit = ((gray >> i) & 1) ^ pn;
		if (v->hbits < 25) {
			v->header |= bit << v->hbits++;
			if (v->hbits == 25 && !vdl2_header(v))
				break;
			continue;
		}
		unsigned col = v->count / 8, pos = v->count % 8;
		unsigned n = (v->length + 7u) / 8u;
		if (n > 249) {
			unsigned last = n - 249;
			col = col < 2 * last ? col / 2 + (col % 2) * 249 : col - last;
		}
		if (!pos)
			v->raw[col] = 0;
		v->raw[col] |= (uint8_t)(bit << pos);
		if (++v->count == n * 8) {
			kept = vdl2_avlc(v);
			if (kept)
				v->good++;
			else
				v->bad++;
			break;
		}
	}
	if (v->hbits == 25 && (!v->length || v->count == ((v->length + 7u) & ~7u)))
		v->lock = v->hbits = 0;
	return kept;
}

// A discriminator sample. True: a frame is waiting in r->frame (r->len octets) until the next call
static bool vdl2_sample(vdl2_rx_t *v, int x)
{
	bool kept = false;
	for (unsigned i = 0; i < 6; ++i) {
		vdl2_lane_t *p = &v->lane[i];
		// 10500/32000 = 21/64. The central part of the discriminator's pulse, to limit adjacent-symbol leakage
		int lo = p->phase, hi = lo + 21;
		int weight = (hi < 58 ? hi : 58) - (lo > 6 ? lo : 6);
		if (weight > 0)
			p->sum += weight * x;
		if (hi < 64) {
			p->phase = (uint8_t)hi;
			continue;
		}
		int value = p->sum / 52;
		p->phase = (uint8_t)(hi - 64);
		p->sum = p->phase > 6 ? (p->phase - 6) * x : 0;
		p->hist[p->pos] = (int16_t)value;
		p->pos = (uint8_t)((p->pos + 1) % 15);
		if (v->lock == i + 1)
			kept = vdl2_symbol(v, value) || kept;
		else if (!v->hbits)
			vdl2_train(v, p, i);
	}
	return kept;
}

// A 27-bit address from its four octets (5.2.4.1: the first transmitted bit, bit 0 here, is the extension bit)
static inline uint32_t vdl2_address(const uint8_t *o, bool *status)
{
	uint32_t a = 0;
	for (unsigned j = 1; j <= 27; ++j) {
		unsigned octet = 3u - (j - 1) / 7u, bit = 7u - (j - 1) % 7u;	// da1 is octet 4's bit 8
		a |= (uint32_t)((o[octet] >> bit) & 1u) << (j - 1);
	}
	*status = (o[0] >> 1) & 1u;
	return a;
}

// The frame's fields; false: too short for its addresses and control octet
static inline bool vdl2_read(const uint8_t *frame, unsigned len, vdl2_frame_t *f)
{
	if (len < 9)
		return false;
	uint32_t d = vdl2_address(frame, &f->ground), s = vdl2_address(frame + 4, &f->response);
	f->dst = d & 0xFFFFFFu;
	f->dst_type = (uint8_t)(d >> 24);
	f->src = s & 0xFFFFFFu;
	f->src_type = (uint8_t)(s >> 24);
	f->control = frame[8];
	f->info = frame + 9;
	f->info_len = (uint16_t)(len - 9);
	return true;
}

static inline void vdl2_put(char *t, unsigned *n, unsigned c)
{
	if (*n < VDL2_TEXT - 1)
		t[(*n)++] = c >= 32 && c < 127 ? (char)c : ' ';
}

// ACARS in AVLC, as the ACARS screen keeps a message: the aircraft's 7 characters, the label's 2, the text between STX
// and ETX or ETB. False: not ACARS (an XID, a link frame, another protocol)
static inline bool vdl2_acars(const vdl2_frame_t *f, char out[VDL2_TEXT])
{
	const uint8_t *a = f->info;
	unsigned n = 0, len = f->info_len;
	if (len < 3 + 1 + 7 + 1 + 2 + 1 || a[0] != 0xFF || a[1] != 0xFF || a[2] != 0x01)
		return false;
	a += 3;
	len -= 3;
	for (unsigned i = 1; i <= 7; ++i)	// mode, then the 7-character address
		vdl2_put(out, &n, a[i] & 0x7F);
	vdl2_put(out, &n, ' ');
	vdl2_put(out, &n, a[9] & 0x7F);		// label, after the acknowledgment character
	vdl2_put(out, &n, a[10] & 0x7F);
	vdl2_put(out, &n, ' ');
	unsigned i = 12;			// after the block identifier
	if (i < len && (a[i] & 0x7F) == 0x02)
		i++;
	for (; i < len; i++) {
		unsigned c = a[i] & 0x7F;
		if (c == 0x03 || c == 0x17)
			break;
		vdl2_put(out, &n, c);
	}
	out[n] = 0;
	return true;
}

#endif
