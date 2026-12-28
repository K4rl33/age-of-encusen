/* RETE inizio — aggiornamenti leggeri dall'host agli ospiti. Blocco gestito da tools/patch_rete.py: modifica tools/rete.js e rilancia lo script.
   L'istantanea completa parte solo quando uno entra (full); poi ogni SNAP_DT secondi va solo ciò che è cambiato rispetto a quello già spedito a quel collegamento:
   righe [id, maschera dei campi, valori…] in P, U e B, id spariti in XU e XB. Il canale è ordinato e affidabile, quindi l'ospite ricostruisce le righe intere (srotola).
   L'ospite conferma ogni istantanea ('k'): se le conferme tardano l'host aspetta invece di accumulare aggiornamenti in coda (pronto), così il ritardo non cresce mai.
   L'ospite muove le unità su un orologio appena indietro rispetto agli arrivi (OSP.r), quanto basta a coprire le irregolarità della rete: niente scatti. */
const uguali=(a,b)=>a===b||(!!a&&!!b&&typeof a==='object'&&typeof b==='object'&&JSON.stringify(a)===JSON.stringify(b));
/* quantità portata: all'ospite serve sapere se c'è qualcosa e il numero intero */
const intero=v=>v>0&&v<1?.5:Math.floor(+v||0);
/* host: righe di adesso (r[0] = id) contro quelle già spedite (gia: id → riga) */
function righe(gia,R){const L=[],vivi=new Set();
 for(const r of R){const p=gia.get(r[0]),n=Math.max(r.length,p?p.length:0),v=[];let m=0;vivi.add(r[0]);
  for(let i=1;i<n;i++){const a=r[i]===undefined?0:r[i];if(!p||!uguali(a,p[i]===undefined?0:p[i])){m|=1<<i;v.push(a)}}
  if(m){L.push([r[0],m,...v]);gia.set(r[0],r)}}
 const X=[];for(const id of gia.keys())if(!vivi.has(id)){X.push(id);gia.delete(id)}return{L,X}}
/* ospite: aggiorna le righe intere M con quelle arrivate */
function unisci(M,L,X){for(const a of L||[]){let r=M.get(a[0]);if(!r)M.set(a[0],r=[a[0]]);for(let i=1,j=2;i<31;i++)if(a[1]>>i&1)r[i]=a[j++]}for(const id of X||[])M.delete(id)}
/* lo stato di adesso, uguale per tutti gli ospiti */
const snapT=()=>({U:units.map(snapU),B:blds.map(snapB),D:typeof rdPack==='function'?rdPack:null,
 P:players.map((p,o)=>[o,Math.floor(p.res.food),Math.floor(p.res.wood),Math.floor(p.res.gold),Math.floor(p.res.stone),p.age,p.alive?1:0,r2(p.heroCd),p.ai?1:0]),
 R:res.filter(r=>r.amt<r.max).map(r=>[r.y*MW+r.x,Math.ceil(r.amt)])});
/* istantanea per il collegamento c (full: tutto, anche risorse esaurite e resti dall'inizio) */
function netSnap(c,full,T){T=T||snapT();c=c||{};if(!c.sU)full=true;
 if(full)Object.assign(c,{sU:new Map(),sB:new Map(),sP:new Map(),sR:new Map(),sD:new Map(),sO:null,sQ:null,vs:new WeakSet(),fl:[],att:false});
 const s={t:'s',n:r2(now),q:c.sq=(c.sq||0)+1};if(full){s.full=1;s.RK=res.filter(r=>!r.dead).map(r=>r.y*MW+r.x)}
 for(const k of['P','U','B']){const d=righe(c['s'+k],T[k]);if(d.L.length)s[k]=d.L;if(d.X.length)s['X'+k]=d.X}
 const R=T.R.filter(a=>c.sR.get(a[0])!==a[1]);if(R.length){for(const a of R)c.sR.set(a[0],a[1]);s.RA=R}
 if(T.D&&(full||c.rdv!==rdV)){const d=righe(c.sD,T.D().map(v=>[v>>4,v]));c.rdv=rdV;if(d.L.length)s.D=d.L;if(d.X.length)s.XD=d.X}
 const rgi=full?0:c.rgi||0;if(resGone.length>rgi)s.RG=resGone.slice(rgi);c.rgi=resGone.length;
 /* colpi, effetti e resti: una volta sola per ogni ospite */
 const una=L=>L.filter(g=>!c.vs.has(g)),D=una(decals).filter(g=>!full||!(g.k==='stump'&&/^v-/.test(g.name))),F=una(fxs).filter(f=>f.k!=='mark'),J=una(proj);
 if(D.length)s.DC=D.map(plain);if(F.length)s.FX=F.map(plain);if(J.length)s.PJ=J.map(p=>[r2(p.x0),r2(p.y0),r2(p.x1),r2(p.y1),r2(p.t),p.z0||0]);
 for(const L of[decals,fxs,proj])for(const g of L)c.vs.add(g);
 if(c.notes&&c.notes.length){s.M=c.notes;c.notes=[]}AM.snap(s,c,full);return s}
/* spedisce un'istantanea e la segna come in viaggio, finché l'ospite non conferma */
function snapSend(c,full,T){const s=netSnap(c,full,T);csend(c,s);c.fl.push([s.q,performance.now()])}
/* si può spedire? No se la più vecchia in viaggio tarda più del solito (rete o telefono in affanno): allora si aspetta che arrivino tutte */
function pronto(c,t){if(csLento(c))return false;const F=c.fl;if(!F||!F.length){c.att=false;return true}
 if(c.att)return false;if(t-F[0][1]<Math.min(900,Math.max(250,Math.min(c.ra||200,c.rb||200)*1.5+100)))return true;c.att=true;return false}
