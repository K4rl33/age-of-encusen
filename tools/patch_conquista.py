#!/usr/bin/env python3
"""Conquista dei paesi, partita che continua se qualcuno esce, pressione lunga per deselezionare, paese e alleato/nemico al tocco.
Uso: python tools/patch_conquista.py <cartella canale>
Il codice sta in tools/conquista.js e tools/recupero.js: se i blocchi ci sono già vengono solo aggiornati, altrimenti si collegano anche i ganci."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
rd=lambda n:io.open(os.path.join(H,n),encoding='utf-8').read().strip()
CQ,RC=rd('conquista.js'),rd('recupero.js')
def blk(s,n,t):return re.sub(r'/\* '+n+r' inizio.*?/\* '+n+r' fine \*/',lambda m:t,s,flags=re.S)
if '/* CONQUISTA inizio' in s:
    s=blk(blk(s,'CONQUISTA',CQ),'RECUPERO',RC)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocchi aggiornati');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte invece di %d: %s'%(c,n,a[:90]))
    s=s.replace(a,b)
def rx(a,b):
    global s
    s,c=re.subn(a,lambda m:b,s,flags=re.S)
    if c!=1:sys.exit('gancio (regex) trovato %d volte: %s'%(c,a[:90]))

# --- conquista
r('/* ---------- logica ---------- */',CQ+'\n\n/* ---------- logica ---------- */')
r("else M.bk=(M.bk||0)+1}kill(e);return}","else M.bk=(M.bk||0)+1}if(canConq(e,src))conquer(e,src.ow);else kill(e);return}")
r("if(!e||e.dead||!visTo(e,u.ow)){u.tgt=null;u.st='idle';u.sc=0;break}","if(!e||e.dead||!foe(e.ow,u.ow)||!visTo(e,u.ow)){u.tgt=null;u.st='idle';u.sc=0;break}")
r("if(!a.dead&&a.st!=='attack'&&!t.dead)setAttack(a,t)","if(!a.dead&&a.st!=='attack'&&!t.dead&&foe(t.ow,a.ow))setAttack(a,t)",2)
r("const tc=mb.find(b=>b.type==='tc'&&b.built>=1);if(!tc)return;","const tc=mb.find(b=>b.built>=1&&tcCiv(b)===p.civ)||mb.find(b=>b.type==='tc'&&b.built>=1);if(!tc)return;")
r("if(!alive&&p.alive){p.alive=false;if(p.id!==ME)toast(p.civ.name+' è stata sconfitta')}","if(!alive&&p.alive){p.alive=false;takeRest(p);if(p.id!==ME)toast(p.civ.name+' è stata sconfitta')}")
# con due Centri: una sola epoca alla volta, un solo eroe
r("||!ac||e.queue.some(q=>q.type==='age'))return;","||!ac||blds.some(x=>x.ow===o&&x.queue.some(q=>q.type==='age')))return;")
r("if(ac&&!e.queue.some(q=>q.type==='age'))btns.push","if(ac&&!blds.some(x=>x.ow===ME&&x.queue.some(q=>q.type==='age')))btns.push")
r("u.type==='hero')&&!e.queue.some(q=>q.type==='hero')){const cd","u.type==='hero')&&!blds.some(x=>x.ow===ME&&x.queue.some(q=>q.type==='hero'))){const cd")

# --- selezione di unità ed edifici altrui
r("function renderPanel(force){sel=sel.filter(e=>!e.dead);","function renderPanel(force){sel=sel.filter(e=>!e.dead&&(e.ow==null||e.ow===ME||visTo(e,ME)));")
r("+'|'+p.age+(e&&e.kind==='f'?FG.sig(e):'');","+'|'+p.age+(e&&e.ow!=null?'o'+e.ow:'')+(e&&e.kind==='f'?FG.sig(e):'');")
r("else if(e&&e.kind==='u'){if(s.some(","else if(e&&e.kind==='u'&&e.ow===ME){if(s.some(")
r("else if(e&&e.kind==='b'){if(e.built>=1){if(e.type==='tc'){btns","else if(e&&e.kind==='b'&&e.ow===ME){if(e.built>=1){if(e.type==='tc'){btns")
r("uName(e.type,players[e.ow],uSet(e)))+'</b><small>Vita","uName(e.type,players[e.ow],uSet(e)))+'</b>'+whoTag(e)+'<small>Vita")
r("bName(e.type,players[e.ow]))+'</b>'+(e.type==='wall'?","bName(e.type,players[e.ow]))+'</b>'+whoTag(e)+(e.type==='wall'&&e.ow===ME?")
r("+(e.queue.length?'<div class=\"pb\">","+(e.queue.length&&e.ow===ME?'<div class=\"pb\">")
r("const e=pickAt(sx,sy),myU=sel.some(s=>s.kind==='u');","const e=pickAt(sx,sy),myU=sel.some(s=>s.kind==='u'&&s.ow===ME);")
r("if(touch&&myU){command(fx,fy,e);S('ack');return}","if(touch&&myU){command(fx,fy,e);S('ack');if(e&&e.ow!=null&&e.ow!==ME)toast(whoTxt(e));return}")
r("if(right){command(fx,fy,e);S('ack');return}","if(right){command(fx,fy,e);S('ack');if(myU&&e&&e.ow!=null&&e.ow!==ME)toast(whoTxt(e));return}")
r("if(e&&e.kind==='b'&&e.ow===ME){sel=[e];S('select')","if(e&&(e.kind==='b'||e.kind==='u')){sel=[e];S('select')")
r("P(b.x,b.y+b.h)],null,'#a6ff8f')}","P(b.x,b.y+b.h)],null,selC(b))}",2)
r("if(isSel){ctx.strokeStyle='#a6ff8f';","if(isSel){ctx.strokeStyle=selC(u);")
r("</style>\n</head>" if "</style>\n</head>" in s else "</head>",("</style>\n" if "</style>\n</head>" in s else "")+"<style id=\"whoCss\">#info .who{display:block}#info .who b{display:inline;font-size:inherit}#info .who i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;border:1px solid #0008}</style>\n</head>")

r("const act=players.find(pl=>pl.civ===c);","const tcb=blds.find(b=>tcCiv(b)===c),act=tcb?players[tcb.ow]:players.find(pl=>pl.civ===c);")

# --- tenere premuto per deselezionare
r("wall:placing==='wall'&&e.button!==1};if(drag.wall","wall:placing==='wall'&&e.button!==1};if(e.button===0)holdStart(drag);if(drag.wall")
r("drag.y-drag.sy)>9)drag.moved=true;","drag.y-drag.sy)>9)drag.moved=true;if(Math.hypot(drag.x-drag.sx,drag.y-drag.sy)>18)drag.far=true;")
r("if(!drag)return;const d=drag;if(d.pinch)","if(!drag)return;const d=drag;clearTimeout(d.ht);if(d.held){drag=null;return}if(d.pinch)")
r("Doppio tocco su un'unità seleziona tutte quelle uguali.","Doppio tocco su un'unità seleziona tutte quelle uguali. Tieni premuto 2 secondi con un dito per togliere la selezione. Se non hai unità selezionate, tocca un personaggio o un edificio altrui per sapere di che paese è e se è alleato o nemico.")
r("Vinci quando gli altri paesi non hanno più edifici.","Il Centro di un paese non si distrugge: quando lo sconfiggi diventa tuo. Vinci quando i paesi nemici non hanno più né Centro né abitanti.")

# --- multiplayer: porte nelle istantanee (gli ospiti le vedevano come mura)
r("b.rally?[r2(b.rally[0]),r2(b.rally[1])]:0];","b.rally?[r2(b.rally[0]),r2(b.rally[1])]:0,b.gate?[b.gate,b.w,b.h]:0];")
r("  if(b.x!==a[3]||b.y!==a[4]){","  const gt=a[10]||null;b.gate=gt?gt[0]:0;if(b.x!==a[3]||b.y!==a[4]||(gt&&(b.w!==gt[1]||b.h!==gt[2]))){")
r("b.x=a[3];b.y=a[4];for(let j=b.y","b.x=a[3];b.y=a[4];if(gt){b.w=gt[1];b.h=gt[2]}for(let j=b.y")
r("if(r){r.dead=true;resAt[k]=null;const n=res.indexOf(r);if(n>=0)res.splice(n,1)}}\n for(const[k,amt]","if(r){r.dead=true;resAt[k]=null;resGone.push(k);const n=res.indexOf(r);if(n>=0)res.splice(n,1)}}\n for(const[k,amt]")
# --- multiplayer: chi esce non ferma gli altri
r("/* ospite */\nfunction myTok()",RC+"\n/* ospite */\nfunction myTok()")
r("hm=from===0?profHero(pl.ci)","hm=from===ME?profHero(pl.ci)")
r("Object.assign(NET,{role:'local',peer:null,conn:null,lob:[],pcs:[],conns:{},started:false,cfg:null});","Object.assign(NET,{role:'local',peer:null,conn:null,lob:[],pcs:[],conns:{},started:false,cfg:null,gen:0,bk:null,lt:0,wk:false,rc:(NET.rc||0)+1});")
r("function netTick(dt){tPing+=dt;const t=performance.now(),cs=","function netTick(dt){tPing+=dt;const t=performance.now(),gap=NET.lt?t-NET.lt:0;NET.lt=t;if(NET.role==='host'&&NET.started&&!over&&gap>NET_TO*1000){hostWoke();return}\n if(NET.role==='host'&&NET.started&&!over){tBk+=dt;if(tBk>2)netBackAll();for(const p of players)if(p.remote&&p.grace&&!NET.conns[p.id]&&now>p.grace){toAI(p.id);sayAll(p.civ.name+' non è rientrato: ora lo gioca il computer')}}\n const cs=")
r("const o=players.findIndex(p=>p.remote&&p.tok&&p.tok===m.tok);","const o=players.findIndex(p=>p.id!==ME&&p.tok&&p.tok===m.tok);")
r("c.o=o;NET.conns[o]=c;c.rgi=0;c.notes=[];csend(c,{t:'start',cfg:NET.cfg,me:o});csend(c,netSnap(c,true));$('#mpLost').hidden=true;if(!$('#pause').hidden)csend(c,{t:'pause',on:true});else running=true;toast(\"L'amico è rientrato\");return}",
  "c.o=o;NET.conns[o]=c;c.rgi=0;c.notes=[];{const p=players[o];p.remote=true;p.ai=false;p.gm=1;p.grace=0}csend(c,{t:'start',cfg:NET.cfg,me:o,g:NET.gen||0,re:1});csend(c,netSnap(c,true));if(!$('#pause').hidden)csend(c,{t:'pause',on:true});tBk=99;sayAll(players[o].civ.name+' è rientrato in partita');return}")
r(" if(m.t==='bye')c.cl()}\nconst TMC"," if(m.t==='bye'){c.bye=true;c.cl()}}\nconst TMC")
r("csend(c,{t:'start',cfg,me:c.o});csend(c,netSnap(c,true))})}","csend(c,{t:'start',cfg,me:c.o,g:0});csend(c,netSnap(c,true))});tBk=99}")
rx(r" running=false;\$\('#mpLT'\)\.textContent=players\[o\]\.civ\.name\+\" si è disconnesso\..*?\$\('#menu'\)\.hidden=false\}\}\n",
   " toAI(o);tBk=99;if(players[o].alive)sayAll(players[o].civ.name+' è uscito: la partita continua, ora lo gioca il computer')}\n")
rx(r" running=false;\$\('#mpLT'\)\.textContent='Collegamento perso con chi ospita la partita\.'.*?renderProf\(\)\}\}\n"," running=false;netRecover(!!c.bye)}\n")
r(" if(m.t==='bye'&&NET.conn)NET.conn.cl()}"," if(m.t==='bk'){if(Array.isArray(m.O)&&Array.isArray(m.Q))NET.bk=m;return}\n if(m.t==='bye'&&NET.conn){NET.conn.bye=true;NET.conn.cl()}}")
# rientro: si tengono nebbia esplorata, statistiche, inquadratura ed eventuale fine partita già vista
r("if(m.t==='start'){const re=NET.started;NET.cfg=m.cfg;if(!re){profBonus(true);STAT('inizio','amici')}setupMatch({...m.cfg,me:m.me});NET.started=true;","if(m.t==='start'){const re=NET.started&&players.length>0,K=re?{M,vis,meDone,x:cam.x,y:cam.y,Z}:null;NET.cfg=m.cfg;NET.gen=m.g||0;if(!re&&!m.re){profBonus(true);STAT('inizio','amici')}setupMatch({...m.cfg,me:m.me});NET.keep=K;if(K){M=K.M;vis=K.vis;meDone=K.meDone;$('#pause').hidden=true}NET.started=true;")
r("$('#menu').hidden=true;$('#end').hidden=true;running=false;return}\n if(m.t==='s')","$('#menu').hidden=true;$('#end').hidden=!(K&&K.meDone);running=false;return}\n if(m.t==='s')")
r("NET.wantFull=false;finishStart()}return}","NET.wantFull=false;const K=NET.keep;NET.keep=null;if(K){cam.x=K.x;cam.y=K.y;Z=K.Z;clampCam();setAccent();updVis();running=true;renderPanel(true);toast('Sei di nuovo in partita')}else finishStart()}return}")
# entrare con il codice: se l'host è cambiato la stanza ha un altro numero
r("function mpJoin(code,again){","function mpJoin(code){")
r("NET.role='guest';NET.code=code;NET.conn=null;$('#mpGo').disabled=true;if(!again)mpStatus('Mi collego…');","NET.role='guest';NET.code=code;NET.conn=null;$('#mpGo').disabled=true;mpStatus('Mi collego…');")
rx(r"if\(again&&players\.length&&!over\)\{.*?\}else\{mpStatus\(t\);\$\('#mpGo'\)\.disabled=false\}\};","mpStatus(t);$('#mpGo').disabled=false};")
r("const pr=NET.peer=new Peer(peerOpts());let opened=false;","const pr=NET.peer=new Peer(peerOpts());let opened=false,miss=0;")
r("pr.on('error',e=>{if(NET.peer!==pr)return;clearTimeout(to);fail(","pr.on('error',e=>{if(NET.peer!==pr||opened)return;if(e.type==='peer-unavailable'&&++miss<4)return;clearTimeout(to);fail(")
r("e.type==='peer-unavailable'?(again?'La partita è finita: chi ospitava si è disconnesso.':'Codice non trovato: controlla che sia giusto e che l\\'amico abbia la partita aperta.')","e.type==='peer-unavailable'?'Codice non trovato: controlla che sia giusto e che l\\'amico abbia la partita aperta.'")
r("pr.on('open',()=>{const c=pr.connect(roomId(code),{reliable:true,serialization:'json'});","pr.on('open',()=>{for(let g=0;g<4;g++){const c=pr.connect(roomG(code,g),{reliable:true,serialization:'json'});")
r("c.on('open',()=>{opened=true;clearTimeout(to);","c.on('open',()=>{if(opened){c.close();return}opened=true;clearTimeout(to);")
r("bonus:profBonus(false),tok:myTok()})})})}).catch(()=>fail(","bonus:profBonus(false),tok:myTok()})})}})}).catch(()=>fail(")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('ganci e blocchi inseriti')
