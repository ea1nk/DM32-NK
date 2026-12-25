# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
import sys, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
cap, out, title, which = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
FS=2e6; DEC=10; fs=FS/DEC
raw=np.fromfile(cap,np.int8).astype(np.float32); iq=(raw[0::2]+1j*raw[1::2])/128; n=len(iq)//DEC*DEC
bb=(iq[:n]*np.exp(-2j*np.pi*1e5*np.arange(n)/FS)).reshape(-1,DEC).mean(axis=1)
L=401; tt=np.arange(L)-L//2; h=np.sinc(tt*20e3/fs)*np.hamming(L)*20e3/fs; bb=np.convolve(bb,h,'same')
p=np.convolve(np.abs(bb)**2,np.ones(5)/5,'same'); top=np.percentile(p,99); on=p>top*1e-3
e=np.diff(on.astype(int)); ups=np.where(e==1)[0]; dns=np.where(e==-1)[0]
fig,axs=plt.subplots(2,2,figsize=(12,6),dpi=110,sharey='row')
for col,(nm,i) in enumerate((('subida', ups[len(ups)//2] if which=='mid' else ups[0]),('bajada', dns[len(dns)//2] if which=='mid' else dns[-1]))):
    s=slice(i-int(fs*0.002),i+int(fs*0.002)); t=(np.arange(s.start,s.stop)-i)/fs*1e3
    axs[0,col].plot(t,10*np.log10(p[s]/top+1e-12),color='#1f5fa8'); axs[0,col].set_ylim(-60,5); axs[0,col].set_title(nm+' (potencia, dB)')
    fr=np.diff(np.unwrap(np.angle(bb[s.start-1:s.stop])))*fs/2/np.pi
    fr=np.convolve(fr,np.ones(5)/5,'same'); fr[10*np.log10(p[s]/top+1e-12)<-40]=np.nan
    axs[1,col].plot(t,fr/1000,color='#d9822b'); axs[1,col].set_ylim(-15,15); axs[1,col].set_title(nm+' (frecuencia instantánea, kHz; oculta bajo -40 dB)')
    for ax in axs[:,col]: ax.grid(alpha=0.3); ax.set_xlabel('ms')
fig.suptitle(title); fig.tight_layout(); fig.savefig(out)
