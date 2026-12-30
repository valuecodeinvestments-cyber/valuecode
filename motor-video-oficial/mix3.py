import json,re,subprocess,numpy as np
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
sr=48000;DUR=177.3;N=int(DUR*sr);S='/tmp/claude-0/s/284435479202/scratchpad/'
def ld(f,ch,af='anull'):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',af,'-ac',str(ch),'-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype(np.float64)
T=json.load(open('T.json'));U=json.load(open('U.json'));Z=json.load(open('cuts.json'));w=lambda i:T[i]-.05
v=ld(S+'s5/voz.wav',1)[:,0];v=np.pad(v,(0,max(0,N-len(v))))[:N]
m=ld('/home/user/valuecode/ES_Catapult - _91nova.mp3',2);bar=60/139*4
# montaje de la canción: (inicio video, inicio canción, fin video)
a1=9.60+18*bar;a2=a1+11*bar;H=T[190]-.03;D2=170.80
SEG=[(0,13.82-9.60,9.60),(9.60,13.82,a1),(a1,55.26,a2),(a2,96.69-(H-a2),H),(H,96.69,w(304)),(w(307),13.82,w(359)),(w(367),96.69,D2-13.80),(D2-13.80,82.89,D2),(D2,96.69,DUR)]
mm=np.zeros((N,2));xf=int(.02*sr)
for k,(t0,s0,t1) in enumerate(SEG):
    i,j=int(t0*sr),min(N,int(t1*sr)+xf);q=m[int(s0*sr):int(s0*sr)+j-i].copy();nx=SEG[k+1][0] if k+1<len(SEG) else t1
    f=int(.22*sr) if nx-t1>.2 else xf
    q[-f:]*=(np.cos(np.linspace(0,np.pi,f))*.5+.5)[:,None]
    if k:q[:xf//2]*=np.linspace(0,1,xf//2)[:,None]
    mm[i:i+len(q)]+=q
def env(x,ms):
    k=int(sr*ms/1000);return np.sqrt(np.maximum(1e-9,fftconvolve(x**2,np.hanning(2*k)/np.hanning(2*k).sum(),'same')))
l=20*np.log10(env(mm.mean(1),700)+1e-6);g=np.where(l>-55,np.clip((-17-l)*.55,-14,7),0);mm*=10**(g/20)[:,None]
hp=butter(2,38,'high',fs=sr,output='sos');bp=butter(2,[900,4200],'band',fs=sr,output='sos');mm=sosfilt(hp,mm,axis=0);mm-=.42*sosfiltfilt(bp,mm,axis=0)
ve=env(v,60);act=np.clip((20*np.log10(ve+1e-6)+42)/14,0,1);k=int(.20*sr);act=fftconvolve(act,np.hanning(k)/np.hanning(k).sum(),'same')
mu=mm*(10**((-3.0-8.5*act)/20))[:,None]
f=int(.5*sr);mu[:f]*=np.linspace(0,1,f)[:,None];f=int(1.7*sr);mu[-f:]*=(np.cos(np.linspace(0,np.pi,f))*.5+.5)[:,None]
src=open(S+'v1/mix.py').read();a=src.index('R=np.random');b=src.index('W=.13;B=.42');exec(src[a:b])
def lp(x,f,o=2):return sosfilt(butter(o,f,'low',fs=sr,output='sos'),x,axis=0)
def hpf(x,f,o=2):return sosfilt(butter(o,f,'high',fs=sr,output='sos'),x,axis=0)
nz=lambda d:R.standard_normal(int(d*sr));tt=lambda d:np.arange(int(d*sr))/sr
def shutter():
    x=np.zeros(int(.16*sr));
    for a,gg in((0,1),(.07,.8)):
        q=hpf(nz(.03),1800)*np.exp(-tt(.03)*160);i=int(a*sr);x[i:i+len(q)]+=gg*q
    return x/abs(x).max()
def glitch(d=.16):
    n=int(d*sr);x=np.zeros(n);i=0
    while i<n:
        q=int(R.uniform(.006,.022)*sr);fq=R.choice([180,420,900,1800,3200]);seg=np.sign(np.sin(2*np.pi*fq*np.arange(q)/sr))*R.uniform(.2,1);x[i:i+q]=seg[:max(0,min(q,n-i))];i+=q
    return lp(x,5200)*np.linspace(1,.2,n)
def rip(d=.7):
    t=tt(d);x=hpf(nz(d),900);am=np.clip(np.convolve((R.random(len(t))<.006).astype(float),np.exp(-np.arange(700)/160),'full')[:len(t)],0,1.6);y=x*(.18+am)*np.minimum(1,t*30)*np.exp(-t*2.6);return y/abs(y).max()
def thud(f0=150,d=.35):t=tt(d);y=np.sin(2*np.pi*np.cumsum(f0*(.45+.55*np.exp(-t*26)))/sr)*np.exp(-t*13)+.25*lp(nz(d),1800)*np.exp(-t*60);return y/abs(y).max()
def clink(f=2600,d=.6):t=tt(d);y=sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-t*dd) for q,a,dd in((1,1,11),(1.47,.6,14),(2.09,.45,18),(2.87,.3,24)));return y/abs(y).max()
def metal(f=520,d=1.1):t=tt(d);y=sum(a*np.sin(2*np.pi*f*q*t)*np.exp(-t*dd) for q,a,dd in((1,1,6),(1.59,.7,8),(2.33,.5,10),(3.2,.35,14),(4.4,.2,18)))+.6*thud(170,d)[:len(t)];return y/abs(y).max()
def down(d=1.3,f0=420,f1=38):t=tt(d);fr=f0*(f1/f0)**(t/d);p=np.cumsum(fr)/sr;y=lp((2*(p%1)-1),1100)*np.minimum(1,t*40)*(1-t/d)**.6;return y/abs(y).max()
def horn(d=1.7):t=tt(d);y=sum(a*np.sin(2*np.pi*f*t+.4*np.sin(2*np.pi*5*t)) for f,a in((87,1),(130.5,.7),(174,.5),(261,.25),(348,.15)));y=np.tanh(1.4*y)*np.minimum(1,t*7)*np.minimum(1,(d-t)*3);return lp(y,900)/2
def zap(d=.5):t=tt(d);y=np.sin(2*np.pi*np.cumsum(90+2200*np.exp(-t*16))/sr)*np.exp(-t*7)+.35*hpf(nz(d),3000)*np.exp(-t*22);return y/abs(y).max()
def beat():
    x=np.zeros(int(.7*sr));
    for a,gg in((0,1),(.24,.72)):q=thud(78,.34);i=int(a*sr);x[i:i+len(q)]+=gg*q
    return x
