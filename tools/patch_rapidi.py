#!/usr/bin/env python3
"""Tasti rapidi per villici e truppe e barra comandi compatta.
Uso: python tools/patch_rapidi.py <cartella canale>   (dopo patch_piazza.py)
Il codice sta in tools/rapidi.js e tools/rapidi.css: se i blocchi ci sono già vengono solo aggiornati, altrimenti si collegano anche i ganci."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
rd=lambda f:io.open(f,encoding='utf-8',newline='').read()
s=rd(p);JS=rd(os.path.join(H,'rapidi.js')).strip();CSS='<style id="rapidiCss">'+rd(os.path.join(H,'rapidi.css')).strip()+'</style>'
def out(m):
    io.open(p,'w',encoding='utf-8',newline='').write(s);print(m)
if '/* RAPIDI inizio' in s:
    s=re.sub(r'/\* RAPIDI inizio.*?/\* RAPIDI fine \*/',lambda m:JS,s,flags=re.S)
    s=re.sub(r'<style id="rapidiCss">.*?</style>',lambda m:CSS,s,flags=re.S)
    out('blocchi aggiornati');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte invece di %d: %s'%(c,n,a[:90]))
    s=s.replace(a,b)
def rx(a,b):
    global s
    s,c=re.subn(a,b,s,flags=re.S)
    if c!=1:sys.exit('gancio (regex) trovato %d volte: %s'%(c,a[:90]))
r("/* PIAZZA fine */","/* PIAZZA fine */\n"+JS)

# --- comandi: ogni ordine nuovo interrompe l'attacco continuo
r("if(cmd.c!=='explore'&&cmd.c!=='ability')for(const u of us)u.exp=0;","if(cmd.c!=='ability')for(const u of us){u.hunt=0;if(cmd.c!=='explore')u.exp=0}")
r(" case 'rally':if(ob)"," case 'seek':case 'hunt':case 'defend':return rpCmd(cmd,us,o);\n case 'rally':if(ob)")
r(" if(u.exp)expTick(u,dt);"," if(u.exp)expTick(u,dt);if(u.hunt)rpHunt(u,dt);")
r("tAi=0;if(NET.role!=='guest')for(const p of players)if(p.ai&&p.alive)aiTick(p);","tAi=0;if(NET.role==='host')rpKnow();if(NET.role!=='guest')for(const p of players)if(p.ai&&p.alive)aiTick(p);")

# --- la partita precedente poteva avere più giocatori: senza azzerare PO una missione avviata dopo dava errore sulle porte
r("function setupMatch(cfg){","function setupMatch(cfg){PO=-1;")

# --- pannello: via il doppione «deseleziona» (c'è già la ✕ nella scheda), costi con le icone, due righe
r(" if(s.length&&!placing&&!moving)btns.unshift({a:'desel',l:'✕',c:'deseleziona'});","")
r(" const btns=[];\n if(placing||moving)"," let btns=[];\n if(placing||moving)")
r(" sig+='|'+btns.map("," if(!placing&&!moving)btns=rpBtns(btns,s);{const P=$('#panel').classList;P.toggle('off',!s.length&&!placing&&!moving);P.toggle('bl',!!e&&e.kind!=='u')}\n sig+='|'+btns.map(")
a=s.index("function renderPanel(force)");b=s.index("function updQueueBar()")
q=s[a:b].replace("+(t==='wall'?' a tratto':'')","").replace("costStr(","cIc(")
s=s[:a]+q+s[b:]
r("c:c?'+'+c.replace(/ · /g,' +'):'non rende nulla'","c:c?'+'+cIc(demBack(b)):'non rende nulla'")
r("af?costStr(c)||'gratis'","af?cIc(c)||'gratis'")
rx(r"\$\('#acts'\)\.innerHTML=btns\.map\(b=>\{.*?\}\)\.join\(''\)\}\n",lambda m:"$('#acts').innerHTML=barHTML(btns);rpFit()}\n")
r(" else if(a==='desel'){sel=[]}\n"," else if(a==='hunt'||a==='defend'||a==='gath'||a.startsWith('g:'))rpTap(a);\n")
rx(r"info='<b>'\+s\.length\+' unità</b>.*?'</small>'\}",lambda m:"info=rpInfo(s,c)}")
r("e.maxhp+' · attacco '+atkOf(e)","e.maxhp+'<br>attacco '+atkOf(e)")
# la barra non è più una sola striscia: col mouse scorre la riga sotto il puntatore, se serve
r("{const A=$('#acts');let d=null;","{const P=$('#acts');let A=P,d=null;P.addEventListener('pointerdown',e=>{if(!d)A=e.target.closest('.rw')||P},true);P.addEventListener('wheel',e=>{A=e.target.closest('.rw')||P},{passive:true,capture:true});")
i=s.index("{const P=$('#acts');let A=P");j=s.index("$('#acts').addEventListener('click',ev=>",i)
q=s[i:j].replace("\n A.addEventListener(","\n P.addEventListener(").replace(";A.addEventListener(",";P.addEventListener(")
s=s[:i]+q+s[j:]
r("mini.style.top=(Math.round($('#top').getBoundingClientRect().bottom)+6)+'px';if(TT)","rpFit();if(TT)")
r("mini.style.top=(Math.round($('#top').getBoundingClientRect().bottom)+6)+'px'}}const idle","rpFit()}}const idle")
s=s.replace("</body>",CSS+"\n</body>",1) if s.count("</body>")==1 else sys.exit("manca </body>")

# --- guida e consigli
r("Tocca un <b>villico</b> e poi un <b>albero</b> o un <b>cespuglio</b>: inizierà a raccogliere da solo.","Tocca un <b>villico</b> e poi <b>Legno</b> o <b>Cibo</b> nella barra: va da solo al più vicino. Oppure tocca tu l\\'albero o il cespuglio.")
r("tocca <b>Esercito</b> e poi un edificio nemico per attaccare.","tocca <b>Esercito</b> e poi <b>Attacca</b>, oppure un edificio nemico.")
r("Tocca <b>Esercito</b> per selezionare i soldati, poi tocca il nemico.","Tocca <b>Esercito</b> e poi <b>Difendi</b>.")
r("Tocca un villico e poi un albero o un cespuglio per iniziare","Tocca un villico e poi Legno o Cibo per iniziare")
r("<p class=\"help\"><b>Costruire:</b>","<p class=\"help\"><b>Tasti rapidi.</b> Villici: Cibo, Legno, Oro e Pietra li mandano alla risorsa conosciuta più vicina. Truppe: «Attacca» va dal nemico più vicino e continua da sola, «Difendi» torna a proteggere il paese, «Raduna» chiama lì tutti i soldati.</p>\n <p class=\"help\"><b>Costruire:</b>")
out('fatto')
