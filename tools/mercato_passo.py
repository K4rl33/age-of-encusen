"""Passo dei mezzi per epoca: dal disegno 4x (896x640) a 8 fotogrammi 224x160. Zampe e gambe sono pezzi del disegno stesso, ruotati su anca e ginocchio; i raggi girano, il resto resta fermo.
   uso: python tools/mercato_passo.py <cartella coi disegni eN_se/no.png> <cartella di uscita>"""
import sys,os,numpy as np
from PIL import Image,ImageFilter,ImageDraw
from mercato_passo_dati import W,L,FERMO
NF=8;H4,W4=640,896;yy,xx=np.mgrid[:H4,:W4].astype(np.float32)
HI=[];FASE={'a':.25,'A':.75,'p':0,'P':.5,'a2':.35,'A2':.85,'p2':.1,'P2':.6,'u':0,'U':.5}
def pre(a):a=a.astype(np.float32);a[...,:3]*=a[...,3:]/255;return a
def over(d,s):d*=1-s[...,3:]/255;d+=s
def seg(A,B,r0,r1):
    A=np.array(A,float);B=np.array(B,float);v=B-A;t=((xx-A[0])*v[0]+(yy-A[1])*v[1])/(v@v);tc=np.clip(t,0,1);return np.hypot(xx-A[0]-tc*v[0],yy-A[1]-tc*v[1])/(r0+(r1-r0)*tc),t
def raggi(k,l):
    if k in'uU':return 25,20,26
    f=.85 if '2' in k else 1
    return (26*f,21*f,24*f) if k[0] in'pP' else (22*f,21*f,24*f)
def muovi(src,A0,A1,B0,B1):
    A0,A1,B0,B1=(np.array(p,float) for p in(A0,A1,B0,B1));u=A1-A0;v=B1-B0;lu,lv=np.hypot(*u),np.hypot(*v);u/=lu;v/=lv
    U=np.array([u,[-u[1],u[0]]]).T;V=np.array([v,[-v[1],v[0]]]).T;M=U@np.diag([lu/lv,1])@V.T;t=A0-M@B0
    return np.stack([np.array(Image.fromarray(src[...,i]).transform((W4,H4),Image.AFFINE,(M[0,0],M[0,1],t[0],M[1,0],M[1,1],t[1]),Image.BILINEAR)) for i in range(4)],-1)
def passo(ph,duty=.62):
    ph%=1
    if ph<duty:return 1-2*ph/duty,0
    q=(ph-duty)/(1-duty);return -1+2*(q*q*(3-2*q)),np.sin(np.pi*q)
def poligoni(P):
    m=Image.new('L',(W4,H4),0)
    for p in P:ImageDraw.Draw(m).polygon(p,fill=1)
    return np.array(m)>0
def riempi(A,buco,buono,giri=45):
    """riempie 'buco' allargando a poco a poco i colori vicini di 'buono'"""
    j,i=np.nonzero(buco)
    if not len(j):return A
    y0,y1,x0,x1=max(0,j.min()-4),j.max()+5,max(0,i.min()-4),i.max()+5;w=buono[y0:y1,x0:x1].astype(np.float32);b=buco[y0:y1,x0:x1];a=A[y0:y1,x0:x1]*w[...,None];v=a.copy();f=w>0;Q=((1,0),(-1,0),(0,1),(0,-1))
    for _ in range(giri):
        t=sum(np.roll(a,q,(0,1)) for q in Q);ws=sum(np.roll(w,q,(0,1)) for q in Q);k=ws>1e-3;a=np.where(k[...,None],t/np.maximum(ws,1e-3)[...,None],0);w=k.astype(np.float32);a[f]=v[f]
    A=A.copy();A[y0:y1,x0:x1][b]=a[b];return A
def zampe(n,src):
    al=src[...,3]>8;D=[];ruo=np.zeros((H4,W4),bool)
    for c,U,V in W[n]:
        X=(xx-c[0]*4)/(U[0]*4);Y=-(yy-c[1]*4-X*U[1]*4)/(V*4);ruo|=np.hypot(X,Y)<1.34
    for k,H,K,F in L[n]:
        r=raggi(k,0);F2=np.array(F)+(np.array(F)-K)/max(1,np.hypot(*np.subtract(F,K)))*10
        a,t=seg(H,K,r[0],r[1]);b,_=seg(K,F2,r[1]*.95,r[2]);a=np.where(t<(.18 if k in'uU' else 0),9,a);dd=np.minimum(a,b)+(.12 if k[0] in'APU' else 0)
        dd[(yy<min(H[1],K[1])-2)]=9;D.append(dd)
    if not D:return[],np.zeros((H4,W4),bool),[]
    D=np.stack(D);pf=poligoni(FERMO.get(n,[]));fe=pf|ruo;i0=D.argmin(0);cop=[(D[j]<.62)&(i0==j)&pf&~ruo for j in range(len(D))];D[:,fe|~al]=9;i=D.argmin(0);m=D.min(0)<1.15;return[(i==j)&m for j in range(len(D))],m,cop
