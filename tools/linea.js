/* LINEA inizio — mura e strade disegnate a mano libera col dito (Carlo, 27/12). Blocco gestito da tools/patch_linea.py: modifica tools/linea.js e rilancia lo script. */
/* Il dito disegna e la linea lo segue, curve comprese; alzato il dito non si è ancora speso niente. Finché non si conferma si corregge:
   - da un capo si allunga, oppure si torna indietro sulla linea per accorciarla;
   - da un punto in mezzo si rifà il pezzo: se si rientra sulla linea il resto rimane, se no si riparte da lì;
   - un tocco lontano dalla linea la allunga dritta fin lì; trascinando lontano dalla linea si sposta la mappa.
   Un tocco sulla linea (o il tasto) la costruisce e si esce: un tracciato alla volta (regola di Carlo, 26/12).
   TR.L = caselle toccate dalla linea, in ordine; TR.prev = la linea di prima, per «Indietro». Che cosa si costruisce davvero lo dice trOut(). */
const LIMAX=120;
let TR=null,TRC={};
const trOn=()=>placing==='wall'||placing==='road',trOff=()=>{TR=null;rdE=false;placing=null};
const trF=(sx,sy)=>{const[x,y]=inv(cam.x+sx/Z,cam.y+sy/Z);return[x,y]},trS=q=>{const p=iso(q[0]+.5,q[1]+.5);return[(p[0]-cam.x)*Z,(p[1]-cam.y)*Z]};
const trEq=(a,b)=>a[0]===b[0]&&a[1]===b[1],trMid=q=>[q[0]+.5,q[1]+.5],trD=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
/* ---------- dal dito alle caselle ---------- */
/* toglie il tremolio: tiene solo i punti che si scostano più di e caselle dalla retta (Douglas-Peucker) */
function trRdp(p,e){if(p.length<3)return p;const a=p[0],b=p[p.length-1],dx=b[0]-a[0],dy=b[1]-a[1],l=dx*dx+dy*dy;let m=0,n=0;
 for(let k=1;k<p.length-1;k++){const t=l?Math.max(0,Math.min(1,((p[k][0]-a[0])*dx+(p[k][1]-a[1])*dy)/l)):0,d=Math.hypot(p[k][0]-a[0]-dx*t,p[k][1]-a[1]-dy*t);if(d>m){m=d;n=k}}
 return m>e?trRdp(p.slice(0,n+1),e).slice(0,-1).concat(trRdp(p.slice(n),e)):[a,b]}
/* caselle da a (esclusa) a b: le strade vanno anche in diagonale, le mura solo di lato in lato, se no resta un varco */
function trSeg(a,b){const di=b[0]-a[0],dj=b[1]-a[1],ai=Math.abs(di),aj=Math.abs(dj),L=[];
 if(placing==='road'){const n=Math.max(ai,aj);for(let s=1;s<=n;s++)L.push([Math.round(a[0]+di*s/n),Math.round(a[1]+dj*s/n)]);return L}
 let i=a[0],j=a[1],u=0,v=0;while(u<ai||v<aj){if(v>=aj||(u<ai&&(u+.5)*aj<=(v+.5)*ai)){i+=Math.sign(di);u++}else{j+=Math.sign(dj);v++}L.push([i,j])}return L}
/* un pezzo lungo che sbanda di una casella sola resta dritto; il capo, però, sta sotto il dito */
function trRas(p){const V=trRdp(p,Math.max(.7,16/(54*Z)));let a=[Math.floor(V[0][0]),Math.floor(V[0][1])];const L=[a];
 for(let k=1;k<V.length;k++){let b=[Math.floor(V[k][0]),Math.floor(V[k][1])];const ai=Math.abs(b[0]-a[0]),aj=Math.abs(b[1]-a[1]);const m=k===V.length-1?.75:1.25;if(aj===1&&ai>3&&Math.abs(V[k][1]-a[1]-.5)<m)b=[b[0],a[1]];else if(ai===1&&aj>3&&Math.abs(V[k][0]-a[0]-.5)<m)b=[a[0],b[1]];L.push(...trSeg(a,b));a=b}return L}
