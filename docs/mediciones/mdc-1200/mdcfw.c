// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2026 EA1NK
// The firmware's MDC-1200 decoder over the capture's discriminator, taken to 8 kHz
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "mdc/mdc1200.h"
int main(int argc, char **argv)
{
	FILE *f = fopen(argv[1], "rb");
	static int16_t in[48000 * 10], out[8000 * 10];
	size_t n = fread(in, 2, sizeof in / 2, f), m = n / 6;
	for (size_t i = 0; i < m; i++) {
		int32_t s = 0;
		for (int j = 0; j < 6; j++) s += in[6 * i + j];
		out[i] = (int16_t)(s / 6 / 2);
	}
	mdc1200_dec_t d; mdc1200_packet_t p;
	mdc1200_dec_init(&d);
	for (size_t i = 0; i < m; i += 80) {
		if (mdc1200_dec(&d, out + i, m - i < 80 ? m - i : 80, &p))
			printf("%.3f s: op %02X arg %02X unit %u\n", (i + 80) / 8000.0, p.op, p.arg, p.unit);
	}
	printf("bursts %u, bad CRC %u\n", d.bursts, d.bad);
	return 0;
}
