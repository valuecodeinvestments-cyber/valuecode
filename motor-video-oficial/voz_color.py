import numpy as np,subprocess
from scipy.signal import welch,fftconvolve,firwin2
from scipy.ndimage import gaussian_filter1d
sr=48000;x=np.fromfile('vn.f32',np.float32).astype(float);n=len(x)
def env(v,ms):
    k=int(sr*ms/1000);w=np.hanning(2*k);return np.sqrt(np.maximum(1e-14,fftconvolve(v**2,w/w.sum(),'same')))
e=20*np.log10(env(x,25));vo=e>np.percentile(e,95)-22
# 1) color: acercar el espectro al de una voz masculina bien grabada, con límites suaves
f,p=welch(x[vo],sr,nperseg=4096);L=10*np.log10(p+1e-20)
fo=np.array([100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500])
byrne=np.array([57.7,57.6,56.0,57.6,58.8,58.4,59.6,60.0,58.2,54.4,52.5,51.7,49.0,46.8,45.3,44.5,42.9,42.4,43.7,42.7,41.5,40.0])-10*np.log10(fo*.2316)
ours=np.array([10*np.log10(np.mean(p[(f>=a/1.122)&(f<a*1.122)])+1e-20) for a in fo]);d=byrne-ours;d-=np.mean(d[4:9])
print('diferencia por banda',dict(zip(fo.tolist(),d.round(1).tolist())))
g=np.clip(gaussian_filter1d(d,1.4)*.55,-3.5,6.5);print('ecualización',dict(zip(fo.tolist(),g.round(1).tolist())))
g[:3]=np.minimum(g[:3],[1.0,1.8,1.8]);g[-2:]=np.minimum(g[-2:],[4.2,4.2])
ff=np.r_[0,60,fo,16000,20000,24000];gg=np.r_[g[0],g[0],g,g[-1]*.6,0,0];h=firwin2(4097,ff,10**(gg/20),fs=sr);y=fftconvolve(x,h,'same')
# 2) nivel por frase: lento, como subir y bajar el volumen a mano
e=env(y,350);l=20*np.log10(e);act=l>np.percentile(l,90)-18;tg=np.median(l[act]);gr=np.where(act,np.clip((tg-l)*.55,-4,4),np.nan)
i=np.arange(n);ok=~np.isnan(gr);gr=np.interp(i[::480],i[ok][::50],gr[ok][::50]);gr=gaussian_filter1d(gr,22);y*=10**(np.interp(i,i[::480],gr)/20)
y*=10**((-19-20*np.log10(np.sqrt(np.mean(y[vo]**2))))/20);y.astype(np.float32).tofile('ve.f32')
# 3) compresión ligera y control de eses
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 1 -i ve.f32 -af acompressor=threshold=-20dB:ratio=1.8:attack=18:release=220:knee=6:makeup=1,deesser=i=.12:m=.4:f=.5 -c:a pcm_f32le voz_natural.wav'.split())
