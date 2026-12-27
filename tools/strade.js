/* STRADE inizio — strade costruibili (sentiero, selciato, lastricato…) e piazze. Blocco gestito da tools/patch_strade.py: modifica tools/strade.js e rilancia lo script. */
/* Una strada non è un edificio: è uno stato della casella, così ci si cammina sopra e ci si può costruire (l'edificio la cancella).
   rdO = proprietario+1, rdP = lavoro fatto (1 = finita). L'aspetto segue l'epoca del proprietario; solo le SUE unità (carretti compresi) ci vanno più svelte.
   Quattro caselle finite in quadrato (2x2) diventano piazza da sole.
   Disegno: rdM è una texture a RDQ punti per casella con la distanza dal bordo della strada (R) e della piazza (G) l'epoca (B) e la strada in testa a un ponte (A), la sola che può stare sul greto.
   Sull'Alta Valcamonica la legge lo shader del terreno (tools/vg.js), sulla mappa vecchia rdDraw. Il materiale di ogni epoca è di Astra: assets/strade/m{N}.webp, 24x24 caselle ricomposte senza giunte (tools/prep_astra.py), lo stesso per strada e piazza. */
const RDQ=8,RDMAX=60,RDT=1.5;
/* per epoca (1..7): mezza larghezza in caselle, passo. Strada e piazza hanno sempre lo stesso materiale (regola di Carlo, 26/12) */
const RDK=[[.23,1.25],[.28,1.3],[.33,1.35],[.33,1.4],[.36,1.45],[.36,1.5],[.39,1.5]];
const RDN=['Sentiero','Selciato','Lastricato','Acciottolato','Strada di pietra','Strada a cubetti','Strada a cubetti'];
let rdO=new Uint8Array(N),rdP=new Float32Array(N),rdU=new Set(),rdC=[],rdV=0,rdM=null,rdD=new Set(),rdA='',rdH=new Map(),rdUp=[],rdE=false;
function rdReset(){rdO=new Uint8Array(N);rdP=new Float32Array(N);rdU=new Set();rdC=[];rdV++;rdM=null;rdD=new Set();rdA='';rdH=new Map();rdUp=[];rdE=false}
const rdOn=k=>rdO[k]>0&&rdP[k]>=1,rdLv=o=>players[o]?players[o].age:1,rdName=o=>RDN[rdLv(o)-1];
/* materiali: si carica solo quello delle epoche in gioco. RDA = epoche che hanno già il loro disegno, le altre prendono il più vicino */
const RDA=[1,2,3,4,5,6,7],RDS=24,rdIms={},rdArt=l=>RDA.reduce((a,b)=>Math.abs(b-l)<Math.abs(a-l)?b:a);
function rdIm(l){l=rdArt(l);let i=rdIms[l];if(!i){i=rdIms[l]=new Image();i.onload=()=>{i.ok=true;rdH=new Map();if(players.length)renderPanel(true)};i.onerror=()=>{delete rdIms[l]};i.src='assets/strade/m'+l+'.webp'}return i.ok?i:null}
const rdLoadIm=()=>{for(const p of players)if(p.id===ME||rdC[p.id]>0)rdIm(p.age)};
/* cambia una casella: o = proprietario (-1 = niente strada), p = lavoro fatto */
function rdSet(k,o,p){if(rdOn(k))rdC[rdO[k]-1]--;rdO[k]=o+1;rdP[k]=p;if(o>=0){rdLoadIm();if(p>=1){rdC[o]=(rdC[o]||0)+1;rdU.delete(k);const x=k%MW,y=(k/MW)|0;if(MAPK==='vg')VG.gone({vg:1,x,y});decals=decals.filter(g=>g.k!=='stump'||(g.x|0)!==x||(g.y|0)!==y)}else rdU.add(k)}else rdU.delete(k);rdV++;rdD.add(k)}
/* fiumi: niente strade né piazze su acqua, guadi e greto. Dove una strada tracciata passa l'acqua nasce da solo un ponte (rdPlan, tools/ponti.js);
   sul greto c'è strada solo in testa ai ponti: n=1 è la casella in testa, n=2 quelle accanto. rdPB = ponti appena tracciati, non ancora ordinati */
