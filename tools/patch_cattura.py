import sys
p=sys.argv[1];s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
assert 'capTick' not in s,'gia applicata'
# soldati umani si fermano accanto a un eroe umano sotto il 10% (multiplayer), salvo ordine ripetuto
rep("  if(dd<=rng+(rng<2?.45:.2)){u.path=[];setDir(u,fdx,fdy);if(u.cd<=0){",
    "  if(dd<=rng+(rng<2?.45:.2)){u.path=[];setDir(u,fdx,fdy);if(capHold(u,e)){u.st='idle';u.sc=.5;u.tgt=null;break}if(u.cd<=0){")
rep("case 'attack':{const e=byId(cmd.t);if(e&&!e.dead&&foe(e.ow,o))for(const u of us)setAttack(u,e);return}",
    "case 'attack':{const e=byId(cmd.t);if(e&&!e.dead&&foe(e.ow,o))for(const u of us){setAttack(u,e);u.kill=e.type==='hero'&&e.kind==='u'&&e.hp<=e.maxhp*.1}return}")
rep("function setAttack(u,e){u.st='attack';u.tgt=e;u.path=[];u.lp=-9}","""function setAttack(u,e){u.st='attack';u.tgt=e;u.path=[];u.lp=-9;u.kill=false}
/* cattura degli eroi (solo multiplayer): eroe nemico sotto il 10%, 3 soldati dello stesso giocatore fermi accanto per 15 s senza colpi */
const CAP_T=15,CAP_N=3,CAP_R=1.8;
const capOn=()=>NET.role==='host'&&NET.started;
function capHold(u,e){return capOn()&&!u.kill&&e.kind==='u'&&e.type==='hero'&&isHum(e.ow)&&isHum(u.ow)&&e.hp<=e.maxhp*.1}
function capTick(dt){if(!capOn()||over)return;for(const h of units){if(h.type!=='hero'||h.dead||!isHum(h.ow)){continue}
 const reset=()=>{if(h.capT>0&&h.capBy!=null){say(h.capBy,'Cattura interrotta');say(h.ow,'Il tuo eroe si è liberato')}h.capT=0;h.cp=0;h.capBy=null;h.capHp=null};
 if(h.hp>h.maxhp*.1){reset();continue}
 const cnt={};for(const u of units)if(!u.dead&&u.type!=='hero'&&UT[u.type].mil&&isHum(u.ow)&&foe(u.ow,h.ow)&&!u.mv&&Math.hypot(u.x-h.x,u.y-h.y)<CAP_R)(cnt[u.ow]=cnt[u.ow]||[]).push(u);
 let by=null,g=null;for(const o in cnt)if(cnt[o].length>=CAP_N&&(!g||cnt[o].length>g.length)){by=+o;g=cnt[o]}
 if(by==null){reset();continue}
 const hit=h.capHp!=null&&h.hp<h.capHp-.01||g.some(u=>u.capHp!=null&&u.hp<u.capHp-.01);
 if(by!==h.capBy||hit){if(hit)reset();h.capBy=by;h.capT=0;say(by,'Stai catturando '+h.hd.n+': resta fermo accanto con 3 soldati per 15 secondi');say(h.ow,'Il tuo eroe sta per essere catturato! Portalo via o colpisci i soldati')}
 h.capHp=h.hp;for(const u of g)u.capHp=u.hp;h.capT+=dt;h.cp=Math.min(1,h.capT/CAP_T);
 if(h.capT>=CAP_T)capture(h,by)}}
function capture(h,by){const from=h.ow,pl=players[from],hm=from===0?profHero(pl.ci):pl.hmsg||null;
 h.dead=true;units.splice(units.indexOf(h),1);sel=sel.filter(x=>x!==h);pl.heroCd=1e9;fxs.push({x:h.x,y:h.y,t:0,k:'ring',r:1.2,dur:1.2,c:'#ffd76a'});
 const m={t:'capt',from,by,civ:pl.ci,n:h.hd.n,hm};applyCap(m);for(const o in NET.conns)csend(NET.conns[o],m)}
function applyCap(m){const P=players[m.by],F=players[m.from];if(!P||!F)return;
 if(ME===m.by){toast('Hai catturato '+m.n+'! La sua carta eroe ora è tua.');S('ageup')}else if(ME===m.from){toast(P.civ.name+' ha catturato il tuo eroe: hai perso la carta.');S('alarm')}else toast(P.civ.name+' ha catturato '+m.n);
 const hm=m.hm;if(!hm||(ME!==m.by&&ME!==m.from))return;
 if(hm.hk==='b'){if(!isI(m.civ,0,CIVS.length-1))return;if(ME===m.by){PROF.cards[m.civ]=true;if(!PROF.active[m.civ])PROF.active[m.civ]='base'}else{delete PROF.cards[m.civ];if(PROF.active[m.civ]==='base')delete PROF.active[m.civ]}}
 else if(hm.hk==='c'){const h=cleanHero(hm.h,true);if(!h)return;if(ME===m.by){if(!PROF.heroes.some(x=>x.id===h.id)&&!(PROF.gone||[]).includes(h.id)){PROF.heroes.push(h);if(!PROF.active[h.civ])PROF.active[h.civ]=h.id}}
  else{const i=PROF.heroes.findIndex(x=>x.id===h.id);if(i>=0){PROF.heroes.splice(i,1);PROF.gone=(PROF.gone||[]).concat(h.id).slice(-200);for(const k in PROF.active)if(PROF.active[k]===h.id)delete PROF.active[k]}}}
 saveProf();try{renderCards()}catch(e){}}""")
