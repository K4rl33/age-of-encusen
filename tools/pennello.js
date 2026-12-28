/* PENNELLO inizio — strade e piazze dipinte col dito (Carlo, 28/12: «una specie di paintbrush che pittura al passaggio del dito», «però l'ok arriva al secondo tocco»). Blocco gestito da tools/patch_pennello.py: modifica tools/pennello.js e rilancia lo script. */
/* Un dito dipinge: sotto il dito compare la strada vera, casella per casella, e ogni passata continua o allarga ciò che c'è, ovunque cominci. Due dita spostano la mappa.
   Non si spende niente finché un tocco breve sulla strada dipinta (o il tasto) non la conferma; poi si esce, e per un'altra si riprende «Strada» (regola di Carlo, 26/12).
   Se il dito passa il fiume, sull'altra riva nasce da solo un ponte. La gomma toglie ciò che si è dipinto e segna, da togliere, la strada già fatta.
   TR = {L: caselle da fare, X: strada da togliere, br: ponti, v: cambia a ogni ritocco, prev: com'era prima della passata, per «Indietro»}.
   rdG (tools/strade.js) = caselle in prova, 1 o 2 se le risorse non bastano: il terreno le disegna come strada vera, più chiara e col bordo acceso, le regole del gioco non le vedono. */
let PNL=0,PNC={},PNV={};/* PNL = 1: pennello largo tre caselle */
const pnOn=()=>placing==='road',pnK=q=>q[1]*MW+q[0];
/* caselle sotto il pennello quando il dito è su t */
const pnTip=([i,j])=>{if(!PNL)return[[i,j]];const o=[];for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++)o.push([i+a,j+b]);return o};
/* casella buona per camminarci: strada in prova o già mia, oppure terreno dove si può fare */
const pnTerra=(s,[i,j])=>s.S.has(pnK([i,j]))||rdMine(i,j,ME)||rdOk(i,j,ME);
/* ---------- la passata ---------- */
function pnStart(d){const s=d.tr,a=TR||{L:[],X:[],br:[],v:0};s.on=true;s.old=TR;s.t0=performance.now();TR={L:a.L.slice(),X:a.X.slice(),br:a.br.slice(),v:a.v+1,prev:TR};
 rdPB=TR.br;s.S=new Set(TR.L.map(pnK));s.Z=new Set(TR.X.map(pnK));s.f=trF(d.sx,d.sy);s.riva=null;pnCas(s,s.f.map(Math.floor))}
/* il dito arriva sulla casella t */
function pnCas(s,t){s.c=t;s.no=null;if(rdE){for(const q of pnTip(t))pnGomma(s,q);return}
 for(const q of pnTip(t))pnMetti(s,q);
 if(pnTerra(s,t)){if(s.acqua&&s.riva)pnPonte(s,t);s.riva=t;s.acqua=false;return}
 const k=pnK(t);if(inb(t[0],t[1])&&(T[k]===WA||T[k]===FD||rdBank(t[0],t[1])))s.acqua=true;else s.no=t}
function pnMetti(s,q){const k=pnK(q);if(!inb(q[0],q[1])||s.S.has(k))return;if(s.Z.delete(k)){TR.X=TR.X.filter(z=>pnK(z)!==k);return}
 if(rdMine(q[0],q[1],ME)||!rdOk(q[0],q[1],ME))return;if(TR.L.length>=RDMAX){if(!s.pieno){s.pieno=true;toast('Al massimo '+RDMAX+' caselle per volta')}return}s.S.add(k);TR.L.push(q)}
function pnGomma(s,q){const k=pnK(q),dentro=b=>q[0]>=b.x&&q[0]<b.x+b.w&&q[1]>=b.y&&q[1]<b.y+b.h;if(s.S.delete(k))TR.L=TR.L.filter(z=>pnK(z)!==k);else if(rdMine(q[0],q[1],ME)&&!s.Z.has(k)){s.Z.add(k);TR.X.push(q)}
 if(TR.br.some(dentro))rdPB=TR.br=TR.br.filter(b=>!dentro(b))}