let rdPB=[];
function rdEnd1(i,j){for(let d=0;d<4;d++){const[a,b]=RD8[d],x=i+a,y=j+b;if(!inb(x,y))continue;const q=bAt[y*MW+x];if(q&&q.type==='bridge'&&brF(q).I===(a!==0))return{a,b,n:1};for(const p of rdPB)if(x>=p.x&&x<p.x+p.w&&y>=p.y&&y<p.y+p.h&&(p.a===1)===(a!==0))return{a,b,n:1}}return null}
function rdBr(i,j){const e=rdEnd1(i,j);if(e)return e;if(rdBank(i,j))for(const[a,b]of RD8)if(inb(i+a,j+b)&&rdBank(i+a,j+b)&&rdEnd1(i+a,j+b))return{a,b,n:2};return null}
const rdBank=(i,j)=>MAPK==='vg'&&VG.noB(i,j);
/* si può fare una strada qui? Anche sotto le mura (per le porte); gli alberi della mappa grande li taglia chi la costruisce */
function rdOk(i,j,o){if(!inb(i,j))return false;const k=j*MW+i;if(T[k]!==GR&&T[k]!==FO)return false;if(resAt[k]&&!resAt[k].vg)return false;if(rdBank(i,j)&&!rdBr(i,j))return false;const b=bAt[k];if(b&&!(b.type==='wall'&&b.ow===o))return false;if(o===ME&&!vis[k])return false;const q=rdO[k]-1;return q<0||(q!==o&&!(players[q]&&players[q].alive))}
const rdMine=(i,j,o)=>inb(i,j)&&rdO[j*MW+i]===o+1;
/* ---------- percorsi e passo ---------- */
/* costo di una casella per astar */
function rdCost(k,i,j,vg){if(PO>=0&&rdO[k]===PO+1&&rdP[k]>=1)return 1/RDK[rdLv(PO)-1][1];return vg&&VG.wood(i,j)?1.8:1}
/* con le strade un passo può costare meno di 1: la stima di astar scende un po', se no le strade non dritte non si trovano */
const rdHf=()=>PO>=0&&rdC[PO]>2?Math.max(.74,1/RDK[rdLv(PO)-1][1]):1;
const rdSpd=u=>{const k=(u.y|0)*MW+(u.x|0);return rdO[k]===u.ow+1&&rdP[k]>=1?RDK[rdLv(u.ow)-1][1]:1};
/* ---------- lavoro dei villici ---------- */
function rdGo(u){if(u.st!=='road'&&!(u.st==='build'&&u.tgt&&u.tgt.rd)){u.rj=/^(gather|farm|ret)$/.test(u.st)?{st:u.st,tgt:u.tgt,gk:u.gk,prev:u.prev}:null}u.st='road';u.tgt=null;u.rdk=-1;u.path=[];u.lp=-9}
/* la prossima casella: la più vicina che nessuno sta già facendo */
function rdNext(u){const T0=new Set();for(const q of units)if(q!==u&&q.ow===u.ow&&q.st==='road'&&q.rdk>=0)T0.add(q.rdk);let best=-1,bd=1e9;for(const k of rdU){if(rdO[k]!==u.ow+1||(u.rdx&&u.rdx[k]>now))continue;const d=Math.hypot(k%MW+.5-u.x,((k/MW)|0)+.5-u.y)+(T0.has(k)?6:0);if(d<bd){bd=d;best=k}}return best}
function rdEnd(u){u.rdk=-1;u.path=[];if(!backToWork(u)){u.st='idle';u.tgt=null;u.sc=0}}
/* i ponti nati da una strada si fanno per primi, poi si torna alla strada (afterBuild) */
function rdBld(u){const M=u.rbx||(u.rbx={});let b=null,bd=1e9;for(const q of blds)if(q.rd&&q.ow===u.ow&&q.built<1&&!(M[q.id]>now)){const d=distRect(u.x,u.y,q.x,q.y,q.w,q.h);if(d<bd){bd=d;b=q}}if(!b)return false;M[b.id]=now+60;u.rdk=-1;setBuild(u,b);return true}
function rdWork(u,dt,p){if(rdBld(u))return;let k=u.rdk;if(k==null||k<0||rdO[k]!==u.ow+1||rdP[k]>=1){k=u.rdk=rdNext(u);u.path=[];u.lp=-9;u.rdt=now;if(k<0){rdEnd(u);return}}
 const i=k%MW,j=(k/MW)|0;if(distRect(u.x,u.y,i,j,1,1)<=.35){u.path=[];u.work=true;u.rdt=now;setDir(u,i+.5-u.x,j+.5-u.y);if(u.ow===ME&&now>(u.snd||0)){u.snd=now+.7+Math.random()*.3;const v=onScr(u.x,u.y);if(v)S(resAt[k]?'chop':'pick',v*.7)}
  const f=rdP[k]+dt*(p.fx.build||1)/(resAt[k]?RDT*2.5:RDT);if(f<1)rdP[k]=f;else{if(resAt[k]&&resAt[k].vg)killRes(resAt[k]);rdSet(k,u.ow,1);if(u.ow===ME&&![...rdU].some(q=>rdO[q]===ME+1)){S('built');toast('Strada completata')}}return}
 if(!u.path.length)goTo(u,(a,b)=>a===i&&b===j,i+.5,j+.5);
 if(now-(u.rdt||now)>25||(!u.path.length&&now-u.lp<.05)){(u.rdx||(u.rdx={}))[k]=now+40;u.rdk=-1}}
