"""Dopo export.py: prepara i file della mappa grande per il gioco (alpha/assets/vg/).
uso: python lite/gioco.py <cartella assets/vg>"""
import sys,shutil
DST=sys.argv[1]+'/'
exec(open('lite/export.py').read())
n=len(L)
os.makedirs(DST,exist_ok=True)
for nn in ('a','b','c','m-prato','m-sottobosco','m-alpeggio','m-roccia','m-greto','acqua'):shutil.copy(O+nn+'.webp',DST+nn+'.webp')
# atlante senza le figure di prova (edifici e villici li disegna il gioco)
keep=[q for q in sp_ if not q[0].startswith(('centro-','casa-','deposito-','sud-est','nord-ovest'))]
x=y=rh=0;at=Image.new('RGBA',(AW,4096));mt={}
n=len(raw)//9
for k,i,w0,h0,ax,ay in sorted(keep,key=lambda q:-q[1].height):
    if x+i.width+2>AW:x=0;y+=rh+2;rh=0
    at.paste(i,(x,y));mt[k]=[x,y,i.width,i.height,round(w0,2),round(h0,2),round(ax,2),round(ay,2)];x+=i.width+2;rh=max(rh,i.height)
AH=y+rh;at.crop((0,0,AW,AH)).save(DST+'atlas.webp',quality=82,alpha_quality=85,method=6)
kk=list(mt);rem=bytes(kk.index(k) if k in mt else 0 for k in ks)
raw2=raw[:6*n]+bytes(rem[b] for b in raw[6*n:7*n])+raw[7*n:]
# sulla neve niente cespugli, alberi o massi con l'erba al piede: restano solo creste, cime e ghiaioni
import re as _re
_xs=P16[:,0]/4;_t=t16/200;_dx=(_xs-6144)/48;_ou=np.clip((_t+_dx),0,2*MW-1).astype(int);_ov=np.clip((_t-_dx),0,2*MH-1).astype(int)
ok_=np.array([not(snow[_ou[i],_ov[i]]>.4 and not ks[raw[6*n+i]].startswith(('cresta','cima','ghi'))) for i in range(n)])
_a=np.frombuffer(raw2[:6*n],'<u2').reshape(3,n)[:,ok_].tobytes();_b=np.frombuffer(raw2[6*n:],'u1').reshape(3,n)[:,ok_].tobytes();raw2=_a+_b;print('tolti dalla neve',int((~ok_).sum()));n=int(ok_.sum())
# caselle: 0 prato 1 bosco 2 acqua 3 roccia 4 neve 5 guado/torrente 7 riva 8 pianura di montagna 9 alpeggio
g4u,g4v=np.meshgrid((np.arange(MW*4)+.5)/4,(np.arange(MH*4)+.5)/4,indexing='ij');f_=fw(g4u,g4v).reshape(MW,4,MH,4)
wet=(f_<.05).mean((1,3));riva=((f_<.75).mean((1,3))>.4)|(f_<.1).any((1,3))
cod=np.zeros((MW,MH),'u1');cod[Kd==3]=9;cod[Kd==1]=1;cod[(Kd==4)|(Kd==5)]=9;cod[CONCHE]=8;cod[riva&(cod!=1)]=7;cod[wet>=.35]=5
cod[NO]=3;cod[NO&(K==5)]=4;cod[NO&WB]=2
lv8=np.round(LV*8).astype('u1').T
u,v=g(2);wood=(np.clip(sm(1),0,1)>.47).T
open(DST+'mappa.bin','wb').write(cod.T.tobytes()+lv8.tobytes()+np.packbits(wood).tobytes()+raw2)
piano=lambda c,r:len(np.unique(LV[c[0]-r:c[0]+r+2,c[1]-r:c[1]+r+2]))==1
json.dump({'n':n,'passo':PASSO,'oy':M/SCv,'keys':kk,'meta':[mt[k] for k in kk],'rocce':[int(k.startswith(('masso','aff','ghi','cresta','cima'))) for k in kk],'atlas':[AW,AH],'paesi':{k:list(map(int,c)) for k,c in C.items()}},open(DST+'mappa.json','w'),separators=(',',':'),ensure_ascii=False)
print('LV max',LV.max(),'codici',np.bincount(cod.ravel()),'atlante',AW,AH);print({k:(piano(c,1),piano(c,2),cod[c[0]-2:c[0]+3,c[1]-2:c[1]+3].tolist()) for k,c in C.items()})
