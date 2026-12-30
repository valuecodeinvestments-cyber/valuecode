import json,numpy as np,subprocess
sr=48000;x=np.fromfile('raw.f32',np.float32).astype(np.float64)
A,B,Cc=[json.load(open(f)) for f in('w0.json','w1.json','w2.json')]
W=[w for w in A if w[1]<103.45]+[w for w in Cc if w[1]<133.0]+[w for w in B if w[1]>=133.3 and w[1]<216.5]
n=480;r=20*np.log10(np.sqrt(np.mean(x[:len(x)//n*n].reshape(-1,n)**2,1))+1e-9);s=r<-66;sil=[];i=0
while i<len(s):
    if s[i]:
        j=i
        while j<len(s) and s[j]:j+=1
        if j-i>=14:sil.append([i/100,j/100])
        i=j
    else:i+=1
CUT=[(56.17,57.50)]
# tramos de voz
sp=[];p=.70
for a,b in sil+[[216.85,218.6]]:
    if a>p+.05:sp.append([p,a])
    p=max(p,b)
sp=[q for q in sp if q[0]<216.8]
out=[]
for a,b in sp:
    for c,d in CUT:
        if a<c<b:
            out.append([a,c]);a=d if d<b else None
        elif a is not None and c<=a<d:
            a=d if d<b else None
        if a is None:break
    if a is not None and b-a>.05:out.append([a,b])
ends={round(w[2],2):w[0] for w in W}
def punct(t):  # signo que cierra la palabra anterior a t
    q=[w for w in W if w[1]<t-.05];return q[-1][0][-1] if q else ''
long_={11.5:.30,14.0:.42,51.6:.42,27.9:.40,80.9:.20,124.2:.45,131.7:.45,204.9:.40,212.3:.42,88.0:.45,47.0:.35}
y=[];mp=[];t=.25
for k,(a,b) in enumerate(out):
    pre,post=.035,.075;a0=max(0,a-pre);b0=min(b+post,out[k+1][0] if k+1<len(out) else 1e9)
    if any(abs(b-c)<.02 for c,_ in CUT):b0=b
    seg=x[int(a0*sr):int(b0*sr)].copy();f=int(.008*sr);seg[:f]*=np.linspace(0,1,f);seg[-f:]*=np.linspace(1,0,f)
    y.append((t,seg));mp.append((a0,b0,t));t+=b0-a0
    if k+1<len(out):
        g=max(0,out[k+1][0]-b);pc=punct(b+.06);tg={'.':.24,'?':.26,',':.13}.get(pc,.07)
        for q,v in long_.items():
            if abs(q-b)<.75 and g>.35:tg=v
        if any(abs(b-c)<.02 for c,_ in CUT):tg=.0;g=0
        t+=min(max(0,g-.11),tg)
T=t+.4;v=np.zeros(int(T*sr))
for t0,seg in y:i=int(t0*sr);v[i:i+len(seg)]+=seg
v.astype(np.float32).tofile('ed.f32');TEMPO=1.08
def m(t):
    for a,b,o in mp:
        if t<a:return o/TEMPO
        if t<=b:return (o+t-a)/TEMPO
    return T/TEMPO
O=[]
for w,a,b,p in W:
    if any(c<=a and b<=d for c,d in CUT):continue
    if w.startswith('crecieron') and a<57:a=57.52
    for c,d in sil:
        if c<=a+.03<d or (a<c<b and c-a<.10):a=d
        if a<c<b and (b-d)<.12 and c-a>.1:b=c
    O.append([w,round(m(a),3),round(m(max(b,a+.05)),3)])
json.dump(O,open('wt.json','w'),ensure_ascii=False)
ch=f'highpass=f=75,afftdn=nr=8:nf=-72,volume=20dB,equalizer=f=230:t=q:w=1.1:g=-2.5,equalizer=f=120:t=q:w=1:g=1.5,equalizer=f=3400:t=q:w=1.2:g=2.5,highshelf=f=9000:g=2,acompressor=threshold=-22dB:ratio=3:attack=8:release=140:makeup=3dB,deesser=i=.35:m=.5:f=.5,rubberband=tempo={TEMPO}:pitchq=quality:formant=preserved,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000'
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','ed.f32','-af',ch,'-ar','48000','voz.wav'])
print('dur',round(T/TEMPO,1),len(out),'tramos');print(' '.join(f'{i}:{w[0]}@{w[1]}' for i,w in enumerate(O)))
