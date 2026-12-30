"""Voz natural: edita la grabación original sin estiramiento espectral ni reducción de ruido.
Quita tiempo recortando periodos completos de la voz en los puntos donde la onda se repite casi igual."""
import re,json,subprocess,sys,numpy as np
from scipy.signal import butter,sosfiltfilt,fftconvolve
sr=48000;S5='/tmp/claude-0/s/284435479202/scratchpad/s5/'
A=sys.argv[1]
o=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',A,'-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
x=.8*o[:,0]+.4*o[:,1]
raw=np.fromfile(S5+'raw.f32',np.float32).astype(float)
q=slice(30*sr,34*sr);k=max(range(-9000,9001,8),key=lambda k:np.dot(raw[q],x[q.start+k:q.stop+k]));k=max(range(k-8,k+9),key=lambda k:np.dot(raw[q],x[q.start+k:q.stop+k]))
c=np.dot(raw[q],x[q.start+k:q.stop+k])/np.sqrt(np.dot(raw[q],raw[q])*np.dot(x[q.start+k:q.stop+k],x[q.start+k:q.stop+k]));print('alineación',k,'corr',round(c,3))
x=np.concatenate([x[k:],np.zeros(sr*2)]) if k>=0 else np.concatenate([np.zeros(-k),x,np.zeros(sr*2)])
x=sosfiltfilt(butter(2,55,'high',fs=sr,output='sos'),x)
src=open(S5+'edl.py').read();src=src[:src.index("O=[]")].replace("'w","'"+S5+"w").replace("'raw.f32'","'"+S5+"raw.f32'").replace(".tofile('ed.f32')","")
src=src.replace('x=np.fromfile','xr=np.fromfile').replace('len(x)','len(xr)').replace('np.mean(x[','np.mean(xr[').replace('seg=x[','seg=xr[')
G={};exec(src,G);mp=G['mp'];TEMPO=G['TEMPO'];T=G['T'];CUT=G['CUT']
N=int(T/TEMPO*sr);y=np.zeros(N+sr)
def quitar(s,R):
    """quita R muestras de s con cortes sincronizados con el tono; devuelve señal y calidad media"""
    n=len(s);e=np.sqrt(fftconvolve(s**2,np.ones(960)/960,'same').clip(0));emx=np.percentile(e,95)+1e-9
    rate=R/n;done=0;p=int(.012*sr);cuts=[];h=480;Q=[]
    while done<R-40 and p<n-1700:
        # ventana de búsqueda: hasta que la deriva llegue a 35 ms
        lo=p;hi=min(n-1700,int((done+ .040*sr)/rate));hi=max(hi,lo+240)
        best=None
        for c0 in range(lo,min(hi,lo+int(.26*sr)),96):
            if c0*rate-done<-.030*sr:continue
            a=s[c0-h if c0>=h else 0:c0+h];i0=max(0,c0-h);Lm=min(int(.0245*sr),R-done+60,n-c0-h-1);Ln=int(.0045*sr)
            if Lm<=Ln:continue
            seg=s[i0+Ln:i0+Lm+len(a)];cc=np.correlate(seg,a,'valid');cs=np.cumsum(np.r_[0,seg**2]);en=cs[len(a):]-cs[:-len(a)]
            r=cc/np.sqrt(en*np.dot(a,a)+1e-12);j=int(np.argmax(r));w=max(.45,(e[c0]/emx)**.6)
            cost=(1-r[j])*w+.003*abs(c0*rate-done-j*.5)/480
            if best is None or cost<best[0]:best=(cost,c0,Ln+j,r[j],w)
        if best is None:p=hi;continue
        _,c0,L,r,w=best;cuts.append((c0,L,r));done+=L;p=c0+L+int(.028*sr);Q.append((r,w))
    out=[];pos=0;f=300
    s2=s
    out=np.zeros(0);prev=0
    parts=[]
    for c0,L,r in cuts:
        parts.append((prev,c0));prev=c0+L
    parts.append((prev,n))
    y=np.zeros(n);t=0
    for i,(a,b) in enumerate(parts):
        a1=a-f//2 if i else a;b1=b+f//2 if i<len(parts)-1 else b
        g=s[max(0,a1):b1].copy();off=t-(a-max(0,a1))
        if i:
            rr=cuts[i-1][2];u=np.linspace(0,1,f);v=np.sin(u*np.pi/2)**2 if rr>.6 else np.sin(u*np.pi/2);g[:f]*=v
        if i<len(parts)-1:
            rr=cuts[i][2];u=np.linspace(1,0,f);v=np.sin(u*np.pi/2)**2 if rr>.6 else np.sin(u*np.pi/2);g[-f:]*=v
        y[off:off+len(g)]+=g;t+=b-a
    return y[:t],Q,done
QQ=[];EX=[];OV=[]
for k,(a0,b0,t0) in enumerate(mp):
    s=x[int(a0*sr):int(b0*sr)];ts=int(t0/TEMPO*sr);want=int(len(s)/TEMPO);z,q,d=quitar(s,len(s)-want);QQ+=q
    if len(z)-want>int(.012*sr):z,q,_=quitar(z,len(z)-want);QQ+=q
    EX.append((len(z)-want)/sr)
    # hueco siguiente: cola de la palabra + respiración real, no silencio digital
    cutj=any(abs(b0-c)<.02 for c,_ in CUT)
    if k+1<len(mp):
        gap=int(mp[k+1][2]/TEMPO*sr)-(ts+len(z));gs=x[int(b0*sr):int(mp[k+1][0]*sr)]
    else:gap=int(.35*sr);gs=x[int(b0*sr):int(b0*sr)+gap]
    f=int(.006*sr);OV.append(gap/sr)
    if gap>f*2 and not cutj and len(gs)>=gap:
        m=min(int(gap*.35),int(.10*sr));X=min(int(.03*sr),m-1,gap-m-1);r=gs[-(gap-m+X):] if len(gs)>gap+X else gs[-(gap-m+X):]
        fill=np.zeros(gap);u=np.sin(np.linspace(0,1,X)*np.pi/2);h=gs[:m].copy();h[-X:]*=u[::-1];fill[:m]+=h;r=r[-(gap-m+X):].copy();r[:X]*=u;fill[m-X:m-X+len(r)]+=r
        z=np.concatenate([z,fill]);y[ts:ts+len(z)]+=z
    else:
        z[:48]*=np.linspace(0,1,48);z[-96:]*=np.linspace(1,0,96);y[ts:ts+len(z)]+=z
r=np.array(QQ);print('cortes',len(r),'parecido ponderado',np.average(r[:,0],weights=r[:,1]).round(3),'p10 en voz fuerte',np.percentile(r[r[:,1]>.5,0],10).round(3))
y[:N].astype(np.float32).tofile('vn.f32');print('dur',N/sr)
# referencia sin tocar la velocidad
print('sobrante ms',np.percentile(np.array(EX)*1000,[50,90,100]).round(1),'huecos negativos',[(i,round(g*1000)) for i,g in enumerate(OV) if g<-.002],'cortes/s',round(len(QQ)/176.5,1))