def sfoca(m,r):return np.array(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)/255
def ruote(n,src):
    """raggi modellati (gli originali non sono regolari), coi colori presi dalla ruota disegnata; dietro, il fondo vero tra un raggio e l'altro"""
    out=[];base=src.copy();N=10 if n[:2]=='e7' else 12
    for c,U,V in W[n]:
        X=(xx-c[0]*4)/(U[0]*4);Y=-(yy-c[1]*4-X*U[1]*4)/(V*4);rr=np.hypot(X,Y);th=np.arctan2(Y,X);a=src[...,3];lum=src[...,:3].mean(-1)
        an=(rr<.97)&(rr>.24);ch=lum[an&(a>250)&(rr<.8)];hi,lo=np.percentile(ch,85),np.percentile(ch,45)
        vuoto=an&(rr<.93)&((a<12)|((a>250)&(lum<np.percentile(ch,22))));v=np.array(Image.fromarray((vuoto*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)))>0
        # il fondo e' o pieno (cassone, telaio) o vuoto (si vede il prato): niente mezze macchie
        op=sfoca(v&(a>250),9);tr=sfoca(v&(a<12),9);pieno=np.clip(sfoca(op>tr*1.6,1.2)*1.5-.25,0,1);P=riempi(base,an&~(v&(a>250)),v&(a>250),70);na=np.maximum(P[...,3:],1)
        P=np.dstack([P[...,:3]*255/na,np.full((H4,W4),255,np.float32)])*pieno[...,None]*(P[...,3:]>20);base=np.where(an[...,None],P,base).astype(np.float32)
        col=np.array([src[an&(a>250)&(np.abs(lum-q)<9)][:,:3].mean(0) for q in(hi,(hi+lo)/2,lo*.55)]);out.append((c,rr,th,X,Y,col))
    def gira(q):
        T=base.copy()
        for c,rr,th,X,Y,col in out:
            t=(th-q/N)%(2*np.pi/N)-np.pi/N;d=np.sin(t)*rr;lar=.062;ad=np.abs(d);m=np.clip((lar-ad)*60,0,1);lu=np.clip(d/lar*.5+.5,0,1)[...,None]
            C=np.where(lu>.5,col[1]+(col[0]-col[1])*(lu-.5)*2,col[1]+(col[2]-col[1])*(.5-lu)*1.1)*(1-.45*np.clip((ad/lar-.7)/.3,0,1))[...,None];S=np.dstack([C*m[...,None],m*255])
            k=(np.clip((.955-rr)*30,0,1)*np.clip((rr-.25)*30,0,1))[...,None];r=T*(1-S[...,3:]/255)+S;T=src*k*0+r*k+src*(1-k) if len(out)==1 else np.where(rr[...,None]<1.05,r*k+src*(1-k),T)
        return T
    return gira
def riduci(A,mg):
    """a 224x160; il colore squadra resta magenta puro, senza sfumature"""
    b=lambda a:a.reshape(160,4,224,4,-1).mean((1,3));m=mg.astype(np.float32)[...,None];al=b(A[...,3:]);nm=A*(1-m);na=b(nm[...,3:]);rgb=b(nm[...,:3])*255/np.maximum(na,1);fm=b(m*255)/np.maximum(al,1)
    o=np.dstack([rgb,al]);q=fm[...,0]>=.5;o[q,:3]=(255,0,255);o[al[...,0]<10]=0;return np.clip(o,0,255).round().astype(np.uint8)
