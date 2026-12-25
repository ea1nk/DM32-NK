# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
import numpy as np, sys
def peak(path, off=1e5, fs=2e6):
    a=np.fromfile(path,np.int8).astype(np.float32); z=(a[0::2]+1j*a[1::2])/128
    z=z[int(1.6*fs):int(3.6*fs)]; n=2**15; w=np.hanning(n)
    P=np.mean([np.abs(np.fft.fftshift(np.fft.fft(z[i:i+n]*w)))**2 for i in range(0,len(z)-n,n)],axis=0)/(w.sum()**2)
    f=np.fft.fftshift(np.fft.fftfreq(n,1/fs))
    m=abs(f-off)<3000; noise=np.median(P[abs(f-off)<50e3])
    return 10*np.log10(P[m].max()), 10*np.log10(noise), np.abs(a).max()
F=peak('fm_carrier_hub.iq'); print('fundamental (LNA0 VGA10): %.1f dBFS, adc %d'%(F[0],F[2]))
for h in (2,3):
    for g in (16,24):
        p=peak('h%d_l%d.iq'%(h,g)); gain=(g-0)+(20-10)
        print('H%d LNA%d: %.1f dBFS (suelo %.1f) -> %.1f dBc (corrigiendo %d dB de ganancia)'%(h,g,p[0],p[1],p[0]-gain-F[0],gain))
