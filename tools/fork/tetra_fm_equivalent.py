#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
# TETRA pi/4-DQPSK (EN 300 392-2 5.3, 5.6: 18 ksymbol/s, root raised cosine 0.35) seen as FM: the envelope it would lose,
# the deviation and the modulation bandwidth a frequency modulator would need. Backs docs/tetra-tx-limits.md
import numpy as np, math
rng=np.random.default_rng(1); N=20000; sps=32; fs=18000*sps
step=np.array([math.pi/4,3*math.pi/4,-math.pi/4,-3*math.pi/4])
sym=np.exp(1j*np.cumsum(step[rng.integers(0,4,N)]))
def rrc(t,a=0.35):
    if abs(t)<1e-9: return 1-a+4*a/math.pi
    if abs(abs(t)-1/(4*a))<1e-9:
        p=math.pi/(4*a); return a/math.sqrt(2)*((1+2/math.pi)*math.sin(p)+(1-2/math.pi)*math.cos(p))
    return (math.sin(math.pi*t*(1-a))+4*a*t*math.cos(math.pi*t*(1+a)))/(math.pi*t*(1-(4*a*t)**2))
h=np.array([rrc((i-8*sps)/sps) for i in range(16*sps+1)])
up=np.zeros(N*sps,complex); up[::sps]=sym; x=np.convolve(up,h)[8*sps:-8*sps]
env=np.abs(x); f=np.diff(np.unwrap(np.angle(x)))*fs/(2*math.pi)
P=np.abs(np.fft.rfft(f*np.hanning(len(f))))**2; fr=np.fft.rfftfreq(len(f),1/fs); c=np.cumsum(P)/P.sum()
print("envelope min/max vs rms: %.2f %.2f"%(env.min()/np.sqrt(np.mean(env**2)), env.max()/np.sqrt(np.mean(env**2))))
print("inst freq p99 %.1f kHz, p99.9 %.1f kHz, rms %.1f kHz"%(np.percentile(abs(f),99)/1e3,np.percentile(abs(f),99.9)/1e3,np.sqrt(np.mean(f**2))/1e3))
print("freq signal 99%% power below %.1f kHz, 99.9%% below %.1f kHz"%(fr[np.searchsorted(c,0.99)]/1e3, fr[np.searchsorted(c,0.999)]/1e3))
