#!/usr/bin/env python3
"""Voci dei villici: dalla registrazione di Carlo alle due voci del gioco (uomo e donna).
  1) python tools/prep_voci.py taglia <audio> <cartella lavoro>
     divide l'audio sulle pause e scrive tagli/01.wav, 02.wav... con durata e volume di ognuno
  2) python tools/prep_voci.py voci <cartella lavoro> <elenco.txt> <cartella canale>
     elenco.txt: una riga per frase, «numero del taglio | quando | testo» (es. «15 | t | Pòta, che fóm?»;
     quando: t villico toccato, o villico comandato, s soldato toccato, m soldato comandato, a attacco, p prete, anche più lettere,
     - = non usata); scrive
     <canale>/assets/voci/u1.mp3, d1.mp3... e voci.json (testi e momenti, nello stesso ordine)
  3) python tools/prep_voci.py campione <cartella lavoro> <elenco.txt> <cartella uscita>
     un file per ogni voce di VOCI con tutte le frasi di seguito, per farle sentire a Carlo
Servono ffmpeg e: pip install praat-parselmouth pyworld numpy soundfile
Regola di Carlo (27/12/2026): le frasi le registra lui; la voce da uomo è la sua un po' diversa, quella da donna è ricavata dalla sua."""
import json,os,re,subprocess,sys
import numpy as np,soundfile as sf
SR=44100
# tono: altezza media in Hz (le frasi dette più in alto o più in basso restano tali, ma meno), oppure rapporto con quella di chi parla; gola: >1 = corpo più piccolo (formanti più alte); vivo: ampiezza dell'intonazione
VOCI={'u':dict(nome='uomo A, più grave',modo='praat',rapporto=.88,gola=.93,vivo=1.05),
      'ub':dict(nome='uomo B, più giovane',modo='praat',rapporto=1.13,gola=1.07,vivo=1.05),
      'd':dict(nome='donna A, più matura',modo='praat',tono=188,gola=1.15,vivo=1.05),
      'db':dict(nome='donna B, più giovane',modo='world',tono=222,gola=1.2,vivo=1.05)}
GIOCO={'u':'u','d':'d'}  # voce del gioco: quale di VOCI
# 27/12/2026: provato anche un modello di conversione (Chatterbox VC, sul PC di Carlo). Astra, che le ha ascoltate senza sapere quale fosse quale, ha
# preferito queste due: il modello storpiava le parole (Ciàpel -> Ciàpen, che fóm -> chi sóm) e appiattiva l'intonazione.

def ff(*a,dati=None):
    r=subprocess.run(['ffmpeg','-v','error','-y',*a],input=dati,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if r.returncode:sys.exit('ffmpeg: '+r.stderr.decode(errors='replace')[:400])
    return r.stdout
def leggi(f):
    """mono; il fruscio si toglie solo se c'è (i telefoni di solito l'hanno già tolto)"""
    l=lambda a:np.frombuffer(ff('-i',f,'-af',a,'-ac','1','-ar',str(SR),'-f','f32le','-'),'<f4').astype(float)
    x=l('highpass=f=70');return x if np.percentile(livelli(x),15)<-65 else l('highpass=f=70,afftdn=nr=10:nt=w')
def livelli(x,p=.01):
    n=int(SR*p);m=len(x)//n;return 20*np.log10(np.sqrt((x[:m*n].reshape(m,n)**2).mean(1))+1e-7)

def tagli(x,pausa=.35,minimo=.12):
    """inizio e fine di ogni frase: più forte del fondo, separate da almeno `pausa` secondi"""
    L=livelli(x);L=np.convolve(L,np.ones(3)/3,'same');fondo=np.percentile(L,15);forte=np.percentile(L,97)
    su=L>max(fondo+(forte-fondo)*.3,forte-38);i=np.flatnonzero(su)
    if not len(i):return []
    g=[[i[0],i[0]]]
    for k in i[1:]:
        if k-g[-1][1]>pausa*100:g.append([k,k])
        else:g[-1][1]=k
    return [(max(0,int((a/100-.05)*SR)),min(len(x),int((b/100+.13)*SR))) for a,b in g if (b-a)/100>=minimo and su[a:b+1].sum()>=minimo*60]

def sfuma(x,a=.008,b=.05):
    x=x.copy();n,m=int(a*SR),int(b*SR);x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m)**2;return x
def pari(x,db=-17):
    """stesso volume per tutte le frasi (misurato solo dove si parla), senza mai saturare"""
    L=livelli(x);v=L[L>L.max()-22];g=10**((db-10*np.log10((10**(v/10)).mean()))/20);x=x*g
    return np.tanh(x/.95)*.95*.93