/* niente andirivieni, gomiti inutili né gobbe strette: se dopo pochi passi si è di nuovo accanto alla linea, si taglia corto */
function trPul(L){const st=placing==='road',o=[];for(const q of L){const n=o.length;if(n&&trEq(o[n-1],q))continue;let via=false;
  for(let k=Math.max(0,n-(st?4:6));k<n-1;k++){const a=Math.abs(o[k][0]-q[0]),b=Math.abs(o[k][1]-q[1]);if((st?Math.max(a,b):a+b)>1)continue;o.length=k+1;via=!a&&!b;break}
  if(!via)o.push(q)}return o}
/* casella della linea più vicina a un punto (in caselle): [indice, distanza] */
function trNear(L,f,da=0,a=L.length){let n=-1,m=1e9;for(let k=da;k<a;k++){const d=trD(trMid(L[k]),f);if(d<m){m=d;n=k}}return[n,m]}
/* ---------- il gesto ---------- */
/* da dove parte il dito: n = casella della linea che si prende (-1 = linea nuova), null = lontano dalla linea, si sposta la mappa */
function trGrab(sx,sy){if(!TR)return{n:-1};let n=-1,m=1e9;TR.L.forEach((q,k)=>{const[x,y]=trS(q),d=Math.hypot(x-sx,y-sy)-(k&&k<TR.L.length-1?0:12);if(d<m){m=d;n=k}});return m<=28?{n}:null}
/* s.sl = il dito sta ancora scorrendo sulla linea di prima; appena se ne scosta comincia il pezzo nuovo s.p */
function trStart(d){const s=d.tr;s.on=true;s.old=TR;s.t0=performance.now();if(s.n<0){s.p=[trF(d.sx,d.sy)];return}
 const z=TR.L.length-1;s.rev=s.n===0&&z>0;s.L=s.rev?TR.L.slice().reverse():TR.L;if(s.rev)s.n=z;s.capo=s.n===z;s.sl=true}
function trPt(s,f){if(s.sl){const[n,m]=trNear(s.L,f);if(m<=1.1||s.L.length===1&&m<.8){s.n=n;return}s.sl=false;s.p=[trMid(s.L[s.n])]}
 const p=s.p,z=p.length;if(trD(p[z-1],f)<.15)return;
 /* si torna sui propri passi: il pezzo si accorcia */let arc=trD(p[z-1],f),far=0;for(let k=z-1;k>=0;k--){const d=trD(p[k],f);far=Math.max(far,d);if(arc>1.2&&d<.5&&arc<=2.25*far+.5){p.length=k+1;return}if(k)arc+=trD(p[k],p[k-1])}
 p.push(f);if(p.length>900)s.p=trRdp(p,.2)}
function trCalc(s,fin){let L;if(s.sl)L=s.capo?s.L.slice(0,s.n+1):s.L;else{let p=s.p;const pre=s.L?s.L.slice(0,s.n+1):[],z=p[p.length-1];
  /* chiude il giro sulla casella di partenza */const all=pre.length?pre[0]:[Math.floor(p[0][0]),Math.floor(p[0][1])],n0=pre.length+p.reduce((a,q,k)=>k?a+trD(q,p[k-1]):0,0);
  if((!s.L||s.capo)&&n0>7&&trD(trMid(all),z)<1.3)p=p.concat([trMid(all)]);
  if(s.L&&!s.capo){/* rientra sulla linea: davanti o dietro il punto da cui è partito */const[n,m]=trNear(s.L,z);
   if(m<=1&&n>s.n+1)L=pre.concat(trRas(p.concat([trMid(s.L[n])])),s.L.slice(n));else if(m<=1&&n<s.n-1)L=s.L.slice(0,n+1).concat(trRas(p.concat([trMid(s.L[n])])).reverse(),s.L.slice(s.n))}
  if(!L)L=pre.concat(trRas(p))}
 L=trPul(L);if(s.rev)L=L.slice().reverse();TR={L:L.slice(0,LIMAX*2),prev:s.old}}