# tick sull'host
rep("for(const p of players)if(p.ai&&p.alive)aiTick(p);checkWin();tipTick()}}","for(const p of players)if(p.ai&&p.alive)aiTick(p);checkWin();tipTick()}if(NET.role==='host')capTick(dt)}")
# l'host ricorda la carta eroe di ogni giocatore
rep("G.forEach((c,n)=>{const gp=players[n+1],g=c.info;gp.remote=true;gp.tok=g.tok;gp.hdef=heroFromMsg(g.hero,g.civ)});","G.forEach((c,n)=>{const gp=players[n+1],g=c.info;gp.remote=true;gp.tok=g.tok;gp.hdef=heroFromMsg(g.hero,g.civ);gp.hmsg=g.hero||null});")
# ospite: messaggio di cattura
rep(" if(m.t==='msg'){toast(m.m);return}"," if(m.t==='msg'){toast(m.m);return}\n if(m.t==='capt'){if(players.length&&isI(m.from,0,players.length-1)&&isI(m.by,0,players.length-1)){if(m.from===ME||m.by===ME){}applyCap(m)}return}")
# progresso della cattura nell'istantanea
rep("if(u.type==='hero'){ex=ex||{};ex.hd=u.hd;ex.acd=r2(u.acd||0)}","if(u.type==='hero'){ex=ex||{};ex.hd=u.hd;ex.acd=r2(u.acd||0);if(u.cp)ex.cp=r2(u.cp)}")
rep("for(const k of TMR)u[k]=0;const ex=a[13];","for(const k of TMR)u[k]=0;u.cp=0;const ex=a[13];")
# anello di avanzamento sopra l'eroe
rep(" for(const p of proj){const t=Math.min(1,p.t/.35)"," for(const u of units){if(u.type!=='hero'||!(u.cp>0))continue;if(u.ow!==ME&&!visTo(u,ME))continue;const[x,y]=iso(u.x,u.y);ctx.lineWidth=5;ctx.strokeStyle='#0009';ctx.beginPath();ctx.arc(x,y-78,13,0,7);ctx.stroke();ctx.strokeStyle='#ffd76a';ctx.beginPath();ctx.arc(x,y-78,13,-Math.PI/2,-Math.PI/2+u.cp*Math.PI*2);ctx.stroke();ctx.font='700 13px Rubik,system-ui,sans-serif';ctx.textAlign='center';ctx.fillStyle='#ffd76a';ctx.fillText('⛓',x,y-73)}\n for(const p of proj){const t=Math.min(1,p.t/.35)")
# spiegazione nella scheda Multiplayer
rep("Difficoltà e avversari del computer li sceglie chi crea.</p>","Difficoltà e avversari del computer li sceglie chi crea.</p><p class=\"help\" style=\"margin:6px 0 0\"><b style=\"color:#ffd76a\">Cattura degli eroi</b> (solo in multiplayer): quando un eroe nemico scende sotto il 10% di vita i tuoi soldati smettono di colpirlo. Se 3 tuoi soldati restano fermi accanto a lui per 15 secondi senza subire colpi, lo catturi e la sua carta eroe diventa tua (chi lo perde perde la carta). Ogni colpo azzera il conto. Per finirlo invece di catturarlo, ridai l'ordine di attacco.</p>")
rep("if(u.type==='hero'){u.hp=Math.min(u.maxhp,u.hp+(hasTr(u,'regen')?4.5:1.5)*dt);","if(u.type==='hero'){if(u.capBy==null)u.hp=Math.min(u.maxhp,u.hp+(hasTr(u,'regen')?4.5:1.5)*dt);")
open(p,'w',encoding='utf-8').write(s);print('ok')
