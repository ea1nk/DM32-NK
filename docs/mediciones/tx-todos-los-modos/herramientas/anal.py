# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
"""anal.py CAP --ref REFCAP --spacing HZ [--sym RATE --levels 4|2 --alpha A] --png OUT --title T [--json OUT]
Measures one HackRF capture (int8 I/Q, 2 MS/s, channel +100 kHz) against a reference capture of a clean carrier from
the same radio and set-up:
 - carrier offset, occupied bandwidth (99 %), peak and rms deviation
 - adjacent channel power as EN 300 113 7.4 (receiver 8.5 kHz wide for 12.5 kHz spacing, 16 for 25, 4.25 for 6.25),
   raw and with the reference's power in the same band subtracted (the instrument's floor and lines)
 - for FSK modes: matched-filter the discriminator (RRC, alpha), recover symbol timing, cluster the levels and give
   their means (the deviation of each symbol) and the scatter around them (FSK error, % of the outer level)
Plot: this capture's spectrum over the reference's (grey), both as dB per 12 Hz bin relative to total power."""
import argparse, json
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('cap'); ap.add_argument('--ref'); ap.add_argument('--spacing', type=float, default=12500)
ap.add_argument('--sym', type=float, default=0); ap.add_argument('--levels', type=int, default=4)
ap.add_argument('--alpha', type=float, default=0.2); ap.add_argument('--offset', type=float, default=100000)
ap.add_argument('--png'); ap.add_argument('--title', default=''); ap.add_argument('--json')
ap.add_argument('--disc'); ap.add_argument('--span', type=float, default=0)
ap.add_argument('--gate', action='store_true', help='TDMA: only the parts with the carrier fully on')
a = ap.parse_args()
FS = 2e6; DEC = 20 if a.spacing > 12500 else 40; fs = FS / DEC
RBW = {6250: 4250, 12500: 8500, 20000: 14000, 25000: 16000}


def load(path):
	raw = np.fromfile(path, np.int8).astype(np.float32)
	iq = (raw[0::2] + 1j * raw[1::2]) / 128
	n = len(iq) // DEC * DEC
	bb = (iq[:n] * np.exp(-2j * np.pi * a.offset * np.arange(n) / FS)).reshape(-1, DEC).mean(axis=1)
	blk = int(fs * 0.01)
	pw = np.array([np.mean(np.abs(bb[i:i + blk]) ** 2) for i in range(0, len(bb) - blk, blk)])
	on = pw > pw.max() / 2
	first, last = np.argmax(on), len(on) - np.argmax(on[::-1])
	return bb[(first + 10) * blk:(last - 10) * blk], np.abs(raw).max()


