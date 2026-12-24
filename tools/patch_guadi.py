#!/usr/bin/env python3
"""Pochi guadi, diversi a ogni partita (dal seme), e computer che costruisce ponti.
Uso: python tools/patch_guadi.py <cartella canale> (dopo patch_vg.py e patch_ponti.py; se si rilancia patch_vg.py, rilanciare anche questo)
Il codice sta in tools/guadi.js: se il blocco c'è già viene solo aggiornato."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'guadi.js'),encoding='utf-8').read().strip()
def r(a,b):
    global s
    if b in s:return
    c=s.count(a)
    if c!=1:sys.exit('gancio trovato %d volte: %s'%(c,a[:110]))
    s=s.replace(a,b)
if '/* GUADI inizio' in s:s=re.sub(r'/\* GUADI inizio.*?/\* GUADI fine \*/',lambda m:JS,s,flags=re.S)
else:r("/* PONTI inizio",JS+"\n\n/* PONTI inizio")
r("c.cy=VCIV[n][1]});vFords();","c.cy=VCIV[n][1]});if(!GV)vFords();")
# i guadi nuovi si scelgono dopo gli alberi, così non finiscono contro un bosco chiuso
r("resAt[k]=null}if(T[k]!==GR)T[k]=GR}\n}","resAt[k]=null}if(T[k]!==GR)T[k]=GR}\n if(GV&&MAPK==='vc')gFords();\n}")
r("maxIt=MAPK==='vg'?16000:7000","maxIt=MAPK==='vg'?25000:7000")
r("SEED=cfg.seed;MAPK=cfg.mapk;","SEED=cfg.seed;GV=cfg.gv|0;MAPK=cfg.mapk;")
r("cfg:{seed:SEED,mapk:MAPK,","cfg:{seed:SEED,gv:GV,mapk:MAPK,")
r("setupMatch({seed,mapk,dk,","setupMatch({seed,gv:1,mapk,dk,")
r("cfg={seed:(Math.random()*9999)|0,mapk:'vc',dk,ag:","cfg={seed:(Math.random()*9999)|0,gv:1,mapk:'vc',dk,ag:")
r("aiMarket(p,mb,vill.length,cx,cy);","aiMarket(p,mb,vill.length,cx,cy);aiBridge(p,mb,vill,cx,cy);")
r("nei guadi si va piano e si subiscono più danni;","i guadi sono pochi e cambiano a ogni partita, ci si va piano e si subiscono più danni; con i ponti ti apri una strada tua;")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('guadi inseriti')
