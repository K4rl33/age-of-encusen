#!/usr/bin/env python3
"""Schieramenti delle truppe e punto di raduno di Centro e caserme.
Uso: python tools/patch_schieramenti.py <cartella canale>   (dopo patch_rapidi.py e patch_basso.py)
Il codice sta in tools/schieramenti.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
rd=lambda f:io.open(f,encoding='utf-8',newline='').read()
s=rd(p);JS=rd(os.path.join(H,'schieramenti.js')).strip()
def out(m):
    io.open(p,'w',encoding='utf-8',newline='').write(s);print(m)
if '/* SCHIERAMENTI inizio' in s:
    s=re.sub(r'/\* SCHIERAMENTI inizio.*?/\* SCHIERAMENTI fine \*/',lambda m:JS,s,flags=re.S);out('blocco aggiornato');sys.exit()
def r(a,b):
    global s
    if s.count(a)!=1:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:90]))
    s=s.replace(a,b)
r('/* RAPIDI fine */','/* RAPIDI fine */\n'+JS)
# --- movimento e comandi
r("case 'move':{const f=formation(cmd.x,cmd.y,us.length);us.forEach((u,n)=>moveU(u,f[n][0],f[n][1]));return}","case 'move':if(us.length)scMove(us,cmd.x,cmd.y);return;\n case 'form':scForm(us,cmd.f);return;\n case 'at':scAt(us,cmd.a);return;\n case 'guard':if(b&&b.kind==='b'&&!b.dead&&!foe(b.ow,o))scGuard(us,b);return;")
r("case 'seek':case 'hunt':case 'defend':return","case 'seek':return")
r("for(const u of us){setAttack(u,e);u.kill=e.type==='hero'&&e.kind==='u'&&e.hp<=e.maxhp*.1}return}","scAttack(us,e);return}")
r("case 'rally':if(ob)ob.rally=[cmd.x,cmd.y];return;","case 'rally':if(ob)ob.rally=cmd.x==null?null:[cmd.x,cmd.y];return;")
r("if(cmd.c!=='ability')for(const u of us){u.hunt=0;u.ab=0;","if(cmd.c!=='ability'&&cmd.c!=='at')for(const u of us){u.ab=0;u.gv=0;u.fa=0;u.nx=0;u.fo=0;u.post=null;if(cmd.c!=='form')u.gd=0;")
r("if(u.hunt)rpHunt(u,dt);","if(u.at==='d'||u.gd||u.nx)scTick(u,dt);")
r("const e=findEnemy(u.x,u.y,u.ow,sightOf(u),true);if(e)setAttack(u,e)}}break;","const e=!u.nx&&scEye(u);if(e)setAttack(u,e)}}break;")
r("if(e.prot>now)a*=.4;","if(e.prot>now)a*=.4;a*=scHit(src,e);")
r("*dt*(u.slow>now?.5:1)*(u.haste>now?1.5:1)","*dt*(u.gv&&u.st==='move'?u.gv:1)*(u.slow>now?.5:1)*(u.haste>now?1.5:1)")
r("case 'move':if(!u.path.length)u.st='idle';break;","case 'move':if(!u.path.length){u.st='idle';if(u.fa&&u.fd){u.fa=0;setDir(u,u.fd[0],u.fd[1])}}break;")
r("else moveU(u,b.rally[0],b.rally[1])}}","else{const q=rlSpot(u,b.rally);moveU(u,q[0],q[1])}}}")
# la bandierina ora si vede: spostando l'edificio resta dov'è
r("if(b.rally)b.rally=[b.rally[0]+dx,b.rally[1]+dy];","")
# --- lo schieramento viaggia con lo stato (ospiti in rete e partite salvate)
r("if(ex)a.push(ex);return a}","if(u.fm||u.at||u.gd){ex=ex||{};ex.fm=u.fm||0;ex.at=u.at||0;ex.gd=u.gd||0}if(ex)a.push(ex);return a}")
r("u.dl=null;u.hold=0;const ex=a[13];","u.dl=null;u.hold=0;u.fm=u.at=u.gd=0;const ex=a[13];")
# --- pannello e tocchi
r("btns=rpBtns(btns,s);","btns=rlBtns(rpBtns(btns,s),s);")
r(" else if(e.kind==='r')info=","\n else if(RLY||rlB().length>1)info=rlInfo(rlB());\n else if(e.kind==='r')info=")
r(" else if(e.kind==='u'){if(s.length>1)"," else if(PRO)info='<b>Tocca l\\'edificio da proteggere</b>';\n else if(e.kind==='u'){if(s.length>1)")
r("if(a==='cancel'){placing=null;","if(a==='cancel'){RLY=PRO=0;placing=null;")
r(" else if(a==='mktr'){mkOpen()}"," else if(/^(rl|fm:|at:|pro$)/.test(a))rlTap(a);\n else if(a==='mktr'){mkOpen()}")
r("issue({c:'train',b:e.id,t:a.slice(2)})","issue({c:'train',b:rlPick(e).id,t:a.slice(2)})")
r(" const myU=sel.some(s=>s.kind==='u'&&s.ow===ME),e=tcPick("," if(PRO){if(right)PRO=0;else scPro(tcPick(sx,sy,touch,false));renderPanel(true);return}\n if(RLY){if(right)RLY=0;else rlSet(fx,fy);renderPanel(true);return}\n const myU=sel.some(s=>s.kind==='u'&&s.ow===ME),e=tcPick(")
s,c=re.subn(r"if\(!us\.length\)\{const b=sel\.find\(s=>s\.kind==='b'&&s\.ow===ME\);if\(b\)\{issue\(\{c:'rally'.*?\}return\}","if(!us.length){rlSet(fx,fy);return}",s)
if c!=1:sys.exit('gancio raduno col mouse')
r("if(e.key==='Escape'){placing=null;","if(e.key==='Escape'){RLY=PRO=0;placing=null;")
r("\n ghDraw();","\n rlDraw();ghDraw();")
# --- guida e consigli
r("«Attacca» va dal nemico più vicino e continua da sola, «Difendi» torna a proteggere il paese, «Raduna» chiama lì tutti i soldati.","«Offensivo» assale chi vede e lo insegue, «Difensivo» tiene il posto, «Proteggi» difende l'edificio che tocchi. Con almeno due soldati scegli anche lo schieramento: falange, triplice schiera, cuneo, testuggine, cerchio, veliti. Caserme e Centro: «Raduno» decide dove vanno i nuovi arrivati.")
r("Tocca lo <b>scudo</b> in basso e poi <b>Difendi</b>.","Tocca lo <b>scudo</b> in basso, poi <b>Proteggi</b> e l\\'edificio da difendere.")
r("tocca lo <b>scudo</b> in basso e poi <b>Attacca</b>, oppure un edificio nemico.","tocca lo <b>scudo</b> in basso e poi un edificio nemico.")
out('fatto')