/* strade lasciate a metà: ci torna un villico inattivo (non quelli fermati con «Fermi»), uno solo e non se c'è già chi fa un ponte della strada */
function rdTick(p){let any=false;for(const k of rdU)if(rdO[k]===p.id+1){any=true;break}if(!any||units.some(u=>u.ow===p.id&&(u.st==='road'||u.st==='build'&&u.tgt&&u.tgt.rd)))return;const u=units.find(u=>u.ow===p.id&&u.type==='villager'&&!u.dead&&u.st==='idle'&&!u.sh&&!u.exp&&!u.fgP&&rdNext(u)>=0);if(u)rdGo(u)}
/* ---------- comandi ---------- */
function rdCmd(cmd,us,p,o){if(FG.on)return 'In questa missione non si costruiscono strade';const c=costOf('road',p),L=(Array.isArray(cmd.pts)?cmd.pts:[]).slice(0,RDMAX);
 if(cmd.x){let n=0;for(const q of L){const i=q[0]|0,j=q[1]|0,k=j*MW+i;if(!rdMine(i,j,o))continue;if(rdP[k]<1)pay(p,c,-1);rdSet(k,-1,0);n++}return n?undefined:'Qui non ci sono tue strade'}
 /* prima i ponti, poi la strada fino alle loro teste */let n=0,poor=false;const cb=costOf('bridge',p);for(const q of(Array.isArray(cmd.br)?cmd.br:[]).slice(0,4)){const r=brRun(q[0]|0,q[1]|0,q[2]===2?2:1,o,1);if(!r)continue;if(!afford(p,cb)){poor=true;continue}brMake(r,p,o,cb).rd=1;n++}
 for(const q of L){const i=q[0]|0,j=q[1]|0;if(!rdOk(i,j,o))continue;if(!afford(p,c)){poor=true;break}pay(p,c);rdSet(j*MW+i,o,0);n++}
 if(!n)return poor?'Risorse insufficienti':'Qui non si può fare una strada';for(const u of us)if(u.type==='villager')rdGo(u);if(poor)return 'Risorse finite: strada incompleta'}
