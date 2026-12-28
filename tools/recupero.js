/* RECUPERO inizio — se qualcuno esce, gli altri continuano. Blocco gestito da tools/patch_conquista.py: modifica tools/recupero.js e rilancia lo script.
   Esce qualcuno: la partita si ferma per tutti con "Aspettiamo…" (NET.wl, messaggio 'wa') finché non rientra. "Continua senza" (messaggio 'go', lo può toccare chiunque)
   passa il suo paese al computer, nella stessa squadra; se rientra dopo con lo stesso codice lo riprende.
   Esce chi ospita: il primo ospite ancora collegato (in ordine di giocatore) diventa l'host e apre la stanza "codice-gN" (N = NET.gen);
   gli altri lo cercano lì. Se la rete cade senza saluto ognuno riprova da solo finché non rientra; se nel frattempo un giocatore rimasto solo
   è andato avanti per conto suo, cerca gli altri ogni 20 s per 5 minuti (NET.sk) e si riunisce: vince la stanza con il numero più basso.
   L'host controlla ogni 5 s la registrazione al servizio degli incontri e la rinnova quando qualcuno esce e poi ogni 30 s finché manca (keepRoom), se no chi rientra
   legge "codice non trovato". Un host con il gioco in secondo piano (niente netTick da NET_TO secondi) rifiuta i rientri, così un altro prende il suo posto. L'host manda ogni 2 s un promemoria 'bk' con quello che l'istantanea non dice: ordini delle unità, eroi, codici dei giocatori. */
const roomG=(code,g)=>roomId(code)+(g?'-g'+g:''),pausa=ms=>new Promise(r=>setTimeout(r,ms));
let tBk=0,tKR=0,tKF=0;
/* versione dei messaggi: a partita iniziata si rientra anche con una build diversa se questo numero è uguale. Va aumentato quando cambiano istantanea, comandi o regole del multiplayer */
const NV=7;
function sayAll(m){for(const p of players)if(isHum(p.id))say(p.id,m)}
function toAI(o){const p=players[o];if(!p||p.ai)return;p.remote=false;p.ai=true;p.dv=DIFF[curDiff]||DIFF.normale;p.gm=p.dv.gm;p.next=now+60;p.wave=0}
/* attesa di chi è uscito. L: numeri dei giocatori che mancano. running dipende anche da qui */
const waiting=()=>!!(NET.wl&&NET.wl.length);
function setWait(L){const was=waiting();NET.wl=L;const on=L.length>0&&NET.role!=='local'&&!over;$('#mpWait').hidden=!on;
 if(on){running=false;const n=L.map(o=>players[o].civ.name).join(' e ');$('#mpWT').textContent='Aspettiamo '+n+'…';$('#mpWP').textContent='La partita è ferma per tutti. '+(L.length>1?'Possono':'Può')+' rientrare dalla scheda Multiplayer con il codice '+NET.code+'.';AM.testo()}
 else if(was&&players.length&&!over&&$('#mpLost').hidden)running=$('#pause').hidden}
/* host: chi manca adesso (umani vivi senza collegamento); lo dice a tutti */
function waitUpd(){if(NET.role!=='host'||!NET.started||over)return;const L=players.filter(p=>p.id!==ME&&p.remote&&!p.ai&&p.alive&&!NET.conns[p.id]).map(p=>p.id);
 const s=AM.att(L);setWait(L);for(const o in NET.conns)csend(NET.conns[o],{t:'wa',L,s});tBk=99}
function goOn(){if(AM.on)return;if(NET.role==='guest'){csend(NET.conn,{t:'go'});return}if(NET.role!=='host')return;
 for(const o of (NET.wl||[]).slice()){if(NET.conns[o])continue;toAI(o);sayAll(players[o].civ.name+': ora lo gioca il computer, finché non rientra')}waitUpd()}
