import sys,os;sys.path.insert(0,'s8');os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as dt,gaussian_filter as gf
from afi import F,tx
N=300;q=1.75/1.5;X=540;Y=lambda y:960+(y-675)*q;S=3
# mascara del 2027 a 3x
cap=158*q;f=ImageFont.truetype(F+'InterDisplay-ExtraBold.otf',int(cap*S/.727));w=[f.getlength(c) for c in'2027'];ls=.02*cap*S;W=sum(w)+3*ls;y0=int(Y(888)-cap-12);h=int(cap+28);m=Image.new('L',(1080*S,h*S));d=ImageDraw.Draw(m);x=X*S-W/2
for i,c in enumerate('2027'):d.text((x,(Y(888)-y0)*S),c,font=f,fill=255,anchor='ls');x+=w[i]+ls
m=np.asarray(m,np.float32)/255;ins=dt(m>.5)/S;dn=lambda a:a.reshape(h,S,1080,S,*a.shape[2:]).mean((1,3))
M=dn(m)[...,None];B=dn(np.clip(1-np.abs(ins-.9)/.95,0,1)*m)[...,None];ED=dn(np.exp(-ins/5)*m)[...,None]
T=Image.new('RGB',(1080,1920));z=int(101*q)
TT=Image.new('RGB',(3240,5760))
for s,y,zz,ft,l,gr in(('Próspero',594,101*q*3,'Inter-ExtraBold.otf',-.05,1),('año nuevo',695,101*q*3,'Inter-ExtraBold.otf',-.05,1),('te desea',941,32*q*3,'Inter-MediumItalic.otf',-.02,0),('ValueCode.',999,51*q*3,'Inter-Bold.otf',-.05,1)):tx(TT,s,1620,int(Y(y)*3),int(zz),ft,l,(226,226,234),gr)
T=np.asarray(TT,np.float32).reshape(1920,3,1080,3,3).mean((1,3))/255;LM=Image.new('L',(3240,5760));del TT
TA=np.clip(T.max(-1,keepdims=True)*1.25,0,1)
P=np.array([[.50,.20,.92],[.36,.09,.50],[.33,.04,.27],[.80,.03,.42],[1,.09,.50],[1,.40,.16],[1,.30,.42],[.78,.32,.95]],np.float32)
def pal(u):
    k=(u%1)*len(P);i=k.astype(int)%len(P);e=k-np.floor(k);e=(e*e*(3-2*e))[...,None];return P[i]*(1-e)+P[(i+1)%len(P)]*e
yy,xx=np.mgrid[:h,:1080].astype(np.float32);yy/=cap;xx=xx/cap
def lava(t):
    a=2*np.pi*t;s=np.sin;c=np.cos
    X1=xx+.20*s(3.1*yy+a)+.13*s(5.3*yy-2.1*xx-2*a);Y1=yy+.22*s(2.3*xx+a+.7)+.12*s(4.7*xx+2.9*yy-2*a)
    X2=X1+.16*s(3.7*Y1+2*a+1.3);Y2=Y1+.18*s(3.3*X1-a+.4)
    u=.62*Y2+.10*s(2.6*X2+a)+.06*s(6.1*X2-3.2*Y2+2*a)+2*t
    col=pal(u);hi=np.clip(s(6.283*(u*1.0)+1.2*s(3*X2+a)),0,1)**10;return np.clip(col*1.08+hi[...,None]*np.array([.5,.34,.34])*.6,0,1)
def frame(i,src):
    r=np.asarray(Image.open(f'{src}/{i:05d}.webp').convert('RGB'),np.float32)/255;o=r*(1-TA)+T
    c=lava(i/N);c=c+(1-c)*ED*.22*np.array([1,.75,.8]);c=c*(1-B*.95)+np.array([1,.86,.84])*B*.95;R=o[y0:y0+h];o[y0:y0+h]=R*(1-M)+c*M;return o,r
if __name__=='__main__':
    src,a,b,step,out=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5];os.makedirs(out,exist_ok=True);occ=TA[...,0]>.3;occ[y0:y0+h]|=M[...,0]>.3;ms=[]
    for i in range(a,b,step):
        if not os.path.exists(f'{src}/{i:05d}.webp'):continue
        o,r=frame(i,src);e=dt(r.max(-1)<.06);ms.append((round(float(e[occ].min())),i));o+=np.random.default_rng(i).normal(0,.0022,o.shape);Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8')).save(f'{out}/{i:05d}.jpg',quality=96,subsampling=0)
    print('sep min',min(ms),sorted(ms)[:5] if len(ms)<30 else '')
