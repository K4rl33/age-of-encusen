# pianure di montagna: i ripiani piu' larghi dentro la roccia diventano prati d'alta quota, visitabili; il resto della roccia e' chiuso
_ro=np.isin(K,(4,5));_fl=_ro&~RAMPA&(K==4);_fl=bopen(_fl,np.ones((2,2)))
_lb,_n=label(_fl);_cn=np.bincount(_lb.ravel());_cn[0]=0;CONCHE=np.zeros((MW,MH),bool);_tot=0
for _k in np.argsort(-_cn):
    if _cn[_k]<16 or _tot>.11*_ro.sum():break
    _m=_lb==_k
    if _cn[_k]>90:                                                                          # quelle enormi: solo il cuore
        _dd=_edt(_m);_c0=np.unravel_index(_dd.argmax(),_dd.shape);_m&=np.hypot(ii-_c0[0],jj-_c0[1])<5.5
    CONCHE|=_m;_tot+=_m.sum()
K[CONCHE]=3
