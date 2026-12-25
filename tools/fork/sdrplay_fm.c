// SPDX-License-Identifier: MIT
// Copyright (c) 2026 EA1NK
// Receive-only capture with an SDRplay API receiver (RSP1 and its clones) for checking narrow FSK transmitters:
// records around a frequency, finds the signal there, demodulates it and writes the frequency deviation as 48 kHz
// s16 (10 counts per Hz), which dsdccx reads. Prints the carrier's offset and the deviation.
//
//   cc -arch x86_64 -O2 -I/opt/local/include		# the arch of the installed SDRplay library
//      -o /tmp/sdrplay_fm tools/fork/sdrplay_fm.c -L/opt/local/lib -lsdrplay_api -lm
//   sdrplay_fm <MHz> <seconds> <out.raw> [gain reduction dB, 20 to 59, default 30]
//
// The samples are kept in <out.raw>.iq; with 0 seconds they are read back from it instead of recorded.
#include <complex.h>
#include <math.h>
#include <sdrplay_api.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

#define FS	3072000.0
#define DECIM	8
#define RATE	(FS / DECIM)		// 384 kHz from the receiver
#define OUT	48000.0
#define OFFSET	50000.0			// tuned this far below, away from the DC spike
#define TAPS	1023

static float complex *iq;
static size_t got, cap;

static void stream(short *xi, short *xq, sdrplay_api_StreamCbParamsT *p, unsigned n, unsigned reset, void *ctx)
{
	(void)p;
	(void)reset;
	(void)ctx;
	for (unsigned i = 0; i < n && got < cap; i++)
		iq[got++] = (xi[i] + I * xq[i]) / 32768.0f;
}

static void event(sdrplay_api_EventT id, sdrplay_api_TunerSelectT tuner, sdrplay_api_EventParamsT *p, void *ctx)
{
	(void)id;
	(void)tuner;
	(void)p;
	(void)ctx;
}

