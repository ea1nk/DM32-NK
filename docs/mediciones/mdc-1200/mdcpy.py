# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
# Independent MDC-1200 check from the FM discriminator (48 kHz s16, 10 counts per Hz)
import sys, numpy as np
x = np.fromfile(sys.argv[1], dtype='<i2').astype(float)/10.0
fs, baud = 48000, 1200; spb = fs//baud
t = np.arange(spb)/fs
c12, c18 = np.exp(-2j*np.pi*1200*t), np.exp(-2j*np.pi*1800*t)
def tones(off):
    n = (len(x)-off)//spb; w = x[off:off+n*spb].reshape(n, spb)
    w = w - w.mean(axis=1, keepdims=True)
    return np.abs(w@c12), np.abs(w@c18)
best = None
SYNC = 0x07092A446F
for off in range(spb):
    e12, e18 = tones(off)
    last, bits = 1, []
    for a, b in zip(e12, e18):
        bit = last if a > b else 1-last; bits.append(bit); last = bit
    v = 0
    for i, bit in enumerate(bits):
        v = ((v << 1) | bit) & ((1 << 40)-1)
        if i >= 39:
            for inv, target in ((0, SYNC), (1, SYNC ^ ((1 << 40)-1))):
                errs = bin(v ^ target).count('1')
                if errs <= 2 and (best is None or errs < best[0]):
                    best = (errs, off, i, inv, bits, e12, e18)
if best is None: sys.exit('no sync word found')
errs, off, i, inv, bits, e12, e18 = best
k0 = i - 39
pre = bits[k0-56:k0]
data = bits[i+1:i+1+112]
if inv: data = [1-b for b in data]; pre = [1-b for b in pre]
print('sync at %.3f s, %d bit errors in sync, inverted=%d, timing offset %d samples' % ((off+k0*spb)/fs, errs, inv, off))
print('preamble 56 bits: %s' % ''.join(map(str, pre)))
d = [0]*14
for k in range(112):
    if data[k]:
        n = 7*(k % 16) + k//16; d[n >> 3] |= 1 << (n & 7)
print('bytes:', ' '.join('%02X' % b for b in d))
crc = 0
for b in d[:4]:
    crc ^= b
    for _ in range(8): crc = (crc >> 1) ^ (0x8408 if crc & 1 else 0)
crc = ~crc & 0xFFFF
sr = 0; bad = 0
for i2 in range(7):
    par = 0
    for j in range(8):
        sr = ((sr << 1) | ((d[i2] >> j) & 1)) & 0xFF
        par |= ((sr ^ (sr >> 2) ^ (sr >> 5) ^ (sr >> 6)) & 1) << j
    bad += bin(par ^ d[7+i2]).count('1')
print('op %02X arg %02X unit %d (0x%04X); CRC sent %04X computed %04X %s; parity bits wrong: %d' %
      (d[0], d[1], (d[2] << 8) | d[3], (d[2] << 8) | d[3], d[4] | (d[5] << 8), crc,
       'OK' if crc == (d[4] | (d[5] << 8)) else 'BAD', bad))
# tone levels over the burst, and deviation
s0 = off + (k0-56)*spb; s1 = off + (i+113)*spb
seg = x[s0:s1]
print('burst %.3f..%.3f s (%.1f ms); peak deviation %.0f Hz, rms %.0f Hz' % (s0/fs, s1/fs, (s1-s0)/fs*1e3, np.percentile(np.abs(seg), 99), np.sqrt(np.mean(seg**2))))
sp = np.abs(np.fft.rfft(seg*np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1/fs)
for ft in (1200, 1800):
    j = np.argmax(sp*(abs(f-ft) < 60)); print('  peak near %d Hz at %.1f Hz' % (ft, f[j]))
