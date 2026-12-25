# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 EA1NK
import sys, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
FS=2e6; DEC=10; fs=FS/DEC
def load(p):
    raw=np.fromfile(p,np.int8).astype(np.float32); iq=(raw[0::2]+1j*raw[1::2])/128; n=len(iq)//DEC*DEC
    return (iq[:n]*np.exp(-2j*np.pi*1e5*np.arange(n)/FS)).reshape(-1,DEC).mean(axis=1)
def filt(bw): L=801; t=np.arange(L)-L//2; return np.sinc(t*bw/fs)*np.hamming(L)*bw/fs
h85=filt(8500); h20=filt(20000)
def ch(bb,f0,h,sm=10):
    x=np.convolve(bb*np.exp(-2j*np.pi*f0*np.arange(len(bb))/fs),h,'same'); return np.convolve(np.abs(x)**2,np.ones(sm)/sm,'same')
out=sys.argv[1]; caps=list(zip(sys.argv[2::3],sys.argv[3::3],sys.argv[4::3]))
fig,axs=plt.subplots(3,2,figsize=(13,10),dpi=105)
for p,lab,col in caps:
    bb=load(p); c0=ch(bb,0,h20); adj=np.maximum(ch(bb,12500,h85),ch(bb,-12500,h85))
    ref=np.percentile(c0,90); on=c0>ref*1e-4
    first=np.argmax(on); last=len(on)-np.argmax(on[::-1])
    ph=np.angle(bb); fr=np.diff(np.unwrap(ph))*fs/2/np.pi; fr=np.convolve(fr,np.ones(20)/20,'same')
    for k,(i,name,pre,post) in enumerate(((first,'al pulsar',0.002,0.008),(last,'al soltar',0.012,0.002))):
        s=slice(i-int(fs*pre),i+int(fs*post)); tt=(np.arange(s.start,s.stop)-i)/fs*1e3
        loc=np.median(c0[i+int(fs*0.05):i+int(fs*0.15)]) if k==0 else np.median(c0[i-int(fs*0.08):i-int(fs*0.03)])
        axs[0,k].plot(tt,10*np.log10(c0[s]/loc+1e-15),color=col,lw=1,label=lab)
        a=10*np.log10(adj[s]/loc+1e-15)
        axs[1,k].plot(tt,a,color=col,lw=1,label='%s: pico %.1f dBc'%(lab,a.max()))
        f=fr[s.start:s.stop].copy(); f[10*np.log10(c0[s]/loc+1e-15)<-40]=np.nan
        axs[2,k].plot(tt,(f-np.nanmedian(fr[i-int(fs*0.05):i]) if k else f-np.nanmedian(fr[i+int(fs*0.05):i+int(fs*0.1)]))/1000,color=col,lw=0.8,label=lab)
        print(lab,name,'pico adyacente %.1f dBc'%a.max())
        axs[0,k].set_title('FM, '+name+': potencia en el propio canal'); axs[1,k].set_title('FM, '+name+': potencia en el canal adyacente')
        axs[2,k].set_title('FM, '+name+': frecuencia (oculta bajo −40 dB)')
for ax in axs[:2].flat: ax.set_ylim(-75,5)
for ax in axs[1]: ax.axhline(-50,color='red',ls='--',lw=0.8)
for ax in axs[2]: ax.set_ylim(-8,8); ax.set_ylabel('kHz')
for ax in axs.flat: ax.grid(alpha=.3); ax.legend(fontsize=7.5,loc='lower left'); ax.set_xlabel('ms desde el flanco')
fig.tight_layout(); fig.savefig(out)