def altezza(x):
    import parselmouth as pm
    v=pm.Sound(x,SR).to_pitch_ac(pitch_floor=60,pitch_ceiling=420).selected_array['frequency'];v=v[v>0]
    return float(np.median(v)) if len(v)>3 else 0.
def cambia(x,v,f0):
    """x = frase, v = voce di VOCI, f0 = altezza media di chi parla in tutta la registrazione"""
    mia=altezza(x) or f0;k=v['tono']/f0*(mia/f0)**-.55 if 'tono' in v else v['rapporto']
    if v['modo']=='praat':
        import parselmouth as pm
        from parselmouth.praat import call
        s=pm.Sound(np.pad(x,int(.06*SR)),SR);y=call(s,'Change gender',max(55,min(75,f0*.6)),max(300,f0*2.8),v['gola'],mia*k,v['vivo'],1).values[0]
        return y[int(.06*SR):int(.06*SR)+len(x)]
    import pyworld as w
    x=np.ascontiguousarray(x);f,t=w.harvest(x,SR,f0_floor=60,f0_ceil=450);sp=w.cheaptrick(x,f,t,SR);ap=w.d4c(x,f,t,SR)
    n=sp.shape[1];q=np.arange(n)/v['gola'];ls=np.log(sp)
    sp=np.exp(np.stack([np.interp(q,np.arange(n),r) for r in ls]));ap=np.stack([np.interp(q,np.arange(n),r) for r in ap])
    g=f.copy();on=f>0;g[on]=mia*k*(f[on]/mia)**v['vivo'];return w.synthesize(g,sp,ap,SR)[:len(x)]

def elenco(f):
    o=[]
    for r in open(f,encoding='utf-8'):
        m=re.match(r'\s*(\d+)\s*\|\s*([tosmap]+|-)\s*\|\s*(.+?)\s*$',r)
        if m:o.append((int(m[1]),m[3],m[2]))
    if not o:sys.exit('elenco vuoto: righe «numero | quando | testo»')
    return o
def frasi(d,l):
    o=[sf.read(os.path.join(d,'tagli','%02d.wav'%n))[0] for n,*_ in l];h=[a for a in map(altezza,o) if a]
    return o,float(np.median(h))
def voce(x,v,f0):return pari(sfuma(cambia(x,v,f0)))
def mp3(x,f,q='5'):ff('-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar','32000','-c:a','libmp3lame','-q:a',q,'-map_metadata','-1',f,dati=x.astype('<f4').tobytes())

if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)==3 and a[0]=='taglia':
        x=leggi(a[1]);d=os.path.join(a[2],'tagli');os.makedirs(d,exist_ok=True)
        for f in os.listdir(d):
            if re.fullmatch(r'\d\d\.wav',f):os.remove(os.path.join(d,f))
        for n,(i,j) in enumerate(tagli(x),1):
            y=x[i:j];sf.write(os.path.join(d,'%02d.wav'%n),y,SR);print('%02d  da %6.2f s  dura %.2f s  volume %.0f dB  picco %.2f  tono %.0f Hz'%(n,i/SR,(j-i)/SR,livelli(y).max(),abs(y).max(),altezza(y)))
    elif len(a)==4 and a[0]=='voci':
        l=elenco(a[2]);X,f0=frasi(a[1],l);d=os.path.join(a[3],'assets','voci');os.makedirs(d,exist_ok=True)
        for f in os.listdir(d):
            if re.fullmatch(r'[ud]\d+\.mp3',f):os.remove(os.path.join(d,f))
        for n,x in enumerate(X,1):
            for k,q in GIOCO.items():mp3(voce(x,VOCI[q],f0),os.path.join(d,'%s%d.mp3'%(k,n)))
        json.dump({'frasi':[t for _,t,_ in l],'quando':[q for *_,q in l]},open(os.path.join(d,'voci.json'),'w',encoding='utf-8'),ensure_ascii=False)
        print(len(l),'frasi, tono di chi parla %.0f Hz,'%f0,sum(os.path.getsize(os.path.join(d,f)) for f in os.listdir(d))//1024,'KB in',d)
    elif len(a)==4 and a[0]=='campione':
        X,f0=frasi(a[1],elenco(a[2]));z=np.zeros(int(.6*SR));os.makedirs(a[3],exist_ok=True)
        for v in VOCI.values():
            f=os.path.join(a[3],re.sub(r'[ ,]+','-',v['nome']).replace('ù','u')+'.mp3');mp3(np.concatenate([q for x in X for q in(voce(x,v,f0),z)]),f,'3');print(f)
    else:sys.exit(__doc__)
