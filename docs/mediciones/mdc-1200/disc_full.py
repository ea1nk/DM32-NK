# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
import sys, numpy as np
raw = np.fromfile(sys.argv[1], dtype=np.int8).astype(np.float32)
iq = (raw[0::2] + 1j*raw[1::2]) / 128.0
fs0 = 2e6; n = len(iq); t = np.arange(n)/fs0
bb = iq*np.exp(-2j*np.pi*100000*t); dec = 40; m = n//dec
bb = bb[:m*dec].reshape(m, dec).mean(axis=1); fs = fs0/dec
blk = int(fs*0.01); pw = np.array([np.mean(np.abs(bb[i:i+blk])**2) for i in range(0, len(bb)-blk, blk)])
on = pw > pw.max()/2; first, last = np.argmax(on), len(on)-np.argmax(on[::-1])
sig = bb[max(0, first-3)*blk:(last+3)*blk]
dev = np.angle(sig[1:]*np.conj(sig[:-1]))*fs/(2*np.pi)
dev -= np.median(dev[len(dev)//4:3*len(dev)//4])  # rough carrier offset
tt = np.arange(0, len(dev)/fs, 1/48000)
out = np.interp(tt, np.arange(len(dev))/fs, dev)*10
np.clip(out, -32000, 32000).astype('<i2').tofile(sys.argv[2])
print('%.3f s, carrier %.2f..%.2f' % (len(out)/48000, first*0.01, last*0.01))
