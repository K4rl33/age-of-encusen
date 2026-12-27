"""Terreno della mappa piccola ('vc': Forgia, Resistenza e multiplayer) per il disegno nuovo in WebGL (tools/grafica/vgpic.js).
Dalle caselle fisse VMAP e dalle quote VHG di alpha/index.html ricava tre fogli piccoli con gli stessi canali di quelli dell'Alta Valcamonica (tools/valle-grande/export.py):
p-a: luce del rilievo, distanza dall'acqua, pareti (nessuna); p-b: bosco, alpeggio, roccia; p-c: neve, guado (lo riempie il gioco), prato di fondovalle.
Uso: python tools/valle-piccola.py   (serve opencv; da rifare solo se cambia VMAP)"""
import re,pathlib,numpy as np,cv2
from PIL import Image
R=pathlib.Path(__file__).resolve().parent.parent;s=(R/'alpha/index.html').read_text(encoding='utf8');W,H=96,64
M=np.array([int(c) for c in re.search(r'VMAP="?\'?(\d{6144})',s).group(1)]).reshape(H,W)
h=re.search(r"VHG='?\"?([0-9a-z]{12288})",s).group(1);Z=np.array([int(h[i:i+2],36)*5. for i in range(0,len(h),2)],'f4').reshape(H,W)
rng=np.random.default_rng(1918)
def su(a,n,i=cv2.INTER_CUBIC):return cv2.resize(a.astype('f4'),(W*n,H*n),interpolation=i)
def sf(a,t):return cv2.GaussianBlur(a.astype('f4'),(0,0),t,borderType=cv2.BORDER_REPLICATE)
def rum(n,passo,k):return cv2.resize(np.random.default_rng(k).normal(size=(int(H/passo)+3,int(W/passo)+3)).astype('f4'),(W*n,H*n),interpolation=cv2.INTER_CUBIC)
n=8;acq=np.isin(M,(6,7,8));m=sf(su(acq,n,cv2.INTER_NEAREST),n*.62)+rum(n,2.2,1)*.035
den=m>.47                                                                            # il fiume: caselle d'acqua con le rive arrotondate
dist=(cv2.distanceTransform((~den).astype('u1'),cv2.DIST_L2,5)-cv2.distanceTransform(den.astype('u1'),cv2.DIST_L2,5))/n
f=sf(dist,n*.12)
zz=sf(su(Z,n),n*.5);gy,gx=np.gradient(zz);sh=np.clip(-(gx+gy*.5)/60,-.20,.16)+rum(n,3.,2)*.018   # luce da sinistra in alto
def salva(l,nome):
    a=np.clip(np.round(np.stack(l,-1)),0,255).astype('u1');Image.fromarray(a).save(R/'alpha/assets/vg'/nome,lossless=True,quality=100,method=6);print(nome,a.shape,(R/'alpha/assets/vg'/nome).stat().st_size//1024,'KB')
salva(((np.clip(sh,-.5,.5)+.5)*255//4*4,(np.clip(f,-1,1.55)+1)*100,np.zeros_like(f)),'p-a.webp')
n=4;q6=lambda x:np.clip(x,0,1)*63*4;cam=lambda c,t=.45:sf(su(np.isin(M,c),n,cv2.INTER_NEAREST),n*t)
salva((q6(cam((1,2))),q6(cam((3,4,5))),q6(cam((4,),.4)*1.05)),'p-b.webp');# neve: l'orlo delle caselle, che in prospettiva dava righe dritte, viene spostato da un rumore largo (fino a una casella circa) e sfumato
yy,xx=np.mgrid[0:H*n,0:W*n].astype('f4');sp=lambda k:(rum(n,2.6,k)*.85+rum(n,1.1,k+1)*.40)*n
nv=sf(cv2.remap(su(M==5,n,cv2.INTER_NEAREST),xx+sp(3),yy+sp(5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),n*.5)
salva((q6(nv),np.zeros((H*n,W*n)),q6(cam((0,9,6,7,8)))),'p-c.webp')
