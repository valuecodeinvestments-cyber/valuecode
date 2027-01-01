import sys;sys.path.insert(0,'s8')
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as dt,zoom
from afi import F,tx
K=2;R=Image.open('s6/out/big/C_1_240/00028.webp').convert('RGBA')
v=Image.open('/root/.claude/uploads/a3f9baf7-3f59-5889-a358-f6e6857bbcbc/281024d7-image.jpg').convert('RGB');sx=v.width/294
VELA=v.crop([int(c*sx) for c in(106,74,226,660)]).filter(ImageFilter.GaussianBlur(4)).resize((12,48),Image.LANCZOS)   # colores de la vela
def ring(H,s,cx,cy):
    z=s*1080*K/R.width;a=R.convert('RGBa').resize((int(R.width*z),int(R.height*z)),Image.LANCZOS).rotate(-10,Image.BICUBIC);L=Image.new('RGBa',(1080*K,H*K));L.paste(a,(int(cx*K-a.width/2),int(cy*K-a.height/2)));return np.asarray(L,np.float32)[...,:3]/255
def num(shape,x,base,cap,ls=.0):
    f=ImageFont.truetype(F+'InterDisplay-ExtraBold.otf',int(cap/.727));m=Image.new('L',shape);d=ImageDraw.Draw(m);w=[f.getlength(c) for c in'2027'];W=sum(w)+3*ls*cap;X=x-W/2;fill=np.zeros((shape[1],shape[0],3),np.float32)
    for i,c in enumerate('2027'):
        d.text((X,base),c,font=f,fill=255,anchor='ls');t=VELA.transpose(Image.FLIP_LEFT_RIGHT) if i%2 else VELA;x0,x1=int(X),int(X+w[i]+ls*cap);y0,y1=int(base-cap*1.04),int(base+cap*.04)
        fill[y0:y1,x0:x1]=np.asarray(t.resize((x1-x0,y1-y0),Image.BICUBIC),np.float32)/255;X+=w[i]+ls*cap
    return np.asarray(m,np.float32)/255,fill
import colorsys
def vela(w,l,me,h):  # vela de cristal vertical: cuerpo w x l y mechas
    S=3;W,L,M=int(w*S),int(l*S),int(me*S);p=40*S//2;A=np.zeros((L+2*M+2*p,W+2*p,4),np.float32);a=Image.new('L',(A.shape[1],A.shape[0]));d=ImageDraw.Draw(a);d.rounded_rectangle([p,p+M,p+W,p+M+L],W*.28,fill=255);m=np.asarray(a,np.float32)/255
    t=np.asarray(VELA.resize((A.shape[1],L+1),Image.BICUBIC),np.float32)/255;H=t@np.array([.3,.5,.2]);hs=np.stack([gf(t[...,c],1) for c in range(3)],-1)
    if h is not None:
        g=np.array(h);hs=np.clip(H[...,None]*2.1*g+.10*g,0,1)
    c=np.zeros(A.shape[:2]+(3,),np.float32);c[p+M:p+M+L+1]=np.clip(hs*1.35,0,1);ins=dt(m>.5);b=np.clip(1-np.abs(ins-S*.8)/(S*.9),0,1);c=c*(1-b[...,None])+np.array([1,.9,.88])*b[...,None]
    u=Image.new('L',a.size);d=ImageDraw.Draw(u);x=p+W/2;d.rounded_rectangle([x-S*.9,p,x+S*.9,p+M],S,fill=255);d.rounded_rectangle([x-S*.9,p+M+L,x+S*.9,p+2*M+L],S,fill=255);u=np.asarray(u,np.float32)/255
    c=c*m[...,None]+np.array([1,.88,.84])*(u*(1-m))[...,None];al=np.maximum(m,u);return np.concatenate([c,al[...,None]],-1)
