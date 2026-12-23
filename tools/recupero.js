/* RECUPERO inizio — se qualcuno esce, gli altri continuano. Blocco gestito da tools/patch_conquista.py: modifica tools/recupero.js e rilancia lo script.
   Esce un ospite: il suo paese passa subito al computer; se rientra con lo stesso codice lo riprende.
   Esce chi ospita: il primo ospite ancora collegato (in ordine di giocatore) diventa l'host e apre la stanza "codice-gN" (N = NET.gen);
   gli altri lo cercano lì. L'host manda ogni 2 s un promemoria 'bk' con quello che l'istantanea non dice: ordini delle unità, eroi, codici dei giocatori. */
const roomG=(code,g)=>roomId(code)+(g?'-g'+g:''),pausa=ms=>new Promise(r=>setTimeout(r,ms));
let tBk=0;
function sayAll(m){for(const p of players)if(isHum(p.id))say(p.id,m)}
function toAI(o){const p=players[o];if(!p||p.ai)return;p.remote=false;p.ai=true;p.grace=0;p.dv=DIFF[curDiff]||DIFF.normale;p.gm=p.dv.gm;p.next=now+60;p.wave=0}
const oRef=t=>!t||t.dead?0:t.kind==='r'?['r',t.y*MW+t.x]:[t.kind,t.id];
function netBack(){return{t:'bk',g:NET.gen||0,me:ME,
 O:units.map(u=>{const e=u.st==='move'&&u.path.length?u.path[u.path.length-1]:null;return[u.id,u.st,oRef(u.tgt),u.gk||0,u.prev||0,e?[r2(e[0]),r2(e[1])]:0,u.exp?1:0]}),
 Q:players.map(p=>({tok:p.id===ME?myTok():p.tok||'',hm:p.id===ME?profHero(p.ci):p.hmsg||null,c:p.remote&&NET.conns[p.id]?1:0,nx:r2(p.next),wv:p.wave|0,cq:p.cqBy==null?-1:p.cqBy}))}}
function netBackAll(){tBk=0;const m=netBack();for(const o in NET.conns)csend(NET.conns[o],m)}
/* prova a entrare in una stanza: 'ok' | 'no' (rifiutato) | 'un' (non esiste) | 'to' (non risponde) | 'net' (io non ho rete). side: non tocca il collegamento attuale finché non riesce */
function tryRoom(id,ms,rc,side){return new Promise(res=>{let fin=false;if(!side&&NET.peer){try{NET.peer.destroy()}catch(e){}NET.peer=null}
 const pr=new Peer(peerOpts());if(!side)NET.peer=pr;let up=false,cn=null;
 const end=r=>{if(fin)return;fin=true;clearTimeout(to);if(r!=='ok'){if(cn)cn.gone=true;if(NET.peer===pr)NET.peer=null;try{pr.destroy()}catch(e){}}res(r)},to=setTimeout(()=>end(up?'to':'net'),ms);
 pr.on('error',e=>end(e.type==='peer-unavailable'?'un':'net'));
 pr.on('open',()=>{up=true;const c=cn=pr.connect(id,{reliable:true,serialization:'json'});
  c.on('open',()=>{if(fin)return;wire(c,m=>{
    if(!fin){if(NET.rc!==rc||m.t==='no'){end('no');return}if(m.t!=='start')return;
     if(side){for(const o in NET.conns){NET.conns[o].gone=true;try{NET.conns[o].close()}catch(e){}}if(NET.peer)try{NET.peer.destroy()}catch(e){}NET.conns={};NET.role='guest'}
     NET.peer=pr;NET.conn=c;end('ok')}
    if(NET.conn===c)guestMsg(m)},()=>{end('to');guestLost(c)});
   csend(c,{t:'hello',ver:MPV,civ:pick,hero:profHero(pick),bonus:profBonus(false),tok:myTok()})})})})}
function hostPeer(pr){pr.on('disconnected',()=>{if(NET.peer===pr&&!pr.destroyed)setTimeout(()=>{try{pr.reconnect()}catch(e){}},1000)});
 pr.on('connection',c=>{c.on('open',()=>wire(c,m=>hostMsg(c,m),()=>hostLost(c)))})}
/* apre la stanza dell'erede: 'ok' | 'dup' (l'ha già aperta un altro) | 'net' */
function heirOpen(){return new Promise(res=>{let fin=false;if(NET.peer)try{NET.peer.destroy()}catch(e){}
 const pr=NET.peer=new Peer(roomG(NET.code,(NET.gen||0)+1),peerOpts()),end=r=>{if(fin)return;fin=true;clearTimeout(to);if(r!=='ok'){if(NET.peer===pr)NET.peer=null;try{pr.destroy()}catch(e){}}res(r)},to=setTimeout(()=>end('net'),8000);
 pr.on('open',()=>end('ok'));pr.on('error',e=>end(e.type==='unavailable-id'?'dup':'net'));hostPeer(pr)})}
function lostBox(t,btn){$('#mpLT').textContent=t;$('#mpL1').textContent='Riprova';$('#mpL1').hidden=!btn;$('#mpL2').textContent='Torna al menu';$('#mpLost').hidden=false;
 $('#mpL1').onclick=()=>netRecover(false);$('#mpL2').onclick=()=>{netLeave();if(!meDone)commitMatch(null);$('#pause').hidden=true;$('#end').hidden=true;$('#menu').hidden=false;renderProf()}}
