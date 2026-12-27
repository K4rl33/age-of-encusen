#!/usr/bin/env python3
"""Risposta visibile a ogni tocco, tocco su un proprio edificio = selezione, niente riquadro tenendo premuto, cantieri in sospeso costruiti da soli.
Uso: python tools/patch_tocchi.py <cartella canale>   (dopo patch_guadi.py)
Il codice sta in tools/tocchi.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'tocchi.js'),encoding='utf-8').read().strip()
if '/* TOCCHI inizio' in s:
    s=re.sub(r'/\* TOCCHI inizio.*?/\* TOCCHI fine \*/',lambda m:JS,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b):
    global s
    c=s.count(a)
    if c!=1:sys.exit('gancio trovato %d volte: %s'%(c,a[:110]))
    s=s.replace(a,b)

r("let lastTap={id:0,t:0};",JS+"\n\nlet lastTap={id:0,t:0};")
# pickAt e afterBuild passano nel blocco
s,c=re.subn(r"function pickAt\(sx,sy\)\{const wx=cam\.x\+sx/Z,wy=cam\.y\+sy/Z;let best.*?return r\}return null\}\n","",s,flags=re.S)
if c!=1:sys.exit('pickAt di prima: %d'%c)
r("function afterBuild(u,b){if(u.st==='repair'","function afterBuild0(u,b){if(u.st==='repair'")

# --- tocco
r("const e=pickAt(sx,sy),myU=sel.some(s=>s.kind==='u'&&s.ow===ME);","const myU=sel.some(s=>s.kind==='u'&&s.ow===ME),e=tcPick(sx,sy,touch,myU),mine=!!e&&e.kind==='b'&&e.ow===ME;")
r("function handleTap(sx,sy,right,touch){const[fx,fy]","function handleTap(sx,sy,right,touch){const e=handleTap0(sx,sy,right,touch);tcFx(sx,sy,e)}\nfunction handleTap0(sx,sy,right,touch){const[fx,fy]")
r("if(right){command(fx,fy,e);S('ack');if(myU&&e&&e.ow!=null&&e.ow!==ME)toast(whoTxt(e));return}","if(right){command(fx,fy,e);S('ack');if(myU&&e&&e.ow!=null&&e.ow!==ME)toast(whoTxt(e));return e}")
r("lastTap={id:e.id,t:tt};S('select');renderPanel(true);return}","lastTap={id:e.id,t:tt};S('select');renderPanel(true);return e}")
# un proprio edificio si seleziona, tranne quando i villici hanno qualcosa da farci o ci sono truppe (tcOwn); sul ponte finito si cammina
r("if(touch&&myU){command(fx,fy,e);S('ack');if(e&&e.ow!=null&&e.ow!==ME)toast(whoTxt(e));return}","if(touch&&mine&&myU&&!(e.type==='bridge'&&e.built>=1&&!needRep(e))&&tcOwn(e)){S('ack');return e}\n if(touch&&myU&&!(mine&&!(e.type==='bridge'&&e.built>=1))){command(fx,fy,e);S('ack');if(e&&e.ow!=null&&e.ow!==ME)toast(whoTxt(e));return e}")
r("if(e&&e.kind==='f'){sel=[e];S('select');renderPanel(true);return}","if(e&&e.kind==='f'){sel=[e];S('select');renderPanel(true);return e}")
r("if(e&&(e.kind==='b'||e.kind==='u')){sel=[e];S('select');renderPanel(true);return}","if(e&&(e.kind==='b'||e.kind==='u')){if(mine&&!sel.includes(e))tcSel(e);sel=[e];S('select');renderPanel(true);return e}")
r("if(e&&e.kind==='r'&&!myU){sel=[e];S('select');renderPanel(true);return}\n sel=[];renderPanel(true)}","if(e&&e.kind==='r'&&!myU){sel=[e];S('select');renderPanel(true);return e}\n sel=[];S('click');renderPanel(true);return e}")
# un tocco rapido col dito che scivola di poco resta un tocco
r("moved:false,cx:cam.x,cy:cam.y,wall:","moved:false,t0:performance.now(),cx:cam.x,cy:cam.y,wall:")
r("if(d.gh&&d.moved){renderPanel(true);return}\n","if(d.gh&&d.moved){renderPanel(true);return}\n if(d.moved&&!d.far&&!d.held&&d.btn===0&&d.type!=='mouse'&&isPan(d)&&performance.now()-d.t0<300){cam.x=d.cx;cam.y=d.cy;handleTap(d.sx,d.sy,false,true);return}\n")

# --- tenere premuto: non compare niente finché non si trascina davvero
r("RZ.hud();holdDraw();","RZ.hud();tcDraw();")
s,c=re.subn(r"function holdDraw\(\)[^\n]*\n","",s)
if c!=1:sys.exit('holdDraw: %d'%c)
r("if(Math.hypot(drag.x-drag.sx,drag.y-drag.sy)>9)drag.moved=true;","if(Math.hypot(drag.x-drag.sx,drag.y-drag.sy)>(drag.held?24:9))drag.moved=true;")

# --- lampo: durata propria
r("const fl=FL&&performance.now()-FL.t0<2000?FL:null;","const fl=FL&&performance.now()-FL.t0<(FL.d||2000)?FL:null;")
r("const k=(performance.now()-fl.t0)/2000,a=Math.min(1,(1-k)*4)*(.75+.25*Math.sin(k*Math.PI*8))","const k=(performance.now()-fl.t0)/(fl.d||2000),a=fl.d?1-k:Math.min(1,(1-k)*4)*(.75+.25*Math.sin(k*Math.PI*8))")

# --- scheda dell'edificio
r(" if(!placing&&!moving){const q=demBtn();"," if(!placing&&!moving&&e&&e.kind==='b'&&e.ow===ME){const q=tcBtn(e);if(q){btns.unshift(q);sig+='|'+q.c}}\n if(!placing&&!moving){const q=demBtn();")
r("else if(a==='rep'){issue({c:'repair',b:e.id})}","else if(a==='rep'){const v=tcPrv(e);issue(v.length?{c:'repair',b:e.id,u:ids(v)}:{c:'repair',b:e.id})}\n else if(a==='snd')tcSend(e);")

# --- cantieri in sospeso
r("if(cmd.c!=='ability')for(const u of us){u.hunt=0;","if(cmd.c!=='ability')for(const u of us){u.hunt=0;u.ab=0;u.sh=cmd.c==='stop'?1:0;")
r("for(const p of players)if(p.ai&&p.alive)aiTick(p);checkWin();","for(const p of players)if(p.alive){if(p.ai)aiTick(p);else if(isHum(p.id))abTick(p)}checkWin();")
r("else if(now-(u.wk||0)>8){u.wk=now;u.path=[];if(u.carry>0","else if(now-(u.wk||0)>8){u.wk=now;u.path=[];if(abStuck(u));else if(u.carry>0")
r("function kill(e){{const v=","function kill(e){if(e.ab&&e.st==='build'&&e.tgt)e.tgt.abT=now+60;{const v=")

# --- stile
r("</style>\n</head>","</style>\n<style id=\"tocchiCss\">*{-webkit-tap-highlight-color:transparent}button:active,#info:active,#tip:active{filter:brightness(1.3)}.tcr{position:fixed;z-index:9999;width:58px;height:58px;margin:-29px 0 0 -29px;border:3px solid #ffe9b0;border-radius:50%;box-shadow:0 0 0 1.5px #2a1a0ccc,inset 0 0 0 1.5px #2a1a0ccc;pointer-events:none;animation:tcr .42s ease-out forwards}@keyframes tcr{from{transform:scale(.3);opacity:1}to{transform:scale(1);opacity:0}}</style>\n</head>")

# --- guida
r("poi tocca un albero, una miniera, un cespuglio o un punto della mappa.","poi tocca un albero, una miniera, un cespuglio o un punto della mappa. Se tocchi un tuo edificio danneggiato, un cantiere o una fattoria libera, i villici selezionati vanno a ripararlo, costruirlo o coltivarla; altrimenti selezioni l'edificio. Le truppe selezionate invece vanno accanto all'edificio.")
r("un cantiere rende tutto, un edificio finito metà del costo.</p>","un cantiere rende tutto, un edificio finito metà del costo. I cantieri in sospeso li costruiscono da soli i villici, uno per cantiere (se ne vuoi di più, mandali tu): prima gli inattivi, poi qualcuno che raccoglie, che dopo torna al suo lavoro. Un villico fermato con «Fermi» resta dov'è.</p>")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('fatto')