def fai(src_dir,n,amp=1.):
    im=np.array(Image.open(f'{src_dir}/{n}.png').convert('RGBA'));mg=(im[...,0]>150)&(im[...,1]<110)&(im[...,2]>150)&(im[...,3]>40);src=pre(im);dx,dy=(1,.5) if n.endswith('se') else(-1,-.5)
    M,tot,cop=zampe(n,src);corpo=src.copy()
    pz=[]
    for (k,H,K,F),m,co_ in zip(L[n],M,cop):
        S_=riempi(src,co_,m) if m.any() else src;m0=m;m=m|co_;r=raggi(k,0);ov=6 if k in'uU' else 11;a,t=seg(H,K,r[0],r[1]);v=np.subtract(K,H)/np.hypot(*np.subtract(K,H));su=((xx-H[0])*v[0]+(yy-H[1])*v[1])
        # la coscia prosegue sotto il corpo, cosi' l'anca non si apre
        z=(m|((su>-26)&(su<=4)&(a<.8)&(src[...,3]>8)&~mg&~poligoni(FERMO.get(n,[]))));lk=np.subtract(F,K)/np.hypot(*np.subtract(F,K));kn=((xx-K[0])*(v+lk)[0]+(yy-K[1])*(v+lk)[1])/np.hypot(*(v+lk))
        al=np.clip(sfoca(z,.8)*1.6,0,1);pz.append((S_*(al*np.clip((ov-kn)/4,0,1))[...,None],S_*(al*np.clip((kn+ov)/4,0,1))[...,None]))
    corpo*=1-np.clip(sfoca(tot,.7)*1.5,0,1)[...,None] if len(M) else 1
    gira=None
    fr=[];src2=corpo;R=ruote(n,corpo)
    for f in range(NF):
        T=np.zeros_like(src)
        for (k,H,K,F),(su,gi) in zip(L[n],pz):
            H,K,F=(np.array(p,float) for p in(H,K,F));l2=np.hypot(*(F-K));l0=np.hypot(*(K-H));e=max(0,(.95 if k in'uU' else .7)*l2-l0);H=H-np.array([(K-H)[0]/l0*.5,1.])/np.hypot((K-H)[0]/l0*.5,1.)*e;l1,l2=np.hypot(*(K-H)),np.hypot(*(F-K));st=(22 if k in'uU' else 20 if '2' in k else 23)*amp;s,al=passo(f/NF+FASE[k]);
            s0=np.clip((F[0]-H[0])/dx,-st,st);P=F+np.array([dx,dy])*(s*st-s0);P[1]-=(9 if k in'uU' else 11)*al*amp
            d=P-H;D=np.hypot(*d);D2=np.clip(D,abs(l1-l2)+1,(l1+l2)*.998);P=H+d/D*D2 if D>D2 else P;d=P-H;D=max(np.hypot(*d),1);co=np.clip((l1*l1+D*D-l2*l2)/(2*l1*D),-1,1);nn=np.array([d[1],-d[0]])/D
            cr=(K-H)[0]*(F-H)[1]-(K-H)[1]*(F-H)[0];av=1 if k[0] in'aAuU' else -1;ver=1 if nn[0]*dx*av>0 else -1
            Kn=H+d/D*l1*co+nn*l1*np.sqrt(1-co*co)*ver
            over(T,muovi(gi,K,F,Kn,P));over(T,muovi(su,H,K,H,Kn))
        over(T,R((-1 if dx>0 else 1)*2*2*np.pi*f/NF));HI.append(T) if f in(0,1,2,5) else 0;fr.append(riduci(T,mg&~tot))
    return fr,M,im
if __name__=='__main__':
    a,b=sys.argv[1:3];os.makedirs(b,exist_ok=True)
    for n in(sys.argv[3:] or W):
        HI.clear();fr,M,im=fai(a,n);z=np.concatenate([np.concatenate(HI[:2],1),np.concatenate(HI[2:],1)]);z=z+np.array([110,130,70,255])*(1-z[...,3:]/255);Image.fromarray(z.clip(0,255).astype(np.uint8)).convert('RGB').save(f'{b}/hi-{n}.png')
        Image.fromarray(np.concatenate(fr,1)).save(f'{b}/{n}.png')
        seg_=im.copy();C=[(255,0,0),(0,200,0),(0,90,255),(255,200,0),(255,0,255),(0,220,220),(255,130,0),(130,0,255),(90,90,90)]
        for m,c in zip(M,C):seg_[m,:3]=seg_[m,:3]*.35+np.array(c)*.65
        q=Image.new('RGBA',(W4,H4),(110,130,70,255));q.alpha_composite(Image.fromarray(seg_));q.save(f'{b}/seg-{n}.png')
        S=Image.new('RGBA',(224*4,320),(110,130,70,255))
        for i,z in enumerate(fr):S.alpha_composite(Image.fromarray(z),(i%4*224,i//4*160))
        S.resize((1792,640),Image.LANCZOS).save(f'{b}/v-{n}.png')
