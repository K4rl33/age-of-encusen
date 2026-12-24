"""Mappa intera 192x128 sulla griglia del gioco, disegnata a meta' grandezza (casella 48x24)."""
import numpy as np, json
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates as mc, gaussian_filter as gf, label
from rasterio.warp import transform
MW,MH,MPC=192,128,103.;CX,CY=609700,5119250;X0,Y1=597000,5131500
A='/mnt/user-data/uploads/age-of-encusen/alpha/assets/';rng=np.random.RandomState(1918)
import os,sys
DEM=gf(np.load('f_dem.npy'),1.5);G,R,NIR=np.load('f_bands.npy')
P=lambda E,N:[(Y1-np.asarray(N))/10-.5,(np.asarray(E)-X0)/10-.5]
S=lambda a,E,N:mc(a,P(E,N),order=1,mode='nearest')
def EN(u,v):u=u-MW/2;v=v-MH/2;return CX+(.8373*u+.5468*v)*MPC,CY+(.5468*u-.8373*v)*MPC
def UV(E,N):a,b=(np.asarray(E)-CX)/MPC,(np.asarray(N)-CY)/MPC;return .8373*a+.5468*b+MW/2,.5468*a-.8373*b+MH/2
ii,jj=np.meshgrid(np.arange(MW),np.arange(MH),indexing='ij');E,N=EN(ii+.5,jj+.5)
m=lambda a,s:S(gf(a,s),E,N)
gy,gx=np.gradient(gf(DEM,3),10);slope=m(np.hypot(gx,gy),2);slw=m(np.hypot(gx,gy),4);z=m(DEM,2)
red,nir,gr=m(R,2.5),m(NIR,2.5),m(G,2.5);nv=(nir-red)/(nir+red+1)
riv=np.load('f_riv.npy');dO=np.full((MW,MH),99.);dT=dO.copy()
for x0,y0,x1,y1,a in riv:
    u,v=UV((x0+x1)/2,(y0+y1)/2)
    if -3<u<MW+3 and -3<v<MH+3:
        i0,i1,j0,j1=[int(max(0,q)) for q in(u-12,u+13,v-12,v+13)];d=np.hypot(ii[i0:i1,j0:j1]+.5-u,jj[i0:i1,j0:j1]+.5-v);t=dO if a>60 else dT
        t[i0:i1,j0:j1]=np.minimum(t[i0:i1,j0:j1],d)
w=np.minimum(dO,dT)
K=np.full((MW,MH),1);op=(red>400)|(nv<.6)
K[op]=np.where(z[op]>1500,3,0);K[(z>1750)&(nv<.38)]=4;K[(z>1500)&(slope>.95)&(nv<.7)]=4
K[(z>2500)&(gr>3800)&(slope<.75)]=5
K[(slw<.34)&(w<9)&(z<1500)]=0
K[(z<1500)&(K==4)]=0
lake=(nir<900)&(nv<.1)&(slw<.35)&(z>1500);K[lake]=6
# paesi (posizioni vere, spostati quel tanto che serve a stare fuori dall'acqua)
V={'Edolo':(46.1786,10.3300),'Monno':(46.2125,10.3411),'Incudine':(46.2219,10.3572),"Vezza d'Oglio":(46.2397,10.3978),'Vione':(46.2483,10.4486),'Temù':(46.2497,10.4683),'Ponte di Legno':(46.2594,10.5097)}
# in pianta vera Monno-Incudine e Vione-Temu' distano 1,5 km: troppo poco per giocare. Punti di partenza distanziati, ognuno resta sul suo versante
LARGO={'Incudine':1.1,'Temù':1.}                                                    # paesi stretti: raggio in piu' di prato e di piano, per avere spazio come gli altri
SPOSTA={'Monno':(37,25),'Incudine':(63,34),"Vezza d'Oglio":(92,34),'Vione':(121,41),'Temù':(147,56),'Ponte di Legno':(174,65)}
K[(dO<.95)|(dT<.6)]=6;C={}
for k,(la,lo) in V.items():
    e,q=transform('EPSG:4326','EPSG:32632',[lo],[la]);u,v=[float(t[0]) for t in UV(e,q)];REALI=globals().setdefault('REALI',{});REALI[k]=(round(u),round(v))
    u,v=SPOSTA.get(k,(u,v))
    best=min(((np.hypot(a-u,b-v)+3*max(0,3.6-w[a,b])+4*slw[a,b],a,b) for a in range(int(u)-7,int(u)+8) for b in range(int(v)-7,int(v)+8)));C[k]=best[1:];
    d=np.hypot(ii-best[1],jj-best[2]);K[(d<6.5)&(K!=6)]=0