/* da una riva all'altra: il ponte e il pezzetto di strada fino alle sue teste (rdPlan). Se il giro è troppo lungo le due strade restano staccate */
function pnPonte(s,t){const a=s.riva,V=rdPlan(a,t);if(!trEq(V[V.length-1],t)||V.length>2*Math.max(Math.abs(a[0]-t[0]),Math.abs(a[1]-t[1]))+10)return;
 for(const b of V.br)if(TR.br.length<4&&!TR.br.some(q=>q.x===b.x&&q.y===b.y))TR.br.push(b);for(const q of V)pnMetti(s,q)}
/* il dito va da s.f a f. Il bordo fra due caselle è morbido e uno spigolo sfiorato non si dipinge: così la strada segue il dito senza seghettare */
function pnPt(s,f){const a=s.f,n=Math.ceil(trD(a,f)/.12);for(let m=1;m<=n;m++){const q=[0,1].map(e=>a[e]+(f[e]-a[e])*m/n),t=pnDove(s.c,q),x=Math.abs(t[0]-s.c[0]),y=Math.abs(t[1]-s.c[1]);
  if(!x&&!y||x+y===1&&Math.abs(q[x?1:0]-t[x?1:0]-.5)>.3)continue;pnLinea(s,t)}
 s.f=f;TR.v++}
const pnDove=(c,q)=>[0,1].map(e=>q[e]>c[e]-.14&&q[e]<c[e]+1.14?c[e]:Math.floor(q[e]));
function pnLinea(s,t){const a=s.c,n=Math.max(Math.abs(t[0]-a[0]),Math.abs(t[1]-a[1]));for(let m=1;m<=n;m++)pnCas(s,[Math.round(a[0]+(t[0]-a[0])*m/n),Math.round(a[1]+(t[1]-a[1])*m/n)])}
function pnMove(d,E){const s=d.tr;if(!s.on)pnStart(d);rdPB=TR.br;/* a ogni quadro pnTick vi mette solo i ponti già attaccati */for(const e of E)pnPt(s,trF(e.clientX,e.clientY))}
/* alzato il dito. Un tocco con un tremito resta un tocco; via = gesto interrotto (due dita, chiamata): torna com'era */
function pnFin(d,via){const s=d.tr;d.tr=null;if(via)TR=s.old;else if(!d.far&&performance.now()-s.t0<350){TR=s.old;pnTap(d.sx,d.sy);return}
 else{rdPB=TR.br;pnLinea(s,pnDove(s.c,s.f));TR.v++;const p=s.old,uguale=(a,b)=>a.length===(b?b.length:0)&&a.every((q,n)=>q===b[n]);if(uguale(TR.L,p&&p.L)&&uguale(TR.X,p&&p.X)&&uguale(TR.br,p&&p.br)){TR=p;if(!p){toast(rdE?'Qui non ci sono tue strade':'Qui non si può fare una strada');S('error')}}}
 pnVuoto();renderPanel(true)}
const pnVuoto=()=>{if(TR&&!TR.L.length&&!TR.X.length&&!TR.prev)TR=null};
/* un tocco: il primo dipinge una casella; il secondo, sulla strada dipinta, la costruisce. Con la gomma toglie la casella toccata */
function pnTap(sx,sy){const f=trF(sx,sy),t=f.map(Math.floor);if(!inb(t[0],t[1]))return;const o=TR&&pnOut(),c=o&&(o.n||o.nb||o.X.length),qui=q=>trEq(q,t);
 if(c&&!(rdE&&(o.T.some(qui)||rdMine(t[0],t[1],ME)&&!o.X.some(qui)))){const vicino=q=>{const[x,y]=trS(q);return Math.hypot(x-sx,y-sy)<=Math.max(34,30*Z)};
  if(o.T.some(vicino)||o.X.some(vicino)||o.br.some(b=>vicino([b.x+(b.w-1)/2,b.y+(b.h-1)/2]))){pnFai();return}toast('Tocca la strada dipinta per costruirla');return}
 const d={sx,sy,tr:{}};pnStart(d);d.far=true;pnFin(d);if(TR)S('click')}
