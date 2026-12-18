// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
// Bench signal for the radio's RDS alerts: two FM broadcast stations of one network as 8-bit IQ for hackrf_transfer.
// Only into a dummy load or a shielded set-up: transmitting in the broadcast band needs a license.
//
//   cc -O2 -o build/rds_bench tools/fork/rds_bench.c -lm
//   build/rds_bench build/rds.iq 98000 98800      write the signal for stations A and B (kHz)
//   build/rds_bench --check build/rds.iq 98000 98800     decode both stations from the file and list what they say
//
// Center (A + B) / 2, 2.28 Msps. The script, in seconds:
//    0 both normal            15 traffic news on A (TA)       30 normal
//   40 traffic news on B (TA there, EON 14A / 14B on A)      70 normal
//   85 alarm on A (PTY 31)   100 normal, end at 110
// With a fifth argument, ta, other or alarm, only that one for 60 s, on from 10 to 50: time to look at the screen.
// af: one program on both, each listing the other, 110 s. A fades at 10 s (B is the strong one) and returns at 60, when B fades.
// A plays a 400 Hz tone and B 1 kHz, so the ear tells which is heard.
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MPX	228000		// 4 samples a cycle of the 57 kHz subcarrier, 192 a bit
#define UP	10
#define RATE	(MPX * UP)
#define BIT	192
#define SECONDS	110
#define SPAN	(2 * BIT)	// half the length of a symbol's waveform
#define PI	3.14159265358979323846

enum { PI_A = 0xE2F1, PI_B = 0xE2F2 };

static uint16_t crc10(uint16_t v)
{
	uint32_t r = (uint32_t)v << 10;
	for (int i = 25; i >= 10; i--)
		if (r >> i & 1u)
			r ^= 0x5B9u << (i - 10);
	return (uint16_t)r;
}

typedef struct {
	uint16_t pi;
	const char *ps, *rt;
	double tone;
	uint8_t bits[104];
	int at;			// next bit
	unsigned group;
	int diff;
	float shape[2 * SPAN + BIT];	// the symbols' sum still to come
	double phase, audio;
} station_t;

static int khz_a, khz_b;
static const char *scene;	// NULL = the whole script
static int on(const char *name, double t, double from, double to)
{
	return scene == NULL ? t >= from && t < to : strcmp(scene, name) == 0 && t >= 10 && t < 50;
}
static int code(int khz) { return (khz - 87500) / 100; }

static void make_group(station_t *s, double t)
{
	int is_a = s->pi == PI_A;
	int ta_a = on("ta", t, 15, 30), ta_b = on("other", t, 40, 70), alarm = on("alarm", t, 85, 100);
	int ta = is_a ? ta_a : ta_b;
	int af = scene != NULL && strcmp(scene, "af") == 0;
	uint16_t common = (uint16_t)(0x0400 | (is_a && alarm ? 31 : 10) << 5), b, c, d;
	unsigned n = s->group++, seg = n / 2 % 4;
	int cprime = 0;
	if (n % 2 == 0) {				// 0A: the name and TA
		b = (uint16_t)(common | ta << 4 | 8 | seg);
		c = af ? (uint16_t)(225 << 8 | code(is_a ? khz_b : khz_a)) : 0xE0CD;
		d = (uint16_t)((uint8_t)s->ps[2 * seg] << 8 | (uint8_t)s->ps[2 * seg + 1]);
	} else if (is_a && n % 4 == 1 && !af) {		// A describes B
		unsigned k = n / 4 % 5;
		d = PI_B;
		if (k == 4) {				// 14B
			b = (uint16_t)(0xE800 | common | 0x10 | ta_b << 3);
			c = s->pi;
			cprime = 1;
		} else {
			static const uint8_t variant[4] = { 4, 5, 13, 13 };
			b = (uint16_t)(0xE000 | common | 0x10 | variant[k]);
			c = (uint16_t)(k == 0 ? 225 << 8 | code(khz_b) : k == 1 ? code(khz_a) << 8 | code(khz_b) : 10 << 11 | ta_b);
		}
	} else {					// 2A: the text, 32 characters
		unsigned at = n / 4 % 8;
		const char *p = s->rt + 4 * at;
		b = (uint16_t)(0x2000 | common | at);
		c = (uint16_t)((uint8_t)p[0] << 8 | (uint8_t)p[1]);
		d = (uint16_t)((uint8_t)p[2] << 8 | (uint8_t)p[3]);
	}
	const uint16_t w[4] = { af ? PI_A : s->pi, b, c, d };
	const uint16_t off[4] = { 0x0FC, 0x198, cprime ? 0x350 : 0x168, 0x1B4 };
	for (int k = 0; k < 4; k++) {
		uint32_t v = (uint32_t)w[k] << 10 | (crc10(w[k]) ^ off[k]);
		for (int i = 0; i < 26; i++)
			s->bits[26 * k + i] = v >> (25 - i) & 1u;
	}
}