function trMove(d,E){if(!trOn())return;const s=d.tr;if(!s.on)trStart(d);for(const e of E)trPt(s,trF(e.clientX,e.clientY));trCalc(s)}
/* alzato il dito. Un tocco con un tremito resta un tocco; via = gesto interrotto (due dita, chiamata): torna com'era */
function trFin(d,via){const s=d.tr;d.tr=null;if(!trOn())return;if(via)TR=s.old;else if(!d.far&&performance.now()-s.t0<350){TR=s.old;trTap(d.sx,d.sy);return}renderPanel(true)}
/* un tocco: sulla linea la costruisce, altrove la allunga dritta fin lì (le mura, se serve, a L) */
function trTap(sx,sy){const f=trF(sx,sy),t=[Math.floor(f[0]),Math.floor(f[1])];if(!inb(t[0],t[1]))return;
 if(!TR){TR={L:[t],prev:null};S('click')}else if(trGrab(sx,sy)){trBuild();return}
 else{const a=TR.L[TR.L.length-1];TR={L:trPul(TR.L.concat(placing==='wall'?wallLine(a,t).slice(1):trSeg(a,t))),prev:TR};S('click')}renderPanel(true)}
/* vicino al bordo la mappa scorre da sola, così si traccia anche oltre lo schermo */
function trTick(dt){const d=drag;if(!d||!d.tr||!d.tr.on||!trOn())return;const s=d.tr,m=Math.min(40,cv.clientHeight*.08),W=cv.clientWidth,
 /* -1…1: quanto il dito è dentro la fascia del bordo */q=(v,a,b)=>v<a+m?-Math.min(1,(a+m-v)/m):v>b-m?Math.min(1,(v-b+m)/m):0,x=q(d.x,0,W),y=q(d.y,$('#top').getBoundingClientRect().bottom,$('#panel').getBoundingClientRect().top);
 if(!x&&!y){s.dentro=true;s.bordo=0;return}if(!s.dentro&&Math.hypot(d.x-d.sx,d.y-d.sy)<80)return;
 /* parte piano: chi sfiora il bordo passando non sposta la mappa */s.bordo=(s.bordo||0)+dt;const v=360*Math.min(1,Math.max(0,s.bordo-.12)/.5)*dt/Z;if(!v)return;cam.x+=x*v;cam.y+=y*v;clampCam();trPt(s,trF(d.x,d.y));trCalc(s)}
/* ---------- che cosa si costruisce ---------- */
/* strada: dove passa l'acqua nasce un ponte, attorno agli edifici si gira (rdPlan) */
function trVia(L){const ok=([i,j])=>{if(!inb(i,j))return false;const q=bAt[j*MW+i];return rdMine(i,j,ME)||rdOk(i,j,ME)||(!!q&&q.type==='bridge'&&q.ow===ME)},o=[],br=[];
 for(let k=0;k<L.length;){if(!o.length||ok(L[k])){o.push(L[k++]);continue}let m=k;while(m<L.length&&!ok(L[m]))m++;const a=o[o.length-1];
  if(m<L.length&&ok(a)){const P0=rdPlan(a,L[m]);if(trEq(P0[P0.length-1],L[m])){o.push(...P0.slice(1));br.push(...P0.br);k=m+1;continue}}while(k<m)o.push(L[k++])}return{L:o,br}}
/* calamita: se un capo si ferma a una casella da un proprio muro (o strada), e ci punta, il buco si chiude */
function trCal(L){const st=placing==='road',mio=(i,j)=>{if(!inb(i,j))return false;if(st)return rdMine(i,j,ME);const q=bAt[j*MW+i];return!!q&&q.ow===ME&&(q.type==='wall'||q.type==='tower')},buono=(i,j)=>st?rdOk(i,j,ME):valid(i,j,1,ME);
 const capo=(q,v)=>{if(!v||!buono(q[0],q[1]))return null;const N4=st?RD8:RD8.slice(0,4);if(N4.some(([a,b])=>mio(q[0]+a,q[1]+b)))return null;const ux=q[0]-v[0],uy=q[1]-v[1];let r=null,m=0;
  for(const[a,b]of N4){const i=q[0]+a,j=q[1]+b;if(a*ux+b*uy<=0||!buono(i,j)||L.some(t=>t[0]===i&&t[1]===j))continue;const n=N4.filter(([c,d])=>mio(i+c,j+d)).length;if(n){const w=(a*ux+b*uy)/Math.hypot(a,b);if(w>m){m=w;r=[i,j]}}}return r};
 const n=L.length;if(n<3)return L;const a=capo(L[0],L[2]),z=capo(L[n-1],L[n-3]);return(a?[a]:[]).concat(L,z?[z]:[])}