#define TRY(x) do { sdrplay_api_ErrT e = (x); if (e != sdrplay_api_Success) { \
	fprintf(stderr, "%s: %s\n", #x, sdrplay_api_GetErrorString(e)); exit(1); } } while (0)

static void record(double hz, double seconds, int reduction)
{
	sdrplay_api_DeviceT dev[6];
	sdrplay_api_DeviceParamsT *par;
	sdrplay_api_CallbackFnsT cb = { .StreamACbFn = stream, .EventCbFn = event };
	unsigned n = 0;
	float version;

	TRY(sdrplay_api_Open());
	TRY(sdrplay_api_ApiVersion(&version));
	TRY(sdrplay_api_LockDeviceApi());
	TRY(sdrplay_api_GetDevices(dev, &n, 6));
	if (n == 0) {
		fprintf(stderr, "no receiver found\n");
		sdrplay_api_UnlockDeviceApi();
		sdrplay_api_Close();
		exit(1);
	}
	TRY(sdrplay_api_SelectDevice(&dev[0]));
	TRY(sdrplay_api_UnlockDeviceApi());
	TRY(sdrplay_api_GetDeviceParams(dev[0].dev, &par));
	par->devParams->fsFreq.fsHz = FS;
	par->rxChannelA->tunerParams.rfFreq.rfHz = hz - OFFSET;
	par->rxChannelA->tunerParams.bwType = sdrplay_api_BW_0_300;
	par->rxChannelA->tunerParams.ifType = sdrplay_api_IF_Zero;
	par->rxChannelA->tunerParams.gain.gRdB = reduction;
	par->rxChannelA->tunerParams.gain.LNAstate = 0;
	par->rxChannelA->ctrlParams.agc.enable = sdrplay_api_AGC_DISABLE;
	par->rxChannelA->ctrlParams.decimation.enable = 1;
	par->rxChannelA->ctrlParams.decimation.decimationFactor = DECIM;
	cap = (size_t)(seconds * RATE);
	iq = malloc(cap * sizeof *iq);
	TRY(sdrplay_api_Init(dev[0].dev, &cb, NULL));
	fprintf(stderr, "recording %.0f s at %.4f MHz\n", seconds, hz / 1e6);
	for (int i = 0; got < cap && i < (int)(seconds * 10) + 50; i++)
		usleep(100000);
	sdrplay_api_Uninit(dev[0].dev);
	sdrplay_api_ReleaseDevice(&dev[0]);
	sdrplay_api_Close();
}

// Mix down by shift Hz, low-pass at cut Hz and keep one sample in eight: 48 kHz
static size_t channel(float complex *out, double shift, double cut)
{
	static float h[TAPS];
	double sum = 0;
	size_t n = 0;

	for (int i = 0; i < TAPS; i++) {
		double t = i - TAPS / 2, x = 2 * cut / RATE;
		double sinc = t == 0 ? x : sin(M_PI * x * t) / (M_PI * t);
		h[i] = (float)(sinc * (0.54 - 0.46 * cos(2 * M_PI * i / (TAPS - 1))));
		sum += h[i];
	}
	for (int i = 0; i < TAPS; i++)
		h[i] = (float)(h[i] / sum);

	float complex *mixed = malloc(got * sizeof *mixed);
	for (size_t i = 0; i < got; i++)
		mixed[i] = iq[i] * cexpf(-I * (float)fmod(2 * M_PI * shift * (double)i / RATE, 2 * M_PI));
	for (size_t i = 0; i + TAPS < got; i += (size_t)(RATE / OUT)) {
		float complex acc = 0;
		for (int k = 0; k < TAPS; k++)
			acc += mixed[i + (size_t)k] * h[k];
		out[n++] = acc;
	}
	free(mixed);
	return n;
}

static int by_value(const void *a, const void *b)
{
	float x = *(const float *)a, y = *(const float *)b;

	return x < y ? -1 : x > y;
}

#define BINS 4096

static void fft(float complex *v)
{
	for (unsigned i = 1, j = 0; i < BINS; i++) {
		unsigned bit = BINS >> 1;
		for (; j & bit; bit >>= 1)
			j ^= bit;
		j |= bit;
		if (i < j) {
			float complex t = v[i];
			v[i] = v[j];
			v[j] = t;
		}
	}
	for (unsigned len = 2; len <= BINS; len <<= 1) {
		float complex step = cexpf(-2 * (float)M_PI * I / len);
		for (unsigned i = 0; i < BINS; i += len) {
			float complex w = 1;
			for (unsigned k = 0; k < len / 2; k++, w *= step) {
				float complex a = v[i + k], b = v[i + k + len / 2] * w;
				v[i + k] = a + b;
				v[i + k + len / 2] = a - b;
			}
		}
	}
}

// The strongest signal at any time within 150 kHz of hz, over the noise around it: says where a transmitter off
// frequency is
static void strongest(double hz)
{
	static float complex v[BINS];
	static float hold[BINS], sorted[BINS];
	double bin = RATE / BINS;
	int best = -1;

	for (size_t at = 0; at + BINS <= got; at += BINS) {
		for (unsigned i = 0; i < BINS; i++)
			v[i] = iq[at + i] * (float)(0.5 - 0.5 * cos(2 * M_PI * i / BINS));
		fft(v);
		for (unsigned i = 0; i < BINS; i++)
			hold[i] = fmaxf(hold[i], cabsf(v[i]));
	}
	for (int i = 0; i < BINS; i++) {
		double off = (i < BINS / 2 ? i : i - BINS) * bin - OFFSET;
		sorted[i] = hold[i];
		if (fabs(off) <= 150000 && fabs(off + OFFSET) > 2000 && (best < 0 || hold[i] > hold[best]))
			best = i;
	}
	qsort(sorted, BINS, sizeof *sorted, by_value);
	printf("strongest signal: %.4f MHz, %.0f dB over the noise\n",
	       (hz - OFFSET + (best < BINS / 2 ? best : best - BINS) * bin) / 1e6,
	       20 * log10(hold[best] / sorted[BINS / 2]));
}

int main(int argc, char **argv)
{
	if (argc < 4) {
		fprintf(stderr, "usage: %s <MHz> <seconds> <out.raw> [gain reduction dB]\n", argv[0]);
		return 2;
	}
	char kept[1024];
	snprintf(kept, sizeof kept, "%s.iq", argv[3]);
	if (atof(argv[2]) > 0) {
		record(atof(argv[1]) * 1e6, atof(argv[2]), argc > 4 ? atoi(argv[4]) : 30);
		FILE *k = fopen(kept, "wb");
		if (k == NULL || fwrite(iq, sizeof *iq, got, k) != got)
			perror(kept);
		if (k != NULL)
			fclose(k);
	} else {
		FILE *k = fopen(kept, "rb");
		if (k == NULL) {
			perror(kept);
			return 1;
		}
		cap = (size_t)(120 * RATE);
		iq = malloc(cap * sizeof *iq);
		got = fread(iq, sizeof *iq, cap, k);
		fclose(k);
	}
	if (got < (size_t)RATE) {
		fprintf(stderr, "only %zu samples\n", got);
		return 1;
	}

	strongest(atof(argv[1]) * 1e6);

	float complex *x = malloc((got / DECIM + 1) * sizeof *x);
	float *f = malloc((got / DECIM + 1) * sizeof *f), *sorted = malloc((got / DECIM + 1) * sizeof *sorted);
	// First look 20 kHz each side for the carrier, then take 5 kHz around it
	double shift = OFFSET;
	float peak = 0;

	for (int pass = 0; pass < 2; pass++) {
		size_t n = channel(x, shift, pass ? 3500 : 20000), on = 0;
		double mean = 0, rms = 0;

		peak = 0;
		for (size_t i = 0; i < n; i++)
			peak = fmaxf(peak, cabsf(x[i]));
		f[0] = 0;
		for (size_t i = 1; i < n; i++) {
			f[i] = cargf(x[i] * conjf(x[i - 1])) * (float)(OUT / (2 * M_PI));
			if (cabsf(x[i]) > peak / 4 && cabsf(x[i - 1]) > peak / 4)
				sorted[on++] = f[i];
		}
		if (on < 4800 || peak < 0.03f) {		// the receiver's own noise peaks near 0.01
			fprintf(stderr, "no signal (peak %.5f): transmit while it records, or lower the gain reduction\n", peak);
			return 1;
		}
		qsort(sorted, on, sizeof *sorted, by_value);
		// The middle of the deviation's extremes, not the mean: the preamble and the data needn't balance
		mean = (sorted[on / 100] + sorted[on - 1 - on / 100]) / 2;
		if (pass == 0) {
			shift += mean;
			continue;
		}
		for (size_t i = 0; i < on; i++)
			rms += (sorted[i] - mean) * (sorted[i] - mean);
		printf("signal for %.1f s, peak level %.3f%s\n", on / OUT, peak, peak > 0.9f ? " (clipping)" : "");
		printf("carrier offset %+.0f Hz, deviation: 99th percentile %.0f Hz, rms %.0f Hz\n",
		       shift - OFFSET + mean, (sorted[on - 1 - on / 100] - sorted[on / 100]) / 2.0, sqrt(rms / on));

		FILE *out = fopen(argv[3], "wb");
		if (out == NULL) {
			perror(argv[3]);
			return 1;
		}
		for (size_t i = 0; i < n; i++) {
			double v = cabsf(x[i]) > peak / 4 ? (f[i] - mean) * 10.0 : 0;
			int16_t s = (int16_t)fmax(-32000, fmin(32000, v));
			fwrite(&s, sizeof s, 1, out);
		}
		fclose(out);
	}
	return 0;
}