/* ospite rimasto senza host. bye: l'host ha detto che esce, quindi è inutile cercarlo ancora */
async function netRecover(bye){const rc=NET.rc=(NET.rc||0)+1,ok=()=>NET.rc===rc&&NET.role==='guest'&&players.length&&!over,g=NET.gen||0,bk=NET.bk;
 lostBox(bye?'Chi ospitava è uscito: la partita riprende tra poco…':'Collegamento perso: provo a riprendere la partita…');let net=false;
 const go=async(id,ms)=>{const r=await tryRoom(id,ms,rc);if(r!=='net')net=true;return r};
 if(!bye)for(let k=0;k<2;k++){if(await go(roomG(NET.code,g),5000)==='ok'||!ok())return;await pausa(600);if(!ok())return}
 const L=bk?bk.Q.map((q,o)=>q.c?o:-1).filter(o=>o>=0):[];if(!L.includes(ME))L.push(ME);
 for(const o of L){
  if(o===ME){const r=await heirOpen();if(!ok())return;if(r==='ok'||(r==='net'&&bye)){netPromote();return}if(r==='net')break;net=true}
  const t0=performance.now(),mx=o===ME?6000:14000;
  while(performance.now()-t0<mx){if(await go(roomG(NET.code,g+1),5000)==='ok'||!ok())return;await pausa(700);if(!ok())return}
  if(o===ME)break}
 lostBox(net?'Non riesco a ritrovare gli altri giocatori.':'Sembra che tu sia senza rete. Controlla la connessione e tocca Riprova.',true)}
/* da ospite a host: riparte dall'ultima istantanea più gli ordini del promemoria */
function netPromote(){const bk=NET.bk||{O:[],Q:[],me:0},old=players[bk.me];
 Object.assign(NET,{role:'host',gen:(NET.gen||0)+1,conn:null,conns:{},lob:[],pcs:[],started:true,rc:(NET.rc||0)+1,lt:0});
 nextId=1000+Math.max(nextId,...units.map(u=>u.id),...blds.map(b=>b.id));sched=[];
 players.forEach((p,o)=>{const q=bk.Q[o]||{};p.cqBy=q.cq>=0?q.cq:null;p.next=q.nx||now+60;p.wave=q.wv|0;if(o===ME){p.ai=false;p.remote=false;return}
  p.tok=q.tok||'';p.hmsg=q.hm||null;p.hdef=heroFromMsg(q.hm,p.ci);if(p.ai)return;if(q.c&&o!==bk.me){p.remote=true;p.grace=now+25}else toAI(o)});
 for(const b of blds){b.cd=0;b.worker=null;for(const q of b.queue)if(q.type==='age')q.c=(AGEC[players[b.ow].age]||{cost:{}}).cost}
 const um=new Map(units.map(u=>[u.id,u])),bm=new Map(blds.map(b=>[b.id,b])),ref=a=>!a?null:a[0]==='r'?resAt[a[1]]||null:(a[0]==='u'?um:bm).get(a[1])||null,O=new Map(bk.O.map(a=>[a[0],a]));
 for(const u of units){if(u.tx!=null){u.x=u.tx;u.y=u.ty}u.it=1;Object.assign(u,{path:[],lp:-9,cd:0,sc:0,tgt:null,prev:null,st:'idle',exT:null,exc:0});if(u.type==='hero')u.hi=players[u.ow].ci}
 for(const u of units){const a=O.get(u.id);if(!a)continue;const s=a[1],t=ref(a[2]);u.gk=a[3]||null;u.prev=a[4]||null;u.exp=a[6]?1:0;
  if(s==='move'){if(a[5])moveU(u,a[5][0],a[5][1])}
  else if(s==='farm'){if(t)setFarm(u,t)}
  else if(s==='attack'||s==='build'||s==='repair'){if(t&&(s!=='attack'||foe(t.ow,u.ow))){u.st=s;u.tgt=t}}
  else{u.st=s;u.tgt=t}}
 $('#mpLost').hidden=true;running=$('#pause').hidden;tBk=99;renderPanel(true);
 toast((old&&old.civ?old.civ.name:'Chi ospitava')+' è uscito: la partita continua, il suo paese passa al computer')}
/* l'host si è svegliato dopo una sospensione (telefono bloccato, altra app): se gli altri sono andati avanti senza di lui rientra da ospite, se no riprende a ospitare */
async function hostWoke(){if(NET.wk)return;NET.wk=true;const rc=NET.rc=(NET.rc||0)+1,run=running;running=false;
 for(const o in NET.conns){const c=NET.conns[o];c.gone=true;try{c.close()}catch(e){}}NET.conns={};
 const r=await tryRoom(roomG(NET.code,(NET.gen||0)+1),5000,rc,true);NET.wk=false;if(r==='ok'||NET.rc!==rc||NET.role!=='host')return;
 for(const p of players)if(p.remote)p.grace=now+12;if(run&&$('#pause').hidden)running=true}
/* RECUPERO fine */