for _ in range(2):
    K2=K.copy()
    for i in range(1,MW-1):
        for j in range(1,MH-1):
            if K[i,j]==6:continue
            q=[K[i-1,j],K[i+1,j],K[i,j-1],K[i,j+1]]
            if q.count(K[i,j])==0:
                q=[c for c in q if c!=6]
                if q:K2[i,j]=max(set(q),key=q.count)
    K=K2
# boschi ridotti: fondovalle e dintorni dei paesi aperti, radure, il bosco resta dove e' davvero fitto
_n=np.random.RandomState(77);_r=gf(_n.randn(MW,MH),2.6);_r/=_r.std();_f=gf(_n.randn(MW,MH),6);_f/=_f.std()
_dc=np.min([np.hypot(ii-c[0],jj-c[1])-LARGO.get(k,0) for k,c in C.items()],0);_sc=gf(nv,1.2);_sc=(_sc-_sc[K==1].mean())/_sc[K==1].std()*.8+_r*.75+_f*.45+np.clip((slw-.35)*2.2,-.8,.8)
_sc-=np.clip((11.5-_dc)/3,0,3)*2+np.clip((4.5-w)/3,0,1)*(z<1450)*.8
_b=K==1;_kp=_b&(_sc>np.quantile(_sc[_b],float(os.environ.get('TAGLIO','.13'))))
lb_,n_=label(_kp);_cn=np.bincount(lb_.ravel());_kp&=_cn[lb_]>=9;K[_b&~_kp]=np.where(z[_b&~_kp]>1550,3,0)
np.save('f_K.npy',K);print(C,{c:round(float((K==c).mean())*100,1) for c in(0,1,3,4,5,6)})

from scipy.ndimage import distance_transform_edt as edt, zoom
D=json.load(open('D.json'));T=D['tiles']
SC=float(os.environ.get('SC','1'));WIN=json.loads(os.environ.get('WIN','null'))   # WIN=[u,v,larghezza,altezza] centro in caselle, px
TW=96*SC;TH=48*SC;KZ=float(os.environ.get('KZ','.15'))*SC;ZS=gf(np.load('f_dem.npy'),5);Z0=600.
def zz(u,v):e_,n_=EN(u,v);return S(ZS,e_,n_)

# --- distanza continua dall'acqua, a 8 punti per casella, tracciato lisciato
Q=8;wo=np.ones((MW*Q,MH*Q),bool);wt_=wo.copy()
def trace(big):
    """segmenti -> catene, poi lisciate: niente scalette del reticolo"""
    r=riv[(riv[:,4]>60)==big];nx={}
    for x0,y0,x1,y1,a in r:nx[(x0,y0)]=(x1,y1,a)
    ends=set((q[0],q[1]) for q in nx.values());out=[];seen=set()
    for h in sorted([k for k in nx if k not in ends],key=lambda k:-k[1]):
        c=[h]
        while c[-1] in nx and c[-1] not in seen:seen.add(c[-1]);c.append(nx[c[-1]][:2])
        if len(c)>6:
            p=np.array(c);n=11;p=np.stack([np.convolve(np.pad(p[:,k],n//2,mode='edge'),np.ones(n)/n,'valid') for k in(0,1)],1);out.append(np.stack(UV(p[:,0],p[:,1]),1))
    return out
for big_,arr in((True,wo),(False,wt_)):
    for c in trace(big_):
        L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(c,axis=0).T))]);t=np.arange(0,L[-1],.08);q=np.stack([np.interp(t,L,c[:,k]) for k in(0,1)],1)
        dq=np.gradient(q,axis=0);nn=np.stack([-dq[:,1],dq[:,0]],1)/(np.hypot(*dq.T)[:,None]+1e-6);q=q+nn*(.42*np.sin(t/2.9)+.25*np.sin(t/1.27+1))[:,None]*(1 if big_ else .7)
        i=(q*Q).astype(int);ok=(i[:,0]>=0)&(i[:,1]>=0)&(i[:,0]<MW*Q)&(i[:,1]<MH*Q);arr[i[ok,0],i[ok,1]]=False