const oRef=t=>!t||t.dead?0:t.kind==='r'?['r',t.y*MW+t.x]:[t.kind,t.id];
function netBack(){return{t:'bk',g:NET.gen||0,me:ME,pz:NET.pb==null?-1:NET.pb,
 O:units.map(u=>{const e=u.st==='move'&&u.path.length?u.path[u.path.length-1]:null;return[u.id,u.st,oRef(u.tgt),u.gk||0,u.prev||0,e?[r2(e[0]),r2(e[1])]:0,u.exp?1:0]}),
 Q:players.map(p=>({tok:p.id===ME?myTok():p.tok||'',hm:p.id===ME?profHero(p.ci):p.hmsg||null,c:p.remote&&NET.conns[p.id]?1:0,nx:r2(p.next),wv:p.wave|0,cq:p.cqBy==null?-1:p.cqBy}))}}
/* anche il promemoria parte a differenze, e aspetta se la rete è in affanno (al massimo 6 s) */
function bkSend(c,m,t){if(!c||!c.open||!c.sU||!pronto(c,t)&&t-c.bt<6000)return;c.bt=t;const b={t:'bk',g:m.g,me:m.me,pz:m.pz};if(!c.sO){c.sO=new Map();b.z=1}
 const d=righe(c.sO,m.O),q=JSON.stringify(m.Q);if(d.L.length)b.O=d.L;if(d.X.length)b.X=d.X;if(q!==c.sQ){c.sQ=q;b.Q=m.Q}csend(c,b)}
function netBackAll(){tBk=0;const m=netBack(),t=performance.now();for(const o in NET.conns)bkSend(NET.conns[o],m,t)}
function bkGet(m){if(m.z)NET.bkO=new Map();else if(!NET.bkO||!NET.bk)return;const Q=Array.isArray(m.Q)?m.Q:NET.bk&&NET.bk.Q;if(!Q)return;unisci(NET.bkO,m.O,m.X);NET.bk={g:m.g,me:m.me,pz:m.pz,O:[...NET.bkO.values()],Q}}
const roomsG=(a,b)=>{const L=[];for(let g=a;g<=b;g++)L.push(roomG(NET.code,g));return L};
/* prova a entrare nella prima stanza che risponde tra ids: 'ok' | 'no' (rifiutato, motivo in NET.why) | 'un' (non esiste o è abbandonata) | 'to' (non risponde) | 'net' (io non ho rete).
   side: non tocca il collegamento attuale finché non riesce; pr0: numero della mia stanza, se la sto cercando mentre ospito; kv: rientro veloce */
function tryRoom(ids,ms,rc,side,pr0,kv){return new Promise(res=>{let fin=false;if(!side&&NET.peer){try{NET.peer.destroy()}catch(e){}NET.peer=null}
 /* nome scelto qui: chiederlo al servizio costa un giro in più e può restare appeso a una connessione morta col cambio di rete */
 const pr=new Peer('enc-'+Math.random().toString(36).slice(2,12)+Date.now().toString(36),peerOpts());if(!side)NET.peer=pr;let up=false,cn=null,miss=0;
 const end=r=>{if(fin)return;fin=true;clearTimeout(to);if(r!=='ok'){if(cn)cn.gone=true;if(NET.peer===pr)NET.peer=null;try{pr.destroy()}catch(e){}}res(r)},to=setTimeout(()=>end(up?'to':'net'),ms);
 pr.on('error',e=>{if(e.type!=='peer-unavailable')end(cn?'to':'net');else if(++miss>=ids.length&&!cn)end('un')});
 pr.on('open',()=>{if(up)return;up=true;const bussa=()=>{for(const id of ids){const c=pr.connect(id,{reliable:true,serialization:'json'});
  c.on('open',()=>{if(fin||cn){c.close();return}cn=c;wire(c,m=>{
    if(!fin){if(NET.rc!==rc){end('no');return}if(m.t==='no'){NET.why=m.m;end(m.wk?'un':'no');return}if(m.t==='seats'){NET.why='Il tuo paese ora lo guida un altro giocatore. Torna al menu ed entra con il codice per sceglierne uno.';end('no');return}if(m.t!=='start')return;
     if(side){const v=NET.conn;if(v&&v!==c){v.gone=true;try{v.close()}catch(e){}}for(const o in NET.conns){NET.conns[o].gone=true;try{NET.conns[o].close()}catch(e){}}if(NET.peer)try{NET.peer.destroy()}catch(e){}NET.conns={};NET.role='guest';NET.sk=0}
     NET.peer=pr;NET.conn=c;end('ok')}
    if(NET.conn===c)guestMsg(m)},()=>{end('to');guestLost(c)});
   csend(c,{...helloMsg(),pr:pr0,kv:kv?1:0})})}};bussa();
  /* rientro veloce: chi ospita può non aver sentito, se ha appena cambiato rete anche lui */
  if(kv)for(const q of[2000,4000])setTimeout(()=>{if(!fin&&!cn&&pr.open)bussa()},q)})})}
