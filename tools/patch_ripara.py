import sys,re
f=sys.argv[1];build=sys.argv[2];s=open(f,encoding='utf-8').read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    assert c==n,(c,a[:80])
    s=s.replace(a,b)
# stato globale: edificio da spostare
R("placing=null,speed=1,","placing=null,moving=null,speed=1,")
R("sel=[];placing=null;nextId=1","sel=[];placing=null;moving=null;nextId=1")
# funzioni nuove dopo setBuild
R("function setBuild(u,b){u.st='build';u.tgt=b;u.path=[];u.lp=-9}",
"""function setBuild(u,b){u.st='build';u.tgt=b;u.path=[];u.lp=-9}
/* riparare: i villici rimettono in sesto un edificio pagando metà del suo costo in proporzione ai danni */
const repBase=b=>b.type==='tc'?{wood:200,stone:150}:BT[b.type].cost;
const repLeft=b=>{const c=repBase(b),f=Math.max(0,1-b.hp/b.maxhp),o={};for(const k in c)o[k]=Math.ceil(c[k]*.5*f);return o};
const needRep=b=>b&&!b.dead&&b.built>=1&&b.hp<b.maxhp-.5;
function setRepair(u,b){u.st='repair';u.tgt=b;u.path=[];u.lp=-9}
function repairers(b,o,us,n){let L=us&&us.length?us.filter(u=>u.type==='villager'):units.filter(u=>u.ow===o&&u.type==='villager'&&!u.dead&&!(u.st==='repair'&&u.tgt===b)&&u.st!=='build').sort((a,c)=>dEnt(a,b)-dEnt(c,b)).slice(0,n);return L}
/* spostare: costa un quarto del prezzo, l'edificio torna cantiere a metà e i villici devono rimontarlo */
const MOVF=.25;
const movCost=b=>{const c=repBase(b),o={};for(const k in c)o[k]=Math.ceil(c[k]*MOVF);return o};
function validMove(b,x,y,ow){for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)if(bAt[j*MW+i]===b)bAt[j*MW+i]=null;const ok=!(x===b.x&&y===b.y)&&valid(x,y,b.w,ow);for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)bAt[j*MW+i]=b;return ok}
function moveB(b,x,y){const dx=x-b.x,dy=y-b.y;for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)if(bAt[j*MW+i]===b)bAt[j*MW+i]=null;
 b.x=x;b.y=y;for(let j=y;j<y+b.h;j++)for(let i=x;i<x+b.w;i++)bAt[j*MW+i]=b;
 if(!BT[b.type].walk)for(const u of units){if(bAt[(u.y|0)*MW+(u.x|0)]===b){const t=freeNear(u.x|0,u.y|0);u.x=t[0]+.5;u.y=t[1]+.5;u.path=[]}}
 if(b.rally)b.rally=[b.rally[0]+dx,b.rally[1]+dy];if(b.worker){if(b.worker.tgt===b){b.worker.st='idle';b.worker.tgt=null}b.worker=null}
 for(const u of units)if(u.tgt===b&&(u.st==='repair'||u.st==='farm')){u.st='idle';u.tgt=null}
 b.built=Math.min(b.built,.5);b.mvg=1;b.queue=[];fxs.push({x:b.x+b.w/2,y:b.y+b.h/2,t:0,k:'puff',big:true})}""")
