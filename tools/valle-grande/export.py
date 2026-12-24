"""Da alta.py ricava i dati compatti della mappa procedurale: poche texture + elenco oggetti."""
import re,json,os,base64,io
os.environ.update(SC='.25',WIN='null',B='[]',U='[]')
s=open('alta.py').read().split("for t,kd,k,x,y,s,tone in sorted(L")[0].replace("for y0 in range(0,H,BAND):","for y0 in range(0):")
exec(s)
O='lite/';SCv=.25
def save(a,n,**k):Image.fromarray(np.clip(np.round(a),0,255).astype('u1')).save(O+n,**k)
g=lambda n:np.meshgrid((np.arange(MW*n)+.5)/n,(np.arange(MH*n)+.5)/n,indexing='ij')
T3=lambda *c:np.stack(c,-1).transpose(1,0,2)                                # righe=v, colonne=u
u,v=g(4);e_,n_=EN(u,v)
sh=np.clip(S(shd,e_,n_)*.10+rs_(u,v)*.8,-.5,.5);rv=np.clip(fw(u,v),-1,1.55);bl=np.clip(bl_(u,v),0,1)
save(T3((sh+.5)*255//4*4,(rv+1)*100,bl*63*4),'a.webp',lossless=True,quality=100,method=6)
u,v=g(2);e_,n_=EN(u,v);sm=lambda c:mc(soft[c],[np.clip(u-.5,0,MW-1),np.clip(v-.5,0,MH-1)],order=1)
sp=S(gf(nl,1.5),e_,n_);zp=S(ZS,e_,n_)
rock=np.maximum(np.clip(sm(4),0,1),S01((sp-1.46)*3.5+.5)*S01((zp-1500)/250));snow=np.maximum(sm(5),S01((zp-2720)/180+.5)*S01((1.42-sp)*6))
gd=np.zeros_like(u)
for a,b in GU:gd=np.maximum(gd,np.clip((1.75-np.hypot(u-a,v-b))*1.2+.4,0,1))
q6=lambda x:np.clip(x,0,1)*63*4
save(T3(q6(sm(1)),q6(sm(3)),q6(rock)),'b.webp',lossless=True,quality=100,method=6);save(T3(q6(snow),q6(gd),q6(sm(0))),'c.webp',lossless=True,quality=100,method=6)
# quote ai vertici delle caselle
gu,gv=np.meshgrid(np.arange(MW+1.),np.arange(MH+1.),indexing='ij');Zv=zz(gu,gv);h=np.round(LV*8).astype(int).T;save(np.stack([h]*3,-1),'h.png',optimize=True)
# terreni ripetibili, 512 px
for n in('prato','sottobosco','alpeggio','roccia','greto'):
    t=np.array(Image.open(f'astra/mat-{n}.png').convert('RGB').resize((597,597),Image.LANCZOS)).astype('f4');m_=85;k=np.linspace(0,1,m_)[:,None,None]
    q=t[:512].copy();q[:m_]=t[:m_]*k+t[512:597]*(1-k);t=q;k=k.transpose(1,0,2);q=t[:,:512].copy();q[:,:m_]=t[:,:m_]*k+t[:,512:597]*(1-k);save(q,f'm-{n}.webp',quality=78,method=6)
# acqua del gioco srotolata su 2x2 caselle
Tt=np.array(Image.open(A+'terrain.webp').convert('RGB')).astype('f4');w_=np.zeros((256,256,3))
for k in range(4):
    a,b=np.meshgrid((np.arange(128)+.5)/128,(np.arange(128)+.5)/128);q=T[f'acqua-oglio-0{k+1}'];lx=(a-b)*48+48;ly=(a+b)*24
    for c in range(3):w_[(k//2)*128:(k//2)*128+128,(k%2)*128:(k%2)*128+128,c]=mc(Tt[...,c],[q[1]+ly*2,q[0]+lx*2],order=1)
save(w_,'acqua.webp',quality=82,method=6)
# figure usate
used={}
L=[o for o in L if o[1]=='R']
# pareti e cime disegnate: le pareti a fette di una casella, cosi' chi passa davanti o dietro sta nell'ordine giusto
LARG={'cima-roccia-6':392,'cima-innevata-3':488,'cima-innevata-4':488,'cima-roccia-1':200,'cima-roccia-2':200,'cima-roccia-3':200}
FIG={}
import scipy.ndimage as nd
def sfuma(i,alto,seme=0):
    """il piede della roccia si scioglie nell'erba: bordo basso irregolare e trasparente, con un'ombra di verde"""
    a=np.array(i).astype('f4');H_,W_=a.shape[:2];o=a[...,3]>90;y_=np.arange(H_)[:,None]
    bas=np.where(o.any(0),H_-1-o[::-1].argmax(0),0).astype('f4');bas=nd.gaussian_filter1d(nd.maximum_filter1d(bas,max(3,W_//24)),W_/40)
    rs=np.random.RandomState(seme+W_);nz=nd.gaussian_filter(rs.randn(H_,W_),(alto*.10,alto*.16));nz/=nz.std();n2=nd.gaussian_filter(rs.randn(H_,W_),(alto*.05,alto*.03));n2/=n2.std()
    d=(bas[None]-y_)/alto+nz*.20+n2*.13;k=np.clip((d-.10)/.42,0,1);k=k*k*(3-2*k);a[...,3]*=k
    v=np.clip(1-(d-.1)/1.3,0,1)[...,None]*.42;l=a[...,:3].mean(-1,keepdims=True)/120;a[...,:3]=a[...,:3]*(1-v)+np.array([92,104,38],'f4')*l*v
    return Image.fromarray(np.clip(a,0,255).astype('u1'))
def figura(k):
    n_=k.split('#')[0]
    if n_ in FIG:return FIG[n_]
    sp=n_.endswith('*');i=Image.open('mont/'+n_.rstrip('*')+'.png').convert('RGBA');i=i.crop(i.getchannel('A').getbbox())
    if sp:
        a=np.array(i.transpose(Image.FLIP_LEFT_RIGHT)).astype('f4');a[...,:3]*=.84;i=Image.fromarray(a.astype('u1'))      # specchiata: la faccia guarda via dal sole
    i=sfuma(i,i.height*(.24 if n_[1]=='r' else .14),len(n_));FIG[n_]=i;return i
rn=np.random.RandomState(4)
for ax,i,j,n_ in MURI:
    if ax==0:nm=['cresta-destra-2','cresta-destra-1','cresta-sinistra-2*','cresta-sinistra-1*'][rn.choice(4,p=[.4,.25,.2,.15])]
    else:nm=['cresta-sinistra-2','cresta-destra-2*','cresta-sinistra-1','cresta-destra-1*'][rn.randint(4)]
    sc=[0,0,.54,.77,1.][n_]*rn.uniform(.92,1.02);cu,cv=(i+n_/2,j+.5) if ax==0 else (i+.5,j+n_/2);lv=np.sort([LV[a,b] for a in(i,i+(n_ if ax==0 else 1)) for b in(j,j+(n_ if ax==1 else 1))])[0:2].mean()
    x=(48*(cu-cv)+6144)*SCv;y=(24*(cu+cv)+M/SCv-lv*PASSO-4)*SCv
    for k in range(4):
        f=(k+.5)/4*n_;t=(i+f)+j+.5 if ax==0 else i+.5+(j+n_-f)
        L.append((t+.42,'R',f'{nm}#{k}',x,y,sc,1.))
for nm,i,j,n_ in CIME:
    lv=min(LV[i,j],LV[i+n_,j],LV[i,j+n_],LV[i+n_,j+n_]);c=(i+n_/2,j+n_/2);L.append((c[0]+c[1]+n_*.35,'R',nm,(48*(c[0]-c[1])+6144)*SCv,(24*(c[0]+c[1])+M/SCv-lv*PASSO)*SCv,1.,1.))
for o in L:used[o[2]]=max(used.get(o[2],0),o[5])
sp_=[];
def senza_ombra(i,roc=0):                                                                    # l'ombra cotta nel PNG ha un colore solo: la tolgo, la proietta il motore
    a=np.array(i).astype(int);m_=(abs(a[...,:3]-[31,19,11]).max(-1)<16)&(a[...,3]<150);a[m_]=0;i=Image.fromarray(a.astype('u1'));return sfuma(i,roc*.20) if roc else i
def pic(k):
    if k in VM:return src['m'],VM[k]
    if k in names:return src['v'],names[k]
    return src['r'],D['res'][k]
for k,mx in used.items():
    if k.startswith(('cresta','cima')):
        i=figura(k);w0=248 if k[1]=='r' else LARG.get(k,296);h0=i.height*w0/i.width;ay=h0-(62 if k[1]=='r' else w0//4)
        if '#' in k:
            n_=int(k.split('#')[1]);f=1.5;i=i.resize((round(w0*f),round(h0*f)),Image.LANCZOS);a_=n_*62-1;i=i.crop((round(a_*f),0,round((a_+64)*f),i.height));sp_.append((k,i,64,h0,w0/2-a_,ay))
        else:f=min(1.4,i.width/w0);sp_.append((k,i.resize((round(w0*f),round(h0*f)),Image.LANCZOS),w0,h0,w0/2,ay))
        continue
    im_,q=pic(k);roc=k.startswith(('masso','aff','ghi'));f=min(1,mx*1.7);sp_.append((k,senza_ombra(im_.crop((q[0],q[1],q[0]+q[2],q[1]+q[3])),roc and q[3]).resize((round(q[2]*f),round(q[3]*f)),Image.LANCZOS),q[2],q[3],q[4],q[5]))
def tint(c):
    q=np.array(c).astype(int);k=(q[...,0]>q[...,1]*1.35+8)&(q[...,2]>q[...,1]*1.35+8)&(abs(q[...,0]-q[...,2])<.45*q[...,:3].max(-1)+6)&(q[...,3]>0);l=q[...,:3].max(-1)/255
    for h_,t in enumerate((40,96,190)):q[...,h_]=np.where(k,t*l,q[...,h_])
    return Image.fromarray(q.astype('u1'))
def veste(c):
    q=np.array(c).astype(int);R_,G_,B__=q[...,0],q[...,1],q[...,2];k=(R_>G_*1.5+12)&(B__>G_*1.12+4);l=np.maximum(R_,B__)/255
    for h_,t in enumerate((40,96,190)):q[...,h_]=np.where(k,t*l+(255-t*l)*G_/255*.4,q[...,h_])
    return Image.fromarray(np.clip(q,0,255).astype('u1'))
eb=Image.open(A+'e1_b.webp').convert('RGBA');eu=Image.open(A+'e1_u_uomo.webp').convert('RGBA')
for k in('centro-villaggio--completo','casa--completo','deposito--completo'):
    q=D['b1'][k];sp_.append((k,tint(eb.crop((q[0],q[1],q[0]+q[2],q[1]+q[3]))),*q[2:6]))
for d_ in('sud-est','nord-ovest'):
    for n,q in enumerate(D['u']['uomo'][d_+'|cammina']):sp_.append((f'{d_}{n}',veste(eu.crop((q[0],q[1],q[0]+112,q[1]+96))),112,96,56,80))
AW=2048;x=y=rh=0;at=Image.new('RGBA',(AW,4096));meta={}
for k,i,w0,h0,ax,ay in sorted(sp_,key=lambda q:-q[1].height):
    if x+i.width+2>AW:x=0;y+=rh+2;rh=0
    at.paste(i,(x,y));meta[k]=[x,y,i.width,i.height,w0,h0,ax,ay];x+=i.width+2;rh=max(rh,i.height)
AH=y+rh;at=at.crop((0,0,AW,AH));at.save(O+'atlas.webp',quality=82,alpha_quality=85,method=6)
ks=list(meta);L.sort(key=lambda o:o[0]);n=len(L)
P16=np.array([[round(o[3]/SCv*4),round((o[4]/SCv)*4)] for o in L]);t16=np.array([round(o[0]*200) for o in L])
raw=(P16[:,0].astype('<u2').tobytes()+P16[:,1].astype('<u2').tobytes()+t16.astype('<u2').tobytes()+bytes(ks.index(o[2]) for o in L)+bytes(min(255,round(o[5]*250)) for o in L)+bytes(min(255,round(o[6]*150)) for o in L))
assert P16.min()>=0 and P16.max()<65536,(P16.min(0),P16.max(0));open(O+'obj.bin','wb').write(raw)
json.dump({'rocce':[int(k.startswith(('masso','aff','ghi','cresta','cima'))) for k in ks],'n':n,'passo':PASSO,'oy':M/SCv,'atlas':[AW,AH],'keys':ks,'meta':[meta[k] for k in ks],'paesi':{k:list(map(int,c)) for k,c in C.items()}},open(O+'meta.json','w'),ensure_ascii=False)
np.packbits(NO.T).tofile(O+'no.bin');
import scipy.ndimage as nd
fl=~RAMPA&~NO;occ_=np.zeros((MW,MH),bool)
for o in L:
    d_=(o[3]/SCv-6144)/48;a_,b_=int((o[0]+d_)/2),int((o[0]-d_)/2)
    if 0<=a_<MW and 0<=b_<MH:occ_[a_,b_]=True
print('oggetti',len(L));print('bosco %.0f%%'%(100*(Kd==1).mean()),'posti casa liberi entro 11 caselle:',{k:int((fl&~occ_)[np.hypot(ii-c[0],jj-c[1])<11].sum()) for k,c in C.items()},'spazi 3x3:',{k:int(nd.binary_erosion(fl&~occ_,np.ones((3,3)))[np.hypot(ii-c[0],jj-c[1])<11].sum()) for k,c in C.items()})
print(n,AW,AH)
_c=np.argwhere(CONCHE&~NO);print('conche: caselle',len(_c),'centro',_c[len(_c)//2] if len(_c) else None)

_nm=list(C);print('distanze:',{a+'-'+b:round(float(np.hypot(C[a][0]-C[b][0],C[a][1]-C[b][1]))) for i_,a in enumerate(_nm) for b in _nm[i_+1:] if np.hypot(C[a][0]-C[b][0],C[a][1]-C[b][1])<45});print('reali',REALI)