const helloMsg=()=>({t:'hello',ver:MPV,nv:NV,civ:pick,hero:profHero(pick),bonus:profBonus(false),tok:myTok(),vg:VG.sup()?1:0});
function hostPeer(pr){pr.on('disconnected',()=>{if(NET.peer===pr&&!pr.destroyed)setTimeout(()=>{try{if(NET.peer===pr&&pr.disconnected)pr.reconnect()}catch(e){}},1000)});
 pr.on('connection',c=>{c.on('open',()=>wire(c,m=>hostMsg(c,m),()=>hostLost(c)))})}
/* l'host resta rintracciabile: rinnova la registrazione, o la rifà da capo se la libreria l'ha chiusa. fresh: la registrazione sembra viva ma la rete è appena cambiata */
function keepRoom(fresh){tKR=0;if(fresh||tKF>30)tKF=0;if(!(NET.role==='host'&&NET.started||NET.role==='local'&&NET.solo)||over||!NET.code||!window.Peer)return;const pr=NET.peer;
 try{if(!pr||pr.destroyed){const q=NET.peer=new Peer(roomG(NET.code,NET.gen||0),peerOpts());q.on('error',()=>{});hostPeer(q)}else if(pr.disconnected)pr.reconnect();else if(fresh&&pr.open)pr.disconnect()}catch(e){}}
/* ---- rientro veloce ----
   Quando il telefono passa da Wi-Fi a rete mobile il collegamento muore senza avvisare. Invece di aspettare NET_TO secondi, dopo un breve silenzio l'ospite ne apre un secondo
   mentre il primo è ancora in piedi: se riesce la partita continua da dove era, senza ricaricarla (stessa) e senza fermare gli altri. Chi ospita intanto rinnova la registrazione. */
let tRete=-1e9,tipoRete='';
{const nc=navigator.connection;if(nc&&nc.addEventListener){tipoRete=nc.type||'';nc.addEventListener('change',()=>{const k=nc.type||'';if(k===tipoRete)return;tipoRete=k;tRete=performance.now();if(k!=='none')keepRoom(true)})}}
/* è la stessa partita che ho già in memoria? */
const stessa=m=>!!(NET.started&&players.length&&!over&&!NET.wantFull&&OSP.M&&NET.cfg&&m.me===ME&&(m.g||0)===(NET.gen||0)&&JSON.stringify(m.cfg)===JSON.stringify(NET.cfg));
function silenzio(t,gap){if(!NET.started||over||!players.length)return;if(gap>1000)NET.sv=t;/* il gioco era fermo: prima si aspetta che arrivi qualcosa */
 const z=c=>(t-Math.max(c.last,NET.sv||0))/1000;
 if(NET.role==='guest'){const c=NET.conn;if(c&&!c.gone&&!NET.qk&&!(t<NET.qkN)&&!NET.hold&&!document.hidden&&z(c)>(t-tRete<1e4?1:running?2.5:4.5))netVeloce()}
 else if(NET.role==='host'&&!(t-NET.kr<6000)&&Object.values(NET.conns).some(c=>c&&!c.gone&&z(c)>(running?3.5:4.5))){NET.kr=t;keepRoom(true)}}