/* T = caselle, st = per ognuna: 1 da fare, 2 c'è già, 0 non si può; br = ponti; n, nb = quante e quanti; k = costo; poor = non basta */
function trOut(){if(!TR)return null;const key=[rdV,blds.length,rdE,ME,placing,now|0].join();if(TRC.L!==TR.L||TRC.key!==key){let L=TR.L,br=[];const road=placing==='road';if(road&&!rdE){const v=trVia(L);L=v.L;br=v.br}if(!rdE)L=trCal(L);
   const G=new Set();L=L.filter(q=>{const k=q[1]*MW+q[0];return!G.has(k)&&G.add(k)}).slice(0,LIMAX);br=br.filter(q=>L.some(([i,j])=>q.a===1?j===q.y&&i===q.x+q.w:i===q.x&&j===q.y+q.h)&&L.some(([i,j])=>q.a===1?j===q.y&&i===q.x-1:i===q.x&&j===q.y-1)).slice(0,4);
   rdPB=br;const st=L.map(([i,j])=>{if(rdE)return rdMine(i,j,ME)?1:0;if(road){const q=inb(i,j)&&bAt[j*MW+i];return rdMine(i,j,ME)||(q&&q.type==='bridge')?2:rdOk(i,j,ME)?1:0}const w=wallAt(i,j);return w&&w.ow===ME?2:valid(i,j,1,ME)?1:0});rdPB=[];
   TRC={L:TR.L,key,v:{T:L,st,br,n:st.filter(x=>x===1).length,nb:br.length}}}
 const v=TRC.v,p=players[ME],c=costOf(placing,p),cb=costOf('bridge',p),k={};if(!rdE){for(const r in c)k[r]=(k[r]||0)+c[r]*v.n;if(v.nb)for(const r in cb)k[r]=(k[r]||0)+cb[r]*v.nb}v.k=k;v.poor=!afford(p,k);return v}
function trBuild(){const o=trOut();if(!o)return;if(!o.n&&!o.nb){toast(rdE?'Qui non ci sono tue strade':placing==='road'?'Qui non si può fare una strada':'Qui non si possono fare mura');S('error');return}
 const pts=o.T.filter((q,k)=>o.st[k]===1),u=rdE?[]:ids(sel.filter(s=>s.kind==='u'&&s.type==='villager'));
 if(issue(placing==='wall'?{c:'wall',pts,u}:{c:'road',pts,br:o.br.map(q=>[q.x,q.y,q.a]),x:rdE?1:0,u}))S('place');trOff();renderPanel(true)}
/* ---------- tasti e disegno ---------- */
const trSig=()=>trOn()&&TR?'|'+TR.L.length+','+(TRC.v?TRC.v.n+','+TRC.v.nb:''):'';
const TRI={si:'<path d="M4.500 12.500l5 5L19.500 7"/>',no:'<path d="M9 7L4 12l5 5M4.500 12H15a5 5 0 0 1 0 10h-2" transform="translate(0 -2)"/>'};
function trBtns(p){const L=[],o=trOut();if(o&&!(drag&&drag.tr&&drag.tr.on)){const c=cIc(o.k);L.push({a:'trok',l:rdE?'Togli':'Costruisci',c:c||'gratis',no:!o.n&&!o.nb,hi:!!(o.n||o.nb),sv:rpSvg(TRI.si)},{a:'trb',l:'Indietro',c:'',sv:rpSvg(TRI.no)})}
 else if(placing==='road')L.push(...rdBtns().filter(b=>b.a!=='cancel'));L.push({a:'cancel',l:'Annulla',c:'',hi:!o});return L}
