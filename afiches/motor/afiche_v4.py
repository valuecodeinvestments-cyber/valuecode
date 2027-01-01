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
for n,H in(('publicacion',1350),('historia',1920)):
    s=1.75;q=s/1.5;dx=35;rg=ring(H,s,540-dx,H/2);X=540*K;Y=lambda y:int((H/2+(y-675)*q)*K);cap=158*q*K
    m,fi=num((1080*K,H*K),X,Y(905),cap,.02);ins=dt(m>.5)
    o=rg.copy()
    for sg,a in((9*K,.95),(26*K,.75)):o+=gf(m,sg)[...,None]*np.array([1,.20,.07])*a*(1-m[...,None])*.62
    c=np.clip(fi*1.18,0,1);e=np.exp(-ins/(5*K))[...,None];c=c+(1-c)*e*.30*np.array([1,.75,.8])   # canto de vidrio
    br=np.clip(1-(np.abs(ins-1.3*K))/(1.1*K),0,1)[...,None];Yy=np.linspace(0,1,H*K)[:,None,None];col=np.array([1,.86,.84]);c=c*(1-br*.9)+col*br*.9
    o=np.clip(o*(1-m[...,None])+c*m[...,None],0,1);o+=np.random.default_rng(2).normal(0,.006,o.shape)*m[...,None]
    im=Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8'));T=Image.new('RGB',im.size)
    for I in(im,T):
        z=int(101*q*K);tx(I,'Próspero',X,Y(600),z,'Inter-ExtraBold.otf',-.05,0,1);tx(I,'año nuevo',X,Y(703),z,'Inter-ExtraBold.otf',-.05,0,1);tx(I,'ValueCode.',X,Y(985),int(37*q*K),'Inter-Bold.otf',-.045,(255,255,255))
    d=dt((rg.max(-1)<.05)[::2,::2]);tt=(np.asarray(T).max(-1)>60)[::2,::2];print(n,'sep',d[tt].min().round(),d[(m>.5)[::2,::2]].min().round())
    im.save(f's8/ValueCode-2027-Instagram-{n}-v4.png')
a=[Image.open(f's8/ValueCode-2027-Instagram-{n}-v4.png') for n in('publicacion','historia')];w=Image.new('RGB',(1859,1350),(60,60,60));w.paste(a[0].resize((1080,1350)));w.paste(a[1].resize((759,1350)),(1100,0));w.save('aud/z.png')