/* un edificio (non mura né ponti) cancella la strada che ha sotto */
function rdUnder(b){if(b.type==='wall'||b.type==='bridge')return;for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)if(rdO[j*MW+i])rdSet(j*MW+i,-1,0)}
/* paese sconfitto: le strade passano a chi lo ha preso */
function rdTake(a,b){for(let k=0;k<N;k++)if(rdO[k]===a+1)rdSet(k,b,rdP[k])}
/* istantanea e salvataggio: un numero per casella */
function rdPack(){const L=[];for(let k=0;k<N;k++)if(rdO[k])L.push(k*16+(rdO[k]-1)*2+(rdP[k]>=1?1:0));return L}
function rdUnpack(L){const S0=new Set();for(const v of L){const k=v>>4,o=(v>>1)&7,d=v&1;if(k>=N)continue;S0.add(k);if(rdO[k]!==o+1||(rdP[k]>=1)!==!!d)rdSet(k,o,d)}for(let k=0;k<N;k++)if(rdO[k]&&!S0.has(k))rdSet(k,-1,0)}
/* ---------- tracciare col dito ---------- */
/* percorso di una strada nuova da a a b: solo dove si può costruire; l'acqua si passa sui ponti che ci sono o con un ponte nuovo (br), da riva a riva.
   Se b non si raggiunge si ferma nel punto più vicino. Torna le caselle di terra, con .br = ponti nuovi */
function rdPlan(a,b){const x0=Math.max(0,Math.min(a[0],b[0])-12),y0=Math.max(0,Math.min(a[1],b[1])-12),x1=Math.min(MW-1,Math.max(a[0],b[0])+12),y1=Math.min(MH-1,Math.max(a[1],b[1])+12),D0=new Map(),F0=new Map(),J=new Map(),H=[],CC=new Map(),done=new Set();
 const brd=k=>{const q=bAt[k];return q&&q.type==='bridge'?q:null},wet=k=>T[k]===WA||T[k]===FD,cost=(i,j)=>{const k=j*MW+i;let c=CC.get(k);if(c===undefined){c=brd(k)||rdMine(i,j,ME)?1:rdOk(i,j,ME)?resAt[k]?1.25:1:rdBank(i,j)&&vis[k]&&!bAt[k]&&!(resAt[k]&&!resAt[k].vg)?3:1e9;CC.set(k,c)}return c};
 const push=(c,k)=>{let n=H.push([c,k])-1;while(n){const p=(n-1)>>1;if(H[p][0]<=H[n][0])break;[H[p],H[n]]=[H[n],H[p]];n=p}},pop=()=>{const t=H[0],l=H.pop();if(H.length){H[0]=l;let n=0;for(;;){let m=n;for(const c of[2*n+1,2*n+2])if(c<H.length&&H[c][0]<H[m][0])m=c;if(m===n)break;[H[m],H[n]]=[H[n],H[m]];n=m}}return t};
 const go=(k,n,c,q)=>{if(c<(D0.has(n)?D0.get(n):1e8)){D0.set(n,c);F0.set(n,k);if(q)J.set(n,q);else J.delete(n);push(c,n)}},s=a[1]*MW+a[0],e=b[1]*MW+b[0];D0.set(s,0);push(0,s);let best=s,bd=1e9;
 while(H.length){const[c,k]=pop();if(done.has(k))continue;done.add(k);const i=k%MW,j=(k/MW)|0,B0=brd(k);if(!B0){const d=Math.hypot(i-b[0],j-b[1]);if(d<bd){bd=d;best=k}}if(k===e)break;
  for(let d=0;d<8;d++){const[u,v]=RD8[d],x=i+u,y=j+v;if(x<x0||y<y0||x>x1||y>y1)continue;const n=y*MW+x,B1=brd(n),w=B0||B1;if(w){if(d>3||brF(w).I!==(u!==0))continue}else if(d>3&&(cost(i+u,j)>1e8||cost(i,j+v)>1e8))continue;
   if(d<4&&!B0&&!B1&&wet(n)){const q=brRun(x,y,u?1:2,ME,1);if(!q)continue;const X=i+u*(q.n+1),Y=j+v*(q.n+1);if(cost(X,Y)<1e8)go(k,Y*MW+X,c+q.n+5+cost(X,Y),q);continue}
   go(k,n,c+cost(x,y)*(d>3?1.414:1))}}
 const L=[],br=[];for(let k=best;k!==undefined;k=F0.get(k)){if(!brd(k))L.push([k%MW,(k/MW)|0]);if(J.has(k))br.push(J.get(k))}L.reverse();L.br=br.reverse();return L}