exec(open('ripiani.py').read())
from scipy.ndimage import binary_opening as bopen
exec(open('conche.py').read())
if WIN:W,H=WIN[2],WIN[3];OX=W/2-(WIN[0]-WIN[1])*TW/2;M=H/2-(WIN[0]+WIN[1])*TH/2+(float(zz(np.array([WIN[0]*1.]),np.array([WIN[1]*1.]))[0])-Z0)*KZ
else:
    M=int(480*SC);W=int((MW+MH)*TW/2);H=int((MW+MH)*TH/2+M+40*SC);OX=MH*TW/2
fO=(edt(wo)/Q-.92).astype('f4');fT=(edt(wt_)/Q-.36).astype('f4');FW=gf(np.minimum(fO,fT),1.6)      # <0 acqua, in caselle
lk=gf(((K==6)&(w>1.6)).astype('f4'),.6);lk=zoom(lk,Q,order=1);FW=np.minimum(FW,(.45-lk)*2.2)
Kd=K.copy();mk=K==6
if mk.any():
    idx=edt(mk,return_distances=False,return_indices=True);Kd=K[idx[0],idx[1]]          # sotto l'acqua continua il terreno vicino
Kd[(Kd==1)&(w<1.7)]=0
soft={c:gf((Kd==c).astype('f4'),.6,mode='nearest') for c in(0,1,3,4,5)}
fw=lambda u,v:mc(FW,[np.clip(u*Q-.5,0,MW*Q-1),np.clip(v*Q-.5,0,MH*Q-1)],order=1,output='f4')
# --- materiali di Astra resi ripetibili
TS=int(520*SC)
def mat(n):
    t=np.array(Image.open(f'astra/mat-{n}.png').convert('RGB').resize((TS+TS//6,)*2,Image.LANCZOS)).astype('f4');m_=TS//6
    k=np.linspace(0,1,m_)[:,None,None];q=t[:TS].copy();q[:m_]=t[:m_]*k+t[TS:TS+m_]*(1-k);t=q;k=k.transpose(1,0,2);q=t[:,:TS].copy();q[:,:m_]=t[:,:m_]*k+t[:,TS:TS+m_]*(1-k);return q
MT={n:mat(n) for n in('prato','sottobosco','alpeggio','roccia','greto')}
NR={}
def noise(X,Y,sc,s):
    sc=sc*SC
    if s not in NR:NR[s]=np.random.RandomState(s).rand(int(H*2/sc)+6,int(W/sc)+6).astype('f4')
    return mc(NR[s],[Y*2/sc,X/sc],order=1,output='f4')-.5
def tex(n,X,Y,mk):
    t=MT[n];a=t[Y.astype(int)%TS,X.astype(int)%TS];b=t[(Y+TS*.43).astype(int)%TS,(X+TS*.61).astype(int)%TS];return a+(b-a)*mk[...,None]
TA=np.array(Image.open(A+'terrain.webp').convert('RGB').resize((int(800*SC),int(624*SC)),Image.LANCZOS)).astype('f4')
var=np.random.RandomState(5).randint(1,5,(MW,MH))
zy,zx=np.gradient(gf(np.load('f_dem.npy'),2.2),10);nl=np.sqrt(1+zx**2+zy**2)   # zy positivo verso sud
lx_,ln_,lz_=-.72,-.10,.69                                                            # sole da sinistra dello schermo
_fe,_fn=(.8373+.5468)/1.414,(.5468-.8373)/1.414;_g=gf(np.load('f_dem.npy'),4);_gy,_gx=np.gradient(_g,10);FAC=-(_gx*_fe-_gy*_fn)
NB=gf(np.random.RandomState(8).randn(*_g.shape),22);NB/=NB.std();FR_=lambda co:1.
exec(open('passo.py').read())
shd=np.clip(((-zx*lx_+zy*ln_+lz_)/nl/lz_-1)*.62,-.46,.34)
S01=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
mix=lambda a,b,k:a+(b-a)*k[...,None]
gxs=np.arange(0,W+4,4.);yf=np.arange(-300*SC-M*0,H+1100*SC,2.);a_=(gxs[None]-OX)/(TW/2);b_=(yf[:,None]-M)/(TH/2)
py=yf[:,None]-(zz(np.clip((a_+b_)/2,0,MW),np.clip((b_-a_)/2,0,MH))-Z0)*KZ
print('terreno nascosto %.2f%%'%(100*(np.diff(py,axis=0)<=0).mean()))
py=np.minimum.accumulate(py[::-1],0)[::-1]                                           # davanti vince
YG=np.stack([np.interp(np.arange(0,H+4,4.),py[:,k]+np.arange(len(yf))*1e-6,yf) for k in range(len(gxs))],1).astype('f4')
yflat=lambda X,Y:mc(YG,[np.clip(Y/4,0,YG.shape[0]-1),np.clip(X/4,0,YG.shape[1]-1)],order=1,output='f4')
big=Image.new('RGB',(W,H),(196,190,172));BAND=384
for y0 in range(0,H,BAND):
    Y,X=np.mgrid[y0:min(H,y0+BAND),0:W].astype('f4');Yf=yflat(X,Y);a=(X-OX)/(TW/2);b=(Yf-M)/(TH/2);u=(a+b)/2;v=(b-a)/2;ins=(u>=0)&(v>=0)&(u<MW)&(v<MH)
    b0=(Y-M)/(TH/2);u0,v0=(a+b0)/2,(b0-a)/2;sk=(~ins)&(u0<MW+.0)&(v0<MH+.0)&(u0>0)&(v0>0)
    if not ins.any() and not sk.any():continue
    n1=noise(X,Y,120,1)*.7+noise(X,Y,40,2)*.45+noise(X,Y,12,3)*.2;n2=noise(X,Y,120,4)*.7+noise(X,Y,40,5)*.45+noise(X,Y,12,6)*.2
    mk=S01((noise(X,Y,170,7)+noise(X,Y,30,8)*.4)*3+.5);fine=noise(X,Y,9,9)
    co=[np.clip(u+n1*1.1-.5,0,MW-1),np.clip(v+n2*1.1-.5,0,MH-1)];g={c:mc(soft[c],co,order=1,output='f4') for c in soft};ee,nn_=EN(u[::4,::4],v[::4,::4]);sp=np.kron(S(gf(nl,1.5),ee,nn_),np.ones((4,4)))[:X.shape[0],:W];zp=np.kron(S(ZS,ee,nn_),np.ones((4,4)))[:X.shape[0],:W]
    pr=tex('prato',X,Y,mk);al=tex('alpeggio',X,Y,mk);sb=tex('sottobosco',X,Y,mk);ro=tex('roccia',X,Y,mk)*1.08
    img=mix(pr,al,S01((g[3]-g[0]-g[1]*.5+fine*.5)*2.2+.5))
    img=mix(img,al*[1.04,1.05,.92],S01(noise(X,Y,260,10)*2.2-.35)*.55)                       # macchie di erba piu' secca nei prati
    fk=S01((g[1]-.5+fine*.35)*3.2+.5);img=mix(img,mix(pr*.80,sb*1.12,S01(noise(X,Y,90,11)*2.4+.55)),fk*.9)
    img=mix(img,ro,S01((g[4]-.47+fine*.45)*4+.5))
    img=mix(img,ro*.94,S01((sp-1.46+fine*.22+n1*.10)*7)*S01((zp-1500)/250))                    # pareti ripide
    sn=np.maximum(S01((g[5]-.45+fine*.3)*4+.5),S01((zp-2720+n1*420+fine*160)/90)*S01((1.42-sp)*6));img=mix(img,np.array([232,238,246],'f4')*(1+fine[...,None]*.05),sn)
    img*=(1+noise(X,Y,420,12)*.16+noise(X,Y,150,13)*.10)[...,None]
    zl=gf(zp,2.);hh=(zl+n1*95+fine*16)/85.;fr=hh-np.floor(hh)
    fac=gf(np.kron(S(FAC,ee,nn_),np.ones((4,4)))[:X.shape[0],:W],3);nb=gf(np.kron(S(NB,ee,nn_),np.ones((4,4)))[:X.shape[0],:W],2)
    mk=S01((fac-.30)*6)*S01(nb*2.2+.15+(sp-1.25)*1.5)*(g[5]<.4)*0.
    face=S01((.34-fr)*14)*S01(fr*30)                                                  # parete
    img=mix(img,ro*(.72+1.5*np.clip(fr,0,.34))[...,None],mk*face)
    img*=(1+.26*mk*S01((fr-.34)*30)*S01((.50-fr)*9))[...,None]                          # ciglio al sole
    img*=(1-.40*mk*S01((fr-.86)*8))[...,None]                                            # ombra ai piedi
    ku,kv=u+n1*.22+fine*.10,v+n2*.22-fine*.10;b0_=bl_(ku,kv)
    if b0_.max()>.05:
        fz=noise(X,Y,5,24)*.10+noise(X,Y,20,25)*.16;b0_=b0_+fz*S01(b0_*8);d_=.30;bu=bl_(ku-d_,kv-d_);bd=bl_(ku+d_,kv+d_);up=S01((bd-bu)*3+.5);F_=S01((b0_-.42)*26)
        col=noise(X+Y*.12,Y*.10,7,21)*.8+noise(X-Y*.2,Y*.16,19,22)*1.1                    # fenditure verticali
        sr=((gf(zp,2.)+noise(X,Y*1.6,46,26)*52+noise(X,Y,14,27)*16)/34.)%1.                 # gradoni di roccia: ciglio chiaro, sotto scuro
        gd_=.70+.42*S01(sr*1.5)+.50*S01((sr-.80)*12)*S01((.99-sr)*40)
        lum=ro.mean(-1,keepdims=True);rk=(ro*.45+lum*np.array([1.06,1.0,.90],'f4')*.55)*1.22;rk=rk*np.clip(1+.42*col,.5,1.5)[...,None]*gd_[...,None]
        rk=mix(rk,pr*.95,S01((sr-.74)*10)*S01((.93-sr)*16)*S01(noise(X,Y,60,28)*5-.1)*.75)      # erba sulle cenge
        b2=bl_(ku-.55,kv-.55);img=mix(img,img*.42,S01((b2-.36)*5)*(1-F_))                    # ombra ai piedi
        img=mix(img,rk,F_);ed=S01((b0_-.40)*26)*S01((.50-b0_)*18)
        img=mix(img,np.array([222,212,178],'f4')*(1+fine[...,None]*.4),ed*up*.62);img=mix(img,img*.45,ed*(1-up)*.7)
    eP,nP=EN(u[::4,::4],v[::4,::4]);sh=np.kron(S(shd,eP,nP),np.ones((4,4)))[:X.shape[0],:W];sh=gf(sh,2.5)*.10+rs_(u,v)*.8;img*=(1+sh)[...,None]
    f=fw(u+n1*.16,v+n2*.16);br=.30+noise(X,Y,150,14)*.75+fine*.12                             # greto: largo e stretto a tratti
    gr=tex('greto',X,Y,mk);img=mix(img,img*.80,S01((br+.16-f)/.12)*.7);img=mix(img,gr*.98,S01((br-f)/.07))
    iu,iv=np.clip(u.astype(int),0,MW-1),np.clip(v.astype(int),0,MH-1);vr=var[iu,iv];lx=((u%1)-(v%1))*TW/2+TW/2;ly=((u%1)+(v%1))*TH/2;wa=np.zeros_like(img)
    near=f<.15
    for k in range(1,5):
        s_=near&(vr==k)
        if s_.any():q=T[f'acqua-oglio-0{k}'];wa[s_]=TA[np.clip(np.round(q[1]*SC/2+np.clip(ly[s_],1,TH-2)).astype(int),0,TA.shape[0]-1),np.clip(np.round(q[0]*SC/2+np.clip(lx[s_],1,TW-2)).astype(int),0,TA.shape[1]-1)]
    dp=S01(-f/.55);wa=wa*(1.12-.30*dp)[...,None]+np.array([10,20,8],'f4')*(1-dp)[...,None];wa=mix(wa,gr*.62+np.array([0,26,34]),(1-S01(-f/.20))*.55)
    fl=noise(X+Y*.6,Y*2.6-X*.5,26,15)+noise(X,Y*2,8,16)*.6;fo=S01((fl-.38)/.10)*.55+S01(1-np.abs(f+.05)/.035)*S01((noise(X,Y,22,17)+.12)*5)*.75
    gd=np.zeros_like(f)
    for ga,gb in GU:gd=np.maximum(gd,S01((1.75-np.hypot(u-ga,v-gb)+n1*.5)*1.6))
    if gd.any():wa=mix(wa,gr*.80+np.array([4,20,22],'f4'),gd*(.62+.3*S01(noise(X,Y,14,23)*5)))
    wa=mix(wa,np.array([214,232,232],'f4'),np.clip(fo,0,1)*.8)
    img=mix(img,img*.62,S01(1-np.abs(f-.015)/.05)*.8);img=mix(img,wa,S01(.5-f/.03))
    img=255*np.clip(img/255,0,1)**.90*1.03
    img[~ins]=(196,190,172);st=(np.array([96,74,52],'f4')*(1+.10*np.sin((Y+fine*30*SC)/(9*SC)))[...,None]+fine[...,None]*40);st=st*np.where(u0>v0+(MW-MH),.78,1.)[...,None];img[sk]=st[sk];big.paste(Image.fromarray(np.clip(img,0,255).astype('u1')),(0,y0))
# --- oggetti
names=json.load(open('vres_names.json'));src={'v':Image.open(A+'vres.webp').convert('RGBA'),'r':Image.open(A+'res.webp').convert('RGBA'),'m':Image.open(A+'vmont.webp').convert('RGBA')}
VM={'ghi1':[0,922,104,64,52,38],'ghi2':[212,922,104,51,52,25],'ghi3':[318,922,104,51,52,25],'ghi4':[106,922,104,55,52,29],'crs1':[890,615,248,129,124,67],'crs2':[1140,615,248,126,124,64],'crd1':[0,798,248,122,124,60],'crd2':[650,798,248,116,124,54]}
pad=int(220*SC);zo=lambda x,y,u,v:y-(float(zz(np.array([u]),np.array([v]))[0])-Z0)*KZ;im=Image.new('RGBA',(W+2*pad,H+2*pad));im.paste(big,(pad,pad));cache={}
def put(k,x,y,s,tone=1.):
    if not(-pad*.6<x<W+pad*.6 and -20<y<H+pad*.7):return
    s=round(s*25)/25;key=(k,s,tone)
    if key not in cache:
        if k in VM:q,sr,s0=VM[k],'m',s
        elif k in names:q,sr,s0=names[k],'v',s
        else:q,sr,s0=D['res'][k],'r',s
        c=src[sr].crop((q[0],q[1],q[0]+q[2],q[1]+q[3])).resize((max(1,round(q[2]*s0*SC)),max(1,round(q[3]*s0*SC))),Image.LANCZOS)
        if tone!=1:
            r_,g_,b_,a_=c.split();c=Image.merge('RGBA',[p.point(lambda z_:min(255,int(z_*tone))) for p in(r_,g_,b_)]+[a_])
        cache[key]=(c,q[4]*s0*SC,q[5]*s0*SC)
    c,ax,ay=cache[key];im.alpha_composite(c,(int(x-ax)+pad,int(y-ay)+pad))
con=m(NIR,4)<2650;rad=m(R,1.2);clr=np.zeros((MW,MH),bool)
for a,b in C.values():clr|=np.hypot(ii-a,jj-b)<3.6
ZC=zz(ii+.5,jj+.5);ZU,ZV=np.gradient(ZC);NL=S(gf(nl,1.5),E,N);LT=np.round((1+np.clip(rs_(ii+.5,jj+.5)*.35,-.1,.1))*24)/24;bosco=(Kd==1).astype('f4');inn=gf(bosco,1.2);L=[];TON=[.95,1.,1.05]
Fc=FW.reshape(MW,Q,MH,Q).min((1,3))
B_=json.loads(os.environ.get('B','[]'));occ=np.zeros((MW,MH),bool)
for k,ci,cj,sz in B_:occ[ci-1:ci+sz+1,cj-1:cj+sz+1]=True;L.append((ci+cj+sz,'B',k,(ci-cj)*TW/2+OX,zo(0,(ci+cj+sz)*TH/2+M,ci+sz/2,cj+sz/2),1,1))
vis=None
if WIN:
    X=(ii-jj)*TW/2+OX;Yy=(ii+jj+1)*TH/2+M;Yy=Yy-(zz(ii+.5,jj+.5)-Z0)*KZ;vis=(X>-pad)&(X<W+pad)&(Yy>-pad)&(Yy<H+pad)
for i in range(MW):
    for j in range(MH):
        r=rng.rand(9)
        if (vis is not None and not vis[i,j]) or occ[i,j]:continue
        du,dv=(r[0]-.5)*.62,(r[1]-.5)*.62;uu,vv=i+.5+du,j+.5+dv;x=(uu-vv)*TW/2+OX;y=(uu+vv)*TH/2+M;t=uu+vv;yb=y;y=y-(ZC[i,j]+ZU[i,j]*du+ZV[i,j]*dv-Z0)*KZ;c=Kd[i,j];f=Fc[i,j];tn=TON[int(r[2]*3)]*LT[i,j]
        if 0<=x<W and 0<=y<H and abs(yflat(np.array([x]),np.array([y]))[0]-yb)>14*SC:continue
        def add(k,s,d=0,tone=tn):L.append((t+d,'R',k,x,y+d*TH/2,s,tone))
        if f<.12:
            if -.1<f+.0<.12 and r[3]<.10:add('masso-0'+str(1+int(r[4]*4)),.26+.1*r[5])
            continue
        if ROCCIA[i,j] and not BLK[i,j]:                                                  # roccia chiusa: tanti pezzi diversi
            if r[3]<.46:
                k_,s_=[('cima-roccia-1',.46),('cima-roccia-2',.44),('cima-roccia-3',.42),('ghi1',.95),('ghi2',.95),('ghi3',.95),('ghi4',.95),('affioramento-01',.62),('affioramento-02',.66),('masso-01',.5),('masso-02',.5),('masso-03',.46),('masso-04',.5),('cresta-destra-1',.40),('cresta-sinistra-1',.40),('cresta-destra-2*',.42),('cresta-destra-1*',.40),('cresta-sinistra-2',.40)][int(r[4]*18)];add(k_,s_*(.75+.5*r[5]))
            continue
        if BLK[i,j]:
            if not BLK[min(i+1,MW-1),min(j+1,MH-1)] and r[3]<.45:add(['masso-01','masso-02','masso-03','masso-04','ghi1','ghi2','ghi3','ghi4','affioramento-01'][int(r[4]*9)],.30+.24*r[5],.7,1.)
            elif r[3]<.80 and z[i,j]<2100:add('ar',.20+.14*r[5],.75)
            elif r[3]>.90:add(['ab3','la1'][int(r[4]*2)],.26+.1*r[5])
            continue
        if NL[i,j]>1.52 and z[i,j]>1600 and c!=0:
            if r[3]<.30 and c==1:add(['ab1','la1','ab3'][int(r[4]*3)],.36+.1*r[5])
            elif r[3]>.93:add(['affioramento-01','affioramento-02','ghi3'][int(r[4]*3)],.6)
            continue
        if c==1:
            if r[3]<.93:
                hi=z[i,j]>1400
                if (con[i,j] or z[i,j]>1150) and r[4]<.80:k=['ab1','ab2','ab3','ab4','ab5','ab6','ab5','ab4'][int(r[5]*8)]
                elif hi or r[4]>.8:k=['la1','la2','la3'][int(r[5]*3)]
                else:k=['fa','ca2','la4','faggio-01--piena','ca1'][int(r[5]*5)]
                add(k,(.50 if inn[i,j]>.75 else .45)+.12*r[6])
            elif r[3]>.965:add(['affioramento-01','affioramento-02'][int(r[4]*2)],.5)
        elif c==0:
            e=inn[i,j]
            if clr[i,j]:continue
            if r[3]<.10+e*1.1:add('ar' if r[4]<.72 else ['fa','ca2','ab3','la1'][int(r[5]*4)],.28+.16*r[6])
            elif r[3]>.975:add('masso-0'+str(1+int(r[4]*4)),.34+.16*r[5])
        elif c==3:
            if r[3]<.05+inn[i,j]*.7:add('ar' if r[4]<.45 or z[i,j]>2050 else ['la1','la2','ab1','ab3'][int(r[5]*4)],.28+.18*r[6])
            elif r[3]>.95:add(['masso-01','masso-02','masso-04','ghi2','ghi3'][int(r[4]*5)],.42+.2*r[5])
            elif r[3]>.93:add(['affioramento-01','affioramento-02'][int(r[4]*2)],.55)
        elif c==4:
            if r[3]<.07:add(['ghi1','ghi2','ghi3','ghi4'][int(r[4]*4)],.75+.3*r[5])
            elif r[3]<.12:add(['affioramento-01','affioramento-02','masso-02'][int(r[4]*3)],.6)
            elif False and Kd[max(0,i-1):i+2,max(0,j-1):j+2].min()==4:add(['crs1','crs2','crd1','crd2'][int(r[4]*4)],.62+.2*r[5])
for U in json.loads(os.environ.get('U','[]')):L.append((U[0]+U[1],'U','',(U[0]-U[1])*TW/2+OX,zo(0,(U[0]+U[1])*TH/2+M,U[0]*1.,U[1]*1.),1,1))
def tint(c):
    q=np.array(c).astype(int);k=(q[...,0]>q[...,1]+60)&(q[...,2]>q[...,1]+60)&(q[...,3]>0);l=q[...,:3].max(-1)/255
    for h,t in enumerate((40,96,190)):q[...,h]=np.where(k,t*l,q[...,h])
    return Image.fromarray(q.astype('u1'))
eb=Image.open(A+'e1_b.webp').convert('RGBA');eu=Image.open(A+'e1_u_uomo.webp').convert('RGBA');BS=.75
for t,kd,k,x,y,s,tone in sorted(L,key=lambda q:q[0]):
    if kd=='R':put(k,x,y,s,tone)
    elif kd=='B':
        q=D['b1'][k];c=tint(eb.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])));c=c.resize((round(c.width*BS*SC),round(c.height*BS*SC)),Image.LANCZOS);im.alpha_composite(c,(int(x-q[4]*BS*SC)+pad,int(y-q[5]*BS*SC)+pad))
    else:
        q=D['u']['uomo']['sud-est|cammina'][0];c=tint(eu.crop((q[0],q[1],q[0]+112,q[1]+96)).resize((int(56*SC),int(48*SC)),Image.LANCZOS));im.alpha_composite(c,(int(x-28*SC)+pad,int(y-40*SC)+pad))