# villici: stato repair
R(""" case 'attack':{const e=u.tgt;if(!e||e.dead||!visTo(e,u.ow)){u.tgt=null;u.st='idle';u.sc=0;break}""",
""" case 'repair':{const b=u.tgt;if(!b||b.dead||b.built<1||b.ow!==u.ow){u.st='idle';u.tgt=null;break}if(b.hp>=b.maxhp-.01){b.hp=b.maxhp;afterBuild(u,b);break}
  if(distRect(u.x,u.y,b.x,b.y,b.w,b.h)<=1.05){u.path=[];setDir(u,b.x+b.w/2-u.x,b.y+b.h/2-u.y);const bt=BT[b.type].time/(p.fx.build||1),dh=Math.min(b.maxhp-b.hp,b.maxhp*dt/bt),c=repBase(b),fr=dh/b.maxhp*.5,pc={};for(const k in c)pc[k]=c[k]*fr;
   if(!afford(p,pc)){if(isHum(u.ow)&&now-(p.rw||-99)>6){p.rw=now;say(u.ow,'Risorse insufficienti per riparare')}u.st='idle';u.tgt=null;break}
   pay(p,pc);b.hp+=dh;u.work=true;if(u.ow===ME&&now>(u.snd||0)){u.snd=now+.7+Math.random()*.3;const v=onScr(u.x,u.y);if(v)S('hammer',v*.7)}if(b.hp>=b.maxhp-.01){b.hp=b.maxhp;if(isHum(u.ow))say(u.ow,BT[b.type].name+' riparata');afterBuild(u,b)}}
  else if(!u.path.length)goTo(u,adjG(b.x,b.y,b.w,b.h),b.x+b.w/2,b.y+b.h/2);break}
 case 'attack':{const e=u.tgt;if(!e||e.dead||!visTo(e,u.ow)){u.tgt=null;u.st='idle';u.sc=0;break}""")
# fine trasloco
R("function onBuilt(b){if(b.ow===ME)S('built');say(b.ow,BT[b.type].name+' completata')}",
  "function onBuilt(b){if(b.ow===ME)S('built');say(b.ow,BT[b.type].name+(b.mvg?' spostata':' completata'));b.mvg=0}")
# animazione
R("act=u.st==='build'?'costruisce'","act=u.st==='build'||u.st==='repair'?'costruisce'")
# comando use: ripara se danneggiato
R("if(e.built<1)setBuild(u,e);else if(e.type==='farm')",
  "if(e.built<1)setBuild(u,e);else if(needRep(e)&&!(BT[e.type].drop&&u.carry>0))setRepair(u,e);else if(e.type==='farm')")
# comandi nuovi
R(""" case 'unq':{const e=ob;""",""" case 'repair':{const e=ob;if(!needRep(e))return;const L=repairers(e,o,us,2);if(!L.length)return 'Nessun villico disponibile';for(const u of L)setRepair(u,e);return}
 case 'moveb':{const e=ob;if(!e||e.built<1||e.type==='tc')return;if(e.queue.length)return 'Prima svuota la coda';if(!validMove(e,cmd.x,cmd.y,o))return 'Qui non si può spostare';const c=movCost(e);if(!afford(p,c))return 'Risorse insufficienti: '+costStr(c);
   pay(p,c);moveB(e,cmd.x,cmd.y);let L=us.filter(u=>u.type==='villager');if(!L.length)L=units.filter(u=>u.ow===o&&u.type==='villager'&&u.st!=='build').sort((a,b)=>dEnt(a,e)-dEnt(b,e)).slice(0,2);for(const u of L)setBuild(u,e);return}
 case 'unq':{const e=ob;""")
# IA: ripara gli edifici danneggiati quando non c'è minaccia
R(""" const threat=units.find(u=>foe(u.ow,o)&&Math.hypot(u.x-cx,u.y-cy)<14);
 if(threat){""",""" const threat=units.find(u=>foe(u.ow,o)&&Math.hypot(u.x-cx,u.y-cy)<14);
 if(!threat&&vill.length>=4){const db=mb.find(b=>needRep(b)&&b.hp<b.maxhp*.75&&!vill.some(v=>v.st==='repair'&&v.tgt===b));if(db&&afford(p,repLeft(db))){const v=vill.filter(v=>v.st!=='build'&&v.st!=='repair').sort((a,c)=>dEnt(a,db)-dEnt(c,db))[0];if(v)setRepair(v,db)}}
 if(threat){""")
# anteprima del trasloco
R("""if(placing&&hover){""","""if(moving&&hover){const b=moving,[fx,fy]=inv(cam.x+hover[0]/Z,cam.y+hover[1]/Z),sz=b.w,x=Math.round(fx-sz/2),y=Math.round(fy-sz/2),ok=!b.dead&&validMove(b,x,y,ME);ctx.globalAlpha=.55;poly([P(x,y),P(x+sz,y),P(x+sz,y+sz),P(x,y+sz)],ok?'#7ec8ff':'#e5533d','#fff');ctx.globalAlpha=1}
 if(placing&&hover){""")