def psd_of(sig, gate=False):
	nfft = 1024 if gate else 4096; win = np.hanning(nfft)
	segs = [sig[i:i + nfft] for i in range(0, len(sig) - nfft, nfft // (8 if gate else 2))]
	if gate:
		pw = np.array([np.min(np.abs(s) ** 2) for s in segs]); segs = [s for s, q in zip(segs, pw) if q > 0.25 * np.max(np.abs(sig) ** 2)]
	p = np.mean([np.abs(np.fft.fftshift(np.fft.fft(s * win))) ** 2 for s in segs], axis=0)
	return np.fft.fftshift(np.fft.fftfreq(nfft, 1 / fs)), p / p.sum()


def deviation(sig):
	inst = np.diff(np.unwrap(np.angle(sig))) * fs / (2 * np.pi)
	if a.gate:		# keep runs where the carrier is on (by amplitude), 1 ms trimmed off each end
		env = np.convolve(np.abs(sig[1:]), np.ones(25) / 25, mode='same')
		on = env > 0.6 * np.percentile(env, 95)
		runs = []; i = 0
		while i < len(on):
			if on[i]:
				j = i
				while j < len(on) and on[j]: j += 1
				if j - i > 0.02 * fs: runs.append(inst[i + 50:j - 50])
				i = j
			else:
				i += 1
		global RUNS
		RUNS = runs
		return np.concatenate(runs)
	return inst


sig, adc = load(a.cap)
f, p = psd_of(sig, a.gate)
inst = deviation(sig)
# carrier: mean frequency (FSK modes are balanced on average); FM: the same
center = float(np.mean(inst))
dev = inst - center
res = {'adc_peak': float(adc), 'seconds': len(sig) / fs, 'offset_hz': center,
       'dev_p99_hz': float(np.percentile(np.abs(dev), 99)), 'dev_p999_hz': float(np.percentile(np.abs(dev), 99.9)),
       'dev_rms_hz': float(np.sqrt(np.mean(dev ** 2)))}
cum = np.cumsum(p)
res['obw99_hz'] = float(f[np.searchsorted(cum, 0.995)] - f[np.searchsorted(cum, 0.005)])

if a.sym:
	# matched filter on the discriminator: RRC at the symbol rate (the receive filter the standards use)
	sps = fs / a.sym
	t = np.arange(-8 * sps, 8 * sps + 1) / sps
	al = a.alpha
	with np.errstate(divide='ignore', invalid='ignore'):
		h = (np.sin(np.pi * t * (1 - al)) + 4 * al * t * np.cos(np.pi * t * (1 + al))) / (np.pi * t * (1 - (4 * al * t) ** 2))
	h[t == 0] = 1 - al + 4 * al / np.pi
	sing = np.isclose(np.abs(t), 1 / (4 * al)) if al > 0 else np.zeros_like(t, bool)
	h[sing] = al / np.sqrt(2) * ((1 + 2 / np.pi) * np.sin(np.pi / (4 * al)) + (1 - 2 / np.pi) * np.cos(np.pi / (4 * al)))
	if a.levels == 2:		# GMSK: a gaussian-ish lowpass, not an RRC
		h = np.exp(-0.5 * (t / 0.35) ** 2)
	h /= h.sum()
	allp = []
	for run in (RUNS if a.gate else [dev + 0]):
		run = run - center if a.gate else run
		y = np.convolve(run, h, mode='same')[len(h):-len(h)]
		if len(y) < 4 * sps:
			continue
		best = None
		for ph in np.linspace(0, sps, 64, endpoint=False):
			idx = (np.arange(ph, len(y) - 1, sps)).astype(int)
			v = np.mean(np.abs(y[idx]))
			if best is None or v > best[0]:
				best = (v, ph)
		allp.append(y[(np.arange(best[1], len(y) - 1, sps)).astype(int)])
	pts = np.concatenate(allp)
	# k-means on the levels
	k = a.levels
	c = np.percentile(pts, np.linspace(100 / (2 * k), 100 - 100 / (2 * k), k))
	for _ in range(50):
		lab = np.argmin(np.abs(pts[:, None] - c[None, :]), axis=1)
		c = np.array([pts[lab == j].mean() if np.any(lab == j) else c[j] for j in range(k)])
	err = pts - c[lab]
	outer = (abs(c[0]) + abs(c[-1])) / 2
	res['levels_hz'] = [float(x) for x in c]
	res['level_sd_hz'] = [float(np.std(pts[lab == j])) for j in range(k)]
	res['level_share'] = [float(np.mean(lab == j)) for j in range(k)]
	res['fsk_error_pct'] = float(100 * np.sqrt(np.mean(err ** 2)) / outer)
	res['_pts'] = pts
	mid = (c[0] + c[-1]) / 2		# the carrier sits midway between the outer levels (data need not be balanced)
	center += mid; dev = dev - mid; c = c - mid; pts = pts - mid
	res['offset_hz'] = center
	res['dev_p99_hz'] = float(np.percentile(np.abs(dev), 99)); res['dev_p999_hz'] = float(np.percentile(np.abs(dev), 99.9)); res['dev_rms_hz'] = float(np.sqrt(np.mean(dev ** 2)))
	res['levels_hz'] = [float(x) for x in c]
	res['_pts'] = pts

bw = RBW.get(int(a.spacing), 0.68 * a.spacing)


def band(pp, c, lo, hi):
	return pp[(f >= c + lo) & (f < c + hi)].sum()


own = band(p, center, -bw / 2, bw / 2)
if a.ref:
	rsig, _ = load(a.ref)
	rf, rp = psd_of(rsig, a.gate)
	g = a.gate; a.gate = False; rc = float(np.mean(deviation(rsig))); a.gate = g
	rown = band(rp, rc, -bw / 2, bw / 2)
for name, s in (('lower', -1), ('upper', 1)):
	adj = band(p, center, s * a.spacing - bw / 2, s * a.spacing + bw / 2) / own
	res['acp_%s_db' % name] = float(10 * np.log10(adj))
	if a.ref:
		radj = band(rp, rc, s * a.spacing - bw / 2, s * a.spacing + bw / 2) / rown
		res['acp_%s_floor_db' % name] = float(10 * np.log10(radj))
		net = adj - radj
		res['acp_%s_net_db' % name] = float(10 * np.log10(net)) if net > 0.12 * radj else None  # under ~0.5 dB over the floor: not measurable

if a.disc:
	tt = np.arange(0, len(dev) / fs, 1 / 48000)
	np.clip(np.interp(tt, np.arange(len(dev)) / fs, dev) * 10, -32000, 32000).astype('<i2').tofile(a.disc)

for k_, v in res.items():
	if k_ == '_pts':
		continue
	if isinstance(v, list):
		print('%s: %s' % (k_, ', '.join('%.0f' % x if abs(x) > 1 else '%.2f' % x for x in v)))
	elif isinstance(v, float):
		print('%s: %.1f' % (k_, v))
	else:
		print('%s: %s' % (k_, v))

if a.png:
	import matplotlib
	matplotlib.use('Agg')
	import matplotlib.pyplot as plt
	span = a.span or 3 * a.spacing
	if a.sym:
		fig, (ax, ax2) = plt.subplots(1, 2, figsize=(12, 4.6), dpi=110, gridspec_kw={'width_ratios': [2.3, 1]})
	else:
		fig, ax = plt.subplots(figsize=(9, 4.6), dpi=110)
	if a.ref:
		ax.plot((rf - rc) / 1000, 10 * np.log10(rp + 1e-15), lw=0.7, color='#9a9a9a', label='portadora limpia (referencia)')
	ax.plot((f - center) / 1000, 10 * np.log10(p + 1e-15), lw=0.8, color='#1f5fa8', label='este modo')
	for s in (-1, 1):
		ax.axvspan((s * a.spacing - bw / 2) / 1000, (s * a.spacing + bw / 2) / 1000, color='#d9822b', alpha=0.13)
	ax.axvspan(-bw / 2000, bw / 2000, color='#3a9a5b', alpha=0.08)
	ax.set_xlim(-span / 1000, span / 1000); ax.set_ylim(-100, 0)
	ax.set_xlabel('kHz desde la portadora'); ax.set_ylabel('dB por bin de 12 Hz, relativo a la potencia total')
	lo = res['acp_lower_net_db'] if a.ref else None
	hi = res['acp_upper_net_db'] if a.ref else None
	txt = 'adyacente (EN 300 113, %.2f kHz): %.1f / %.1f dB' % (bw / 1000, res['acp_lower_db'], res['acp_upper_db'])
	if a.ref:
		txt += '\nsin el suelo del HackRF: %s / %s' % tuple('%.1f dB' % x if x is not None else 'en el suelo' for x in (lo, hi))
	txt += '\nancho 99 %%: %.2f kHz   desplazamiento %+.0f Hz' % (res['obw99_hz'] / 1000, center)
	ax.text(0.01, 0.98, txt, transform=ax.transAxes, va='top', fontsize=8, family='monospace',
	        bbox=dict(facecolor='white', alpha=0.85, edgecolor='#cccccc'))
	ax.legend(loc='upper right', fontsize=8); ax.grid(alpha=0.3)
	ax.set_title(a.title)
	if a.sym:
		pts = res['_pts']
		ax2.hist(pts, bins=160, color='#1f5fa8')
		for x in res['levels_hz']:
			ax2.axvline(x, color='#d9822b', lw=0.8)
		ax2.set_xlabel('desviación en el instante del símbolo (Hz)')
		ax2.set_title('niveles: ' + ' / '.join('%+.0f' % x for x in res['levels_hz']) + ' Hz', fontsize=9)
		ax2.grid(alpha=0.3)
	fig.tight_layout(); fig.savefig(a.png)
if a.json:
	res.pop('_pts', None)
	json.dump(res, open(a.json, 'w'), indent=1)
