#!/usr/bin/env python3
"""Ponti costruibili sui fiumi (legno, pietra dalla Romana, ferro dall'Ottocento).
Uso: python tools/patch_ponti.py <cartella canale> (dopo patch_mercato.py; va bene sia prima sia dopo patch_vg.py)
Il codice sta in tools/ponti.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'ponti.js'),encoding='utf-8').read().strip()
if '/* PONTI inizio' in s:
    s=re.sub(r'/\* PONTI inizio.*?/\* PONTI fine \*/',lambda m:JS,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte invece di %d: %s'%(c,n,a[:110]))
    s=s.replace(a,b)
# --- dati e passaggio
r(" wall:{name:'Mura',size:1,"," bridge:{name:'Ponte',size:1,hp:500,cost:{wood:100,stone:40},time:24,walk:true,sight:2,H:12},\n wall:{name:'Mura',size:1,")
r("function pas(i,j){if(!inb(i,j))return false;const k=j*MW+i,t=T[k];","function pas(i,j){if(!inb(i,j))return false;const k=j*MW+i,t=T[k];if(t===WA&&brOn(k))return true;")
r("let lastTap={id:0,t:0};",JS+"\n\nlet lastTap={id:0,t:0};")
# --- logica: nessuno li attacca da solo, si attaccano solo con un ordine
r("if(!best&&bldToo){bd=range*.7;for(const b of blds){if(!foe(b.ow,ow))continue;","if(!best&&bldToo){bd=range*.7;for(const b of blds){if(b.type==='bridge'||!foe(b.ow,ow))continue;")
r("let tgt=null,bd=1e9;for(const b of blds){if(!foe(b.ow,o)||","let tgt=null,bd=1e9;for(const b of blds){if(b.type==='bridge'||!foe(b.ow,o)||")
r("e=>!e.dead&&e.type!=='wall'&&foe(e.ow,o)&&rpSees(e,o)","e=>!e.dead&&e.type!=='wall'&&e.type!=='bridge'&&foe(e.ow,o)&&rpSees(e,o)")
r("const mine=blds.filter(b=>b.ow===o&&b.type!=='wall')","const mine=blds.filter(b=>b.ow===o&&b.type!=='wall'&&b.type!=='bridge')")
r("B=blds.filter(b=>b.ow===0&&!b.dead&&b.type!=='wall')","B=blds.filter(b=>b.ow===0&&!b.dead&&b.type!=='wall'&&b.type!=='bridge')")
r("else decals.push({k:'ruin',mk:","else if(e.type!=='bridge')decals.push({k:'ruin',mk:")
r("for(let j=e.y;j<e.y+e.h;j++)for(let i=e.x;i<e.x+e.w;i++)bAt[j*MW+i]=null}}","for(let j=e.y;j<e.y+e.h;j++)for(let i=e.x;i<e.x+e.w;i++)bAt[j*MW+i]=null;if(e.type==='bridge')brFall(e)}}")
r(":b.type==='market'?' completato':' completata')",":b.type==='market'||b.type==='bridge'?' completato':' completata')")
r("BT[b.type].name+' riparata')","BT[b.type].name+(b.type==='market'||b.type==='bridge'?' riparato':' riparata'))")
# --- comandi
r(" case 'place':{const t=cmd.t;"," case 'place':{const t=cmd.t;if(t==='bridge')return brPlace(cmd,us,p,o);")
r("if(!e||e.built<1||e.type==='tc')return;if(e.queue.length)return 'Prima svuota la coda'","if(!e||e.built<1||e.type==='tc'||e.type==='bridge')return;if(e.queue.length)return 'Prima svuota la coda'")
r(" if(e&&e.kind==='b'&&e.ow===ME){issue({c:'use'"," if(e&&e.kind==='b'&&e.ow===ME&&!(e.type==='bridge'&&e.built>=1&&!(needRep(e)&&us.some(q=>q.type==='villager')))){issue({c:'use'")
r("const b=bAt[j*MW+i];if(b&&(b.ow===ME||visTo(b,ME)))return b}","const b=bAt[j*MW+i];if(b&&!(off&&b.type==='bridge')&&(b.ow===ME||visTo(b,ME)))return b}")
# --- piazzamento
r("ghSz=()=>moving?moving.w:BT[placing].size;","ghSz=()=>moving?moving.w:placing==='bridge'?3:BT[placing].size;")
r("const ghOk=()=>{","const ghOk=()=>{if(placing==='bridge')return!!brNear(GP.x,GP.y);")
r("function ghStart(){$('#tip').hidden=true;","function ghStart(){$('#tip').hidden=true;if(placing==='bridge'){brStart();return}")
r("function ghHit(sx,sy){if(!ghOn()||!GP)return false;","function ghHit(sx,sy){if(!ghOn()||!GP)return false;if(placing==='bridge')brSnap();")
r("function ghDraw(){if(!ghOn())return;","function ghDraw(){if(!ghOn())return;if(placing==='bridge'){brGhost();return}")
r("function tryPlace(fx,fy){","function tryPlace(fx,fy){if(placing==='bridge'){brTry(fx,fy);return}")
r("toast('Trascina l\\'edificio dove vuoi, poi premi «Costruisci qui»')","toast(t==='bridge'?'Trascinalo lungo il fiume: si aggancia da solo alle due rive':'Trascina l\\'edificio dove vuoi, poi premi «Costruisci qui»')")
# --- pannello
r("mkBuildBtn(btns,p);cartBtns","{brBtn(btns,p);mkBuildBtn(btns,p)}cartBtns")
r("e.type!=='tc'&&e.type!=='wall'&&e.type!=='rocca'){const c=movCost","e.type!=='tc'&&e.type!=='wall'&&e.type!=='rocca'&&e.type!=='bridge'){const c=movCost")
r("'<small>'+wallUse(e)+'</small>':e.type==='rocca'","'<small>'+wallUse(e)+'</small>':e.type==='bridge'?'<small>'+brUse+'</small>':e.type==='rocca'")
# --- disegno
r(" for(const g of decals){const[x,y]=iso(g.x,g.y);if(x<vx0"," brDraw(vx0,vy0,vx1,vy1);\n for(const g of decals){const[x,y]=iso(g.x,g.y);if(x<vx0")
r(" for(const b of blds){const[x,y]=iso(b.x+b.w/2,b.y+b.h/2);if(x<vx0-60"," for(const b of blds){if(b.type==='bridge')continue;const[x,y]=iso(b.x+b.w/2,b.y+b.h/2);if(x<vx0-60")
r(" for(const u of units){const[x,y]=iso(u.x,u.y);if(x<vx0||"," for(const u of units){const[x,y]=brXY(u);if(x<vx0||")
# --- istantanee multiplayer: anche i ponti hanno w e h propri
r("b.gate?[b.gate,b.w,b.h]:0]","b.gate||b.w!==b.h?[b.gate|0,b.w,b.h]:0]")
# --- guida
r(" <li><b>Attacca.</b>"," <li><b>Costruisci ponti.</b> Con un villico selezionato tocca «Ponte» e trascinalo lungo il fiume: si aggancia da solo alle due rive. Ci passano tutti, anche i nemici.</li>\n <li><b>Attacca.</b>")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('ganci e blocco inseriti')