async function netVeloce(){NET.qk=true;const g=NET.gen||0,r=await tryRoom(roomsG(g,g),6500,NET.rc,true,undefined,true);NET.qk=false;NET.qkN=performance.now()+(r==='net'?500:r==='ok'?1500:3000);if(NET.qp){NET.qp=false;if(r!=='ok'&&NET.role==='guest'&&NET.started&&!NET.conn&&!over){running=false;netRecover(false)}}}
addEventListener('online',()=>{keepRoom(true);if(NET.role==='guest'&&NET.started&&!NET.conn&&!$('#mpLost').hidden)netRecover(false)});
/* chi ospita ed è rimasto solo senza che nessuno abbia salutato cerca gli altri senza fermare la partita */
const alone=()=>!Object.keys(NET.conns||{}).length;
async function probe(){NET.sp=true;const g=NET.gen||0,rc=NET.rc,ids=roomsG(0,g+3).filter(id=>id!==roomG(NET.code,g));
 const r=await tryRoom(ids,12000,rc,true,g);NET.sp=false;NET.skN=performance.now()+(waiting()?8000:20000);if(r==='ok')toast('Ritrovati gli altri giocatori')}
/* ---- entrare a partita iniziata ----
   Ogni partita ha un codice: in singolo (non Forgia né Resistenza) la stanza si apre alla prima pausa (soloOpen, NET.solo) e la partita resta 'local' finché non entra qualcuno (goHost).
   Chi ha il codice sceglie un paese guidato dal computer (messaggi 'seats' e 'take') e lo prende com'è, nella sua squadra. */
let CFGL=null;/* ultima partita preparata: serve a chi entra dopo */
const live=()=>!!(NET.started||NET.solo)&&players.length>0;
const soloOk=()=>NET.role==='local'&&players.length>1&&!over&&!meDone&&!FG.on&&!RZ.on;
function pzCode(){$('#bNew').textContent=AM.on?'Esci dalla sfida':'Nuova partita';if(AM.on){AM.pausa();return}const b=$('#pzInv'),t=$('#pzCode');const on=NET.role!=='local'||soloOk();t.hidden=!on;b.hidden=!on||!NET.code||(NET.role==='local'&&!NET.solo);if(!on)return;
 t.textContent=NET.role!=='local'||NET.solo?'Codice della partita: '+NET.code:NET.solE?'Per far entrare un amico serve la rete.':'Preparo il codice per gli amici…'}
function soloOpen(){if(!soloOk())return;if(NET.solo){keepRoom();return}if(NET.solP)return;NET.solP=true;NET.solE=false;const rc=NET.rc,code=newCode();
 const ko=()=>{if(NET.rc!==rc)return;NET.solP=false;NET.solE=true;pzCode()};
 loadPeer().then(()=>{if(NET.rc!==rc||!soloOk()){if(NET.rc===rc)NET.solP=false;return}const pr=new Peer(roomId(code),peerOpts());let ok=false;const to=setTimeout(()=>{if(!ok){try{pr.destroy()}catch(e){}ko()}},12000);
  pr.on('error',()=>{if(!ok){clearTimeout(to);try{pr.destroy()}catch(e){}ko()}});
  pr.on('open',()=>{if(ok)return;ok=true;clearTimeout(to);if(NET.rc!==rc||!soloOk()){pr.destroy();if(NET.rc===rc)NET.solP=false;return}NET.solP=false;NET.solo=true;NET.code=code;NET.peer=pr;hostPeer(pr);pzCode()})}).catch(ko)}
