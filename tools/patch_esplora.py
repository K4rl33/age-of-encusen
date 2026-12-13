"""Tasto Esplora per le unita' selezionate. Uso: python tools/patch_esplora.py <cartella> (alpha, beta o .)"""
import sys,io
f=sys.argv[1].rstrip('/')+'/index.html'
s=io.open(f,encoding='utf-8').read()
if '/* ESPLORA */' in s: print('gia applicata');sys.exit()
def rep(a,b):
    global s
    assert s.count(a)==1,('trovato %d volte: '%s.count(a))+a[:80]
    s=s.replace(a,b)
# 1. pulsante nella scheda delle unita'
rep("btns.push({a:'stop',l:'Fermi',c:'interrompi'})}",
    "{const ex=s.some(x=>x.ow===ME&&x.exp);btns.push({a:'expl',l:'Esplora',c:ex?'in esplorazione':'scopri la mappa',hi:ex})}btns.push({a:'stop',l:'Fermi',c:'interrompi'})}")
rep("sig+='|'+btns.map(b=>b.a+(b.no?0:1)).join(',')","sig+='|'+btns.map(b=>b.a+(b.no?0:1)+(b.hi?1:0)).join(',')")
# 2. tocco sul pulsante
rep(" else if(a==='stop'){issue({c:'stop',u:ids(sel.filter(u=>u.kind==='u'))})}",
    " else if(a==='stop'){issue({c:'stop',u:ids(sel.filter(u=>u.kind==='u'))})}\n else if(a==='expl'){const us=sel.filter(u=>u.kind==='u'&&u.ow===ME);if(us.length&&issue({c:'explore',u:ids(us)})){S('click');toast(us.length>1?'Esplorano la nebbia finché non dai un altro ordine':'Esplora la nebbia finché non dai un altro ordine')}}")
# 3. comando: qualsiasi altro ordine ferma l'esplorazione
rep(" const us=(cmd.u?[].concat(cmd.u):[]).map(byId).filter(u=>u&&u.kind==='u'&&u.ow===o&&!u.dead);\n",
    " const us=(cmd.u?[].concat(cmd.u):[]).map(byId).filter(u=>u&&u.kind==='u'&&u.ow===o&&!u.dead);\n if(cmd.c!=='explore'&&cmd.c!=='ability')for(const u of us)u.exp=0;\n")
rep(" case 'stop':for(const u of us){u.st='idle';u.path=[];u.tgt=null}return;",
    " case 'stop':for(const u of us){u.st='idle';u.path=[];u.tgt=null}return;\n case 'explore':for(const u of us){u.exp=1;u.exT=null;u.exc=0;u.st='idle';u.path=[];u.tgt=null;u.prev=null}return;")
# 4. ogni unita' in esplorazione sceglie da sola la prossima zona nella nebbia
rep(" if(u.type==='villager'){if(u.mv||u.work||",
    " if(u.exp)expTick(u,dt);\n if(u.type==='villager'){if(u.mv||u.work||")
rep("function spawnFrom(b,type){",
r"""/* ESPLORA */
function exGrid(o){if(o===ME)return vis;const p=players[o];if(!p.exg){p.exg=new Uint8Array(N);for(const u of units)if(u.ow===o)exMark(p.exg,u.x,u.y,sightOf(u));for(const b of blds)if(b.ow===o)exMark(p.exg,b.x+b.w/2,b.y+b.h/2,sightOf(b))}return p.exg}
function exMark(g,x,y,r){const r2=r*r;for(let j=Math.max(0,Math.floor(y-r));j<=Math.min(MH-1,Math.ceil(y+r));j++)for(let i=Math.max(0,Math.floor(x-r));i<=Math.min(MW-1,Math.ceil(x+r));i++){const dx=i+.5-x,dy=j+.5-y;if(dx*dx+dy*dy<=r2&&!g[j*MW+i])g[j*MW+i]=1}}
function expTick(u,dt){u.exc=(u.exc||0)-dt;if(u.exc>0)return;u.exc=.4;const g=exGrid(u.ow);if(g!==vis)exMark(g,u.x,u.y,sightOf(u));
 if(u.st==='attack'&&u.tgt&&u.tgt.kind==='b'){u.st='idle';u.tgt=null;u.path=[]}
 if(u.st!=='idle'&&u.st!=='move')return;
 if(UT[u.type].mil&&u.st==='move'){const e=findEnemy(u.x,u.y,u.ow,sightOf(u),false);if(e){setAttack(u,e);return}}
 const t=u.exT;if(u.st==='move'&&u.path.length&&t&&!g[t[1]*MW+t[0]])return;
 const q=expPick(u,g);if(!q){u.exp=0;u.exT=null;if(u.st==='move'&&!u.path.length)u.st='idle';say(u.ow,'Non c\'è altro da esplorare qui');return}
 u.exT=q;moveU(u,q[0]+.5,q[1]+.5);if(!u.path.length)(u.exS||(u.exS={}))[q[1]*MW+q[0]]=1}
function expPick(u,g){const si=Math.max(0,Math.min(MW-1,u.x|0)),sj=Math.max(0,Math.min(MH-1,u.y|0)),dist=new Int16Array(N).fill(-1),Q=new Int32Array(N);let h=0,n=0;const s0=sj*MW+si;dist[s0]=0;Q[n++]=s0;const C=[];
 while(h<n&&C.length<240){const k=Q[h++],i=k%MW,j=(k/MW)|0;for(let dj=-1;dj<=1;dj++)for(let di=-1;di<=1;di++){if(!di&&!dj)continue;const a=i+di,b=j+dj;if(!pas(a,b))continue;if(di&&dj&&(!pas(i+di,j)||!pas(i,j+dj)))continue;const kk=b*MW+a;if(dist[kk]>=0)continue;dist[kk]=dist[k]+1;Q[n++]=kk;if(!g[kk]&&!(u.exS&&u.exS[kk]))C.push(kk)}}
 if(!C.length)return null;const oth=units.filter(x=>x!==u&&!x.dead&&x.ow===u.ow&&x.exp&&x.exT),hx=u.exT?u.exT[0]+.5-u.x:0,hy=u.exT?u.exT[1]+.5-u.y:0,hl=Math.hypot(hx,hy)||1;let best=null,bs=1e9;
 for(const k of C){const i=k%MW,j=(k/MW)|0;let sc=dist[k];for(const x of oth){const d=Math.hypot(x.exT[0]-i,x.exT[1]-j);if(d<12)sc+=(12-d)*2}if(u.exT){const dx=i+.5-u.x,dy=j+.5-u.y,dl=Math.hypot(dx,dy)||1;sc-=(dx*hx+dy*hy)/(dl*hl)*3}if(sc<bs){bs=sc;best=[i,j]}}return best}
function spawnFrom(b,type){""")
io.open(f,'w',encoding='utf-8',newline='').write(s)
print('ok',f)
