# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
import sys, numpy as np
exec(open('tran.py').read().split("res = {}")[0].replace("a = ap.parse_args()", "a = ap.parse_args(sys.argv[1:2] + ['--spacing', sys.argv[2]])"))
e = np.diff(on.astype(int)); ups = np.where(e == 1)[0]; dns = np.where(e == -1)[0]
w = int(fs * 0.003)
def pk(i): return max(db(lo[max(0,i-w):i+w].max()), db(hi[max(0,i-w):i+w].max()))
print('edges up %d down %d' % (len(ups), len(dns)))
print('first keyup %.1f dBc' % pk(ups[0]))
if len(ups) > 2:
	print('slot ups median %.1f  max %.1f' % (np.median([pk(i) for i in ups[1:]]), max(pk(i) for i in ups[1:])))
	print('slot downs median %.1f  max %.1f' % (np.median([pk(i) for i in dns[:-1]]), max(pk(i) for i in dns[:-1])))
print('last keydown %.1f dBc' % pk(dns[-1]))
# power fall time 90->10 % at the last keydown and rise at first keyup
for nm, i in (('rise', ups[0]), ('fall', dns[-1])):
	seg = c0[i - 2000:i + 2000]
	a90 = np.where(seg > 0.9 * top)[0]; a10 = np.where(seg > 0.1 * top)[0]
	print(nm, '10-90 %% approx %.2f ms' % (abs((a90[0] - a10[0]) if nm == 'rise' else (a10[-1] - a90[-1])) / fs * 1e3))
