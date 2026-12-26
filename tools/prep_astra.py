#!/usr/bin/env python3
"""Grafica di Astra per strade, mura, porte e ponti: dai pezzi singoli ai file del gioco.
Uso: python tools/prep_astra.py <epoca> <foglio.png|-> <materiale.png|-> [caselle coperte dal materiale]
- alpha/assets/mura/e{N}.webp: foglio con mura, porte e ponte (celle in MUC, tools/mura.js: tenerle uguali)
- alpha/assets/strade/m{N}.webp: il materiale della strada, 1536x1536 = 24x24 caselle. Il quadrato di Astra copre poche caselle: qui se ne
  ricompongono pezzi scelti a caso, uniti lungo il taglio che si vede meno, così il disegno non torna mai uguale a vista d'occhio e i bordi combaciano."""
import sys,os,numpy as np
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));V=os.path.join(H,'..','alpha','assets')
def foglio(E,f):
    """senza perdita: con la compressione normale il magenta della squadra sbava sui bordi delle bandiere"""
    im=Image.open(f).convert('RGBA');assert im.size==(1152,1560),im.size;a=np.array(im);o=os.path.join(V,'mura','e%d.webp'%E)
    for i in range(21):
        if not a[i//6*240:i//6*240+240,i%6*192:i%6*192+192,3].any():print('cella vuota',i)
    im.save(o,lossless=True,quality=100,method=6);print('foglio',os.path.getsize(o)//1024,'KB')
def taglio(e):
    """taglio di costo minimo dall'alto in basso: maschera True a destra del taglio"""
    h,w=e.shape;c=e.copy()
    for y in range(1,h):p=np.pad(c[y-1],1,constant_values=1e9);c[y]+=np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
    m=np.zeros((h,w),bool);x=int(c[-1].argmin())
    for y in range(h-1,-1,-1):
        m[y,x:]=True
        if y:a=max(0,x-1);x=a+int(c[y-1,a:min(w,x+2)].argmin())
    return m
def materiale(E,f,k,S=1536,PT=64,B=128,O=32):
    im=Image.open(f).convert('RGB');n=round(k*PT);src=np.array(im.resize((n,n),Image.LANCZOS)).astype(np.float32);R=np.random.default_rng(1500+E)
    # luce uniforme: toglie le macchie larghe, che farebbero riconoscere i pezzi
    lo=np.array(Image.fromarray(src.astype(np.uint8)).resize((5,5),Image.BOX).resize((n,n),Image.BICUBIC)).astype(np.float32);src=np.clip(src*(1-.7+.7*src.mean((0,1))/lo),0,255)
    P=B-O;N=S//P;assert N*P==S;out=np.zeros((S,S,3),np.float32);full=np.zeros((S,S),bool);last=[]
    for j in range(N):
        for i in range(N):
            ys=(np.arange(B)+j*P)%S;xs=(np.arange(B)+i*P)%S;ix=np.ix_(ys,xs);old=out[ix];fu=full[ix];best=None;ks=np.nonzero(fu[::3,::3]);ol=old[::3,::3][ks];near=last[-3:]+last[-N-1:-N+2]
            def prova(C):
                nonlocal best
                for y,x in C:
                    if y<0 or x<0 or y>n-B or x>n-B or any(abs(y-a)<B*.3 and abs(x-b)<B*.3 for a,b in near):continue
                    e=float(((src[y:y+B:3,x:x+B:3][ks]-ol)**2).sum())
                    if best is None or e<best[0]:best=(e,int(y),int(x))
            prova(R.integers(0,n-B+1,(1500,2)))
            for r in(6,3,1):_,y0,x0=best;prova([(y0+a*r//2 if r>1 else y0+a,x0+b*r//2 if r>1 else x0+b) for a in range(-3,4) for b in range(-3,4)])   # così le file di pietre restano allineate
            _,y,x=best;last.append((y,x));q=src[y:y+B,x:x+B];er=((q-old)**2).sum(-1);m=np.ones((B,B),bool)
            for r,on in((0,fu[B//2,0]),(1,fu[0,B//2]),(2,fu[B//2,-1]),(3,fu[-1,B//2])):   # i quattro lati già disegnati (gli ultimi due dove il foglio si richiude)
                if on:z={0:er,1:er.T,2:er[:,::-1],3:er.T[:,::-1]}[r];t=np.ones((B,B),bool);t[:,:O]=taglio(z[:,:O]);m&={0:t,1:t.T,2:t[:,::-1],3:t[:,::-1].T}[r]
            m|=~fu;w=m[...,None].astype(np.float32);out[ix]=old*(1-w)+q*w;full[ix]=True
    o=os.path.join(V,'strade','m%d.webp'%E);Image.fromarray(out.round().astype(np.uint8)).save(o,quality=80,method=6);print('materiale',os.path.getsize(o)//1024,'KB')
if __name__=='__main__':
    E=int(sys.argv[1])
    if sys.argv[2]!='-':foglio(E,sys.argv[2])
    if sys.argv[3]!='-':materiale(E,sys.argv[3],float(sys.argv[4]) if len(sys.argv)>4 else 5.4)
