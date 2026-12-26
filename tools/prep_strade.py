#!/usr/bin/env python3
"""Materiali delle strade: alpha/assets/strade/strade.webp (7 quadri 512x512 uno sotto l'altro, ognuno copre 4x4 caselle e si ripete).
Sono disegnati nel piano della mappa (u verso destra-basso dello schermo, v verso sinistra-basso): l'assonometria 2:1 la dà il gioco.
Luce da in alto a sinistra dello schermo = da -u. Colori presi dai materiali del terreno (greto, roccia).
0 terra battuta, 1 ciottoli radi nella terra, 2 lastre irregolari, 3 acciottolato, 4 cubetti, 5 lastre da piazza, 6 cubetti con fasce di pietra."""
import numpy as np,os
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));V=os.path.join(H,'..','alpha','assets')
S=512;R=np.random.default_rng(1918)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32)+.5
def noise(n,seed):
    g=np.random.default_rng(seed).random((n,n)).astype(np.float32);f=np.arange(S)/S*n;i=f.astype(int);t=f-i;t=t*t*(3-2*t);a=g[:,i]*(1-t)+g[:,(i+1)%n]*t
    return a[i]*(1-t)[:,None]+a[(i+1)%n]*t[:,None]-.5
def fbm(n,seed,o=4):return sum(noise(min(S,n*2**k),seed+k)/1.7**k for k in range(o))
def blur(a,r):
    n=int(r*3+1);k=np.exp(-np.arange(-n,n+1)**2/(2*r*r));k/=k.sum()
    for ax in(0,1):a=sum(w*np.roll(a,i-n,ax) for i,w in enumerate(k))
    return a.astype(np.float32)
