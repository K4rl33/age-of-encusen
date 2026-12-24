# dove si cammina: pendii liberi, bloccano solo le pareti (linee lungo il versante, con varchi) e l'Oglio fuori dai guadi
from scipy.ndimage import binary_dilation as bdil
_h=gf(np.load('f_dem.npy'),4.5);_py,_px=np.gradient(_h,10);PS=S(np.hypot(_px,_py),E,N);_e,_n=S(_px,E,N),-S(_py,E,N)
_u=.8373*_e+.5468*_n;_v=.5468*_e-.8373*_n;_l=np.hypot(_u,_v)+1e-6;_u/=_l;_v/=_l
_a=lambda k:mc(PS,[ii+_u*k,jj+_v*k],order=1,mode='nearest')
def righe(q_hi,q_lo):
    r=(PS>=_a(1.2))&(PS>=_a(-1.2))&(PS>=_a(2.4))&(PS>=_a(-2.4));lo=r&(PS>q_lo);lo=bdil(lo,np.array([[0,1,0],[0,1,1],[0,0,0]],bool))&(PS>q_lo*.93)
    lb,n=label(lo,np.ones((3,3)));ok=[k for k in range(1,n+1) if (lb==k).sum()>=7 and PS[lb==k].max()>q_hi];return np.isin(lb,ok)
# pareti = tratti disegnati lunghi 2-4 caselle, messi sulle rampe che scendono verso chi guarda, dove il versante vero e' piu' ripido
Fmin=FW.reshape(MW,Q,MH,Q).min((1,3));_s=gf(PS,1)
_dv=(LV[:-1,1:]+LV[1:,1:]-LV[:-1,:-1]-LV[1:,:-1])/2;_du=(LV[1:,:-1]+LV[1:,1:]-LV[:-1,:-1]-LV[:-1,1:])/2
_ok=(Fmin>.35)&(np.min([np.hypot(ii-a,jj-b) for a,b in C.values()],0)>6)
_soglia=np.quantile(_s[RAMPA],float(os.environ.get('PARETI','.55')))
MURI=[];BLK=np.zeros((MW,MH),bool);_occ=np.zeros((MW,MH),bool)
def _prova(n,minimo):
    c=[]
    for ax,D_ in((0,_dv),(1,_du)):                                                      # 0: lungo u (scende verso +v), 1: lungo v (scende verso +u)
        for i in range(1,MW-1-(n if ax==0 else 1)):
            for j in range(1,MH-1-(n if ax==1 else 1)):
                q=(slice(i,i+n),j) if ax==0 else (i,slice(j,j+n))
                if (D_[q]<=-.5).sum()>=minimo and _ok[q].all() and _s[q].mean()>_soglia:c.append((_s[q].mean()+(D_[q]).min()*-.05,ax,i,j,n))
    for sc,ax,i,j,n_ in sorted(c,reverse=True):
        q=(slice(i,i+n_),slice(j,j+1)) if ax==0 else (slice(i,i+1),slice(j,j+n_))
        if _occ[q].any():continue
        BLK[q]=True;MURI.append((ax,i,j,n_));o=(slice(max(0,q[0].start-0),q[0].stop+0),slice(max(0,q[1].start-2),q[1].stop+2)) if ax==0 else (slice(max(0,q[0].start-2),q[0].stop+2),q[1]);_occ[o]=True
_prova(4,3);_prova(3,3);_prova(2,2)
# un tratto isolato di 2 non serve
lb,n=label(BLK,np.ones((3,3)));_c=np.bincount(lb.ravel());_t=[]
for m_ in MURI:
    if _c[lb[m_[1],m_[2]]]>=4:_t.append(m_)
    else:BLK[(slice(m_[1],m_[1]+m_[3]),m_[2]) if m_[0]==0 else (m_[1],slice(m_[2],m_[2]+m_[3]))]=False
MURI=_t
# cime in piedi solo in alto, su roccia e neve, con passaggi in mezzo
CIME=[];_za=S(ZS,E,N);_oc=BLK.copy()
def _cime(nm,n_,quante,zmin,cls,gap=2):
    k_=0;c=[]
    for i in range(1,MW-n_-1):
        for j in range(1,MH-n_-1):
            q=(slice(i,i+n_),slice(j,j+n_))
            if _za[q].mean()>zmin and np.isin(K[q],cls).mean()>.8 and not (Fmin[q]<.3).any():c.append((_za[q].mean(),i,j))
    for _,i,j in sorted(c,reverse=True):
        if k_>=quante:break
        if _oc[max(0,i-gap):i+n_+gap,max(0,j-gap):j+n_+gap].any():continue
        _oc[i:i+n_,j:j+n_]=True;BLK[i:i+n_,j:j+n_]=True;CIME.append((nm[k_%len(nm)],i,j,n_));k_+=1
