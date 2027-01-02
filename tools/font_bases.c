// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (c) 2027 EA1NK
// Finds, for one font, which glyph each glyph is best packed after (tools/font_bases.json, read by
// tools/pack_ui_assets.py): an e with an accent costs little once the e is at hand. Only run again if a font changes;
// an old table still packs right, only less tightly:
//
//   cc -O3 -o font_bases tools/font_bases.c
//   tools/pack_ui_assets.py --bases ./font_bases TREE      (TREE as prepared, its fonts not packed yet)
//
// In: a line per glyph, its number of bytes and the bytes in hex ("-" none). Out: "glyph base" per line. A base may
// have one of its own, and no more (DEPTH): the radio unpacks the whole chain for each letter it draws. ASCII and the
// extras (the first ALWAYS) never lean on a Latin-1 letter, which a build without translations leaves out.
#include <stdio.h>
#include <string.h>

#define GLYPHS	195
#define ALWAYS	99
#define BYTES	128
#define DEPTH	2
#define NEVER	(1 << 20)

static unsigned char g[GLYPHS][BYTES];
static int len[GLYPHS], own[GLYPHS], with[GLYPHS][GLYPHS], base[GLYPHS];

// Bytes glyph k takes after glyph b (-1: after nothing), with the tokens of font_glyph (core/ui/fonts.c)
static int cost(int b, int k)
{
	unsigned char u[2 * BYTES];
	int c[2 * BYTES + 1], at = b < 0 ? 0 : len[b], end = at + len[k];

	if (b >= 0)
		memcpy(u, g[b], (size_t)at);
	memcpy(u + at, g[k], (size_t)len[k]);
	c[end] = 0;
	for (int i = end - 1; i >= at; i--) {
		int best = NEVER, longest = 0;

		for (int l = 1; l <= 128 && i + l <= end; l++)
			if (1 + l + c[i + l] < best)
				best = 1 + l + c[i + l];
		for (int d = 1; d <= i && d <= 256; d++) {
			int l = 0;
			while (i + l < end && l < 130 && u[i + l] == u[i + l - d])
				l++;
			if (l > longest)
				longest = l;
		}
		for (int l = 3; l <= longest; l++)
			if (2 + c[i + l] < best)
				best = 2 + c[i + l];
		c[i] = best;
	}
	return c[at];
}

static int now(int i)
{
	return base[i] < 0 ? own[i] : with[i][base[i]];
}

// Steps from i up to `to` (-1: to the top); -1 when `to` is not above it
static int steps(int i, int to)
{
	int n = 0;

	for (; i != to; i = base[i], n++)
		if (i < 0)
			return -1;
	return n;
}

int main(void)
{
	char hex[2 * BYTES + 2];

	for (int i = 0; i < GLYPHS; i++) {
		if (scanf("%d %257s", &len[i], hex) != 2 || len[i] < 0 || len[i] > BYTES)
			return 1;
		for (int j = 0; j < len[i]; j++) {
			unsigned v;
			if (sscanf(hex + 2 * j, "%2x", &v) != 1)
				return 1;
			g[i][j] = (unsigned char)v;
		}
	}
	for (int i = 0; i < GLYPHS; i++) {
		int alone = cost(-1, i);

		base[i] = -1;
		own[i] = alone < len[i] ? alone : len[i];
		for (int j = 0; j < GLYPHS; j++)
			with[i][j] = i == j || len[j] == 0 || (i < ALWAYS && j >= ALWAYS) ? NEVER : 1 + cost(j, i);
	}
	// The change that saves most, until none does
	for (;;) {
		int most = 0, bi = -1, bj = -1;

		for (int i = 0; i < GLYPHS; i++) {
			int under = 0;		// the longest chain that hangs from i

			for (int k = 0; k < GLYPHS; k++)
				if (steps(k, i) > under)
					under = steps(k, i);
			for (int j = 0; j < GLYPHS; j++)
				if (now(i) - with[i][j] > most && steps(j, i) < 0 && steps(j, -1) + under <= DEPTH) {
					most = now(i) - with[i][j];
					bi = i;
					bj = j;
				}
		}
		if (bi < 0)
			break;
		base[bi] = bj;
	}
	for (int i = 0; i < GLYPHS; i++)
		if (base[i] >= 0)
			printf("%d %d\n", i, base[i]);
	return 0;
}