setInterval(()=>{if(NET.solo&&NET.role==='local'){if(over||!players.length)return;keepRoom()}},15000);
/* da partita in singolo a partita ospitata */
function goHost(){if(NET.role!=='local')return;Object.assign(NET,{role:'host',started:true,solo:false,conns:{},lob:[],pcs:[],cfg:CFGL,gen:0,wl:[],lt:0,pb:$('#pause').hidden?null:ME});speed=1;$('#bSpd').textContent='x1';$('#bSpd').hidden=true;$('#bSave').hidden=true;mpLast(NET.code)}
/* paesi che si possono prendere: del computer, o di chi è uscito e si sta aspettando */
const freeSeats=()=>players.filter(p=>p.id!==ME&&p.alive&&!NET.conns?.[p.id]&&(p.ai||p.remote)).map(p=>p.id);
/* posto di chi entra: >=0 è suo, -1 deve scegliere, -2 non c'è posto. Suo se è lo stesso telefono, o se si aspetta solo lui e non ci sono paesi del computer */
function seatOf(m){const o=players.findIndex(p=>p.id!==ME&&p.tok&&p.tok===m.tok);if(o>=0)return o;if(AM.on)return -3;const L=freeSeats();return!L.length?-2:L.length===1&&!players[L[0]].ai?L[0]:-1}
const seatMsg=()=>({t:'seats',h:players[ME].ci,L:freeSeats().map(o=>{const p=players[o];return{o,civ:p.ci,age:p.age,al:foe(o,ME)?0:1,n:units.filter(u=>u.ow===o).length}})});
/* mette il collegamento c al posto o e gli manda la partita */
function seatIn(c,o,m){if(NET.role==='local')goHost();if(NET.sp)NET.rc++;NET.sk=0;const p=players[o],nuovo=p.tok!==m.tok;if(nuovo){p.tok=String(m.tok||'').slice(0,40);p.hdef=AM.on?null:heroFromMsg(m.hero,p.ci);p.hmsg=m.hero||null}
 const old=NET.conns[o];if(old&&old!==c){old.gone=true;try{old.close()}catch(e){}}c.o=o;c.info={...m,civ:p.ci};NET.conns[o]=c;p.remote=true;p.ai=false;p.gm=1;
 csend(c,{t:'start',cfg:NET.cfg,me:o,g:NET.gen||0,re:1});seatFull(c);waitUpd();if(nuovo||!old)sayAll(p.civ.name+(nuovo?': è entrato un amico':' è rientrato in partita'));if(NET.role==='host'&&!$('#pause').hidden)pzCode()}
/* tutta la partita a chi è appena entrato, o ha appena finito di caricare la mappa */
function seatFull(c){c.rgi=0;c.notes=[];snapSend(c,true);if(!$('#pause').hidden)csend(c,{t:'pause',on:true});if(waiting())csend(c,{t:'wa',L:NET.wl,s:AM.att(NET.wl)})}
/* ospite: elenco dei paesi da prendere, nella scheda Multiplayer */
function seatPick(m){const L=(Array.isArray(m.L)?m.L:[]).filter(q=>q&&isI(q.o,0,6)&&isI(q.civ,0,CIVS.length-1)),h=isI(m.h,0,CIVS.length-1)?CIVS[m.h].name:'chi ospita';
 mpStatus('Lo prendi com\'è adesso, nella sua squadra.');$('#mpGo').hidden=true;
 $('#mpRoom').innerHTML='<p style="margin:6px 0"><b>La partita è già iniziata: scegli il paese da guidare</b></p>'+L.map(q=>`<button class="pr seat" data-seat="${q.o}"><i class="em" style="${emSt(q.civ,34)}"></i><div><b>${CIVS[q.civ].name}</b><span>${q.al?'Alleato':'Avversario'} di ${esc(h)} · ${EP[Math.max(1,Math.min(EP.length,q.age|0))-1].n} · ${q.n|0} unità</span></div></button>`).join('');$('#mpRoom').scrollIntoView({block:'center'})}