def light(h,k):
    """luce da -u (un po' da -v) sul rilievo h"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2;gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2;return np.clip(1+k*(gx*.9+gy*.4),.45,1.5)
def cells(pts,wx=0,wy=0):
    """per ogni punto: pietra più vicina e distanza dal bordo (px)"""
    d1=np.full((S,S),1e9,np.float32);d2=d1.copy();id=np.zeros((S,S),int);X=xx+wx;Y=yy+wy
    for n,(px,py) in enumerate(pts):
        dx=(X-px+S/2)%S-S/2;dy=(Y-py+S/2)%S-S/2;d=dx*dx+dy*dy;m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));id=np.where(m,n,id);d1=np.where(m,d,d1)
    return id,np.sqrt(d2)-np.sqrt(d1)
def scatter(n,it=9):
    p=R.random((n,2))*S
    for _ in range(it): # allontana i punti troppo vicini
        d=(p[:,None]-p[None]+S/2)%S-S/2;l=np.hypot(d[...,0],d[...,1])+np.eye(n)*1e6;r=S/np.sqrt(n)*1.02;f=np.clip(r-l,0,None)/l*.33;p=(p+(d*f[...,None]).sum(1))%S
    return p
C=lambda *a:np.array(a,np.float32)
def earth(dark=1.):
    n=fbm(6,11,6);c=C(139,113,76)+n[...,None]*C(46,42,34);c+=noise(256,31)[...,None]*30+noise(512,32)[...,None]*22;return c*dark
def pebbles(img,n,r0,r1,seed):
    q=np.random.default_rng(seed)
    for _ in range(n):
        px,py=q.random(2)*S;r=r0+(r1-r0)*q.random()**2;a=q.random()*3.14;dx=(xx-px+S/2)%S-S/2;dy=(yy-py+S/2)%S-S/2;u=dx*np.cos(a)+dy*np.sin(a);v=(-dx*np.sin(a)+dy*np.cos(a))*1.35
        d=np.hypot(u,v)/r;m=np.clip((1-d)*r,0,1);sh=np.clip((1-np.hypot((dx-r*.5),(dy-r*.15))/r/1.05)*r,0,1)*.45*(1-m);t=C(150,144,132)*(.85+.3*q.random())*(1-.38*np.clip(dx/r*.9+dy/r*.3,-1,1))[...,None];img=img*(1-sh[...,None]);img=img*(1-m[...,None])+t*m[...,None]
    return img
def stones(id,ed,n,joint,rnd,pal,seed,rel=1.,gap=None,bed=None):
    """pietre con giunti: ed distanza dal bordo in px, joint larghezza del giunto, rnd raggio della bombatura"""
    q=np.random.default_rng(seed);ed=ed+fbm(48,seed+5,3)*1.6;m=np.clip((ed-joint)/1.6,0,1);h=np.clip((ed-joint)/rnd,0,1);h=np.sqrt(1-(1-h)**2)*rnd*.42
    k=q.integers(0,len(pal),n);col=(np.array(pal,np.float32)[k]*(1+(q.random(n)[:,None]-.5)*.26))[id];g=fbm(32,seed+9,5);col=col*(1+g[...,None]*.24+noise(512,seed+3)[...,None]*.12)
    if gap is not None:keep=(q.random(n)>gap)[id];m=m*keep;h=h*keep
    b=earth(.62) if bed is None else bed;b=b*(1-.25*np.clip(1-np.abs(ed)/6,0,1))[...,None];moss=np.clip(fbm(7,seed+20,4)*3.2-.35,0,1)[...,None]*.55;b=b*(1-moss)+C(82,98,44)*(1+noise(512,8)[...,None]*.5)*moss
    sh=np.clip(blur(np.roll(np.roll(h,3,1),1,0),1.2)/(rnd*.42),0,1)*.35;b=b*(1-sh[...,None]);col=col*light(blur(h,.8),rel)[...,None];return b*(1-m[...,None])+col*m[...,None]
GR=[(149,143,131),(136,131,121),(158,149,133),(127,125,119),(146,134,116),(122,117,108)]
POR=[(158,146,134),(146,138,130),(166,149,132),(150,146,140),(142,131,122),(162,153,142)]
def grid(nx,ny,off,jit,seed):
    """file di pietre squadrate: id e distanza dal bordo; nx pietre per fila, ny file"""
    q=np.random.default_rng(seed);wx=fbm(8,seed,3)*jit;wy=fbm(8,seed+40,3)*jit;X=(xx+wx)%S;Y=(yy+wy)%S;hy=S/ny;r=np.minimum((Y/hy).astype(int),ny-1);id=np.zeros((S,S),int);ed=np.zeros((S,S),np.float32)
    for k in range(ny):
        w=.72+.56*q.random(nx);c=np.concatenate([[0],np.cumsum(w)/w.sum()*S]);sf=(k*off+q.random()*.2)*S/nx;x=(X+sf)%S;i=np.clip(np.searchsorted(c,x,side='right')-1,0,nx-1);e=np.minimum(x-c[i],c[i+1]-x);m=r==k;id[m]=(k*nx+i)[m];ed[m]=e[m]
    ey=np.minimum(Y-r*hy,(r+1)*hy-Y);return id,2*np.minimum(ed,ey)-np.clip(5-ed,0,5)*np.clip(5-ey,0,5)*.25
L=[]
n=fbm(5,70,3);L.append(pebbles(earth(1.0)*(1+n[...,None]*.16),230,1.6,5,5))
p=scatter(620);id,ed=cells(p,fbm(20,60)*7,fbm(20,66)*7);L.append(stones(id,ed,620,3.4,8,GR,21,1.15,gap=.30,bed=pebbles(earth(.94),120,1.5,3.5,6)))
p=scatter(170);id,ed=cells(p,fbm(14,61)*10,fbm(14,67)*10);L.append(stones(id,ed,170,2.8,9,GR,22,.8))
p=scatter(1150);id,ed=cells(p,fbm(24,62)*4,fbm(24,68)*4);L.append(stones(id,ed,1150,1.9,8,GR,23,1.0,bed=earth(.75)))
id,ed=grid(44,44,.5,5,24);L.append(stones(id,ed,44*44,1.3,5,POR,24,.8,bed=earth(.8)))
id,ed=grid(11,18,.5,5,25);L.append(stones(id,ed,11*18,2.4,7,GR,25,.75))
b=np.minimum(np.abs((xx+S/4)%(S/2)-S/4),np.abs((yy+S/4)%(S/2)-S/4));fx=np.abs((xx+S/4)%(S/2)-S/4);u=np.where(fx<13,yy,xx);e=np.minimum(26-2*b,2*np.minimum(u%64,64-u%64));idb=((xx//64)+(yy//64)*8).astype(int)
fa=stones(idb,e,64,2.4,6,GR,26,.75);cu=L[4];m=np.clip(13-b,0,1)[...,None];L.append(cu*(1-m)+fa*m)
im=Image.fromarray(np.clip(np.concatenate(L),0,255).astype(np.uint8));o=os.path.join(V,'strade','strade.webp');im.save(o,quality=84,method=6);print(os.path.getsize(o))