static float wave[2 * SPAN + 1];	// one impulse through the standard's filter cos(pi f td / 4), |f| < 2 / td

static void make_wave(void)
{
	for (int i = -SPAN; i <= SPAN; i++) {
		double t = (double)i / BIT, sum = 0;
		for (int k = 0; k < 400; k++) {
			double f = (k + 0.5) / 200;
			sum += cos(PI * f / 4) * cos(2 * PI * f * t) / 200;
		}
		wave[i + SPAN] = (float)sum;
	}
}

// One MPX sample: the tone, the pilot and RDS, in Hz of deviation
static double mpx(station_t *s, long n)
{
	int in = (int)(n % BIT);
	if (in == 0) {
		memmove(s->shape, s->shape + BIT, sizeof(float) * 2 * SPAN);
		memset(s->shape + 2 * SPAN, 0, sizeof(float) * BIT);
		if (s->at == 0)
			make_group(s, (double)n / MPX);
		s->diff ^= s->bits[s->at];
		s->at = (s->at + 1) % 104;
		float a = s->diff ? 1.f : -1.f;
		for (int i = 0; i <= 2 * SPAN; i++) {
			s->shape[i] += i < 2 * SPAN + BIT ? a * wave[i] : 0;
			if (i + BIT / 2 < 2 * SPAN + BIT)
				s->shape[i + BIT / 2] -= a * wave[i];
		}
	}
	static const float sub[4] = { 0, 1, 0, -1 };
	double pilot = sin(2 * PI * (n % 12) / 12);
	return 30000 * sin(2 * PI * s->tone * (double)n / MPX) + 6750 * pilot + 4000 * s->shape[in] * sub[n % 4];
}

static int write_iq(const char *path)
{
	station_t s[2] = { { .pi = PI_A, .ps = "PRUEBA A", .rt = "Emisora A \x9A \x82 tono de 400 Hz     ", .tone = 400 },
		{ .pi = PI_B, .ps = "PRUEBA B", .rt = "Emisora B, tono de 1000 Hz      ", .tone = 1000 } };
	double off[2] = { (khz_a - khz_b) * 500.0, (khz_b - khz_a) * 500.0 }, last[2] = { 0, 0 };
	FILE *f = fopen(path, "wb");
	if (f == NULL)
		return perror(path), 1;
	make_wave();
	static int8_t out[2 * UP * 4096];
	size_t k = 0;
	int af = scene != NULL && strcmp(scene, "af") == 0;
	int seconds = scene == NULL || af ? SECONDS : 60;
	if (af)
		s[1].ps = s[0].ps;
	for (long n = 0; n < (long)seconds * MPX; n++) {
		double v[2] = { mpx(&s[0], n), mpx(&s[1], n) }, t = (double)n / MPX;
		double amp[2] = { af && t >= 10 && t < 60 ? 4 : 55, af && (t < 10 || t >= 60) ? 12 : 55 };
		if (af && t >= 70)
			amp[1] = 4;
		for (int u = 0; u < UP; u++) {
			double i = 0, q = 0;
			for (int j = 0; j < 2; j++) {
				double dev = last[j] + (v[j] - last[j]) * (u + 1) / UP;
				s[j].phase = fmod(s[j].phase + 2 * PI * (off[j] + dev) / RATE, 2 * PI);
				i += amp[j] * cos(s[j].phase);
				q += amp[j] * sin(s[j].phase);
			}
			out[k++] = (int8_t)lrint(i);
			out[k++] = (int8_t)lrint(q);
		}
		last[0] = v[0];
		last[1] = v[1];
		if (k == sizeof out) {
			fwrite(out, 1, k, f);
			k = 0;
		}
	}
	fwrite(out, 1, k, f);
	printf("center %d Hz, %d samples a second, %d s\n", (khz_a + khz_b) * 500, RATE, seconds);
	return fclose(f) != 0;
}

