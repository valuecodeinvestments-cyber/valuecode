import numpy as np,sys
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import gaussian_filter as gf,zoom
from concurrent.futures import ThreadPoolExecutor
F='/usr/share/fonts/opentype/inter/'
def glyph(ch,H):
    f=ImageFont.truetype(F+'InterDisplay-Bold.otf',1000);b=f.getbbox('7');s=H/(b[3]-b[1]);f=ImageFont.truetype(F+'InterDisplay-Bold.otf',int(1000*s))
    b=f.getbbox(ch);p=12;im=Image.new('L',(b[2]-b[0]+2*p,b[3]-b[1]+2*p));ImageDraw.Draw(im).text((p-b[0],p-b[1]),ch,font=f,fill=255);return np.asarray(im,np.float32)/255
def inflate(m):  # Poisson: lap h=-2, h=0 en el borde; multinivel
    L=[m]
    while min(L[-1].shape)>70:
        a=L[-1];a=a[:a.shape[0]//2*2,:a.shape[1]//2*2];L.append((a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4)
    h=None
    for i,a in enumerate(L[::-1]):
        M=a>.5
        if h is None:h=np.zeros(a.shape,np.float32);n=3000
        else:
            z=np.kron(h,np.ones((2,2),np.float32))*4;h=np.zeros(a.shape,np.float32);h[:z.shape[0],:z.shape[1]]=z;h=gf(h,1)*M;n=500 if a.shape[0]<900 else 220
        # CG
        A=lambda x:(4*x-np.roll(x,1,0)-np.roll(x,-1,0)-np.roll(x,1,1)-np.roll(x,-1,1))*M
        r=(2.*M-A(h)).astype(np.float32);p=r.copy();rs=(r*r).sum()
        for k in range(n):
            q=A(p);al=rs/max((p*q).sum(),1e-12);h+=al*p;r-=al*q;t=(r*r).sum()
            if t<1e-7*M.sum():break
            p=r+t/rs*p;rs=t
    return h
b=lambda x,c,w:np.exp(-((x-c)/w)**2)
PAL=np.array([[.10,.27,1],[.46,.20,1],[1,.30,.38],[1,.47,.10],[.28,.55,1],[.10,.27,1]],np.float32)
def pal(u):
    k=(u%1)*5;i=np.minimum(k.astype(int),4);f=(k-i);f=(f*f*(3-2*f))[...,None];return PAL[i]*(1-f)+PAL[i+1]*f
def shade(n,wx,wy,ph,off,wob=.24,back=False):
    n=n.copy();n[...,0]+=wob*np.sin(1.5*wy+.5*wx+ph);n[...,1]+=wob*np.sin(1.35*wx-1.0*wy+ph*1.3);n[...,0]+=wob*.4*np.sin(2.9*wy-2.1*wx);n[...,1]+=wob*.4*np.sin(2.3*wx+1.2*wy)
    n/=np.linalg.norm(n,axis=-1,keepdims=True);nv=np.clip(n[...,2],0,1);rx,ry,rz=2*nv*n[...,0],2*nv*n[...,1],2*nv*nv-1;a=np.arctan2(rx,rz+.25);h=ry
    f=(1-nv)**2.6;rim=(1-nv)**5
    w1=b(h,.52+.12*np.sin(a*2+ph),.24);w2=b(h,-.5+.1*np.sin(a-ph),.2);w3=b(a,1.15,.42)*b(h,0,.7);w4=b(a,-1.35,.4)*b(h,.05,.8)
    s1=b(h,.8,.045);s2=b(a,1.75,.1)*b(h,.1,.8);s3=b(h,-.8,.05);s4=b(a,-.72,.07)*b(h,.35,.45)
    u=wx*.055+wy*.085+off;E=lambda x:x[...,None]
    c=pal(u)*E(w1)*1.25+pal(u+.4)*E(w2)*1.45+pal(u+.16)*E(w3)*1.2+pal(u+.6)*E(w4)+np.array([.8,.88,1])*E(s1*.85+s2*.75+s3*.45+s4*.7)
    c*=E(.34+1.15*f+.25*(1-nv));tf=.5+.5*np.cos(6.283*(np.array([0,.33,.6])+E(nv*1.35+wy*.1)))
    c+=(np.array([.62,.76,1])*.55+tf*1.25*.45)*E(rim)*1.05+pal(u+.1)*E(f)*.28+pal(u+.3)*.03
    l=E(c@np.array([.3,.5,.2]));c=np.maximum(0,l+(c-l)*1.38);return (1-np.exp(-c*2.35))**.84+pal(u+.05)*.07
def digit(ch,H,cx,cy,ph,off):
    m=glyph(ch,H);h=inflate(m);S=H/4.4
    gy,gx=np.gradient(h);R=np.sqrt(np.maximum(h,0));n=np.stack([-gx,gy,2*R*1.0+1e-3],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Y,X=np.mgrid[:m.shape[0],:m.shape[1]].astype(np.float32);wx=cx+(X-m.shape[1]/2)/S;wy=cy-(Y-m.shape[0]/2)/S
    c=shade(n,wx,wy,ph,off)
    bk=n.copy();bk[...,:2]*=-.85;c=c+.30*shade(bk,wx*1.25,wy*1.25,ph+2,off+.35,.4)*(1-c)   # cara posterior vista a traves
    a=m[...,None];o=np.concatenate([np.clip(c,0,1)*a,a],-1);o=o[:o.shape[0]//2*2,:o.shape[1]//2*2];return o.reshape(o.shape[0]//2,2,-1,2,4).mean((1,3))
def tx(im,s,x,y,z,w,ls,fill,grad=0):
    f=ImageFont.truetype(F+w,z);W=sum(f.getlength(s[i:i+2])-f.getlength(s[i+1:i+2]) for i in range(len(s)))+ls*z*(len(s)-1);L=Image.new('L',im.size);d=ImageDraw.Draw(L);X=x-W/2
    for i,c in enumerate(s):
        d.text((X,y),c,font=f,fill=255,anchor='ls');X+=f.getlength(s[i:i+2])-f.getlength(s[i+1:i+2])+ls*z if i<len(s)-1 else 0
    if grad:
        t=np.clip((np.arange(im.size[1])-(y-z*.75))/(z*.95),0,1);g=np.stack([np.interp(t,[0,.55,1],q) for q in((255,227,169),(255,233,182),(255,246,214))],-1);C=Image.fromarray(np.repeat(g[:,None],im.size[0],1).astype('uint8'))
    else:C=Image.new('RGB',im.size,fill)
    im.paste(C,(0,0),L)
K=2
SZ={'publicacion':(1350,160,430,38,98,1200,1270),'historia':(1920,385,462,42,310,1500,1574)}
if __name__=='__main__':
  for n,(H,top,dh,gap,logo,t,sub) in [(k,v) for k,v in SZ.items() if k in sys.argv]:
    sp=34;G=[('2',0,.4,.02),('0',0,1.9,.34),('2',1,3.1,.52),('7',1,4.6,.16)]
    with ThreadPoolExecutor(4) as e:D=list(e.map(lambda q:digit(q[0],dh*2*K,(-2.1,2.1)[q[0] in'07'],(2.3,-2.3)[q[1]],q[2],q[3]),G))
    cv=np.zeros((H*K,1080*K,4));cw=max(d.shape[1] for d in D);x0=(1080*K-2*cw-sp*K)//2
    for i,(d,q) in enumerate(zip(D,G)):
        x=x0+(i%2)*(cw+sp*K)+(cw-d.shape[1])//2;base=(top+dh*(q[1]+1)+gap*q[1])*K
        ov=d.shape[0]-12-dh*K;y=base-d.shape[0]+6+(ov//2 if q[0]!='7' else 0) ;cv[y:y+d.shape[0],x:x+d.shape[1]]+=d
    lo=cv[::8,::8,:3];gl=np.stack([gf(lo[...,c],14) for c in range(3)],-1);gl=np.asarray([zoom(gl[...,c],8,order=1) for c in range(3)]).transpose(1,2,0)[:H*K,:1080*K]
    o=cv[...,:3]+gl*.20*(1-np.clip(cv[...,3:],0,1));o=o+np.random.default_rng(1).normal(0,.0025,o.shape)*(gl.max(-1,keepdims=True)>.01)
    im=Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8'))
    tx(im,'ValueCode.',540*K,logo*K,42*K,'Inter-Bold.otf',-.045,(255,255,255));tx(im,'Próspero año nuevo',540*K,t*K,104*K,'Inter-Bold.otf',-.05,0,1);tx(im,'Que el 2027 sea un año para entender mejor.',540*K,sub*K,37*K,'Inter-Regular.otf',-.02,(212,212,216))
    im.save(f's8/ValueCode-2027-Instagram-{n}-v2.png')