/* ---------- che cosa si costruisce ---------- */
/* T = caselle da fare, X = da togliere, br = ponti; n, nb = quante e quanti; k = costo; poor = non basta */
function pnOut(){if(!TR||!TR.br)return null;const key=[TR.v,rdV,blds.length,ME,now|0].join();if(PNC.TR!==TR||PNC.key!==key){const S0=new Set(TR.L.map(pnK)),testa=(x,y)=>S0.has(y*MW+x)||rdMine(x,y,ME),
   br=rdPB=TR.br.filter(q=>q.a===1?testa(q.x-1,q.y)&&testa(q.x+q.w,q.y):testa(q.x,q.y-1)&&testa(q.x,q.y+q.h)),T=TR.L.filter(q=>rdOk(q[0],q[1],ME));PNC={TR,key,v:{T,br,X:TR.X.filter(q=>rdMine(q[0],q[1],ME)),n:T.length,nb:br.length}};rdPB=TR.br}
 const v=PNC.v,p=players[ME],c=costOf('road',p),cb=costOf('bridge',p),k={};if(v.n)for(const r in c)k[r]=c[r]*v.n;if(v.nb)for(const r in cb)k[r]=(k[r]||0)+cb[r]*v.nb;v.k=k;v.poor=!afford(p,k);return v}
function pnFai(){const o=pnOut();if(!o)return;const p=players[ME];if(!o.n&&!o.nb&&!o.X.length)return;
 if(!o.X.length&&!afford(p,costOf(o.nb?'bridge':'road',p))){toast('Risorse insufficienti: '+costStr(o.k));S('error');return}
 let ok=true;if(o.X.length)ok=issue({c:'road',x:1,pts:o.X,u:[]});if(o.n||o.nb)ok=issue({c:'road',pts:o.T,br:o.br.map(q=>[q.x,q.y,q.a]),x:0,u:trVil()})&&ok;if(ok)S('place');trOff();renderPanel(true)}
/* a ogni quadro: il terreno riceve le caselle in prova appena cambiano, e le toglie quando si esce, si annulla o si conferma */
function pnTick(){const o=pnOn()&&TR?pnOut():null,n=o?pnPaga(o):0;if(PNV.o===o&&PNV.n===n)return;PNV={o,n};const G1=new Map(o&&pnVera()?o.T.map((q,m)=>[pnK(q),m<n?1:2]):[]);
 for(const k of rdG.keys())if(!G1.has(k))rdD.add(k);for(const[k,v]of G1)if(rdG.get(k)!==v)rdD.add(k);rdG=G1;rdPB=o?o.br:[]}
/* quante caselle si possono pagare, tolti i ponti: si costruiscono nell'ordine in cui sono state dipinte */
function pnPaga(o){const R=players[ME].res,c=costOf('road',players[ME]),cb=costOf('bridge',players[ME]);let n=o.n;for(const r in c)if(c[r]>0)n=Math.min(n,Math.floor((R[r]-(cb[r]||0)*o.nb+1e-6)/c[r]));return Math.max(0,n)}
/* il terreno sa disegnarla? Senza WebGL, o se il materiale non è ancora arrivato, la strada in prova sono rombi colorati (pnDraw) */
const pnVera=()=>(MAPK==='vg'||!!VG.vc())&&rdMo(rdLv(ME))>0;
/* ---------- tasti e disegno ---------- */
const PNI={largo:'<path d="M12 3.5l8.500 4.700L12 13 3.500 8.200z"/><path d="M3.500 12.600L12 17.400l8.500-4.800M3.500 16.600l8.500 4.700 8.500-4.700" opacity=".55"/>',gomma:'<path d="M8.500 20L3.800 15.300a1.500 1.500 0 0 1 0-2.100L13 4a1.500 1.500 0 0 1 2.100 0l5 5a1.500 1.500 0 0 1 0 2.100L11.200 20zM8.400 8.600l7.100 7.100M8.500 20H20.500"/>'};
const pnSig=()=>{const o=pnOut();return'|'+PNL+rdE+(o?o.n+','+o.nb+','+o.X.length:'')};
function pnBtns(){const o=pnOut(),c=!!o&&!!(o.n||o.nb||o.X.length);return[{a:'trok',l:o&&o.X.length&&!o.n&&!o.nb?'Togli':'Costruisci',c:c?cIc(o.k)||'gratis':'',no:!c,hi:c,sv:rpSvg(TRI.si)},{a:'trb',l:'Indietro',c:'',no:!TR,sv:rpSvg(TRI.no)},
 {a:'pnl',l:'Largo',t:'Pennello largo tre caselle, per le piazze',c:'',hi:!!PNL,sv:rpSvg(PNI.largo)},{a:'rdx',l:'Gomma',t:'Cancella le strade dove passa il dito',c:'',hi:rdE,sv:rpSvg(PNI.gomma)},{a:'cancel',l:'Annulla',c:''}]}