/* linea dritta se è tutta libera (così due strade vicine restano accostate e fanno piazza), altrimenti rdPlan; .ok = caselle dove si costruisce */
let rdLC={k:''};
function rdLine(a,b){const key=[a,b,rdV,blds.length,rdE,ME].join();if(rdLC.k===key)return rdLC.v;const n=Math.max(Math.abs(b[0]-a[0]),Math.abs(b[1]-a[1])),L=[];for(let s=0;s<=n;s++)L.push(n?[Math.round(a[0]+(b[0]-a[0])*s/n),Math.round(a[1]+(b[1]-a[1])*s/n)]:a);let v=L,br=[];
 if(!rdE&&!L.every(([i,j])=>rdOk(i,j,ME)||rdMine(i,j,ME))&&inb(a[0],a[1])&&inb(b[0],b[1])){v=rdPlan(a,b);br=v.br}
 v=v.slice(0,RDMAX);/* un ponte oltre il limite di caselle non serve */br=br.filter(q=>v.some(([i,j])=>q.a===1?j===q.y&&i===q.x+q.w:i===q.x&&j===q.y+q.h)&&v.some(([i,j])=>q.a===1?j===q.y&&i===q.x-1:i===q.x&&j===q.y-1));
 rdPB=br;v.ok=v.map(([i,j])=>rdOk(i,j,ME));rdPB=[];v.br=br;rdLC={k:key,v};return v}
function rdGhost(){let pts;if(WD)pts=rdLine(WD.a,WD.b);else if(hover){pts=[tileOf(hover[0],hover[1])]}else return;const p=players[ME],c=costOf('road',p),cb=costOf('bridge',p),BR=pts.br||[],R={...p.res};let n=0,nb=0,poor=false;
 for(const q of BR){const ok=afford({res:R},cb);if(ok)for(const r in cb)R[r]-=cb[r];else poor=true;nb++;ctx.globalAlpha=.85;brPaint(ctx,q,1,p.color);ctx.globalAlpha=1;ctx.save();ctx.lineWidth=3;ctx.strokeStyle=ok?'#a6ff8f':'#e5533d';brPath(ctx,brCorn(q));ctx.stroke();ctx.restore()}
 ctx.globalAlpha=.5;pts.forEach(([i,j],m)=>{let col='';if(rdE)col=rdMine(i,j,ME)?(n++,'#ff8a5c'):'';else if(rdMine(i,j,ME))col='#ffe9b0';else if(pts.ok?pts.ok[m]:rdOk(i,j,ME)){n++;if(R.stone>=c.stone){R.stone-=c.stone;col='#7ee36a'}else{poor=true;col='#e5533d'}}else col=inb(i,j)&&rdBank(i,j)?'':'#e5533d';if(col)poly([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],col,'#fff')});ctx.globalAlpha=1;
 if(WD){const l=pts[pts.length-1],q=P(l[0]+.5,l[1]+.5),S0=n*c.stone+nb*(cb.stone||0),s=rdE?'togli '+n+(n===1?' casella':' caselle'):n+(n===1?' casella':' caselle')+(nb?nb>1?' + '+nb+' ponti':' + ponte':'')+' · '+(nb?nb*cb.wood+' legno, ':'')+S0+' pietra'+(poor?' (non basta)':'');ctx.font='700 '+Math.round(14/Math.min(1,Z))+'px Georgia,serif';ctx.textAlign='center';ctx.lineWidth=4/Math.min(1,Z);ctx.strokeStyle='#3a2410';
  /* la scritta resta dentro lo schermo */const hw=ctx.measureText(s).width/2+8/Z,tx=Math.max(cam.x+hw,Math.min(cam.x+cv.clientWidth/Z-hw,q[0]));ctx.strokeText(s,tx,q[1]-34/Z);ctx.fillStyle='#ffe9b0';ctx.fillText(s,tx,q[1]-34/Z)}}