SNZ=(_za>2650)
_cime(['cima-innevata-3','cima-innevata-4'],5,4,2600,(3,4,5));_cime(['cima-innevata-1','cima-innevata-2'],3,12,2500,(3,4,5));_cime(['cima-roccia-6'],4,4,2250,(3,4,5));_cime(['cima-roccia-4','cima-roccia-5'],3,10,2150,(4,5));_cime(['cima-roccia-1','cima-roccia-2','cima-roccia-3'],2,16,2050,(4,5))
GAP=[]
# Oglio: guadi larghi 3 caselle circa ogni 13; i torrenti sono bassi e si attraversano ovunque
OG=fO.reshape(MW,Q,MH,Q).mean((1,3))<0;GU=[]
for c in trace(True):
    c=c[(c[:,0]>1)&(c[:,1]>1)&(c[:,0]<MW-1)&(c[:,1]<MH-1)]
    if len(c)<20:continue
    L_=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(c,axis=0).T))])
    for t_ in np.arange(6,L_[-1],13):
        p=(float(np.interp(t_,L_,c[:,0])),float(np.interp(t_,L_,c[:,1])))
        if all(np.hypot(p[0]-q[0],p[1]-q[1])>7 for q in GU):GU.append(p)
WB=OG|((K==6)&(w>1.6))
for a,b in GU:WB&=~(np.hypot(ii+.5-a,jj+.5-b)<1.9)
ROCCIA=np.isin(Kd,(4,5))&(Fmin>.35)
import heapq
NO=BLK|WB|ROCCIA
def sentiero(m_,main_):                                                                  # mulattiera piu' breve dalla conca al resto della mappa
    D_=np.full((MW,MH),1e9);pr_={};h_=[(0.,int(a),int(b)) for a,b in np.argwhere(m_)]
    for _,a,b in h_:D_[a,b]=0
    heapq.heapify(h_)
    while h_:
        d_,a,b=heapq.heappop(h_)
        if d_>D_[a,b]:continue
        if main_[a,b]:
            while (a,b) in pr_:
                for c_ in((a,b),(min(a+1,MW-1),b)):
                    if not BLK[c_] and not WB[c_]:ROCCIA[c_]=False;Kd[c_]=3
                a,b=pr_[(a,b)]
            return True
        for x_,y_ in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
            if 0<x_<MW-1 and 0<y_<MH-1 and not BLK[x_,y_] and not WB[x_,y_]:
                e_=d_+1+(1.5 if RAMPA[x_,y_] else 0)
                if e_<D_[x_,y_]:D_[x_,y_]=e_;pr_[(x_,y_)]=(a,b);heapq.heappush(h_,(e_,x_,y_))
    return False
nc=0
for _ in range(80):
    lb,n=label(~NO);z_=np.bincount(lb.ravel());z_[0]=0;b_=z_.argmax();r_=[k for k in np.argsort(-z_) if z_[k]>=12 and k!=b_]
    if not r_:break
    nc+=1
    if not sentiero(lb==r_[0],lb==b_):NO[lb==r_[0]]=True;ROCCIA|=lb==r_[0]
    else:NO=BLK|WB|ROCCIA
print('conche collegate',nc)
for _ in range(30):                                                                    # niente sacche chiuse: si toglie un tratto di parete
    lb,n=label(~NO);z_=np.bincount(lb.ravel());z_[0]=0;big_=z_.argmax();bad=(lb>0)&(lb!=big_)
    if not bad.any():break
    o=bdil(bad,np.ones((3,3)));k=next((m_ for m_ in MURI if o[(slice(m_[1],m_[1]+m_[3]),m_[2]) if m_[0]==0 else (m_[1],slice(m_[2],m_[2]+m_[3]))].any()),None)
    if k is None:NO|=bad;break
    MURI.remove(k);BLK[(slice(k[1],k[1]+k[3]),k[2]) if k[0]==0 else (k[1],slice(k[2],k[2]+k[3]))]=False;NO=BLK|WB|ROCCIA
print('pareti',len(MURI),'cime',len(CIME))
BLZ=np.zeros((MW*Q,MH*Q),'f4');bl_=lambda u,v:mc(BLZ,[np.clip(u*Q-.5,0,MW*Q-1),np.clip(v*Q-.5,0,MH*Q-1)],order=1,output='f4')   # la roccia ora e' disegnata, non dipinta a terra
soft={c:gf((Kd==c).astype('f4'),.6,mode='nearest') for c in(0,1,3,4,5)}
soft[4]=np.maximum(soft[4],gf(BLK.astype('f4'),.75)*.62)
lb,n=label(~NO);main=lb==np.bincount(lb.ravel())[1:].argmax()+1
print('percorribile %.1f%%  pareti e roccia %.1f%%  acqua %.1f%%  guadi %d varchi %d  raggiungibile dal resto %.2f%%'%(100*(~NO).mean(),100*(BLK|ROCCIA).mean(),100*WB.mean(),len(GU),len(GAP),100*main.sum()/(~NO).sum()),{k:bool(main[c]) for k,c in C.items()})
np.save('f_no.npy',NO)