const pnHint=()=>toast(rdE?'Passa il dito sulle strade da togliere':'Dipingi la strada col dito, poi toccala per costruirla. Due dita spostano la mappa');
function rdStart(){rdE=false;PNL=0;rdLoadIm();if(!rdM)rdM=new Uint8Array(N*RDQ*RDQ*4);pnHint()}
/* contorno di un gruppo di caselle: solo i lati verso l'esterno */
function pnBordo(L){const S0=new Set(L.map(pnK));ctx.beginPath();for(const[i,j]of L)for(const[a,b,x0,y0,x1,y1]of[[0,-1,0,0,1,0],[1,0,1,0,1,1],[0,1,1,1,0,1],[-1,0,0,1,0,0]])if(!S0.has((j+b)*MW+i+a)){const p=P(i+x0,j+y0),q=P(i+x1,j+y1);ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1])}}
const pnRombo=(i,j)=>[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)];
function pnDraw(){const p=players[ME],o=pnOut(),on=drag&&drag.tr&&drag.tr.on?drag.tr:null;ctx.save();ctx.lineCap='round';
 if(o){for(const q of o.br){ctx.globalAlpha=.9;brPaint(ctx,q,1,p.color);ctx.globalAlpha=1;ctx.lineWidth=2;ctx.strokeStyle=o.poor?'#e5533d':'#ffe9b0';brPath(ctx,brCorn(q));ctx.stroke()}
  if(!rdG.size&&o.T.length){const n=pnPaga(o);ctx.globalAlpha=.8;o.T.forEach(([i,j],m)=>poly(pnRombo(i,j),m<n?'#9a8258':'#e5533d'));ctx.globalAlpha=1;pnBordo(o.T);ctx.lineWidth=2/Z;ctx.strokeStyle='#ffe9b0';ctx.stroke()}
  if(o.X.length){ctx.globalAlpha=.5;for(const[i,j]of o.X)poly(pnRombo(i,j),'#ff7a4a');ctx.globalAlpha=1;pnBordo(o.X);ctx.lineWidth=2/Z;ctx.strokeStyle='#ffb08a';ctx.stroke()}}
 if(on&&on.no&&!rdE&&inb(on.no[0],on.no[1])){ctx.globalAlpha=.45;poly(pnRombo(on.no[0],on.no[1]),'#e5533d');ctx.globalAlpha=1}
 if(!on&&hover&&hover.m&&!o){const L=pnTip(tileOf(hover[0],hover[1])).filter(q=>inb(q[0],q[1])&&(rdE?rdMine(q[0],q[1],ME):rdOk(q[0],q[1],ME)));if(L.length){pnBordo(L);ctx.lineWidth=2/Z;ctx.strokeStyle='#ffe9b0';ctx.stroke()}}
 ctx.restore()}
/* scritta: sopra il dito mentre dipinge, sopra la strada quando aspetta il tocco */
function pnLabel(){const o=pnOut();if(!o)return;const on=drag&&drag.tr&&drag.tr.on,nx=o.X.length,cas=n=>n+(n===1?' casella':' caselle'),c=o.n||o.nb||nx,R=[];
 if(o.n||o.nb)R.push((o.n?cas(o.n):'')+(o.nb?(o.n?' + ':'')+(o.nb>1?o.nb+' ponti':'ponte'):'')+' · '+costStr(o.k)+(o.poor?' (non basta)':''));if(nx)R.push('Togli '+cas(nx));if(!c)return;
 trScritta(on?[R.join(' · ')]:[o.n||o.nb?'Tocca la strada per costruirla':'Tocca la strada per toglierla',R.join(' · ')],o.T.length?o.T:nx?o.X:TR.L,on,o.poor?'#ff9c8a':'#ffe9b0','#c8ff9f')}
/* PENNELLO fine */
