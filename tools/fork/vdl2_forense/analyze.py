#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""Forensics of a VDL2 capture campaign (campaign.py): sample by sample before any integration, then a decoder
benchmark on the same captures. Writes <campaign>/analysis-<time>/ (report.md, figures, metrics.json); never touches
the captures.

  build/venv/bin/python tools/fork/vdl2_forense/analyze.py CAMPAIGN_DIR

Units: a step is 45 degrees (D8PSK: -3..4, 4 is 180). Captures are scaled to the ideal discriminator's counts by a fit
on the samples away from 180 degree transitions; times are in symbols, symbol j's constellation point at t = j, the
transition into it (steps[j]) centered at t = j - 0.5.
"""
import datetime
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bursts  # noqa: E402

UNIT = 3000 * 64 / 21
DC = 310
SPS = 64 / 21				# 32 kHz samples per symbol
import matplotlib			# noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt		# noqa: E402


def wrap(x):
	"""A step value into (-4, 4]"""
	y = (x + 4) % 8 - 4
	return np.where(y <= -4 + 1e-9, y + 8, y)


def load(campaign):
	shots = []
	for sj in sorted(glob.glob(os.path.join(campaign, 'rx', '*.json'))):
		s = json.load(open(sj))
		b = json.load(open(os.path.join(campaign, 'tx', s['burst'] + '.json')))
		cap = np.fromfile(sj[:-5] + '.s16', '<i2').astype(float)
		ideal = bursts.ideal_disc(b['steps'])	# floats: an int16 file wraps at the 180 degree peaks
		shots.append({'shot': s, 'burst': b, 'cap': cap, 'ideal': ideal})
	return shots


def sample_at(x, idx):
	return np.interp(idx, np.arange(len(x)), x)


def align(cap, ideal, steps, first):
	"""Lag (fractional, capture index of ideal sample 0), gain and offset; the capture in ideal counts"""
	c = cap - np.median(cap)
	r = np.correlate(c, ideal, 'valid')
	lag0 = int(np.argmax(np.abs(r)))
	sign = 1.0 if r[lag0] > 0 else -1.0
	n = len(ideal)
	# samples away from 180 degree transitions, in the controlled part
	keep = np.ones(n, bool)
	for j, s in enumerate(steps):
		if abs(s) == 4:
			m = (j - 0.5) * SPS - 0.5	# disc sample k is centered at (k + 0.5) / SPS symbols
			keep[max(0, int(m - 1.5 * SPS)):min(n, int(m + 1.5 * SPS) + 1)] = False
	keep[:int(first * SPS)] = False
	best = None
	for frac in np.arange(-1.5, 1.5001, 0.05):
		y = sample_at(c, np.arange(n) + lag0 + frac)
		A = np.vstack([ideal[keep], np.ones(keep.sum())]).T
		g, o = np.linalg.lstsq(A, sign * y[keep], rcond=None)[0]
		res = np.sum((sign * y[keep] - (g * ideal[keep] + o)) ** 2)
		if best is None or res < best[0]:
			best = (res, frac, g, o)
	_, frac, g, o = best
	y = sample_at(c, np.arange(n) + lag0 + frac)
	rho = float(np.corrcoef(sign * y[keep], ideal[keep])[0, 1])	# the burst really in the ring
	return (sign * y - o) / g, {'lag': lag0 + frac, 'gain': sign * g, 'offset': o, 'rho': rho}


def phase(x):
	return np.concatenate([[0.0], np.cumsum(x)])	# P(m): the phase at sample time m, in counts


def at(P, t):
	return sample_at(P, np.asarray(t) * SPS)		# P at time t (symbols)


def window_steps(x, js, w):
	"""w = 1: the phase change from symbol center to symbol center (the whole symbol integrated). w < 1: each symbol's
	phase averaged over the central w of the symbol, away from the transitions, then differenced"""
	P = phase(x)
	if w >= 1:
		return (at(P, js) - at(P, js - 1)) / UNIT
	off = np.linspace(-w / 2, w / 2, 9)
	c = lambda t: np.mean([at(P, t + o) for o in off], axis=0)
	return (c(js) - c(js - 1)) / UNIT


def decide(est):
	d = np.round(wrap(est))
	return np.where(d == -4, 4, d)


def medfilt(x, k):
	h = k // 2
	p = np.pad(x, h, mode='edge')
	return np.median(np.lib.stride_tricks.sliding_window_view(p, k), axis=1)


def fir_fit(x, y, taps, rows=None):
	"""Least-squares FIR from x to y; rows: the output samples the fit uses (each with its full input context)"""
	h = taps // 2
	X = np.lib.stride_tricks.sliding_window_view(np.pad(x, h), taps)
	if rows is not None:
		X, y = X[rows], y[rows]
	return np.linalg.lstsq(X, y, rcond=None)[0]


def fir_apply(x, f):
	h = len(f) // 2
	return np.lib.stride_tricks.sliding_window_view(np.pad(x, h), len(f)) @ f


SHAPE_GRID = np.linspace(-1.0, 1.0, 9)	# instants (symbols) around a transition, for its shape
SHAPE_VALS = np.array([-4, -3, -2, -1, 0, 1, 2, 3, 4])	# a half turn either way: its own template each way


def shape_features(x, js):
	"""The capture around the transition into each symbol j (centered at j - 0.5), in steps per symbol"""
	out = np.empty((len(js), len(SHAPE_GRID)))
	for i, j in enumerate(js):
		out[i] = sample_at(x, (j - 0.5 + SHAPE_GRID) * SPS - 0.5)
	return out / UNIT * SPS


def shape_signed(steps, js, est):
	"""The steps with each half turn's own way round (the sign of its integral in the capture)"""
	s = np.where(steps == -4, 4, steps).copy()
	for i, j in enumerate(js):
		if s[j] == 4 and est[i] < 0:
			s[j] = -4
	return s


