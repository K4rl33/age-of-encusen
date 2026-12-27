#!/usr/bin/env python3
"""Voci dei villici: dalla registrazione di Carlo alle dieci voci del gioco (cinque uomini e cinque donne).
  1) python tools/prep_voci.py taglia <audio> <cartella lavoro>
     divide l'audio sulle pause e scrive tagli/01.wav, 02.wav... con durata e volume di ognuno
  2) python tools/prep_voci.py voci <cartella lavoro> <elenco.txt> <cartella canale>
     elenco.txt: una riga per frase, «numero del taglio | quando | testo» (es. «15 | t | Pòta, che fóm?»;
     quando: t villico toccato, o villico comandato, s soldato toccato, m soldato comandato, a attacco, p prete, anche più lettere,
     - = non usata; un ! dopo le lettere = detta secca, con la vocale finale accorciata); scrive
     <canale>/assets/voci/<persona>-<frase>.mp3 (u1-1.mp3 ... d5-15.mp3) e voci.json (testi e momenti, nello stesso ordine)
  3) python tools/prep_voci.py campione <cartella lavoro> <elenco.txt> <cartella uscita>
     uomini.mp3 e donne.mp3: ogni frase detta dalle cinque persone di seguito, per farle sentire a Carlo
Servono ffmpeg e: pip install praat-parselmouth numpy soundfile
Regola di Carlo (27/12/2026): le frasi le registra lui; le voci da uomo sono la sua un po' diversa, quelle da donna sono ricavate dalla sua."""
import json,os,re,subprocess,sys
import numpy as np,soundfile as sf
SR=44100
# Le persone del gioco: cinque uomini e cinque donne, tutti ricavati dalla voce di Carlo ma con cadenze diverse (Carlo, 27/12/2026: «cambia un po' le intonazioni e variale», «anche di più se puoi»).
# tono: altezza media in Hz, oppure rapporto con quella di chi parla; gola: >1 = corpo più piccolo (formanti più alte); vivo: ampiezza dell'intonazione;
# pende: semitoni guadagnati (o persi) dall'inizio alla fine; coda: semitoni in più sull'ultima sillaba; onda: quanto la melodia si scosta da quella di Carlo,
# diversa a ogni frase; tempo: >1 = più lento; trema: tremolio in semitoni (anziani)
VOCI={'u1':dict(nome='uomo adulto, grave',rapporto=.88,gola=.93,vivo=.95,pende=-1.6,coda=-.5,onda=1.3,tempo=1.04),
      'u2':dict(nome='uomo giovane',rapporto=1.14,gola=1.06,vivo=1.25,pende=1.4,coda=1.2,onda=1.7,tempo=.93),
      'u3':dict(nome='uomo anziano',rapporto=1.02,gola=.98,vivo=1.15,pende=-2.6,coda=.8,onda=1.8,tempo=1.05,trema=.18),
      'u4':dict(nome='omone',rapporto=.8,gola=.9,vivo=1.1,pende=.6,coda=-1.2,onda=1.3,tempo=1.08),
      'u5':dict(nome='ragazzo',rapporto=1.25,gola=1.08,vivo=1.1,pende=-.6,coda=1.8,onda=1.8,tempo=.9),
      'd1':dict(nome='donna adulta',tono=190,gola=1.15,vivo=1.05,pende=-1,coda=1.6,onda=1.5,tempo=1.),
      'd2':dict(nome='donna giovane',tono=216,gola=1.18,vivo=1.2,pende=1.6,coda=.8,onda=1.7,tempo=.92),
      'd3':dict(nome='donna anziana',tono=181,gola=1.17,vivo=1.15,pende=-2.4,coda=1,onda=1.8,tempo=1.03,trema=.2),
      'd4':dict(nome='donna energica',tono=200,gola=1.16,vivo=1.25,pende=1,coda=-1,onda=1.5,tempo=.97),
      'd5':dict(nome='ragazza',tono=236,gola=1.22,vivo=1.,pende=-.8,coda=2,onda=1.7,tempo=.95)}