def pen(d=1.1):t=tt(d);y=sosfilt(butter(2,[2200,7000],'band',fs=sr,output='sos'),nz(d))*(.5+.5*np.sin(2*np.pi*6.5*t+2*np.sin(t*9)))**2*np.minimum(1,t*20)*np.minimum(1,(d-t)*20);return y/abs(y).max()
def crack():
    x=np.zeros(int(.8*sr));
    for a in np.sort(R.uniform(0,.5,16)):q=hpf(nz(.05),1400)*np.exp(-tt(.05)*R.uniform(70,160));i=int(a**1.3*sr);x[i:i+len(q)]+=q*R.uniform(.3,1)
    return x/abs(x).max()
def beep(f=1760,d=.09):t=tt(d);return np.sin(2*np.pi*f*t)*np.minimum(1,t*300)*np.minimum(1,(d-t)*300)
W=.12;B=.40
for t0,k in Z:
    if k=='whip':put(whoosh(),t0-.16,W*1.05)
    if k=='zoom':put(whoosh(.42,240,3400),t0-.16,W*.75)
    if k=='rgb':put(glitch(),t0,.075);put(boom(.9),t0,B*.62)
for a,e,s,k in U:
    if k in'BK':put(boom(1.1),a,B*(.80 if k=='B' else .55))
    if k=='k':put(pop(520,.07),a,.035)
    if k=='d' and 'de' not in s:put(tick(),a,.09)
def ticks(a,b,n,g=.05,ac=1):
    for q in np.linspace(0,1,n)**ac*(b-a)+a:put(tick(),q,g,R.uniform(-.5,.5))