/* un tracciato alla volta (regola di Carlo, 26/12): fatto quello si esce da soli; per un altro si tocca di nuovo «Strada». Se il tracciato non vale si resta, per riprovare */
function rdFinish(){const L=rdLine(WD.a,WD.b),br=rdE?[]:L.br,pts=L.filter(([i,j],m)=>rdE?rdMine(i,j,ME):L.ok[m]),e=WD.b;WD=null;if(!pts.length&&!br.length){toast(rdE?'Qui non ci sono tue strade':inb(e[0],e[1])&&(T[e[1]*MW+e[0]]===WA||T[e[1]*MW+e[0]]===FD)?'Per fare un ponte traccia la strada fino all\'altra riva':'Qui non si può fare una strada');S('error');return}
 if(issue({c:'road',pts,br:br.map(q=>[q.x,q.y,q.a]),x:rdE?1:0,u:rdE?[]:ids(sel.filter(s=>s.kind==='u'&&s.type==='villager'))}))S('place');placing=null;rdE=false;renderPanel(true)}
function rdStart(){rdE=false;rdLoadIm();toast('Trascina da un punto all\'altro, oppure tocca l\'inizio e la fine. Sul fiume nasce da solo un ponte, strade affiancate diventano una piazza')}
const rdBtns=()=>[{a:'rdx',l:rdE?'Costruisci':'Togli',c:rdE?'nuove strade':'strade fatte',st:'background:none;font:700 22px/26px Georgia,serif;color:'+(rdE?'#c8ff9f':'#ff9c8a'),ch:rdE?'+':'✕'},{a:'cancel',l:'Annulla',c:'',hi:1}];
let rdIC={};
/* icona del tasto: un pezzo di strada con il materiale dell'epoca */
function rdIc(a){if(rdIC[a])return rdIC[a];const im=rdIm(a);if(!im)return '';const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d'),m=document.createElement('canvas');m.width=m.height=96;const h=m.getContext('2d');h.lineCap='round';h.lineWidth=RDK[a-1][0]*2*64;h.beginPath();h.moveTo(48,-40);h.lineTo(48,48);h.lineTo(140,48);h.stroke();h.globalCompositeOperation='source-in';h.drawImage(im,64,64,96,96,0,0,96,96);g.setTransform(.42,.21,-.42,.21,32,12);g.drawImage(m,0,0);
 g.setTransform(1,0,0,1,0,0);return rdIC[a]='background:url('+c.toDataURL()+') 50% 50%/118% auto no-repeat'}
function rdBtn(btns,p){if(FG.on)return;rdLoadIm();const c=costOf('road',p);btns.push({a:'b:road',l:'Strada',t:'Strada: '+RDN[p.age-1].toLowerCase(),c:cIc(c),no:!afford(p,c),st:rdIc(p.age)})}
/* ---------- forma ---------- */
const RD8=[[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,1],[-1,-1],[1,-1]];
const rdAt=(i,j)=>inb(i,j)&&rdOn(j*MW+i);
/* tratti che partono dal centro della casella: verso le strade vicine, la testa di un ponte e, se è un capolinea, l'edificio di fronte */
function rdSeg(i,j){const L=[],t=[];for(let d=0;d<8;d++){const[a,b]=RD8[d];if(!rdAt(i+a,j+b))continue;if(d>3&&(rdAt(i+a,j)||rdAt(i,j+b)))continue;L.push([a*.5,b*.5])}
 /* le assi del ponte cominciano a 0,2 dal centro: la strada ci finisce sotto, mai sull'acqua */const br=rdBr(i,j);if(br&&br.n===1)t.push([br.a*.25,br.b*.25]);
 if(L.length===1&&!t.length){const a=-Math.sign(L[0][0]),b=-Math.sign(L[0][1]);if(!a!==!b&&inb(i+a,j+b)){const q=bAt[(j+b)*MW+i+a];if(q&&!BT[q.type].walk)L.push([a*.5,b*.5])}}
 return L.concat(t)}