# 27/12/2026: provato anche un modello di conversione (Chatterbox VC, sul PC di Carlo). Astra, che le ha ascoltate senza sapere quale fosse quale, ha
# preferito queste: il modello storpiava le parole (Ciàpel -> Ciàpen, che fóm -> chi sóm) e appiattiva l'intonazione.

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
def cambia(x,v,f0,seme=0,domanda=False,secca=False):
    """x = frase, v = voce di VOCI, f0 = altezza media di chi parla in tutta la registrazione, seme = frase e persona (la melodia resta la stessa a ogni giro).
    Un passaggio solo: si ricampiona (gola) e poi si rimette a posto la durata e si ridisegna l'intonazione con PSOLA."""
    import parselmouth as pm
    from parselmouth.praat import call
    if secca:v=dict(v,pende=v['pende']-1.2,coda=-1.2,onda=v['onda']*.6)
    mia=altezza(x) or f0;k=v['tono']/f0*(mia/f0)**-.55 if 'tono' in v else v['rapporto'];g=v['gola'];b=.06
    s=pm.Sound(np.pad(x,int(b*SR)),SR*g);M=call(s,'To Manipulation',.01,max(55,min(75,f0*.6))*g,max(300,f0*2.8)*g);P=call(M,'Extract pitch tier')
    n=call(P,'Get number of points');T=np.array([call(P,'Get time from index',i) for i in range(1,n+1)]);F=np.array([call(P,'Get value at index',i) for i in range(1,n+1)])/g
    if n>3:
        t0,t1=T[0],T[-1];q=(T-t0)/max(.05,t1-t0);R=np.random.default_rng(seme);st=12*np.log2(F/mia)*v['vivo']
        st+=v['pende']*(q-.5)*(.4 if domanda and v['pende']<0 else 1)
        st+=(abs(v['coda'])+.8 if domanda else v['coda'])*np.clip((q-.72)/.28,0,1)**1.5
        st+=v['onda']*(R.uniform(-1,1)*np.sin(np.pi*q)+R.uniform(-.8,.8)*np.sin(2*np.pi*q))
        if 'trema' in v:st+=v['trema']*np.sin(2*np.pi*R.uniform(5,6)*(T*g)*v['tempo'])
        N=mia*k*2**(np.clip(st,-13,13)/12);call(P,'Remove points between',0,s.duration)
        for t,f in zip(T,N):call(P,'Add point',float(t),float(f))
        call([P,M],'Replace pitch tier')
    D=call(M,'Extract duration tier');[call(D,'Add point',s.duration*q,g*v['tempo']*m) for q,m in(((.5,.9),(.6,.66)) if secca else ((.5,1),))];call([D,M],'Replace duration tier')
    y=call(M,'Get resynthesis (overlap-add)');y=y.resample(SR).values[0];c=int(b*v['tempo']*SR);return y[int(c*(.9 if secca else 1)):len(y)-int(c*(.66 if secca else 1))]

def elenco(f):
    o=[]
    for r in open(f,encoding='utf-8'):
        m=re.match(r'\s*(\d+)\s*\|\s*([tosmap]+!?|-)\s*\|\s*(.+?)\s*$',r)
        if m:o.append((int(m[1]),m[3],m[2]))
    if not o:sys.exit('elenco vuoto: righe «numero | quando | testo»')
    return o
def stringi(x,resta=.07,soglia=-54):
    """Accorcia le pause dentro la frase (quella di «Pòta, fómel» la faceva sembrare spezzata)."""
    h=int(.01*SR);m=[20*np.log10(np.sqrt(np.mean(x[i:i+h]**2))+1e-9)<soglia for i in range(0,len(x)-h+1,h)];i=0;o=[];da=0;f=int(.004*SR);r=np.linspace(0,1,f)
    while i<len(m):
        j=i
        while j<len(m) and m[j]:j+=1
        if i>0 and j<len(m) and (j-i)*.01>resta+.05:
            a=(i+int(resta*50))*h;b=(j-int(resta*50))*h;y=x[da:a].copy();y[-f:]=y[-f:]*(1-r)+x[b-f:b]*r;o.append(y);da=b
        i=max(j,i+1)
    return np.concatenate(o+[x[da:]])
def frasi(d,l):
    o=[stringi(sf.read(os.path.join(d,'tagli','%02d.wav'%n))[0]) for n,*_ in l];h=[a for a in map(altezza,o) if a]
    return o,float(np.median(h))
def voce(x,k,f0,n,testo='',quando=''):return pari(sfuma(cambia(x,VOCI[k],f0,n*100+sorted(VOCI).index(k),testo.endswith('?'),'!' in quando)))
def mp3(x,f,q='6',hz='24000'):ff('-f','f32le','-ar',str(SR),'-ac','1','-i','-','-ar',hz,'-c:a','libmp3lame','-q:a',q,'-map_metadata','-1',f,dati=x.astype('<f4').tobytes())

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
            if f.endswith('.mp3'):os.remove(os.path.join(d,f))
        for n,x in enumerate(X,1):
            for k in VOCI:mp3(voce(x,k,f0,n,*l[n-1][1:]),os.path.join(d,'%s-%d.mp3'%(k,n)))
        json.dump({'frasi':[t for _,t,_ in l],'quando':[q.strip('!-') for *_,q in l]},open(os.path.join(d,'voci.json'),'w',encoding='utf-8'),ensure_ascii=False)
        print(len(l),'frasi, tono di chi parla %.0f Hz,'%f0,sum(os.path.getsize(os.path.join(d,f)) for f in os.listdir(d))//1024,'KB in',d)
    elif len(a)==4 and a[0]=='campione':
        l=elenco(a[2]);X,f0=frasi(a[1],l);z=np.zeros(int(.45*SR));os.makedirs(a[3],exist_ok=True)
        for f,c in(('uomini','u'),('donne','d')):
            mp3(np.concatenate([q for n,x in enumerate(X,1) for k in VOCI if k[0]==c for q in((voce(x,k,f0,n,*l[n-1][1:]),z) if k[1]!='5' else (voce(x,k,f0,n,*l[n-1][1:]),z,z))]),os.path.join(a[3],f+'.mp3'),'3','44100')
    else:sys.exit(__doc__)