def shape_train(feats, steps, js):
	"""A mean template per (s[j-1], s[j], s[j+1]); a triple seen under three times falls back to s[j]'s mean"""
	idx = {v: i for i, v in enumerate(SHAPE_VALS)}
	n = len(SHAPE_VALS)
	T = np.zeros((n, n, n, len(SHAPE_GRID))); N = np.zeros((n, n, n))
	for i, j in enumerate(js):
		a, b, c = idx[int(steps[j - 1])], idx[int(steps[j])], idx[int(steps[j + 1])]
		T[a, b, c] += feats[i]; N[a, b, c] += 1
	Tb = T.sum((0, 2)) / np.maximum(N.sum((0, 2)), 1)[:, None]
	for a in range(n):
		for b in range(n):
			for c in range(n):
				T[a, b, c] = T[a, b, c] / N[a, b, c] if N[a, b, c] >= 3 else Tb[b]
	return T


def shape_viterbi(feats, T):
	"""States (s[j-1], s[j]); the branch to s[j+1] costs the squared distance of the transition's shape to its template"""
	n = len(SHAPE_VALS)
	cost = np.zeros((n, n))
	back = np.zeros((len(feats), n, n), int)
	for i, f in enumerate(feats):
		tot = cost[:, :, None] + ((T - f) ** 2).sum(-1)
		back[i] = tot.argmin(0)
		cost = tot.min(0)
	b, c = np.unravel_index(cost.argmin(), cost.shape)
	seq = [c]
	for i in range(len(feats) - 1, -1, -1):
		a = back[i][b, c]
		seq.append(b)
		b, c = a, b
	return SHAPE_VALS[np.array(seq[::-1][:-1])]


def mask_short(s):
	"""The disc samples away from 180 degree transitions"""
	k = np.ones(len(s['ideal']), bool)
	for j, v in enumerate(s['steps']):
		if abs(v) == 4:
			m = (j - 0.5) * SPS - 0.5
			k[max(0, int(m - SPS)):int(m + SPS) + 1] = False
	return k


def fit_rows(s):
	"""The samples a linear fit may use: the controlled span, away from every 180 degree transition (the sync's too)"""
	k = mask_short(s)
	k[:int(s['js'][0] * SPS)] = False
	k[int(s['js'][-1] * SPS) + 1:] = False
	return k


