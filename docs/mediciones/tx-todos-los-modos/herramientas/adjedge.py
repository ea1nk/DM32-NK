# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
import sys, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
FS=2e6; DEC=10; fs=FS/DEC; bw=8500
L=801; t=np.arange(L)-L//2; h=np.sinc(t*bw/fs)*np.hamming(L)*bw/fs
def load(p):
    raw=np.fromfile(p,np.int8).astype(np.float32); iq=(raw[0::2]+1j*raw[1::2])/128; n=len(iq)//DEC*DEC
    return (iq[:n]*np.exp(-2j*np.pi*1e5*np.arange(n)/FS)).reshape(-1,DEC).mean(axis=1)
def ch(bb,f0,sm=10):
    x=np.convolve(bb*np.exp(-2j*np.pi*f0*np.arange(len(bb))/fs),h,'same'); return np.convolve(np.abs(x)**2,np.ones(sm)/sm,'same')
out=sys.argv[1]; caps=sys.argv[2::2]; labs=sys.argv[3::2]
fig,axs=plt.subplots(1,2,figsize=(12,4.5),dpi=110,sharey=True)
for cap,lab,col in zip(caps,labs,['#c0392b','#1f5fa8']):
    bb=load(cap); c0=ch(bb,0); top=np.percentile(c0,99); on=c0>top*1e-3
    e=np.diff(on.astype(int)); ups=np.where(e==1)[0]; dns=np.where(e==-1)[0]
    up=ch(bb,12500); lo=ch(bb,-12500); adj=np.maximum(up,lo)
    W=int(fs*0.003)
    for k,(edges,name) in enumerate(((ups[2:-2],'subida'),(dns[2:-2],'bajada'))):
        segs=np.array([adj[i-W:i+W] for i in edges if i-W>0 and i+W<len(adj)])
        pw=np.array([c0[i-W:i+W] for i in edges if i-W>0 and i+W<len(adj)])
        tt=(np.arange(2*W)-W)/fs*1e3
        axs[k].plot(tt,10*np.log10(np.median(segs,0)/top+1e-15),color=col,lw=1.2,label=lab+': canal adyacente')
        axs[k].plot(tt,10*np.log10(np.median(pw,0)/top+1e-15),color=col,lw=0.8,ls=':',label=lab+': canal propio')
        axs[k].set_title('DMR, '+name+' de cada ráfaga (mediana de %d)'%len(segs))
        pk=10*np.log10(np.median(segs,0).max()/top); print(lab,name,'pico adyacente mediano %.1f dBc'%pk)
for ax in axs:
    ax.axhline(-50,color='red',ls='--',lw=0.8,label='límite EN 300 113 7.9.4.2'); ax.set_ylim(-75,3); ax.grid(alpha=.3); ax.set_xlabel('ms desde el flanco')
axs[0].set_ylabel('dBc (ventana de 0,05 ms)'); axs[1].legend(fontsize=7,loc='lower left')
fig.tight_layout(); fig.savefig(out)
