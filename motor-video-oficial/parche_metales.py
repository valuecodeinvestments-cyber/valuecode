"""Reordena la frase de los metales con la grabación original, a velocidad real.
Antes: «…y el cobre un 20 %. Producto … del dólar y también el cobre que está muy ligado a la inversión en IA.»
Ahora: «…y el cobre un 20 %, que está muy ligado a la inversión en IA. Producto … tasas y el crecimiento del dólar.»"""
import numpy as np,sys,subprocess,parselmouth
from parselmouth.praat import call
from scipy.signal import butter,sosfiltfilt
sr=48000;o=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(float)
x=.8*o[:,0]+.4*o[:,1];x=sosfiltfilt(butter(2,55,'high',fs=sr,output='sos'),x)
y=np.fromfile('vn_c.f32',np.float32).astype(float);I=lambda t:int(round(t*sr))
def dolar():
    # «…del dólar» subía de tono porque la frase seguía; ahora la frase termina ahí: bajar solo el final
    a,b=173.915,175.12;s=x[I(a):I(b)];S=parselmouth.Sound(s/np.abs(s).max()*.7,sr);M=call(S,'To Manipulation',.005,90,320);P=call(M,'Extract pitch tier')
    c=174.76-a;call(P,'Remove points between',c,9.)
    for t,f in((174.765,199),(174.83,186),(174.90,160),(174.97,138),(175.05,122),(175.12,116)):call(P,'Add point',t-a,f)
    call([P,M],'Replace pitch tier');z=call(M,'Get resynthesis (overlap-add)').values[0][:len(s)]*np.abs(s).max()/.7
    z=np.pad(z,(0,len(s)-len(z)));n=I(174.70-a);k=np.clip((np.arange(len(s))-n)/I(.03),0,1);k=k*k*(3-2*k);q=s*(1-k)+z*k   # antes de 174.70 queda la voz intacta
    q[-I(.09):]*=np.cos(np.linspace(0,np.pi/2,I(.09)));return q
SEG=[(135.37,x[I(177.385):I(180.04)]),(138.60,x[I(169.44):I(172.54)]),(141.96,x[I(167.50):I(167.712)]),(141.96+.212,dolar())]
t0,t1=135.075,144.015;room=x[I(175.28):I(175.92)];room=room/np.sqrt(np.mean(room**2))*np.sqrt(np.mean(x[I(172.55):I(172.68)]**2))
n=I(t1)-I(t0);r=np.zeros(n+sr);p=0;h=I(.12)
while p<n:
    g=room.copy();w=np.sin(np.linspace(0,np.pi/2,h));g[:h]*=w;g[-h:]*=w[::-1];e=min(len(r),p+len(g));r[p:e]+=g[:e-p];p+=len(g)-h
z=r[:n]
for k,(t,s) in enumerate(SEG):
    s=s.copy();f=I(.004 if k in(2,3) else .010);u=np.linspace(0,1,f);s[:f]*=u;s[-f:]*=u[::-1];i=I(t)-I(t0);z[i:i+len(s)]=s+z[i:i+len(s)]*.0
f=I(.012);u=np.linspace(0,1,f);z[:f]=z[:f]*u+y[I(t0):I(t0)+f]*(1-u);z[-f:]=z[-f:]*u[::-1]+y[I(t1)-f:I(t1)]*u
y[I(t0):I(t1)]=z;y.astype(np.float32).tofile('vn.f32')
