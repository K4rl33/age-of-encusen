"""Corso dei fiumi delle due mappe (Alta Valcamonica 'vg' e mappa piccola 'vc') per l'acqua della grafica nuova.
Dal foglio della distanza dall'acqua (canale verde di a.webp e p-a.webp) ricava la linea di mezzo di ogni fiume e torrente, resa morbida, da monte a valle.
Il gioco (tools/grafica/fiume.js) ci misura sopra due coordinate per ogni punto d'acqua, quanto si è scesi lungo la corrente e quanto si è lontani dal mezzo:
schiuma e increspature disegnate in quelle coordinate seguono le anse da sole.
Uso: python tools/fiumi.py   (servono numpy, scipy, scikit-image; da rifare solo se cambiano i fiumi)"""
import json,pathlib,numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize
R=pathlib.Path(__file__).resolve().parent.parent;V=R/'alpha/assets/vg'
def foglio(n):return np.asarray(Image.open(V/n).convert('RGB'))[...,1]/100.-1
def percorso(S,a,b=None):
    """passi più corti sullo scheletro S dal punto a: verso b, o fino al punto più lontano"""
    D=np.full(S.shape,np.inf);D[a]=0;da={};q=[a]
    while q:
        z=set()
        for k in q:
            for y in(-1,0,1):
                for x in(-1,0,1):
                    n=(k[0]+y,k[1]+x);c=D[k]+(y*y+x*x)**.5
                    if (y or x) and 0<=n[0]<S.shape[0] and 0<=n[1]<S.shape[1] and S[n] and c<D[n]-1e-6:D[n]=c;da[n]=k;z.add(n)
        q=list(z)
    if b is None:E=np.where(np.isfinite(D),D,-1);b=np.unravel_index(E.argmax(),E.shape)
    p=[tuple(b)]
    while p[-1]!=a:p.append(da[p[-1]])
    return p,D[tuple(b)]
def liscia(P,t):
    """curva morbida (t in caselle) con i punti a distanza costante; gli estremi proseguono dritti"""
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=max(4,int(d[-1]/.1));u=np.linspace(0,d[-1],n);Q=np.stack([np.interp(u,d,P[:,i]) for i in(0,1)],1)
    k=int(t*4/.1);A=np.r_[2*Q[0]-Q[k:0:-1],Q,2*Q[-1]-Q[-2:-k-2:-1]] if n>k+2 else np.r_[np.repeat(Q[:1],k,0),Q,np.repeat(Q[-1:],k,0)]
    return nd.gaussian_filter1d(A,t/.1,axis=0)[k:-k][::8]
def fiumi(f,W,H,quota,t):
    n=f.shape[1]/W;m=nd.gaussian_filter(f,n*.25)<-.02;L,c=nd.label(m,np.ones((3,3)));out=[]
    for i in range(1,c+1):
        o=L==i
        if o.sum()<n*n*9:continue                       # laghetti: acqua ferma
        # il bordo della mappa si allunga, così lo scheletro arriva fino in fondo
        b=int(n*3);S=skeletonize(np.pad(o,b,mode='edge'));fatto=np.zeros_like(S);
        G=S&(np.pad(-f,b,mode='edge')>.42);l,_=nd.label(G,np.ones((3,3)));l=np.where(l==1+np.argmax(np.bincount(l.ravel())[1:]),1,0)>0 if G.sum()>n*8 else S   # prima il fiume largo, poi i torrenti
        y,x=np.nonzero(l);a,_=percorso(l,(y[0],x[0]));p,_=percorso(l,a[0]);rami=[p]
        for _ in range(20):
            for q in rami[-1]:fatto[q]=1
            T=nd.distance_transform_edt(~fatto);best=None
            for s in zip(*np.nonzero(S&~fatto)):
                viz=[(s[0]+y,s[1]+x) for y in(-1,0,1) for x in(-1,0,1) if y or x]
                if any(fatto[v] for v in viz if 0<=v[0]<S.shape[0] and 0<=v[1]<S.shape[1]):
                    g=S&~fatto;p,l=percorso(g,s)
                    if best is None or l>best[1]:best=(p,l,[v for v in viz if fatto[v]][0])
            if best is None or best[1]<n*5:break
            rami.append(best[0]+[best[2]])
        for j,p in enumerate(rami):
            P=[((x-b+.5)/n,(y-b+.5)/n) for y,x in p];Q=liscia(P,t if j==0 else t*.8)
            if j==0 and quota(*Q[0])<quota(*Q[-1]):Q=Q[::-1]    # il ramo principale scende verso la quota più bassa; gli affluenti finiscono nel principale
            d=nd.map_coordinates(-f,[Q[:,1]*n-.5,Q[:,0]*n-.5],order=1,mode='nearest');w=nd.gaussian_filter1d(d,3)
            out.append([round(float(np.median(w)),2),[int(round(v*20)) for v in Q.ravel()]])
    return out
if __name__=='__main__':
    b=(V/'mappa.bin').read_bytes();L=np.frombuffer(b[192*128:192*128+193*129],'u1').reshape(129,193)/8
    vg=fiumi(foglio('a.webp'),192,128,lambda x,y:L[int(np.clip(y,0,128)),int(np.clip(x,0,192))]+x*1e-3,1.1)
    vc=fiumi(foglio('p-a.webp'),96,64,lambda x,y:x,1.6)
    p=R/'tools/grafica/fiumi.json';p.write_text(json.dumps({'vg':vg,'vc':vc},separators=(',',':')));print(p.stat().st_size,'byte');[print(k,a,len(q)//2,[v/20 for v in q[:2]],[v/20 for v in q[-2:]]) for k,l in(('vg',vg),('vc',vc)) for a,q in l]