// --check: an FM demodulator and a block decoder of its own timing, so an error in the signal shows
static void check_station(FILE *f, double off)
{
	static float bitv[SECONDS * 1200];
	double li = 0, lq = 0, ph = 0, acc = 0, best = -1;
	long n = 0, nm = SECONDS * (long)MPX;
	float *m = calloc((size_t)nm, sizeof *m);
	int8_t iq[2 * UP];
	rewind(f);
	for (long k = 0; k < nm && fread(iq, 1, sizeof iq, f) == sizeof iq; k++, n++) {
		double i = 0, q = 0;
		for (int u = 0; u < UP; u++) {
			double c = cos(ph), s = sin(ph);
			i += iq[2 * u] * c + iq[2 * u + 1] * s;
			q += iq[2 * u + 1] * c - iq[2 * u] * s;
			ph = fmod(ph + 2 * PI * off / RATE, 2 * PI);
		}
		m[k] = (float)atan2(q * li - i * lq, i * li + q * lq);
		li = i;
		lq = q;
	}
	int bt = 0, bs = 0;
	for (int t0 = 0; t0 < BIT; t0 += 8)		// the bit clock and the subcarrier's phase: most energy
		for (int sp = 0; sp < 2; sp++) {
			double e = 0;
			for (long b = 100; b < 600; b++) {
				acc = 0;
				for (int i = 0; i < BIT; i++) {
					long at = b * BIT + t0 + i;
					acc += m[at] * ((at + sp) % 4 == 1 ? 1 : (at + sp) % 4 == 3 ? -1 : 0) * (i < BIT / 2 ? 1 : -1);
				}
				e += fabs(acc);
			}
			if (e > best)
				best = e, bt = t0, bs = sp;
		}
	long nb = n / BIT - 2;
	for (long b = 0; b < nb; b++) {
		acc = 0;
		for (int i = 0; i < BIT; i++) {
			long at = b * BIT + bt + i;
			acc += m[at] * ((at + bs) % 4 == 1 ? 1 : (at + bs) % 4 == 3 ? -1 : 0) * (i < BIT / 2 ? 1 : -1);
		}
		bitv[b] = (float)acc;
	}
	long groups = 0, bad = 0;
	int state = -1;
	char ps[9] = "        ", rt[33] = "                                ";
	for (long b = 1; b + 104 < nb;) {
		uint16_t w[4];
		static const uint16_t of[4] = { 0x0FC, 0x198, 0x168, 0x1B4 };
		int ok = 1;
		for (int k = 0; k < 4 && ok; k++) {
			uint32_t v = 0;
			for (int i = 0; i < 26; i++)
				v = v << 1 | (uint32_t)((bitv[b + 26 * k + i] > 0) != (bitv[b + 26 * k + i - 1] > 0));
			w[k] = (uint16_t)(v >> 10);
			uint16_t o = (uint16_t)((v & 0x3FF) ^ crc10(w[k]));
			ok = o == of[k] || (k == 2 && o == 0x350);
		}
		if (!ok) {
			bad += groups != 0;
			b++;
			continue;
		}
		groups++;
		unsigned type = w[1] >> 11;
		if (type == 0)
			ps[2 * (w[1] & 3)] = (char)(w[3] >> 8), ps[2 * (w[1] & 3) + 1] = (char)w[3];
		if (type == 4)
			for (int i = 0; i < 4; i++)
				rt[4 * (w[1] & 7) + i] = (char)(w[2 + i / 2] >> (i & 1 ? 0 : 8));
		static int eon;
		if (state < 0)
			eon = 0;
		if (type == 28 && (w[1] & 15) == 13)
			eon = w[2] & 1;
		if (type == 29)
			eon = w[1] >> 3 & 1;
		int now = (w[1] >> 5 & 31) | (type == 0 ? w[1] >> 4 & 1 : state < 0 ? 0 : state >> 5 & 1) << 5 | eon << 6;
		if (now != state)
			printf("  %6.1f s  PI %04X PTY %2d TA %d other network's TA %d\n", (double)b * BIT / MPX, w[0], now & 31,
			       now >> 5 & 1, now >> 6 & 1);
		state = now;
		b += 104;
	}
	printf("  %ld groups, %ld bits out of step, PS \"%s\"\n", groups, bad, ps);
	free(m);
}

int main(int argc, char **argv)
{
	int check = argc == 5 && strcmp(argv[1], "--check") == 0;
	khz_a = argc >= 4 ? atoi(argv[2 + check]) : 0;
	khz_b = argc >= 4 ? atoi(argv[3 + check]) : 0;
	if (argc == 5 && !check)
		scene = argv[4];
	if (argc > 5 || (scene != NULL && strcmp(scene, "ta") && strcmp(scene, "other") && strcmp(scene, "alarm") && strcmp(scene, "af")) ||
	    khz_b - khz_a < 500 || khz_b - khz_a > 1800 || khz_a < 87600 || khz_b > 107900 || khz_a % 100 || khz_b % 100) {
		fprintf(stderr, "usage: rds_bench OUT.iq A_KHZ B_KHZ [ta|other|alarm|af] (B 500 to 1800 above A, 87600 to 107900) | --check FILE.iq A_KHZ B_KHZ\n");
		return 2;
	}
	if (check) {
		FILE *f = fopen(argv[2], "rb");
		if (f == NULL)
			return perror(argv[2]), 1;
		printf("A (below the center)\n");
		check_station(f, (khz_a - khz_b) * 500.0);
		printf("B (above it)\n");
		check_station(f, (khz_b - khz_a) * 500.0);
		return fclose(f);
	}
	return write_iq(argv[1]);
}