# pannello
R("let sig=s.map(x=>x.id).join(',')+'|'+placing+'|'+p.age;","if(moving&&(moving.dead||moving.built<1))moving=null;let sig=s.map(x=>x.id).join(',')+'|'+placing+'|'+(moving?moving.id:'')+'|'+p.age;")
R("if(placing)btns.push({a:'cancel',l:'Annulla',c:'Tocca la mappa',hi:1});",
  "if(placing||moving)btns.push({a:'cancel',l:'Annulla',c:moving?'Tocca il nuovo posto':'Tocca la mappa',hi:1});")
R("""  if(e.queue.length)btns.push({a:'unq',l:'Annulla coda',c:e.queue.length+' in coda'})}}""",
"""  if(e.queue.length)btns.push({a:'unq',l:'Annulla coda',c:e.queue.length+' in coda'});
  if(e.ow===ME){if(needRep(e)){const c=repLeft(e);btns.push({a:'rep',l:'Ripara',c:costStr(c)||'gratis',no:!afford(p,c)&&!Object.keys(c).some(k=>p.res[k]>=1),ic:'rep'})}if(e.type!=='tc'){const c=movCost(e);btns.push({a:'mvb',l:'Sposta',c:costStr(c),no:!afford(p,c)||e.queue.length>0})}}}}""")
R("sig+='|'+btns.map(b=>b.a+(b.no?0:1)).join(',')","sig+='|'+btns.map(b=>b.a+(b.no?0:1)).join(',')+'|'+(e&&e.kind==='b'&&needRep(e)?'r':'')")
R("(e.built<1?'In costruzione <span id=\"ihp\">'","(e.built<1?(e.mvg?'In trasloco':'In costruzione')+' <span id=\"ihp\">'")
R(""" if(a==='cancel'){placing=null}""",""" if(a==='cancel'){placing=null;moving=null}
 else if(a==='rep'){issue({c:'repair',b:e.id})}
 else if(a==='mvb'){const c=movCost(e);if(e.queue.length){toast('Prima svuota la coda');S('error')}else if(!afford(p,c)){toast('Risorse insufficienti: '+costStr(c));S('error')}else{moving=e;placing=null;toast('Tocca il nuovo posto per: '+bName(e.type,p))}}""")
R("""function tryPlace(fx,fy){""","""function tryMove(fx,fy){const b=moving,sz=b.w,x=Math.round(fx-sz/2),y=Math.round(fy-sz/2);if(b.dead){moving=null;return}
 if(!validMove(b,x,y,ME)){toast('Qui non si può spostare');S('error');return}
 if(issue({c:'moveb',b:b.id,x,y,u:ids(sel.filter(s=>s.kind==='u'&&s.type==='villager'))})){S('place');toast('Trasloco iniziato: i villici rimontano '+bName(b.type,players[ME]))}moving=null;renderPanel(true)}
function tryPlace(fx,fy){""")
R(""" if(placing){if(right)placing=null;else tryPlace(fx,fy);renderPanel(true);return}""",
""" if(moving){if(right)moving=null;else tryMove(fx,fy);renderPanel(true);return}
 if(placing){if(right)placing=null;else tryPlace(fx,fy);renderPanel(true);return}""")
R("if(e.key==='Escape'){placing=null;","if(e.key==='Escape'){placing=null;moving=null;")
# ospite multiplayer: segue lo spostamento degli edifici
R("""  b.ow=a[2];b.hp=a[5];""","""  if(b.x!==a[3]||b.y!==a[4]){for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)if(bAt[j*MW+i]===b)bAt[j*MW+i]=null;b.x=a[3];b.y=a[4];for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)bAt[j*MW+i]=b}
  b.ow=a[2];b.hp=a[5];""")
# build
s=re.sub(r"BETA_N=\d+;","BETA_N=%s;"%build,s,count=1)
open(f,'w',encoding='utf-8').write(s)
print('ok')
