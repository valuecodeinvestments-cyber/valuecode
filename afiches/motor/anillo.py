import sys;sys.path.insert(0,'s8')
from afi import *
K=2
R=Image.open('s6/out/big/C_1_240/00028.webp').convert('RGBA')
def ring(H,s,rot,cx,cy):
    z=s*1080*K/R.width;a=R.convert('RGBa').resize((int(R.width*z),int(R.height*z)),Image.LANCZOS).rotate(-rot,Image.BICUBIC);L=Image.new('RGBa',(1080*K,H*K));L.paste(a,(int(cx*K-a.width/2),int(cy*K-a.height/2)));return np.asarray(L,np.float32)[...,:3]
C={'publicacion':(1350,1.50),'historia':(1920,1.75)}
for n,(H,s) in C.items():
    q=s/1.5;rg=ring(H,s,10,540,H/2);im=Image.fromarray(np.clip(rg,0,255).astype('uint8'));X=lambda v:(540+(v-540)*q)*K;Y=lambda v:(H/2+(v-675)*q)*K
    T=Image.new('RGB',im.size)
    for I in(im,T):
        tx(I,'Próspero año nuevo',X(540),Y(694),int(61*q*K),'Inter-Bold.otf',-.045,0,1);tx(I,'2027',X(540),Y(900),int(226*q*K),'InterDisplay-Bold.otf',-.03,0,1);tx(I,'ValueCode.',X(540),Y(984),int(40*q*K),'Inter-Bold.otf',-.045,(255,255,255))
    from scipy.ndimage import distance_transform_edt as dt
    d=dt((rg.max(-1)<12)[::2,::2]);print(n,'separacion minima px',d[(np.asarray(T).max(-1)>60)[::2,::2]].min())
    im.save(f's8/ValueCode-2027-Instagram-{n}-v3.png')
a=[Image.open(f's8/ValueCode-2027-Instagram-{n}-v3.png') for n in C];w=Image.new('RGB',(1859,1350),(60,60,60));w.paste(a[0].resize((1080,1350)));w.paste(a[1].resize((759,1350)),(1100,0));w.save('aud/z.png')