def burst(o,cx,cy,r,n,seed):  # cx,cy,r en px finales
    rn=np.random.default_rng(seed);H,W=o.shape[:2];lay=Image.new('RGBa',(W,H));C=[None,(1,.55,.16),None,(.62,.36,1),None,(.35,.62,1)]
    for i in range(n):
        k=i%2;l=r*(.44 if k==0 else .27);me=r*(.11 if k==0 else .07);w=r*.15 if k==0 else r*.105;sp=vela(w,l,me,C[i%6]);z=Image.fromarray((np.clip(np.concatenate([sp[...,:3]*sp[...,3:],sp[...,3:]],-1),0,1)*255).astype('uint8'),'RGBA');z=Image.frombytes('RGBa',z.size,z.tobytes())
        an=i/n*360+6;z=z.rotate(-an,Image.BICUBIC,expand=True);z=z.resize((z.width//3,z.height//3),Image.LANCZOS);mid=r*(.25 if k==0 else .30)+(l+2*me)/2;t=np.radians(an);x=cx+mid*np.sin(t);y=cy-mid*np.cos(t);q=Image.new('RGBa',(W,H));q.paste(z,(int(x-z.width/2),int(y-z.height/2)))
        A=np.asarray(lay,np.float32);B=np.asarray(q,np.float32);lay=Image.fromarray(np.clip(B+A*(1-B[...,3:]/255),0,255).astype('uint8'),'RGBA');lay=Image.frombytes('RGBa',lay.size,lay.tobytes())
    A=np.asarray(lay,np.float32)/255;yy,xx=np.mgrid[:H,:W].astype(np.float32);dots=np.zeros((H,W),np.float32)
    for i in range(n*2):
        t=np.radians(i/(n*2)*360+6+180/n/2*(i%2));d=r*((1.10 if i%4==0 else .88) if i%2==0 else 1.02+.1*rn.random());x,y=cx+d*np.sin(t),cy-d*np.cos(t);dots=np.maximum(dots,np.clip(r*(.011+.010*rn.random())+.7-np.hypot(xx-x,yy-y),0,1))
    co=np.exp(-((xx-cx)**2+(yy-cy)**2)/(r*.085)**2);ha=np.exp(-((xx-cx)**2+(yy-cy)**2)/(r*.42)**2)
    g=np.stack([gf(A[...,c],r*.055) for c in range(3)],-1)*.95+np.stack([gf(A[...,c],r*.16) for c in range(3)],-1)*.6
    o=np.clip(o,0,1);o=o*(1-A[...,3:])+A[...,:3];return np.clip(o+(gf(dots,1)*1.0)[...,None]*np.array([1,.90,.82]),0,1)
for n,H in[x for x in(('publicacion',1350),('historia',1920)) if x[0] in sys.argv]:
    s=1.75;q=s/1.5;dx=35;rg=ring(H,s,540-dx,H/2);X=540*K;Y=lambda y:int((H/2+(y-675)*q)*K);cap=158*q*K
    m,fi=num((1080*K,H*K),X,Y(888),cap,.02);ins=dt(m>.5)
    o=rg.copy()
    for sg,a in():o+=gf(m,sg)[...,None]*np.array([1,.20,.07])*a*(1-m[...,None])*.62
    c=np.clip(fi*1.18,0,1);e=np.exp(-ins/(5*K))[...,None];c=c+(1-c)*e*.30*np.array([1,.75,.8])   # canto de vidrio
    br=np.clip(1-(np.abs(ins-1.3*K))/(1.1*K),0,1)[...,None];Yy=np.linspace(0,1,H*K)[:,None,None];col=np.array([1,.86,.84]);c=c*(1-br*.9)+col*br*.9
    o=np.clip(o*(1-m[...,None])+c*m[...,None],0,1);o+=np.random.default_rng(2).normal(0,.006,o.shape)*m[...,None]
    Xb=lambda v:int((540+(v-570)*q)*K);B=[] if 'sinfuegos' in sys.argv else [(534,372,122,14,1),(872,522,58,12,4)]
    for bx,by,br_,nn,sd in B:
        x,y,r=Xb(bx),Y(by),br_*q*K;e=int(r*1.7);ya,yb,xa,xb=max(0,y-e),y+e,x-e,min(1080*K,x+e);k=gf((rg[ya:yb,xa:xb].max(-1)<.03).astype(np.float32),1.2)[...,None];o[ya:yb,xa:xb]=o[ya:yb,xa:xb]*(1-k)+burst(o[ya:yb,xa:xb],x-xa,y-ya,r,nn,sd)*k
    im=Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8'));T=Image.new('RGB',im.size)
    for I in(im,T):
        z=int(101*q*K);tx(I,'Próspero',X,Y(594),z,'Inter-ExtraBold.otf',-.05,0,1);tx(I,'año nuevo',X,Y(695),z,'Inter-ExtraBold.otf',-.05,0,1);tx(I,'te desea',X,Y(941),int(32*q*K),'Inter-MediumItalic.otf',-.02,(226,226,234));tx(I,'ValueCode.',X,Y(999),int(51*q*K),'Inter-Bold.otf',-.05,0,1)
    d=dt((rg.max(-1)<.05)[::2,::2]);tt=(np.asarray(T).max(-1)>60)[::2,::2];print(n,'sep',d[tt].min().round(),d[(m>.5)[::2,::2]].min().round())
    im.save(f"s8/ValueCode-2027-{'Instagram-publicacion' if H==1350 else 'TikTok-e-historia'}-v6{'-sin-fuegos' if 'sinfuegos' in sys.argv else ''}.png")
