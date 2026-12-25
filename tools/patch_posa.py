#!/usr/bin/env python3
"""Piazzare e spostare gli edifici con un tocco breve sulla sagoma, senza «Costruisci qui».
Uso: python tools/patch_posa.py <cartella canale>   (dopo patch_piazza.py, patch_ponti.py e patch_tocchi.py)
Il codice sta in tools/posa.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'posa.js'),encoding='utf-8').read().strip()
if '/* POSA inizio' in s:
    s=re.sub(r'/\* POSA inizio.*?/\* POSA fine \*/',lambda m:JS,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte invece di %d: %s'%(c,n,a[:90]))
    s=s.replace(a,b)
def rx(a,b):
    global s
    s,c=re.subn(a,lambda m:b,s,flags=re.S)
    if c!=1:sys.exit('gancio (regex) trovato %d volte: %s'%(c,a[:90]))

# --- pannello: resta solo «Annulla»
rx(r"if\(!GP\)ghStart\(\);\n const ok=ghOk\(\),c=moving\?movCost.*?return\[\{a:'ghok'.*?\},\{a:'cancel'","if(!GP)ghStart();\n return[{a:'cancel'")
rx(r"function ghConfirm\(\)\{[^\n]*\n","function ghConfirm(){if(!GP)return;const w=ghWhy();if(w){toast(ghHome()?'Trascina l\\'edificio nel nuovo posto':(moving?'Qui non si può spostare: ':'Qui non si può costruire: ')+w);S('error');return}if(moving)tryMove(GP.x,GP.y);else if(placing)tryPlace(GP.x,GP.y)}\n"+JS+"\n")
r(" else if(a==='ghok')ghConfirm();\n","")
rx(r"\.ab\[data-a=\"ghok\"\]\{min-width:112px;max-width:140px[^}]*\}\.ab\[data-a=\"ghok\"\]:not\(\.no\)\{[^}]*\}","")
rx(r"\.ab\[data-a=\"ghok\"\]\{min-width:112px;max-width:170px;font-size:14px\}\n","")

# --- scritta sopra la sagoma, sopra a tutta la mappa
r("RZ.hud();tcDraw();","RZ.hud();ghLabel();tcDraw();")

# --- tocco
r("else if(touch)GP={x:fx,y:fy};","else if(touch)ghTap(sx,sy,fx,fy);",2)
# durata del tocco presa dagli eventi, non dall'orologio della pagina: su un telefono lento resta giusta
r("moved:false,t0:performance.now(),","moved:false,t0:performance.now(),ts:e.timeStamp,")
r(" if(!d.moved)handleTap("," POSA_T=e.timeStamp-d.ts;if(!d.moved)handleTap(")

# --- testi
r("poi premi «Sposta qui»","poi toccalo per spostarlo lì")
r("Trascina l\\'edificio dove vuoi, poi premi «Costruisci qui»","Trascina l\\'edificio dove vuoi, poi toccalo per costruirlo")
r("si aggancia da solo alle due rive'","si aggancia da solo alle due rive, poi toccalo per costruirlo'")
r("(verde = va bene, rosso = occupato) e premi «Costruisci qui».","(verde = va bene, rosso = non si può) e toccalo per costruirlo. Se tocchi un altro punto, l'edificio si sposta lì. «Annulla» lascia perdere.")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('fatto')
