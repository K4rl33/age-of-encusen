# Aggiunge i due punti della Ü al titolo "Encusen" gia' disegnato nelle immagini, con l'oro preso dalle lettere stesse.
# Uso: python dieresi.py <immagine> <uscita> <cx> <cy> <scala> <oro.png>  (oro.png = ritaglio della S di menu.jpg; centro tra i due punti; scala 1 = titolo largo 685 px)
import sys, math
from PIL import Image, ImageFilter, ImageChops
import numpy as np
def dieresi(tex, k, seed=3):
    """tex: ritaglio RGB di oro. Restituisce RGBA con i due punti e l'ombra, centrato."""
    S=6; D=16.5*k; gap=36*k; W,H=int(gap+D*3)|1,int(D*3)|1
    yy,xx=np.mgrid[0:H*S,0:W*S].astype('float32'); yy=(yy+.5)/S-H/2; xx=(xx+.5)/S-W/2
    r0=D/2; dist=np.full(xx.shape,-99,'float32'); rng=np.random.default_rng(seed)
    for sx in(-1,1):
        p=rng.uniform(0,6.28,3); dx=xx-sx*gap/2; a=np.arctan2(yy,dx)
        r=r0*(1+.035*np.sin(2*a+p[0])+.03*np.sin(3*a+p[1])+.02*np.sin(5*a+p[2]))
        dist=np.maximum(dist,r-np.hypot(dx,yy))
    T=tex.resize((int(D*S*1.15),)*2,Image.LANCZOS); base=Image.new('RGB',(W*S,H*S))
    for i,sx in enumerate((-1,1)):
        t=T if i==0 else T.transpose(Image.ROTATE_180)
        base.paste(t,(int((W/2+sx*gap/2)*S-T.width/2),int(H*S/2-T.height/2)))
    c=np.asarray(base).astype('float32')*.93; gx,gy=np.gradient(dist)[::-1]
    n=np.hypot(gx,gy)+1e-6; lit=(gx+gy)/n/1.414           # +1 = bordo verso l'alto a sinistra
    rim=np.exp(-((dist-1.5*k)/(1.0*k))**2)                 # filo di luce appena dentro il bordo, come sulle lettere
    edge=np.clip(1-dist/(1.1*k),0,1)
    c=c*(1+.10*lit*np.clip(1-dist/(r0*.9),0,1))[...,None]
    hi=np.array([255,226,150],'float32'); w=(rim*np.clip(.30+.50*lit,0,1))[...,None]; c=c*(1-w)+hi*w
    c*=(1-edge*np.clip(.62-.25*lit,0,1))[...,None]
    al=np.clip(dist*S/2+.5,0,1)
    g=Image.fromarray(np.dstack([np.clip(c,0,255),al*255]).astype('uint8'),'RGBA')
    pm=g.convert('RGBa').resize((W,H),Image.LANCZOS).convert('RGBA')
    m=ImageChops.offset(pm.split()[3],round(2*k),round(3*k)).filter(ImageFilter.GaussianBlur(3.2*k)).point(lambda v:int(v*.8))
    out=Image.new('RGBA',(W,H),(18,10,4,0)); out.putalpha(m); out.alpha_composite(pm); return out
if __name__=='__main__':
    src,dst,cx,cy,k=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]); im=Image.open(src)
    tex=Image.open(sys.argv[6]).convert('RGB')
    d=dieresi(tex,k); o=im.convert('RGBA'); o.alpha_composite(d,(round(cx-d.width/2),round(cy-d.height/2))); o=o.convert('RGB')
    if im.format=='JPEG':
        from PIL import JpegImagePlugin as J
        o.save(dst,qtables=im.quantization,subsampling=J.get_sampling(im),progressive='progression' in im.info)
    else: o.save(dst)