/* esce chi aveva messo in pausa: gli altri ripartono */
function unpause(o){if(NET.pb!==o)return;NET.pb=null;if($('#pause').hidden)return;setPause(false,true);for(const k in NET.conns)csend(NET.conns[k],{t:'pause',on:false})}
/* ultima stanza, per il tasto "Rientra nella partita" (3 ore) */
function mpLast(v){try{if(v===undefined){const q=JSON.parse(localStorage.getItem(KP+'mpult')||'null');return q&&/^[A-Z0-9]{6}$/.test(q.c)&&Date.now()-q.t<108e5?q:null}
 if(v)localStorage.setItem(KP+'mpult',JSON.stringify({c:v,t:Date.now()}));else localStorage.removeItem(KP+'mpult')}catch(e){}backBtn();return null}
function backBtn(){const q=mpLast(),b=$('#mpBack');b.hidden=!q;if(q)b.textContent='Rientra nella partita '+q.c}
/* apre la stanza dell'erede: 'ok' | 'dup' (l'ha già aperta un altro) | 'net' */
function heirOpen(){return new Promise(res=>{let fin=false;if(NET.peer)try{NET.peer.destroy()}catch(e){}
 const pr=NET.peer=new Peer(roomG(NET.code,(NET.gen||0)+1),peerOpts()),end=r=>{if(fin)return;fin=true;clearTimeout(to);if(r!=='ok'){if(NET.peer===pr)NET.peer=null;try{pr.destroy()}catch(e){}}res(r)},to=setTimeout(()=>end('net'),8000);
 pr.on('open',()=>end('ok'));pr.on('error',e=>end(e.type==='unavailable-id'?'dup':'net'));hostPeer(pr)})}
function lostBox(t){$('#mpLT').textContent=t+' Codice della stanza: '+NET.code+'.';$('#mpL1').textContent='Riprova ora';$('#mpL1').hidden=false;$('#mpL2').textContent='Torna al menu';$('#mpLost').hidden=false;
 $('#mpL1').onclick=()=>netRecover(false);$('#mpL2').onclick=()=>{netLeave();if(AM.on){AM.via();return}if(!meDone)commitMatch(null);$('#pause').hidden=true;$('#end').hidden=true;$('#menu').hidden=false;renderProf();backBtn()}}
/* ospite rimasto senza host: riprova da solo finché non rientra, non diventa host o il giocatore non torna al menu. bye: l'host ha detto che esce, quindi è inutile cercarlo ancora */
async function netRecover(bye){if(AM.on){AM.cerca(bye);return}setWait([]);running=false;const rc=NET.rc=(NET.rc||0)+1,ok=()=>NET.rc===rc&&NET.role==='guest'&&players.length&&!over,g=NET.gen||0,bk=NET.bk;
 lostBox(bye?'Chi ospitava è uscito: la partita riprende tra poco…':'Collegamento perso: provo a riprendere la partita…');
 /* true = finito (rientrato, rifiutato o annullato) */
 const go=async(a,b)=>{while(document.hidden){await pausa(500);if(!ok())return true}
  const r=await tryRoom(roomsG(a,b),12000,rc);if(r==='ok'||!ok())return true;
  if(r==='no'){lostBox(NET.why||'Non è possibile rientrare.');return true}
  if(r==='net')lostBox('Sembra che tu sia senza rete: rientro da solo appena torna.');else if(!bye)lostBox('Collegamento perso: provo a riprendere la partita…');
  last=r;await pausa(1500);return!ok()};let last='';
 for(;;){
  if(!bye)for(let un=0,to=0;un<2&&to<2;){if(await go(g,g+3))return;if(last==='un')un++;else if(last==='to')to++}
  const L=bk?bk.Q.map((q,o)=>q.c?o:-1).filter(o=>o>=0):[];if(!L.includes(ME))L.push(ME);
  for(const o of L){
   if(o===ME){const r=await heirOpen();if(!ok())return;if(r==='ok'||(r==='net'&&bye)){netPromote(bye);return}}
   const t0=performance.now(),mx=o===ME?6000:14000;
   while(performance.now()-t0<mx)if(await go(g+1,g+3))return;
   if(o===ME)break}
  bye=false}}