if os.environ.get('GRID'):
    d=ImageDraw.Draw(im,'RGBA');pg=lambda u,v:(float((u-v)*TW/2+OX+pad),float((u+v)*TH/2+M-(ZT[u,v]-Z0)*KZ+pad))
    for a in range(MW+1):
        for b in range(MH+1):
            p=pg(a,b)
            if -99<p[0]<W+2*pad+99 and -99<p[1]<H+2*pad+99:
                for a2,b2 in((a+1,b),(a,b+1)):
                    if a2<=MW and b2<=MH:d.line([p,pg(a2,b2)],fill=(255,255,255,150),width=max(1,int(1.5*SC)))
im=im.crop((pad,pad,pad+W,pad+H)).convert('RGB');print(im.size,len(L),'oggetti')
if os.environ.get('NOMI'):
    d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',int(128*SC))
    for k,(a,b) in C.items():
        x=(a-b)*TW/2+OX;y=(a+b+1)*TH/2+M-(ZC[a,b]-Z0)*KZ;q=44*SC;d.ellipse((x-q,y-q/2,x+q,y+q/2),fill=(244,230,200),outline=(58,36,16),width=max(2,int(10*SC)));d.text((x,y-120*SC),k,font=f,fill='#f4e6c8',stroke_width=max(2,int(12*SC)),stroke_fill='#3a2410',anchor='mm')
im.save(os.environ.get('OUT','bella.png'))
