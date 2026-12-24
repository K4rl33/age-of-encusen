# quote a ripiani: ogni vertice sta su un livello intero, i ripiani sono piani (caselle 96x48 esatte), fra un livello e l'altro una rampa di una casella
from scipy.ndimage import distance_transform_edt as _edt, minimum_filter as _mf
PASSO=float(os.environ.get('PASSO','30'));MLIV=PASSO/.15                        # px per livello, metri per livello
_gu,_gv=np.meshgrid(np.arange(MW+1.),np.arange(MH+1.),indexing='ij');_eg,_ng=EN(_gu,_gv)
_q=S(gf(np.load('f_dem.npy'),13),_eg,_ng)
_wm=np.minimum(edt(wo),edt(wt_))                                                     # accanto all'acqua: quota dell'acqua, uguale sulle due rive
_wi=_edt(np.minimum(wo,wt_),return_distances=False,return_indices=True)
_a=np.clip((_gu*Q).astype(int),0,MW*Q-1);_b=np.clip((_gv*Q).astype(int),0,MH*Q-1);_dw=_wm[_a,_b]/Q
_wu,_wv=_wi[0][_a,_b]/Q,_wi[1][_a,_b]/Q;_ew,_nw=EN(_wu,_wv);_qw=S(gf(np.load('f_dem.npy'),9),_ew,_nw)
_k=np.clip((3.2-_dw)/1.2,0,1);_q=_q*(1-_k)+np.minimum(_q,_qw)*_k
LV=np.round((_q-620)/MLIV)
for _nome,_c in C.items():
    _d=np.hypot(_gu-_c[0]-1,_gv-_c[1]-1);_r=_d<8.8+LARGO.get(_nome,0);_l=np.median(LV[_d<3]);_l=min(_l,LV[_r&(_dw<2.6)].min()) if (_r&(_dw<2.6)).any() else _l;LV[_r]=_l   # paese in piano, fiume compreso
LV=np.maximum(LV,0)
for _ in range(60):                                                                   # vicini: al massimo un livello di differenza
    _n=np.minimum(LV,_mf(LV,3)+1)
    if (_n==LV).all():break
    LV=_n
_lk=np.zeros_like(LV,bool);_kk=(K==6)&(w>1.6)                                          # laghetti: specchio d'acqua in piano
for _da in(-1,0,1,2):
    for _db in(-1,0,1,2):_lk|=np.pad(_kk,((2,3),(2,3)))[2-_da:2-_da+MW+1,2-_db:2-_db+MH+1]
_ll,_nn=label(_lk)
for _x in range(1,_nn+1):LV[_ll==_x]=LV[_ll==_x].min()
for _y in range(4):                                                                   # versanti che scendono dietro: rampa lunga due caselle, cosi' non si taglia
    for _i in range(1,MW+1):LV[_i]=np.minimum(LV[_i],LV[_i-1]+.5)
    for _j in range(1,MH+1):LV[:,_j]=np.minimum(LV[:,_j],LV[:,_j-1]+.5)
ZT=600+LV*MLIV
def zz(u,v):return mc(ZT,[np.clip(u,0,MW),np.clip(v,0,MH)],order=1)
_t=np.stack([LV[:-1,:-1],LV[1:,:-1],LV[:-1,1:],LV[1:,1:]]);RAMPA=(_t.max(0)!=_t.min(0))
_u4,_v4=np.meshgrid((np.arange(MW*4)+.5)/4,(np.arange(MH*4)+.5)/4,indexing='ij');_l4=mc(LV,[_u4,_v4],order=1)
_ru,_rv=np.gradient(_l4,.25);RS=gf(np.clip(_ru,-1,1)*.34+np.clip(_rv,-1,1)*.15,.9)
rs_=lambda u,v:mc(RS,[np.clip(u*4-.5,0,MW*4-1),np.clip(v*4-.5,0,MH*4-1)],order=1,output='f4')
print('livelli %d  caselle piane %.0f%%'%(LV.max(),100*(~RAMPA).mean()),{k:'%.0f%% piano'%(100*(~RAMPA)[np.hypot(ii-c[0],jj-c[1])<5].mean()) for k,c in C.items()})