const rdBox=(i,j)=>rdAt(i,j)&&rdAt(i+1,j)&&rdAt(i,j+1)&&rdAt(i+1,j+1);
/* ricalcola la texture attorno alle caselle cambiate; restituisce i rettangoli toccati [x,y,w,h] in caselle */
function rdBuild(){let sig=players.map(p=>p.age).join();for(const b of blds)if(b.type==='bridge')sig+='|'+b.x+','+b.y+','+b.w+','+b.h;if(sig!==rdA){if(rdA)for(let k=0;k<N;k++)if(rdO[k])rdD.add(k);rdA=sig}if(!rdD.size)return[];if(!rdM)rdM=new Uint8Array(N*RDQ*RDQ*4);
 const Z0=new Set();for(const k of rdD){const i=k%MW,j=(k/MW)|0;for(let b=-2;b<=2;b++)for(let a=-2;a<=2;a++)if(inb(i+a,j+b))Z0.add((j+b)*MW+i+a)}rdD.clear();
 const W8=MW*RDQ,SG=new Map(),seg=(i,j)=>{const k=j*MW+i;let s=SG.get(k);if(!s){s=rdSeg(i,j);SG.set(k,s)}return s};
 for(const k of Z0){const i=k%MW,j=(k/MW)|0,R=[],B=[],E=[];let ag=0,ad=9;for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++)if(rdAt(i+a,j+b)){const l=rdLv(rdO[(j+b)*MW+i+a]-1),d=Math.abs(a)+Math.abs(b);const c=[a+.5,b+.5,RDK[l-1][0],seg(i+a,j+b)];R.push(c);if(rdBr(i+a,j+b))E.push(c);if(d<ad){ad=d;ag=l}}
  for(let b=-2;b<=1;b++)for(let a=-2;a<=1;a++)if(rdBox(i+a,j+b))B.push([a+1,b+1]);
  for(let y=0;y<RDQ;y++)for(let x=0;x<RDQ;x++){const u=(x+.5)/RDQ,v=(y+.5)/RDQ;let s=.5,pz=.5,te=.5;for(const c of R){const[cx,cy,hw,L]=c;const px=u-cx,py=v-cy;let m=Math.hypot(px,py)-hw;for(const[a,b]of L){const t=Math.max(0,Math.min(1,(px*a+py*b)/(a*a+b*b))),d=Math.hypot(px-a*t,py-b*t)-hw;m=rdMin(m,d)}s=rdMin(s,m);if(E.includes(c)&&m<te)te=m}
   for(const[cx,cy]of B){const dx=Math.abs(u-cx)-.86,dy=Math.abs(v-cy)-.86,d=Math.hypot(Math.max(dx,0),Math.max(dy,0))+Math.min(0,Math.max(dx,dy))-.1;if(d<pz)pz=d}
   const n=((j*RDQ+y)*W8+i*RDQ+x)*4;rdM[n]=Math.max(0,Math.min(255,(.5-s)*255));rdM[n+1]=Math.max(0,Math.min(255,(.5-pz)*255));rdM[n+2]=ag;rdM[n+3]=Math.max(0,Math.min(255,(.58-te)*255))}}
 rdH.forEach((c,q)=>{const a=q%64,b=(q/64)|0;for(const k of Z0)if(((k%MW)>>3)===a&&(((k/MW)|0)>>3)===b){rdH.delete(q);break}});
 let x0=1e9,y0=1e9,x1=0,y1=0;for(const k of Z0){const i=k%MW,j=(k/MW)|0;if(i<x0)x0=i;if(i>x1)x1=i;if(j<y0)y0=j;if(j>y1)y1=j}return[[x0,y0,x1-x0+1,y1-y0+1]]}
