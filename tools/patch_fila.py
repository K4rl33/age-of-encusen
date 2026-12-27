#!/usr/bin/env python3
"""Più edifici piazzati con gli stessi villici: si costruiscono in fila, nell'ordine in cui sono stati piazzati.
Uso: python tools/patch_fila.py <cartella canale>   (dopo patch_tocchi.py, patch_ponti.py e patch_strade.py)
Il codice sta in tools/fila.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci.
Aggiorna allo stesso modo tools/tocchi.js e tools/ponti.js, così rilanciando i loro script i ganci restano."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'fila.js'),encoding='utf-8').read().strip()
if '/* FILA inizio' in s:
    s=re.sub(r'/\* FILA inizio.*?/\* FILA fine \*/',lambda m:JS,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
AN={}
def r(a,b,anche=None):
    global s
    c=s.count(a)
    if c!=1:sys.exit('gancio trovato %d volte: %s'%(c,a[:110]))
    s=s.replace(a,b)
    if anche:
        f=os.path.join(H,anche);t=AN.get(f) or io.open(f,encoding='utf-8',newline='').read()
        if t.count(a)==1:t=t.replace(a,b)
        elif b not in t:sys.exit('gancio non trovato in '+anche+': '+a[:90])
        AN[f]=t
r("/* TOCCHI inizio",JS+"\n/* TOCCHI inizio")
# ordini
r("for(const u of us){u.ab=0;u.gv=0;","for(const u of us){u.ab=0;if(cmd.c!=='place'&&cmd.c!=='wall')u.fl=null;u.gv=0;")
r("const nb=addB(t,o,cmd.x,cmd.y,false);for(const u of us)if(u.type==='villager')setBuild(u,nb);return}","const nb=addB(t,o,cmd.x,cmd.y,false);filPosa(us,nb,o);return}")
r("if(!n)return 'Qui non si possono fare mura';for(const u of us)if(u.type==='villager')setBuild(u,first);return}","if(!n)return 'Qui non si possono fare mura';filPosa(us,first,o);return}")
r("if(e.built<1)setBuild(u,e);else if(needRep(e)","if(e.built<1)filVai(u,e);else if(needRep(e)")
r("const b=brMake(q,p,o,c);for(const u of us)if(u.type==='villager')setBuild(u,b)}","const b=brMake(q,p,o,c);filPosa(us,b,o)}",'ponti.js')
# costruzione
r("case 'build':{const b=u.tgt;if(!b||b.dead){u.st='idle';break}","case 'build':{const b=u.tgt;if(!b||b.dead){filPerso(u);break}")
r("function abFree(o,crew){const S=new Set(crew.map(u=>u.tgt));","function abFree(o,crew){const S=new Set(crew.map(u=>u.tgt).concat(filDi(o)));",'tocchi.js')
r("/* cantieri senza nessuno. Le mura","/* cantieri senza nessuno e non in fila per qualcuno (filDi). Le mura",'tocchi.js')
r("abGo(u,b);u.ab=1}","u.fl=null;abGo(u,b);u.ab=1}",'tocchi.js')
r(" let n=abNear(abFree(u.ow,abCrew(u.ow,u)),x=>dEnt(u,x));"," const f=filDopo(u);if(f){setBuild(u,f);return}\n let n=abNear(abFree(u.ow,abCrew(u.ow,u)),x=>dEnt(u,x));",'tocchi.js')
r(" if(u.ab&&u.rj){if(n){abGo(u,n);return}u.ab=0;if(backToWork(u))return}"," /* chi era stato mandato dal giocatore coltiva il campo appena fatto, raccoglie vicino al deposito, prega: come sempre. Altrimenti il lavoro di prima */\n if(u.rj&&(u.ab||u.fl&&!/^(farm|depot|church)$/.test(b.type))){if(n){u.fl=null;abGo(u,n);u.ab=1;return}u.ab=0;u.fl=null;if(backToWork(u))return}\n u.fl=null;",'tocchi.js')
r("if(u.tgt)u.tgt.abT=now+30;if(!u.ab)return false;","if(u.tgt)u.tgt.abT=now+30;if(u.fl){filPerso(u);return true}if(!u.ab)return false;",'tocchi.js')
io.open(p,'w',encoding='utf-8',newline='').write(s)
for f,t in AN.items():io.open(f,'w',encoding='utf-8',newline='').write(t)
print('fatto')