const trHint=()=>toast(rdE?'Passa il dito sulle strade da togliere':'Disegna col dito: la linea ti segue'+(placing==='road'?'. Sul fiume nasce da solo un ponte':'')+'. Due dita spostano la mappa');
function trDraw(){const p=players[ME];let o=trOut(),T,st;if(o){T=o.T;st=o.st}else if(hover&&hover.m){T=[tileOf(hover[0],hover[1])];st=[placing==='wall'?valid(T[0][0],T[0][1],1,ME):rdE?rdMine(T[0][0],T[0][1],ME):rdOk(T[0][0],T[0][1],ME)].map(x=>x?1:0);o={br:[],n:1}}else return;
 const c=costOf(placing,p),cb=costOf('bridge',p),R={...p.res},go=x=>{if(rdE)return true;const ok=afford({res:R},x);if(ok)for(const r in x)R[r]-=x[r];return ok};
 for(const q of o.br){const ok=go(cb);ctx.globalAlpha=.85;brPaint(ctx,q,1,p.color);ctx.globalAlpha=1;ctx.save();ctx.lineWidth=3;ctx.strokeStyle=ok?'#a6ff8f':'#e5533d';brPath(ctx,brCorn(q));ctx.stroke();ctx.restore()}
 ctx.save();ctx.lineWidth=1.2;ctx.globalAlpha=.58;T.forEach(([i,j],k)=>{if(!inb(i,j))return;const x=st[k],col=x===2?'#ffe9b0':x?go(c)?rdE?'#ff8a5c':'#7ee36a':'#e5533d':'#e5533d';poly([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],col,'#fff')});ctx.globalAlpha=1;
 if(TR){/* i due capi, da prendere col dito */const L=TR.L,on=drag&&drag.tr&&drag.tr.on?drag.tr:null,E=L.length>1?[L[0],L[L.length-1]]:[L[0]];E.forEach((q,k)=>{const[x,y]=P(q[0]+.5,q[1]+.5),viv=on&&(on.rev?k===0:k===E.length-1),r=(viv?30:11)/Z;ctx.beginPath();ctx.arc(x,y,r,0,7);if(!viv){ctx.fillStyle='#ffe9b0';ctx.fill()}ctx.lineWidth=(viv?5:4)/Z;ctx.strokeStyle='#2a1a0c';ctx.stroke();if(viv){ctx.lineWidth=2.500/Z;ctx.strokeStyle='#ffe9b0';ctx.stroke()}})}
 ctx.restore()}
/* scritta sopra il dito mentre si disegna, sopra la linea quando è ferma: che cosa fare e quanto costa */
function trLabel(){if(!trOn()||!TR)return;const o=trOut(),L=TR.L,on=drag&&drag.tr&&drag.tr.on?drag.tr:null,W=cv.clientWidth,top=$('#top').getBoundingClientRect().bottom+22,bot=$('#panel').getBoundingClientRect().top-54;
 const nm=placing==='wall'?o.n===1?' tratto':' tratti':o.n===1?' casella':' caselle',S1=(rdE?'Togli ':'')+o.n+nm+(o.nb?o.nb>1?' + '+o.nb+' ponti':' + ponte':'')+(rdE?'':' · '+(costStr(o.k)||'gratis'))+(o.poor?' (non basta)':'');
 const t=on?'':!o.n&&!o.nb?rdE?'Qui non ci sono tue strade':'Qui non si può':L.length===1?'Tocca dove finisce':rdE?'Tocca la linea per togliere':'Tocca la linea per costruire',R=t?[t,S1]:[S1];
 let x,y;if(on){x=drag.x;y=drag.y-62}else{y=1e9;for(const q of L){const c=trS(q);if(c[1]<y){x=c[0];y=c[1]}}y-=46}
 ctx.save();ctx.textAlign='center';ctx.lineJoin='round';ctx.font='700 15px Rubik,system-ui,sans-serif';const w=Math.max(...R.map(s=>ctx.measureText(s).width))/2+10;x=Math.max(w,Math.min(W-w,x));y=Math.max(top,Math.min(bot,y));
 R.forEach((s,n)=>{ctx.font='700 '+(n?13:15)+'px Rubik,system-ui,sans-serif';ctx.lineWidth=4;ctx.strokeStyle='#2a1a0c';ctx.strokeText(s,x,y+n*17);ctx.fillStyle=n||on?o.poor?'#ff9c8a':'#ffe9b0':o.n||o.nb?'#c8ff9f':'#ff9c8a';ctx.fillText(s,x,y+n*17)});ctx.restore()}
/* LINEA fine */