/* minimo morbido: arrotonda gli incroci */
const rdMin=(a,b)=>{const k=.07,h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25};
/* ---------- mappa vecchia (canvas): la stessa forma, a riquadri di 8x8 caselle tenuti in memoria ---------- */
function rdChunk(a,b){const Q=48,n=8*Q,c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),im=g.createImageData(n,n),o=im.data,W8=MW*RDQ,H8=MH*RDQ,PX={};let any=false;
 const mat=l=>{if(PX[l])return PX[l];const q=rdIm(l);if(!q)return null;const d=document.createElement('canvas');d.width=d.height=n;const h=d.getContext('2d',{willReadFrequently:true});h.drawImage(q,a*8%RDS*64,b*8%RDS*64,512,512,0,0,n,n);return PX[l]=h.getImageData(0,0,n,n).data};
 const at=(x,y,e)=>rdM[(Math.max(0,Math.min(H8-1,y))*W8+Math.max(0,Math.min(W8-1,x)))*4+e];
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const u=a*8+(x+.5)/Q,v=b*8+(y+.5)/Q,fx=u*RDQ-.5,fy=v*RDQ-.5,ix=Math.floor(fx),iy=Math.floor(fy),tx=fx-ix,ty=fy-iy,s0=e=>(at(ix,iy,e)*(1-tx)+at(ix+1,iy,e)*tx)*(1-ty)+(at(ix,iy+1,e)*(1-tx)+at(ix+1,iy+1,e)*tx)*ty;
  const r=s0(0),pz=s0(1);if(r<4&&pz<4)continue;const l=at(u*RDQ|0,v*RDQ|0,2);if(!l)continue;const nz=(fbm(u*7+40,v*7+9)-.5)*(l===1?.34:l===2?.24:.07),s=.5-r/255,q=.5-pz/255,d=Math.min(s,q)+nz,al=Math.max(0,Math.min(1,.5-d/.05)),f=Math.max(0,Math.min(1,(.12-d)/.16))*.5,A=al+f*(1-al);if(A<=.01)continue;const mc=mat(l);if(!mc)return;any=true;
  const z=(y*n+x)*4;let e=1;if(l>2&&d>-.06)e=.86;
  for(let w=0;w<3;w++)o[z+w]=(mc[z+w]*e*al+[92,74,44][w]*f*(1-al))/A;o[z+3]=A*255}
 if(!any)return 0;g.putImageData(im,0,0);return c}
function rdDraw(x0,y0,x1,y1){rdBuild();if(!rdM)return;let made=0;for(let b=0;b<MH/8;b++)for(let a=0;a<MW/8;a++){const p=iso(a*8,b*8);if(p[0]-384>x1||p[0]+384<x0||p[1]>y1||p[1]+384<y0)continue;const q=b*64+a;let c=rdH.get(q);if(c===undefined){if(made++>2)continue;c=rdChunk(a,b);if(c!==undefined)rdH.set(q,c)}if(!c)continue;ctx.save();ctx.transform(1,.5,-1,.5,p[0],p[1]);ctx.drawImage(c,0,0);ctx.restore()}}
/* caselle ancora da fare: picchetti e corda; la parte fatta si riempie di terra */
function rdMarks(x0,y0,x1,y1,VX){for(const k of rdU){const o=rdO[k]-1;if(foe(o,ME)||!vis[k])continue;const i=k%MW,j=(k/MW)|0,c=P(i+.5,j+.5);if(c[0]<x0||c[0]>x1||c[1]<y0||c[1]>y1)continue;if(VX)VX.push([c[0]-42,c[1]-24,c[0]+42,c[1]+24]);
  const e=.2,Q=[P(i+e,j+e),P(i+1-e,j+e),P(i+1-e,j+1-e),P(i+e,j+1-e)];if(rdP[k]>0){ctx.globalAlpha=.75*Math.min(1,rdP[k]+.15);poly(Q,'#7d6238');ctx.globalAlpha=1}
  ctx.lineWidth=1.4;ctx.strokeStyle='#e6d3a2cc';ctx.beginPath();Q.forEach((q,n)=>n?ctx.lineTo(q[0],q[1]-4):ctx.moveTo(q[0],q[1]-4));ctx.closePath();ctx.stroke();for(const q of Q){ctx.fillStyle='#4a301b';ctx.fillRect(q[0]-1.2,q[1]-7,2.6,8);ctx.fillStyle='#a0743f';ctx.fillRect(q[0]-1.2,q[1]-7,1.1,7)}}}
/* STRADE fine */