/* conferma dell'ospite: tempo di andata e ritorno, minimo degli ultimi 4-8 secondi */
function conferma(c,q){const F=c.fl,t=performance.now();if(!F)return;if(!(t-c.rt<4000)){c.rb=c.ra||0;c.ra=0;c.rt=t}
 while(F.length&&F[0][0]<=q){const d=t-F.shift()[1];c.sp=0;if(!c.ra||d<c.ra)c.ra=d}}
/* un pacchetto perso viene rispedito subito solo se dopo ne arrivano altri tre; senza, il canale aspetta mezzo secondo o più. Se qualcosa tarda (z = ms da quando si aspetta) partono messaggi minuscoli: quattro subito, poi più radi */
function spinta(c,z,t){if(!c||!c.open||c.gone||z<0||c.sp>12||t-c.spt<(c.sp>3?70:14))return;c.sp=(c.sp||0)+1;c.spt=t;csend(c,{t:'ping'})}
function spinte(t){if(!NET.started||over)return;if(NET.role==='host')for(const o in NET.conns){const c=NET.conns[o];if(c.fl&&c.fl.length)spinta(c,t-c.fl[0][1]-Math.min(c.ra||200,c.rb||200)-50,t)}
 else if(NET.conn&&running)spinta(NET.conn,t-OSP.t1-140,t)}
/* full assente (fine partita): parte comunque l'ultimo stato, anche se la rete è lenta */
function netSnapAll(full){const t=performance.now();let T=null;for(const o in NET.conns){const c=NET.conns[o];if(c&&c.open&&(full!==false||pronto(c,t)))snapSend(c,!!full,T||(T=snapT()))}}
/* ---- ospite ---- */
const OSP={M:null,n:0,r:0,o:0,d:.15,t:0,t1:0,L:[]};
/* istantanea a differenze → righe intere, come le vuole applySnap; false se manca la partenza */
function srotola(s){if(s.full)OSP.M={P:new Map(),U:new Map(),B:new Map(),D:new Map()};const M=OSP.M;if(!M)return false;
 if(s.full||s.D||s.XD){unisci(M.D,s.D,s.XD);s.RD=[...M.D.values()].map(r=>r[1])}
 for(const k of['P','U','B']){unisci(M[k],s[k],s['X'+k]);s[k]=[...M[k].values()]}
 s.P=s.P.map(r=>r.slice(1));arrivo(s.n,s.full);return true}
/* orologio degli arrivi: o = tempo di gioco meno tempo del telefono (il migliore degli ultimi 30), d = quanto stare indietro per avere quasi sempre già il passo dopo */
function arrivo(n,full){const t=performance.now()/1000,O=OSP;O.p=O.n;if(full&&Math.abs(n-O.n)>5||n<O.n){Object.assign(O,{p:n,r:n-.15,d:.15,t,L:[]})}
 const o=n-t;if(O.L.length&&O.o-o>1)O.L=[];O.L.push([o,n-O.p]);if(O.L.length>30)O.L.shift();O.o=Math.max(...O.L.map(a=>a[0]));
 const R=O.L.map(a=>O.o-a[0]+a[1]).sort((a,b)=>a-b);O.d+=(Math.max(.12,Math.min(.8,R[Math.floor((R.length-1)*.9)]+.02))-O.d)*.2;O.n=n}
const segni=(u,f)=>{u.mv=!!(f&1);u.work=!!(f&2);u.north=!!(f&4);u.flip=!!(f&8)};
/* nuova posizione arrivata: si aggiunge al percorso da mostrare u.q = [tempo, x, y, segni]; tx, ty, tf = l'ultima ricevuta */
function passo(u,x,y,f){if(u.tx===x&&u.ty===y&&u.tf===f)return;const p=OSP.p,n=OSP.n;
 if(u.tx==null||Math.abs(x-u.tx)+Math.abs(y-u.ty)>3+4*(n-p)){u.q=null;u.x=x;u.y=y;segni(u,f)}
 else{const q=u.q||(u.q=[]),l=q[q.length-1];if(!l||l[0]<p)q.push([p,u.tx,u.ty,u.tf]);q.push([n,x,y,f])}u.tx=x;u.ty=y;u.tf=f}
function guestTick(){const O=OSP,t=performance.now()/1000;let dt=t-O.t;O.t=t;if(dt>.6){O.o-=dt;O.L=[];dt=.05}
 const e=t+O.o-O.d-O.r;O.r=Math.min(O.n,Math.abs(e)>1.5?O.r+e:O.r+dt*(1+Math.max(-.3,Math.min(.6,e*2))));
 for(const u of units){const q=u.q;if(!q)continue;while(q.length>1&&q[1][0]<=O.r)q.shift();const a=q[0],b=q[1];
  if(!b){u.x=a[1];u.y=a[2];segni(u,a[3]);u.q=null;continue}
  const k=Math.max(0,(O.r-a[0])/(b[0]-a[0]));u.x=a[1]+(b[1]-a[1])*k;u.y=a[2]+(b[2]-a[2])*k;segni(u,b[3]&1?b[3]:a[3])}}
/* RETE fine */