/* da ospite a host: riparte dall'ultima istantanea più gli ordini del promemoria */
function netPromote(bye){const bk=NET.bk||{O:[],Q:[],me:0},old=players[bk.me];
 Object.assign(NET,{role:'host',gen:(NET.gen||0)+1,conn:null,conns:{},lob:[],pcs:[],started:true,rc:(NET.rc||0)+1,lt:0,sp:false,pb:bk.pz>=0?bk.pz:null,sk:bye?0:performance.now()+300000,skN:performance.now()+15000});
 nextId=1000+Math.max(nextId,...units.map(u=>u.id),...blds.map(b=>b.id));sched=[];
 players.forEach((p,o)=>{const q=bk.Q[o]||{};p.cqBy=q.cq>=0?q.cq:null;p.next=q.nx||now+60;p.wave=q.wv|0;if(o===ME){p.ai=false;p.remote=false;return}
  p.tok=q.tok||'';p.hmsg=q.hm||null;p.hdef=heroFromMsg(q.hm,p.ci);if(p.ai)return;if(p.alive)p.remote=true;else toAI(o)});
 for(const b of blds){b.cd=0;b.worker=null;for(const q of b.queue)if(q.type==='age')q.c=(AGEC[players[b.ow].age]||{cost:{}}).cost}
 const um=new Map(units.map(u=>[u.id,u])),bm=new Map(blds.map(b=>[b.id,b])),ref=a=>!a?null:a[0]==='r'?resAt[a[1]]||null:(a[0]==='u'?um:bm).get(a[1])||null,O=new Map(bk.O.map(a=>[a[0],a]));
 for(const u of units){if(u.tx!=null){u.x=u.tx;u.y=u.ty}u.it=1;Object.assign(u,{path:[],lp:-9,cd:0,sc:0,tgt:null,prev:null,st:'idle',exT:null,exc:0});if(u.type==='hero')u.hi=players[u.ow].ci}
 for(const u of units){const a=O.get(u.id);if(!a)continue;const s=a[1],t=ref(a[2]);u.gk=a[3]||null;u.prev=a[4]||null;u.exp=a[6]?1:0;
  if(s==='move'){if(a[5])moveU(u,a[5][0],a[5][1])}
  else if(s==='farm'){if(t)setFarm(u,t)}
  else if(s==='attack'||s==='build'||s==='repair'){if(t&&(s!=='attack'||foe(t.ow,u.ow))){u.st=s;u.tgt=t}}
  else{u.st=s;u.tgt=t}}
 $('#mpLost').hidden=true;if(NET.pb!=null&&NET.pb!==ME&&!(players[NET.pb]&&players[NET.pb].remote)){NET.pb=null;$('#pause').hidden=true}running=$('#pause').hidden;waitUpd();renderPanel(true);
 toast((old&&old.civ?old.civ.name:'Chi ospitava')+' è uscito: ora la partita la ospiti tu')}
/* l'host si è svegliato dopo una sospensione (telefono bloccato, altra app): se gli altri sono andati avanti senza di lui rientra da ospite, se no riprende a ospitare */
async function hostWoke(){if(NET.wk)return;NET.wk=true;const rc=NET.rc=(NET.rc||0)+1,run=running;running=false;
 for(const o in NET.conns){const c=NET.conns[o];c.gone=true;try{c.close()}catch(e){}}NET.conns={};
 const g=NET.gen||0,r=await tryRoom(roomsG(g+1,g+3),9000,rc,true);NET.wk=false;if(r==='ok'||NET.rc!==rc||NET.role!=='host')return;
 keepRoom(true);NET.sk=performance.now()+300000;NET.skN=performance.now()+20000;
 if(run&&$('#pause').hidden)running=true;waitUpd()}
/* RECUPERO fine */