ticks(2.62,3.55,24,.05,1.5)
for q in(3.22,3.36,3.50):put(beep(),q,.035)
ticks(w(16),w(16)+1.25,16);put(boom(1.6,120,34),9.60,B*1.25);put(riser(1.6),7.9,.13)
for q in np.arange(w(30),w(36)-.1,.235):put(shutter(),q,.10)
put(pop(700),w(38),.12);put(zap(),w(50),.17);put(horn(),w(48)-.1,.10)
for i in range(18):put(thud(R.uniform(190,300),.18),w(58)+.05+i*.022,.045,R.uniform(-.6,.6))
for i in range(6):put(pop(500+60*i),w(61)+.05+i*.06,.06)
ticks(w(73),w(77)+.3,26,.05,.8);put(thud(120,.5),w(77)+.75,.26);ticks(w(81),w(81)+.8,12)
for i in(86,94):put(thud(150,.4),w(i)+.1,.22)
put(down(1.2,500,60),w(103)-.2,.09);put(bell(1046),w(112),.10);put(bell(1318),w(112)+.10,.10);put(bell(1568),w(112)+.20,.09)
put(thud(150,.4),w(125),.2);put(thud(170,.3),w(121)+.1,.14)
for i in range(22):put(clink(R.uniform(2300,3600)),w(128)+.05+i*.022,.030,R.uniform(-.6,.6))
for i in range(10):put(clink(2600+120*i),w(134)+.1+i*.05,.035,R.uniform(-.4,.4))
put(riser(1.0),w(143)-.95,.08)
for q in(.02,.32,.62):put(shutter(),Z[[z[0] for z in Z].index(min((z[0] for z in Z),key=lambda c:abs(c-w(146))))][0]+q+.10,.15);put(thud(210,.2),w(146)+q+.2,.10)
put(thud(130,.45),w(150)+.05,.30);put(whoosh(.5,200,2600),w(153)-.05,.08);put(pen(),w(161)-.02,.055)
put(down(1.6,420,110),w(168),.045);put(riser(1.1),H-1.15,.15);put(rip(),H-.05,.34);put(boom(1.5,110,34),H,B*1.0)
ticks(w(179),w(179)+1.35,21,.07);ticks(w(194),w(197),14)
put(whoosh(1.6,160,1500),w(198)+.1,.08);put(crack(),w(203),.30);put(boom(1.2),w(203),B*.55)
put(down(1.1,700,70),w(212),.10)
for i,q in enumerate((233,235)):put(pop(620+120*i),w(q),.13)
put(tick(),w(238),.12);put(thud(140,.4),w(271)+.15,.24)
for i in range(11):put(pop(420+45*i,.06),w(280)+.05+i*.055,.045)
for i in range(9):put(pop(R.uniform(500,1100),.06),w(299)+.05+i*.06,.045,R.uniform(-.7,.7))
put(boom(1.8,100,30),w(305),B*.7);put(thud(160,.35),w(307)+.2,.16);put(thud(120,.45),w(314),.24)
put(down(.8,600,60),w(320),.12);put(zap(.7)*.6,w(341)+.0,.10);put(down(1.5,360,30),w(341),.20)
for i in range(9):put(thud(90,.2),w(341)+i*.075,.09,(-1)**i*.6)
for i in range(18):put(pop(560+20*i,.04),w(332)+i*.045,.028)
put(down(.7,800,60),w(355),.13)
for q in np.arange(w(359)+.12,w(367)-.5,.92):put(beat(),q,.34)
put(riser(1.0),w(367)-1.02,.13);put(boom(1.4),w(367),B*.9)
put(shutter(),w(377)+.05,.15);ticks(w(378),w(378)+1.05,12,.09);put(boom(1.8,90,30),w(381),B*.55)
for i in range(6):put(metal(R.uniform(430,560)),w(393)+.36+i*.07,.085,R.uniform(-.4,.4));put(metal(R.uniform(700,900)),w(401)+.36+i*.07,.065,R.uniform(-.4,.4))
put(thud(140,.4),w(433)+.15,.26);put(down(2.0,480,60),w(456),.075);put(boom(1.1),w(465),B*.35)
put(whoosh(.6),w(479)+.05,.13)
for i,q in enumerate((w(481),w(483),w(486),w(487)+.15)):put(pop(520+90*i),q+.03,.16)
put(whoosh(.5),w(497)-.2,.12);put(thud(110,.5),w(501),.22);put(thud(110,.5),w(504),.22);put(boom(1.6),D2,B*.9);put(riser(1.4),D2-1.42,.13)
put(boom(1.8),w(513),B*.8)
for i,f0 in enumerate((784,1046,1318,1568)):put(bell(f0),w(513)+.05+i*.09,.075)
np.stack([v,v],1).astype(np.float32).tofile('v.f32')
vc=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar','48000','-ac','2','-i','v.f32','-af','equalizer=f=3200:t=q:w=1:g=1.5,acompressor=threshold=-20dB:ratio=2.6:attack=6:release=120:makeup=1','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)[:N]
ac0=act>.5;vc=vc*np.sqrt(np.mean(v[ac0]**2)/np.mean(vc[ac0,0]**2))*10**(2.2/20);v=vc[:,0];x=mu+fx+vc
act2=act>.5;db=lambda q:20*np.log10(np.sqrt(np.mean(q**2))+1e-9)
print('voz',db(v[act2]).round(1),'música bajo voz',db(mu[act2].mean(1)).round(1),'música sola',db(mu[~act2].mean(1)).round(1),'efectos',db(fx.mean(1)).round(1))
x.astype(np.float32).tofile('mix.f32')
base=['ffmpeg','-v','info','-nostats','-y','-f','f32le','-ar','48000','-ac','2','-i','mix.f32','-af']
def lufs(e):return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1])
TG=-10.5;gn=TG-lufs(subprocess.run(base+['ebur128','-f','null','-'],capture_output=True,text=True).stderr)
for _ in range(4):
    ch=f'volume={gn:.2f}dB,aresample=192000,alimiter=limit=.86:attack=4:release=60:level=false,aresample=48000'
    e=lufs(subprocess.run(base+[ch+',ebur128','-f','null','-'],capture_output=True,text=True).stderr);print('ganancia',round(gn,2),'->',e);
    if abs(TG-e)<.12:break
    gn+=(TG-e)*1.1
subprocess.run(base+[ch,'-c:a','pcm_s16le','-ar','48000','mix.wav'],capture_output=True)
