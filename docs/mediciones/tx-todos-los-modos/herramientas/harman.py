# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
import numpy as np, glob, sys, re, collections
tag=sys.argv[1]; D=(sys.argv[2] if len(sys.argv) > 2 else 'harm') + '/'
gain={'F':10,'H2a':36,'H2b':44,'H3a':36,'H3b':44}
def meas(p):
    a=np.fromfile(p,np.int8).astype(np.float32); z=(a[0::2]+1j*a[1::2])/128; z=z[200000:]
    n=2**15; w=np.hanning(n); P=np.mean([np.abs(np.fft.fftshift(np.fft.fft(z[i:i+n]*w)))**2 for i in range(0,len(z)-n,n)],axis=0)/(w.sum()**2)
    f=np.fft.fftshift(np.fft.fftfreq(n,1/2e6)); off=1e5
    m=abs(f-off)<5000; pk=10*np.log10(P[m].max()); nz=10*np.log10(np.median(P[abs(f-off)<60e3]))
    return pk, pk-nz, np.abs(a).max()
res=collections.defaultdict(dict)
for p in glob.glob(D+tag+'_*.iq'):
    k,r=re.match(r'.*_(\w+?)_(\d+)\.iq',p).groups(); res[int(r)][k]=meas(p)
out=collections.defaultdict(list)
for r,d in sorted(res.items()):
    if 'F' not in d or d['F'][1]<30: continue   # no carrier in this round
    for k in ('H2a','H2b','H3a','H3b'):
        if k in d: out[k].append(d[k][0]-gain[k]+gain['F']-d['F'][0]); 
    out['Fsnr'].append(d['F'][1]); out['adc'].append(d['F'][2])
print(tag,'rondas con portadora',len(out['Fsnr']),'SNR fundamental %.0f dB'%np.median(out['Fsnr']) if out['Fsnr'] else '', 'ADC', max(out['adc']) if out['adc'] else '')
for k in ('H2a','H2b','H3a','H3b'):
    if out[k]: print('  %s: %.1f dBc (mediana de %d, de %.1f a %.1f)'%(k,np.median(out[k]),len(out[k]),min(out[k]),max(out[k])))
