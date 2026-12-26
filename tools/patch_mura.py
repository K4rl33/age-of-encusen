"""Inserisce (o aggiorna) le mura in <cartella>/index.html.
Uso: python tools/patch_mura.py alpha
Il blocco /* MURA inizio */.../* MURA fine */ viene da tools/mura.js; i ganci si aggiungono una volta sola."""
import re, sys, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
ch = sys.argv[1] if len(sys.argv) > 1 else 'alpha'
f = root / ch / 'index.html'
s = f.read_text(encoding='utf-8')
blk = (root / 'tools' / 'mura.js').read_text(encoding='utf-8').strip()

if '/* MURA inizio' in s:
    s = re.sub(r'/\* MURA inizio.*?/\* MURA fine \*/', lambda m: blk, s, flags=re.S)
    f.write_text(s, encoding='utf-8')
    print('blocco aggiornato')
    sys.exit()
else:
    a = '/* ESPLORA */'
    assert a in s, a
    s = s.replace(a, blk + '\n' + a, 1)
    print('blocco inserito')

HOOKS = [
    # tipo di edificio
    (" tower:{name:'Torre',", " wall:{name:'Mura',size:1,hp:300,cost:{wood:6},time:5,sight:2,H:40},\n tower:{name:'Torre',"),
    # porte: passano solo proprietario e alleati
    ("function pas(i,j){", "let PO=-1;function pas(i,j){"),
    ("resAt[k])return false;const b=bAt[k];return !b||!!BT[b.type].walk}", "resAt[k])return false;const b=bAt[k];return !b||!!BT[b.type].walk||(b.gate>0&&PO>=0&&b.built>=1&&!foe(b.ow,PO))}"),
    ("function updU(u,dt){", "function updU(u,dt){PO=u.ow;"),
    ("function moveU(u,x,y){", "function moveU(u,x,y){PO=u.ow;"),
    ("function goTo(u,goal,hx,hy){if(now-u.lp<.5)return;u.lp=now;u.path=astar(u.x,u.y,goal,hx,hy);",
     "function goTo(u,goal,hx,hy){if(now-u.lp<.5)return;u.lp=now;PO=u.ow;u.path=astar(u.x,u.y,goal,hx,hy);if(u.st==='attack'&&UT[u.type].mil)wallBlock(u,goal,hx,hy);"),
    # disegno
    ('else f=(px+py)-(r[0]+r[1]+r[2]+r[3])/2;\n',
     "else{const g=(ra?a:b)[1];/* sotto l'arco di una porta: dietro la facciata finché non ne esce */f=g.gate?(r[2]-r[0]>1||(r[3]-r[1]===1&&wallDir(g)==='i')?py-r[1]:px-r[0])-(g.gate===2?.72:.65):(px+py)-(r[0]+r[1]+r[2]+r[3])/2}\n"),
    ("function drawB(b,x,y){", "function drawB(b,x,y){if(b.type==='wall'){drawWall(b,x,y);return}"),
    ("else decals.push({k:'ruin',ep:", "else if(e.type==='wall')decals.push({k:'ruin',mw:(e.gate===2?'portacitta-rovina-':'rovina-')+(wallDir(e)==='i'?'b':'a'),x:e.x+e.w/2,y:e.y+e.h/2,t:0,ow:e.ow});else decals.push({k:'ruin',ep:"),
    ("else if(g.k==='ruin'){", "else if(g.k==='ruin'&&g.mw){const im=mTint(g.mw,g.ow),big=g.mw[5]==='c';ctx.globalAlpha=Math.max(0,Math.min(1,(40-g.t)/5));if(im)ctx.drawImage(im,x-(big?140:96),y-(big?220:184));ctx.globalAlpha=1}\n else if(g.k==='ruin'){"),
    (" if(placing&&hover){const[fx,fy]=inv(", " if(placing==='wall')wallGhost();else if(placing&&hover){const[fx,fy]=inv("),
    ("else if(e.kind==='b')drawB(e,x,y);else drawU(e,x,y)", "else if(e.kind==='b'){twArm(e,x,y,0);drawB(e,x,y);twArm(e,x,y,1)}else drawU(e,x,y)"),
    # costruzione
    ("function afterBuild(u,b){", "function afterBuild(u,b){if(b.type==='wall'){const n=nextWall(u);if(n){setBuild(u,n);return}}"),
    ("function onBuilt(b){", "function onBuilt(b){if(b.type==='wall'&&blds.some(x=>x.type==='wall'&&x.ow===b.ow&&x.built<1&&!x.dead)){b.mvg=0;return}"),
    (" case 'ability':{const h=us.find(",
     " case 'wall':{const c=costOf('wall',p);let n=0,first=null;for(const q of(cmd.pts||[]).slice(0,48)){const i=q[0]|0,j=q[1]|0;if(!valid(i,j,1,o))continue;if(!afford(p,c))break;pay(p,c);const nb=addB('wall',o,i,j,false);if(!first)first=nb;n++}if(!n)return 'Qui non si possono fare mura';for(const u of us)if(u.type==='villager')setBuild(u,first);return}\n"
     " case 'gate':{if(!ob||ob.type!=='wall')return;const g=gatePlan(ob);if(!g)return 'Qui non si può mettere una porta';if(!afford(p,g.cost))return 'Risorse insufficienti';pay(p,g.cost);makeGate(ob,g);return}\n"
     " case 'ability':{const h=us.find("),
    # interfaccia
    ("for(const t of['house','farm','depot','barracks','tower']){const c=costOf(t,p);btns.push({a:'b:'+t,l:bName(t,p),c:costStr(c),no:!afford(p,c)})}",
     "for(const t of['house','farm','depot','barracks','tower','wall']){const c=costOf(t,p);btns.push({a:'b:'+t,l:bName(t,p),c:costStr(c)+(t==='wall'?' a tratto':''),no:!afford(p,c),st:t==='wall'?mBg('dritto-a','230%'):''})}"),
    ("if(e.type!=='tc'){const c=movCost(e);", "if(e.type==='wall'&&e.built>=1){const g=gatePlan(e);if(g)btns.push({a:'gate',l:g.big?'Metti porta cittadina':'Metti porta',c:costStr(g.cost),no:!afford(p,g.cost),hi:afford(p,g.cost),st:g.big?mBg('portacitta-chiusa-a','170%'):mBg('porticina-chiusa-a','230%')})}if(e.type!=='tc'&&e.type!=='wall'){const c=movCost(e);"),
    ("const pa=players[ME].age,est=b.ep?", "const pa=players[ME].age,est=b.st?b.st:b.ep?"),
    ("else info='<b>'+esc(bName(e.type,players[e.ow]))+'</b><small>'", "else info='<b>'+esc(e.type==='wall'?wallName(e):bName(e.type,players[e.ow]))+'</b>'+(e.type==='wall'?'<small>'+wallUse(e)+'</small>':'')+'<small>'"),
    (" else if(a==='desel'){sel=[]}", " else if(a==='gate'){issue({c:'gate',b:e.id})}\n else if(a==='desel'){sel=[]}"),
    ("else{placing=t;toast('Tocca la mappa dove costruire: '+bName(t,p))}", "else{placing=t;WD=null;if(t==='wall'){muraLoad();toast('Trascina sulla mappa da un punto all\\'altro, oppure tocca l\\'inizio e la fine')}else toast('Tocca la mappa dove costruire: '+bName(t,p))}"),
    # tocco e mouse
    ("const isPan=d=>d.btn===1", "const isPan=d=>!d.wall&&(d.btn===1"),
    ("(d.type!=='mouse'&&!boxMode);", "(d.type!=='mouse'&&!boxMode));"),
    ("drag={sx:e.clientX,sy:e.clientY,x:e.clientX,y:e.clientY,btn:e.button,type:e.pointerType,moved:false,cx:cam.x,cy:cam.y}});",
     "drag={sx:e.clientX,sy:e.clientY,x:e.clientX,y:e.clientY,btn:e.button,type:e.pointerType,moved:false,cx:cam.x,cy:cam.y,wall:placing==='wall'&&e.button!==1};if(drag.wall&&e.button!==2&&!(WD&&WD.fix))WD={a:tileOf(e.clientX,e.clientY),b:tileOf(e.clientX,e.clientY)}});"),
    ("drag.x=e.clientX;drag.y=e.clientY;if(Math.hypot(drag.x-drag.sx,drag.y-drag.sy)>9)drag.moved=true;",
     "drag.x=e.clientX;drag.y=e.clientY;if(Math.hypot(drag.x-drag.sx,drag.y-drag.sy)>9)drag.moved=true;if(drag.wall&&WD&&drag.moved)WD.b=tileOf(e.clientX,e.clientY);"),
    ("cv.addEventListener('pointermove',e=>{hover=[e.clientX,e.clientY];", "cv.addEventListener('pointermove',e=>{hover=[e.clientX,e.clientY];if(WD&&WD.fix&&placing==='wall')WD.b=tileOf(e.clientX,e.clientY);"),
    ("drag=null;if(cancel||!running)return;\n", "drag=null;if(cancel||!running)return;if(d.wall){wallUp(e,d);return}\n"),
    ("if(e.key==='Escape'){placing=null;moving=null;", "if(e.key==='Escape'){placing=null;moving=null;WD=null;"),
]
for a, b in HOOKS:
    if b in s:
        continue
    assert s.count(a) == 1, ('gancio non trovato o doppio', a[:70], s.count(a))
    s = s.replace(a, b, 1)
f.write_text(s, encoding='utf-8')
print('ganci ok')