def main(campaign):
	shots = load(campaign)
	if not shots:
		sys.exit('no captures in ' + campaign)
	out = os.path.join(campaign, 'analysis-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
	os.makedirs(out)
	rows = []
	for s in shots:
		b = s['burst']
		steps = np.array(b['steps'])
		first, nc = b['first_controlled'], b['n_controlled']
		x, al = align(s['cap'], s['ideal'], steps, first)
		js = np.arange(first, first + nc)
		# The gain from the whole-symbol integrals of the steps below 180 degrees: a sample-by-sample fit is pulled down
		# by the path's high-frequency loss
		t = steps[js]; e = window_steps(x, js, 1.0)
		m = (np.abs(t) <= 2) & ~np.convolve(np.abs(t) == 4, [1, 1, 1], 'same').astype(bool)	# no 135/180, no 180 next door
		k = float(np.dot(t[m], e[m]) / np.dot(t[m], t[m]))
		x = x / k
		al['gain'] *= k
		s.update(x=x, al=al, steps=steps, js=js, res=x - s['ideal'])
		nb = s['shot'].get('bursts_detected', 1)
		seg = s['cap'][int(al['lag']):int(al['lag']) + len(s['ideal'])]
		al['rail_samples'] = int(np.sum(np.abs(seg) >= 32767))	# the int16 ring at its rails inside the burst
		al['ok'] = al['rho'] > 0.5 and 0.3 < abs(al['gain']) < 3.0 and nb == 1
		al['shot'] = s['shot']['shot']
		rows.append(al)
	rejected = [r['shot'] for r in rows if not r['ok']]
	railed = [f"{r['shot']} ({r['rail_samples']})" for r in rows if r['rail_samples']]
	shots = [s for s in shots if s['al']['ok']]
	if not shots:
		sys.exit('no capture holds its burst')
	# Residual scale away from 180 degree transitions (kind A): for click detection
	resA = np.concatenate([s['res'][int(s['js'][0] * SPS):int(s['js'][-1] * SPS)] for s in shots if s['burst']['kind'] == 'A']) \
		if any(s['burst']['kind'] == 'A' for s in shots) else np.concatenate([s['res'] for s in shots])
	if not any(s['burst']['kind'] == 'A' for s in shots):	# B only: its residual away from the 180 degree steps
		resA = np.concatenate([s['res'][mask_short(s)] for s in shots])
	sigma = 1.4826 * np.median(np.abs(resA - np.median(resA)))
	# --- Decoders ---
	cal = {}	# a window's gain: the fit of its raw value on the true step, |step| <= 3
	widths = [1.0, 0.8, 0.6, 0.5, 0.4]
	for w in widths:
		u, v = [], []
		for s in shots:
			e = window_steps(s['x'], s['js'], w)
			t = s['steps'][s['js']]
			m = (np.abs(t) <= 2) & ~np.convolve(np.abs(t) == 4, [1, 1, 1], 'same').astype(bool)
			u.append(t[m]); v.append(e[m])
		u, v = np.concatenate(u), np.concatenate(v)
		cal[w] = float(np.dot(u, v) / np.dot(u, u))
	trainA = [s for s in shots if s['burst']['kind'] == 'A'][::2]
	eq = None
	if trainA:
		X = np.concatenate([s['x'] for s in trainA]); Y = np.concatenate([s['ideal'] for s in trainA])
		eq = fir_fit(X, Y, 21, np.concatenate([fit_rows(s) for s in trainA]))
	clipC = np.percentile(np.abs(resA + 0), 99) if len(resA) else 3 * sigma
	def short_samples(s):	# the ideal away from 180 degree transitions
		k = np.ones(len(s['ideal']), bool)
		for j, v in enumerate(s['steps']):
			if abs(v) == 4:
				m = (j - 0.5) * SPS - 0.5	# disc sample k is centered at (k + 0.5) / SPS symbols
				k[max(0, int(m - SPS)):int(m + SPS) + 1] = False
		return s['ideal'][k]
	pk = np.percentile(np.abs(np.concatenate([short_samples(s) for s in shots])), 99.5)
	decoders = {
		'baseline (whole symbol)': lambda s: window_steps(s['x'], s['js'], 1.0) / cal[1.0],
		**{f'center window {w:.1f} symbol': (lambda w: lambda s: window_steps(s['x'], s['js'], w) / cal[w])(w) for w in widths[1:]},
		'median 3, then whole symbol': lambda s: window_steps(medfilt(s['x'], 3), s['js'], 1.0) / cal[1.0],
		'median 5, then whole symbol': lambda s: window_steps(medfilt(s['x'], 5), s['js'], 1.0) / cal[1.0],
		'clip at the short steps\' 99.5 %': lambda s: window_steps(np.clip(s['x'], -pk, pk), s['js'], 1.0) / cal[1.0],
		'clip at 0.8 x that': lambda s: window_steps(np.clip(s['x'], -0.8 * pk, 0.8 * pk), s['js'], 1.0) / cal[1.0],
	}
	if eq is not None:
		decoders['linear EQ (21 taps, trained on half of A)'] = lambda s: window_steps(fir_apply(s['x'], eq), s['js'], 1.0) / cal[1.0]
	# Shape: a Viterbi over templates of the transition's samples (modelo_chip.py), trained on every other capture of
	# each kind; it asks whether the pulse the radio leaves on a half turn differs in shape from a 135 degree one
	trainS = [s for k in ('A', 'B') for s in [x for x in shots if x['burst']['kind'] == k][::2]]
	shapeT = None
	if trainS and any(s['burst']['kind'] == 'B' for s in trainS):
		F, S_, J_, off = [], [], [], 0
		for s in trainS:
			est = window_steps(s['x'], s['js'], 1.0) / cal[1.0]
			F.append(shape_features(s['x'], s['js'])); S_.append(shape_signed(s['steps'], s['js'], est)); J_.append(s['js'] + off)
			off += len(s['steps'])
		shapeT = shape_train(np.concatenate(F), np.concatenate(S_), np.concatenate(J_))
		decoders['shape Viterbi (templates per step triple, trained on half of A and B)'] = \
			lambda s: shape_viterbi(shape_features(s['x'], s['js']), shapeT).astype(float)
	bench = {}
	for name, f in decoders.items():
		tot = {'A': [0, 0], 'B': [0, 0], 'B180': [0, 0], 'Bshort': [0, 0]}
		for s in shots:
			t = s['steps'][s['js']]; d = decide(f(s)); err = d != np.where(t == -4, 4, t)
			k = s['burst']['kind']
			if (eq is not None and 'EQ' in name and s in trainA) or ('shape' in name and s in trainS):
				continue	# trained on it
			tot[k][0] += err.sum(); tot[k][1] += len(t)
			if k == 'B':
				m = np.abs(t) == 4
				tot['B180'][0] += err[m].sum(); tot['B180'][1] += m.sum()
				tot['Bshort'][0] += err[~m].sum(); tot['Bshort'][1] += (~m).sum()
		bench[name] = {k: (100 * v[0] / v[1] if v[1] else None) for k, v in tot.items()}
	# The residual for clicks: the capture against the ideal through the linear response fitted on kind A (no 180 degree
	# step), so a 'click' is only what a linear path can't explain
	lin = None
	if any(x['burst']['kind'] == 'A' for x in shots):
		A_ = [x for x in shots if x['burst']['kind'] == 'A']
		lin = fir_fit(np.concatenate([x['ideal'] for x in A_]), np.concatenate([x['x'] for x in A_]), 31,
			      np.concatenate([fit_rows(x) for x in A_]))
		for x in shots:
			x['lin_ideal'] = fir_apply(x['ideal'], lin)
			x['res'] = x['x'] - x['lin_ideal']
		resA = np.concatenate([x['res'][mask_short(x)] for x in A_])
		sigma = 1.4826 * np.median(np.abs(resA - np.median(resA)))
	# --- Per step type and conditioned on the previous step (baseline) ---
	vals = [-3, -2, -1, 0, 1, 2, 3, 4]
	ser = {v: [0, 0] for v in vals}
	cond = np.zeros((8, 8, 2))
	nb_err = {'t-1': [0, 0], 't': [0, 0], 't+1': [0, 0]}
	clicks = []
	for s in shots:
		t = s['steps'][s['js']]; tt = np.where(t == -4, 4, t)
		est = decoders['baseline (whole symbol)'](s); d = decide(est); err = d != tt
		s['err'] = err
		for i, (v, e) in enumerate(zip(tt, err)):
			ser[int(v)][0] += e; ser[int(v)][1] += 1
			if i:
				cond[vals.index(int(tt[i - 1])), vals.index(int(v))] += (e, 1)
		# clicks: the residual's peak within 0.6 symbol of each transition
		r = s['res']
		for i, j in enumerate(s['js']):
			m = (j - 0.5) * SPS - 0.5	# disc sample k is centered at (k + 0.5) / SPS symbols
			lo, hi = int(np.ceil(m - 0.5 * SPS)), int(np.floor(m + 0.5 * SPS)) + 1	# this transition's own half
			seg = r[max(0, lo):hi]
			if not len(seg):	# one record per symbol all the same: the erasure pass indexes them
				clicks.append({'step': int(tt[i]), 'amp_sigma': 0.0, 'width': 0, 'sign': 0, 'click': False,
					       'err_t-1': False, 'err_t': bool(err[i]), 'err_t+1': False})
				continue
			if abs(int(tt[i])) == 4:
				# A half turn goes round either side of the origin (+pi or -pi decode alike): the ideal's side, if the
				# capture went the other way, is not a loss. Compare with the ideal on the capture's own side
				cs, idl = s['x'][max(0, lo):hi].sum(), s['ideal'][max(0, lo):hi].sum()
				if np.sign(cs) != np.sign(idl) and s.get('lin_ideal') is not None:
					seg = s['x'][max(0, lo):hi] + s['lin_ideal'][max(0, lo):hi]
			p = int(np.argmax(np.abs(seg))); amp = seg[p]
			width = int(np.sum(np.abs(seg) > abs(amp) / 2))
			step_sign = (np.sign(s['x'][max(0, lo):hi].sum()) if abs(int(tt[i])) == 4 else np.sign(s['ideal'][max(0, lo):hi].sum())) or 1
			clicks.append({'step': int(tt[i]), 'amp_sigma': float(abs(amp) / sigma), 'width': width,
				       'sign': int(np.sign(amp) * step_sign), 'click': bool(abs(amp) > 6 * sigma),
				       'err_t-1': bool(err[i - 1]) if i else False, 'err_t': bool(err[i]),
				       'err_t+1': bool(err[i + 1]) if i + 1 < len(err) else False})
	# --- Impulse response from kind A (ideal -> capture) ---
	ir = None
	if any(s['burst']['kind'] == 'A' for s in shots):
		A_ = [s for s in shots if s['burst']['kind'] == 'A']
		ir = fir_fit(np.concatenate([s['ideal'] for s in A_]), np.concatenate([s['x'] for s in A_]), 31,
			     np.concatenate([fit_rows(s) for s in A_]))
	# --- Traces around 180 and 135 degree transitions ---
	grid = np.arange(-1.5, 1.5001, 0.05)
	traces = {'180': [], '135': []}
	for s in shots:
		for i, j in enumerate(s['js']):
			v = abs(int(s['steps'][j]))
			key = '180' if v == 4 else '135' if v == 3 else None
			if key is None:
				continue
			m = (j - 0.5) * SPS - 0.5	# disc sample k is centered at (k + 0.5) / SPS symbols
			win = s['x' if key == '180' else 'ideal'][int(m - SPS):int(m + SPS)]	# a half turn: the capture's own side
			sg = np.sign(win.sum()) or 1
			traces[key].append((sg * sample_at(s['x'], m + grid * SPS), sg * sample_at(s['ideal'], m + grid * SPS)))
	# --- Figures ---
	fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
	for a_, key in zip(ax, ('135', '180')):
		if not traces[key]:
			continue
		X = np.array([t[0] for t in traces[key]]) / UNIT * SPS; I = np.array([t[1] for t in traces[key]]) / UNIT * SPS
		q1, med, q3 = np.percentile(X, [25, 50, 75], axis=0)
		a_.fill_between(grid, q1, q3, alpha=.3, label='capture IQR'); a_.plot(grid, med, label='capture median')
		a_.plot(grid, X.mean(0), '--', label='capture mean'); a_.plot(grid, np.median(I, 0), 'k', lw=1, label='ideal median')
		a_.set_title(f'{key} degree transitions (n={len(X)}), sign-normalized'); a_.set_xlabel('symbols from the transition')
		a_.set_ylabel('instantaneous frequency, steps per symbol'); a_.grid(alpha=.3); a_.legend(fontsize=8)
	fig.tight_layout(); fig.savefig(os.path.join(out, 'traces.png'), dpi=110); plt.close(fig)
	fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
	for key, col in (('135', 'C0'), ('180', 'C3')):
		c = [k for k in clicks if abs(k['step']) == (4 if key == '180' else 3)]
		if c:
			ax[0].hist([k['amp_sigma'] for k in c], bins=40, alpha=.5, color=col, label=key)
	ax[0].axvline(6, color='k', ls=':'); ax[0].set_xlabel('residual peak near the transition, x sigma'); ax[0].legend(); ax[0].set_title('click amplitude')
	M = np.where(cond[:, :, 1] > 0, 100 * cond[:, :, 0] / np.maximum(cond[:, :, 1], 1), np.nan)
	im = ax[1].imshow(M, cmap='magma', origin='lower'); ax[1].set_xticks(range(8)); ax[1].set_yticks(range(8))
	ax[1].set_xticklabels(vals); ax[1].set_yticklabels(vals); ax[1].set_xlabel('step t'); ax[1].set_ylabel('step t-1')
	ax[1].set_title('baseline symbol error %, by previous step'); fig.colorbar(im, ax=ax[1])
	fig.tight_layout(); fig.savefig(os.path.join(out, 'clicks-conditional.png'), dpi=110); plt.close(fig)
	gd = None
	if ir is not None:
		h = ir[::-1]	# fir_fit's tap k weighs ideal[i - 15 + k]: a delay of 15 - k; reversed, tap k is delay k - 15
		H = np.fft.rfft(h, 512); f = np.fft.rfftfreq(512, 1 / 32000)
		phs = np.unwrap(np.angle(H)); gdl = -np.gradient(phs, 2 * np.pi * f / 32000) - 15	# samples, + = the capture lags
		gd = float(np.sum(np.arange(31) * h ** 2) / np.sum(h ** 2) - 15)
		fig, ax = plt.subplots(1, 2, figsize=(13, 4))
		ax[0].plot(f / 1e3, 20 * np.log10(np.abs(H) / np.abs(H[1]))); ax[0].set_xlabel('kHz'); ax[0].set_ylabel('dB'); ax[0].set_title('ideal -> capture, fitted (kind A)'); ax[0].grid(alpha=.3)
		ax[1].plot(f / 1e3, gdl / SPS); ax[1].set_xlabel('kHz'); ax[1].set_ylabel('group delay, symbols'); ax[1].set_ylim(-1, 1); ax[1].grid(alpha=.3)
		fig.tight_layout(); fig.savefig(os.path.join(out, 'response.png'), dpi=110); plt.close(fig)
	# --- Erasures: flags from doubt and clicks ---
	er = {'errors': 0, 'flagged_errors': 0, 'flags': 0, 'symbols': 0}
	ci = 0
	for s in shots:
		est = decoders['baseline (whole symbol)'](s); doubt = np.abs(wrap(wrap(est) - decide(est))) > 0.35
		n = len(s['err']); ck = np.array([clicks[ci + i]['click'] for i in range(n)]); ci += n
		flag = doubt | ck
		er['errors'] += int(s['err'].sum()); er['flagged_errors'] += int((s['err'] & flag).sum())
		er['flags'] += int(flag.sum()); er['symbols'] += n
	# --- Report ---
	ck = [k for k in clicks if k['click']]
	def rate(sel):
		return 100 * sum(sel) / max(1, len(sel))
	c180 = [k for k in clicks if abs(k['step']) == 4]; cshort = [k for k in clicks if abs(k['step']) <= 3]
	near = {w: rate([k[f'err_{w}'] for k in ck]) for w in ('t-1', 't', 't+1')}
	base = {w: rate([k[f'err_{w}'] for k in clicks if not k['click']]) for w in ('t-1', 't', 't+1')}
	sim = any(s['shot'].get('simulated') for s in shots)
	L = [f'# VDL2: discriminator forensics, campaign {os.path.basename(campaign)}', '',
	     (f'Rejected (burst not in the ring, or more than one detection): {", ".join(rejected)}.' if rejected else
	      'Every capture holds its burst (correlation above 0.5, a sane gain, one detection).'), '',
	     (f'At the int16 rails inside the burst (kept; samples at the rail): {", ".join(railed)}.' if railed else
	      'No capture reaches the int16 rails inside its burst.'), '',
	     f'{len(shots)} captures ({sum(s["burst"]["kind"] == "A" for s in shots)} A, {sum(s["burst"]["kind"] == "B" for s in shots)} B)'
	     + ('. **Simulated captures** (simulate.py): a check of the pipeline, not of the radio.' if sim else '.'), '',
	     '## Decoders (symbol error %, controlled steps)', '', '| Decoder | A (no 180) | B all | B 180 | B short |', '|---|---|---|---|---|']
	for name, v in bench.items():
		L.append(f'| {name} | ' + ' | '.join('-' if v[k] is None else f'{v[k]:.1f}' for k in ('A', 'B', 'B180', 'Bshort')) + ' |')
	L += ['', 'Center windows wider than about 0.5 symbol take in part of the neighbouring transitions (widened by the path): '
	      'their errors are partly that, not the radio.']
	L += ['', '## Error by step (baseline)', '', '| Step | ' + ' | '.join(str(v) for v in vals) + ' |', '|---' * 9 + '|',
	      '| SER % | ' + ' | '.join(f'{100 * ser[v][0] / ser[v][1]:.1f}' if ser[v][1] else '-' for v in vals) + ' |',
	      '| n | ' + ' | '.join(str(ser[v][1]) for v in vals) + ' |', '',
	      '![traces](traces.png)', '', '## Clicks', '',
	      (f'Residual against the ideal through the linear response fitted on kind A (what a linear path cannot explain); its sigma away from 180 degree transitions: {sigma:.0f} counts.' if lin is not None else
	       f'No kind A capture to fit a linear response: the residual is against the raw ideal, so the path\'s linear loss counts as clicks here. Sigma {sigma:.0f} counts.') +
	      ' A click is a peak above 6 sigma within half a symbol of a transition.', '',
	      f'- 180 degree transitions with a click: {rate([k["click"] for k in c180]):.1f} % of {len(c180)}; short ones: {rate([k["click"] for k in cshort]):.1f} % of {len(cshort)}',
	      f'- clicks: median width {np.median([k["width"] for k in ck]) if ck else 0:.0f} samples; sign with the step: {rate([k["sign"] > 0 for k in ck]):.0f} % same, the rest against',
	      f'- symbol errors at t-1 / t / t+1 with a click at t: {near["t-1"]:.1f} / {near["t"]:.1f} / {near["t+1"]:.1f} %; without: {base["t-1"]:.1f} / {base["t"]:.1f} / {base["t+1"]:.1f} %',
	      '', '![clicks](clicks-conditional.png)', '']
	if ir is not None:
		L += ['## Response (ideal -> capture, kind A)', '', f'Energy centroid of the fitted response: {gd:+.2f} samples ({gd / SPS:+.2f} symbols) from the alignment.', '', '![response](response.png)', '']
	L += ['## Erasures', '', f'Flags (doubt > 0.35 step or a click): {100 * er["flags"] / er["symbols"]:.1f} % of symbols; they cover '
	      f'{100 * er["flagged_errors"] / max(1, er["errors"]):.0f} % of the {er["errors"]} errors. VDL2\'s RS(255,249) corrects 2e + f <= 6 per 255 octets.', '']
	open(os.path.join(out, 'report.md'), 'w').write('\n'.join(L) + '\n')
	json.dump({'rejected': rejected, 'bench': bench, 'ser': {str(k): v for k, v in ser.items()}, 'sigma': sigma, 'erasures': er, 'align': rows,
		   'group_delay_samples': gd, 'simulated': sim}, open(os.path.join(out, 'metrics.json'), 'w'), indent=1, default=float)
	print(os.path.join(out, 'report.md'))


if __name__ == '__main__':
	main(sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__))
