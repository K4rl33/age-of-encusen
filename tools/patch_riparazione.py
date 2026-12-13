"""Riparazione: al massimo 2 villici per edificio con il tasto Ripara (prima ogni tocco ne mandava altri 2),
preferendo quelli liberi; finita la riparazione (o senza risorse) i villici tornano al lavoro di prima.
Uso: python tools/patch_riparazione.py <cartella>   (es. alpha, beta o .)"""
import sys,io,os
p=os.path.join(sys.argv[1],'index.html');s=io.open(p,encoding='utf-8',newline='').read()
if '/*RIP2*/' in s: print('gia applicata',p);sys.exit()
R=[
("function setRepair(u,b){u.st='repair';u.tgt=b;u.path=[];u.lp=-9}",
 "/*RIP2*/function setRepair(u,b){if(u.st!=='repair')u.rj={st:u.st,tgt:u.tgt,gk:u.gk,prev:u.prev};u.st='repair';u.tgt=b;u.path=[];u.lp=-9}\n"
 "function backToWork(u){const j=u.rj;u.rj=null;if(!j)return false;const w=j.st==='ret'?j.prev:j.st;"
 "if(w==='gather'){const r=j.tgt&&!j.tgt.dead&&j.tgt.kind==='r'&&j.tgt.amt>0?j.tgt:j.gk?nearestRes(u.x,u.y,j.gk,14):null;if(r){setGather(u,r);return true}}"
 "if(w==='farm'){const f=j.tgt;if(f&&!f.dead&&f.kind==='b'&&f.type==='farm'&&f.built>=1&&(!f.worker||f.worker.dead||f.worker.tgt!==f||f.worker===u)){setFarm(u,f);return true}}return false}"),
("function repairers(b,o,us,n){let L=us&&us.length?us.filter(u=>u.type==='villager'):units.filter(u=>u.ow===o&&u.type==='villager'&&!u.dead&&!(u.st==='repair'&&u.tgt===b)&&u.st!=='build').sort((a,c)=>dEnt(a,b)-dEnt(c,b)).slice(0,n);return L}",
 "function repairers(b,o,us,n){const k=u=>dEnt(u,b)-(u.st==='idle'?8:0);let L=us&&us.length?us.filter(u=>u.type==='villager'):n<=0?[]:units.filter(u=>u.ow===o&&u.type==='villager'&&!u.dead&&!(u.st==='repair'&&u.tgt===b)&&u.st!=='build').sort((a,c)=>k(a)-k(c)).slice(0,n);return L}"),
("const L=repairers(e,o,us,2);if(!L.length)return 'Nessun villico disponibile';for(const u of L)setRepair(u,e);return}",
 "const busy=units.filter(u=>u.ow===o&&!u.dead&&u.st==='repair'&&u.tgt===e).length;if(!us.length&&busy>=2)return 'Già 2 villici la stanno riparando';const L=repairers(e,o,us,2-busy);if(!L.length)return 'Nessun villico disponibile';for(const u of L)setRepair(u,e);return}"),
("function afterBuild(u,b){",
 "function afterBuild(u,b){if(u.st==='repair'&&u.rj&&backToWork(u))return;"),
("say(u.ow,'Risorse insufficienti per riparare')}u.st='idle';u.tgt=null;break}",
 "say(u.ow,'Risorse insufficienti per riparare')}if(!backToWork(u)){u.st='idle';u.tgt=null}break}"),
]
for a,b in R:
  n=s.count(a)
  if n!=1: sys.exit('non trovato (%d): %s'%(n,a[:70]))
  s=s.replace(a,b)
io.open(p,'w',encoding='utf-8',newline='').write(s);print('ok',p)
