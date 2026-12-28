/* SEGUI inizio — tasto «Segui»: le truppe (e il prete) vanno dietro a un compagno (Carlo, 28/12/2026: «Dovremmo mettere un tasto segui così almeno le truppe seguono tutte una truppa»). Blocco gestito da tools/patch_segui.py: modifica tools/segui.js e rilancia lo script.
   u.sg = id di chi si segue: un soldato, l'eroe, il prete, un villico, un carretto, anche di un alleato. Finché non arriva un altro ordine:
   - se lui cammina gli stanno dietro al suo passo, ognuno al suo posto; se hanno uno schieramento lo tengono;
   - se lui attacca attaccano con lui; se è fermo difendono i dintorni (SGR caselle) e poi tornano; chi se ne va si porta via anche chi combatte;
   - il prete non combatte: quando ci sono nemici sta dalla parte opposta. Legato alle truppe, benedice e guarisce da solo (prAuto).
   I posti si calcolano una volta per gruppo, non per ogni soldato (sgGr), e le strade passano dalla fila di PERCORSI. */
const SGR=6,SGC=new Map();let SGU=0,SGA=null;
const sgPuo=u=>!!UT[u.type].mil||u.type==='priest',sgD=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y);
const sgSel=()=>sel.filter(u=>u.kind==='u'&&u.ow===ME&&!u.dead&&sgPuo(u)),sgDi=id=>units.filter(u=>u.sg===id&&!u.dead);
/* chi è già legato resta legato quando l'ordine vale anche per la sua guida, quando cambia schieramento e quando il prete usa un potere */
const sgTiene=(cmd,u)=>!!u.sg&&(cmd.c==='form'||cmd.c==='power'||(cmd.c==='move'||cmd.c==='attack')&&[].concat(cmd.u).includes(u.sg));
function sgCapo(u){if(SGA!==units){SGC.clear();SGA=units}const c=SGC.get(u.sg),L=c&&!c.L.dead?c.L:units.find(e=>e.id===u.sg);return L&&!L.dead&&!foe(L.ow,u.ow)?L:null}
function sgVia(u){u.sg=0;u.gv=0;u.post=null;u.sgd=null;if(u.st==='move'){PV.Q.delete(u);u.st='idle';u.path=[]}}
/* un gruppo ha una guida sola: chi tocca uno che segue si mette dietro alla sua guida (in mezzo a un gruppo il dito può prendere chiunque) */
function sgTop(e,us){for(let n=0;e.sg&&n<50;n++){const L=units.find(o=>o.id===e.sg);if(!L||L.dead||us.includes(L))break;e=L}return e}
/* ordine: us seguono e; senza e smettono. Chi seguiva uno di loro passa anche lui alla guida nuova */
function sgCmd(us,e){if(e&&e.kind==='u')e=sgTop(e,us);us=us.filter(u=>sgPuo(u)&&u!==e);if(!e){for(const u of us)sgVia(u);return}if(e.kind!=='u'||e.dead||!us.length||foe(e.ow,us[0].ow))return;
 if(e.sg)sgVia(e);/* niente giri in tondo: la guida seguiva uno di questi */
 const S=new Set(us.map(u=>u.id));us=us.concat(units.filter(u=>u!==e&&!u.dead&&u.ow===us[0].ow&&S.has(u.sg)&&!S.has(u.id)));
 for(const u of us){sgVia(u);u.sg=e.id;u.sgt=0;u.sgn=0;if(u.st!=='idle'&&S.has(u.id)){PV.Q.delete(u);u.st='idle';u.path=[];u.tgt=null}}}

/* ---------- il gruppo ---------- */
/* c.F = chi segue L, c.g = dove si radunano, c.pos = posto di ognuno, c.r = quanto è largo il gruppo, c.foes = nemici vicini. Si rifà al massimo quattro volte al secondo.
   In marcia c.g è un punto della strada di L pochi passi più avanti (c.rf), che si sposta mentre lui cammina: con la meta finale ognuno sceglierebbe una strada sua e il gruppo si aprirebbe. Così le ricerche sono anche brevi */
const SGH=8;
function sgGr(L){let c=SGC.get(L.id);if(c&&now>=c.t&&now-c.t<.25)return c;if(!c||now<c.t||now-c.t>4)c={L,g:null,rf:null,pos:new Map(),r:0,dir:null,k:''};SGC.set(L.id,c);c.t=now;
 c.F=sgDi(L.id);c.foes=units.filter(e=>foe(e.ow,L.ow)&&!e.dead&&sgD(e,L)<=SGR+c.r+2&&visTo(e,L.ow));c.va=L.path.length>0&&L.st!=='attack';
 let g=[L.x,L.y];if(c.va){const Z=L.path,n=Z.length-1;let i=Z.indexOf(c.rf);if(i<0||i<SGH/2&&i<n){i=Math.min(SGH,n);while(i<n&&!pas(Z[i][0]|0,Z[i][1]|0))i++;c.rf=Z[i]}g=[c.rf[0],c.rf[1]]}else if(PV.Q.has(L)&&c.g)g=c.g;
 const k=c.F.map(u=>u.id+'.'+(u.fm||0)).join()+(c.foes.length?'!':'');
 if(c.k!==k||!c.g||Math.hypot(g[0]-c.g[0],g[1]-c.g[1])>(c.va?.6:1.2)){c.k=k;c.g=g;sgPosti(c,L)}
 /* la guida va al passo dei suoi, così il gruppo resta unito: solo quando esegue un ordine di movimento dello stesso giocatore, e non per chi è rimasto lontano */
 if(c.va&&L.st==='move'&&!L.sg){let v=9,w=1;for(const u of c.F)if(u.ow===L.ow&&!u.sgl){v=Math.min(v,scV(u));if(sgD(u,L)>c.r+2.5&&u.st==='move')w=.75}L.gv=v<9?Math.min(1,v/scV(L)*w):0}
 if(L.type==='priest'&&c.F.length)prAuto(L);return c}
function sgPosti(c,L){const F=c.F,g=c.g,dx=g[0]-L.x,dy=g[1]-L.y,l=Math.hypot(dx,dy);if(l>1.5)c.dir=[dx/l,dy/l];else if(!c.dir){const f=L.fd||[1,1],m=Math.hypot(f[0],f[1])||1;c.dir=[f[0]/m,f[1]/m]}
 c.pos.clear();c.r=0;if(!F.length)return;PO=F[0].ow;const S=new Set(F),M=scMil(F),k=scK(M),took=[g];
 if(k){for(const u of M)u.fm=k;/* schierati dietro alla guida; attorno se è un cerchio; davanti se la guida non combatte */
  const A=M.filter(u=>!scFar(u)).length,P=scSlots(k,A,M.length-A),h=k==='cerchio'?0:(P.reduce((m,q)=>Math.min(m,q[0]),0)/-2+1.1)*(UT[L.type].mil?-1:1);
  scGo(M,g[0]+c.dir[0]*h,g[1]+c.dir[1]*h,k,c.dir,null,4,(all,Q)=>all.forEach((u,i)=>{let q=Q[i];const a=q[0]-g[0],b=q[1]-g[1],d=Math.hypot(a,b);if(d<.7){const w=d>.05?[a/d,b/d]:[-c.dir[1],c.dir[0]],n=[g[0]+w[0]*.8,g[1]+w[1]*.8];if(pas(n[0]|0,n[1]|0))q=n}c.pos.set(u.id,q);took.push(q)}))}
 /* gli altri nelle caselle libere attorno, dal prete ai guerrieri: chi è più debole sta più vicino alla guida */
 for(const u of units)if(u!==L&&!S.has(u)&&!u.dead&&Math.hypot(u.x-g[0],u.y-g[1])<14){const z=u.path[u.path.length-1];took.push(z?[z[0],z[1]]:[u.x,u.y])}
 const R=F.filter(u=>!c.pos.has(u.id)),cl=u=>u.type==='priest'?0:scFar(u)?1:2;R.sort((a,b)=>cl(a)-cl(b)||a.id-b.id);
 const free=[],s=[g[0]|0,g[1]|0],seen=new Set([s[1]*MW+s[0]]),Q=[s];for(let h=0;h<Q.length&&h<900&&free.length<R.length+30;h++){const[i,j]=Q[h],x=i+.5,y=j+.5;if(pas(i,j)&&!took.some(q=>Math.abs(q[0]-x)<.7&&Math.abs(q[1]-y)<.7))free.push([x,y]);
  for(const[a,b]of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]]){const n=b*MW+a;if(inb(a,b)&&!seen.has(n)&&psVa(i,j,a,b)){seen.add(n);Q.push([a,b])}}}
 let f=null;if(c.foes.length){let x=0,y=0;for(const e of c.foes){x+=e.x-g[0];y+=e.y-g[1]}const m=Math.hypot(x,y)||1;f=[g[0]-x/m*3,g[1]-y/m*3]}
 const T=R.map(u=>{if(!free.length)return[g[0],g[1]];let n=0;if(f&&u.type==='priest')free.forEach((q,i)=>{if(Math.hypot(q[0]-f[0],q[1]-f[1])<Math.hypot(free[n][0]-f[0],free[n][1]-f[1]))n=i});return free.splice(n,1)[0]});
 /* chi va dove: visti dalla guida, così in marcia nessuno taglia la strada a un altro */
 const D=(u,q)=>(u.x-L.x-q[0]+g[0])**2+(u.y-L.y-q[1]+g[1])**2;for(let t=0,mo=1;mo&&t<6;t++){mo=0;for(let i=0;i<R.length;i++)for(let j=i+1;j<R.length;j++)if(cl(R[i])===cl(R[j])&&D(R[i],T[j])+D(R[j],T[i])<D(R[i],T[i])+D(R[j],T[j])-.01){[T[i],T[j]]=[T[j],T[i]];mo=1}}
 R.forEach((u,i)=>c.pos.set(u.id,T[i]));for(const q of c.pos.values())c.r=Math.max(c.r,Math.hypot(q[0]-g[0],q[1]-g[1]))}

/* ---------- ogni soldato ---------- */
function sgTick(u,dt){const p=players[u.ow];if(p.ai){sgVia(u);return}const L=sgCapo(u);
 if(!L){sgVia(u);if(isHum(u.ow)&&!(now-(p.sgs||-9)<4)){p.sgs=now;say(u.ow,'Chi guidava non c\'è più: ora non seguono nessuno')}return}
 /* attacco ordinato insieme alla guida: prima si finisce quello */
 if(u.nx){scTick(u,dt);return}if(u.fo){if(u.st!=='idle')return;u.fo=0}
 if(u.sgt>now&&u.sgt<now+1)return;u.sgt=now+.25+u.id%5*.02;u.post=null;const c=sgGr(L),d=sgD(u,L);if(u.type==='priest')prAuto(u);
 if(UT[u.type].mil){if(u.st==='attack'){const e=u.tgt;if(!e||e.dead||e===L.tgt)return;
   if(!(c.va&&d>SGR+c.r+1)&&dEnt(L,e)<=SGR+c.r+3)return;u.st='idle';u.tgt=null;u.path=[];u.sgr=now+1.5}
  else if(!(u.sgr>now)){const e=sgEye(u,L,c);if(e){setAttack(u,e);return}}}
 const q=c.pos.get(u.id);if(!q||PV.Q.has(u))return;u.sgl=d>c.r+(u.sgl?3.5:5)?1:0;/* rimasto lontano: prima raggiunge la guida (le taglia la strada, se cammina), poi prende il suo posto */
 const z=u.sgl?(L.path.length?L.path[Math.min(L.path.length-1,d*.7|0)]:[L.x,L.y]):q,o=u.sgd,st=!!o&&Math.hypot(o[0]-z[0],o[1]-z[1])<(u.sgl?Math.max(3,d*.35):.3);
 if(u.st==='move'&&st){u.gv=sgPasso(u,L,c);return}
 if(Math.hypot(u.x-z[0],u.y-z[1])<.35){if(u.st==='move'){u.st='idle';u.path=[]}u.gv=0;return}
 if(u.st!=='move'&&st&&Math.hypot(u.x-o[0],u.y-o[1])>.5){if(now<(u.sgn||0))return;u.sgn=now+4}else u.sgn=now+1.2;/* posto che non si raggiunge: si riprova di rado */
 u.sgd=z;moveG(u,z[0],z[1],u.sgl?undefined:z);u.fd=c.dir;u.fa=1;u.gv=sgPasso(u,L,c)}
/* in marcia: chi è avanti rallenta, chi è indietro va al suo passo normale (0) */
function sgPasso(u,L,c){if(u.sgl||!c.va)return 0;const k=scV(L)*(L.gv&&L.st==='move'?L.gv:1)/scV(u),a=L.path.indexOf(c.rf)+1-u.path.length;return a>3?.35:a>1?Math.min(1,k*.7):a>=-1?Math.min(1,k):0}
/* chi attaccare: difensivo = solo chi arriva a tiro; offensivo = chi è vicino alla guida. In marcia solo chi ci sta attaccando */
function sgEye(u,L,c){const r=u.rng||UT[u.type].range,df=u.at==='d';let b=null,m=df?(r>2?r:2.4):1e9;
 for(const e of c.foes){if(e.dead||!visTo(e,u.ow))continue;const a=sgD(e,u);if(a>=m||sgD(e,L)>SGR+c.r)continue;if(c.va&&!df&&a>2.2&&!(e.tgt&&(e.tgt===L||e.tgt.sg===L.id)))continue;m=a;b=e}
 if(b||df)return b;const t=L.st==='attack'?L.tgt:null;if(t&&!t.dead&&foe(t.ow,u.ow)&&visTo(t,u.ow))return t;
 if(!c.va){m=4.5;for(const e of blds){if(e.type==='bridge'||!foe(e.ow,u.ow))continue;const a=dEnt(L,e);if(a<m&&visTo(e,u.ow)){m=a;b=e}}}return b}

/* ---------- il prete fa da solo ----------
   Carlo, 28/12/2026: «Benedici e guarisci dovrebbero essere azioni automatizzate per il prete che segue le truppe». Vale se segue qualcuno o se le truppe seguono lui. Ispira resta a mano.
   Guarisce solo se la cura serve davvero (metà vita persa conta 1, un eroe 2,5: ci vuole circa un ferito serio ogni tre soldati, mai per un graffio);
   benedice quando inizia lo scontro, se metà delle truppe vicine non è già benedetta e i nemici non sono quattro gatti. */
function prAuto(u){const p=players[u.ow];if(p.ai||u.dead||now-u.atkT<1.2||u.pra>now&&u.pra<now+1)return;u.pra=now+.5;const F=p.res.faith||0;if(F<Math.min(PW.g.c,PW.b.c))return;
 const V=alliesNear(u.x,u.y,u.ow,PRR),A=V.filter(e=>UT[e.type].mil);if(!A.length)return;let v=0,g=false,th=0;
 for(const e of V){if(e.type==='cart')continue;const q=Math.min(1,(e.maxhp-e.hp)/e.maxhp*2);if(q>.35)v+=q*(e.type==='hero'?2.5:1);if(q>=.6)g=true}
 if(g&&F>=PW.g.c&&v>=Math.max(1,Math.min(2.5,A.length*.3))){prPow(u,'g');return}if(F<PW.b.c)return;
 for(const e of A)th+=e.hp;const E=units.filter(e=>foe(e.ow,u.ow)&&!e.dead&&UT[e.type].mil&&sgD(e,u)<=PRR+3&&visTo(e,u.ow)),lt=e=>now-e.atkT<2.5;let fh=E.reduce((s,e)=>s+e.hp,0);
 for(const b of blds)if(BT[b.type].shoot&&b.built>=1&&foe(b.ow,u.ow)&&distRect(u.x,u.y,b.x,b.y,b.w,b.h)<=BT[b.type].shoot.range+2&&visTo(b,u.ow))fh+=150;
 if(fh>=th*.3&&(A.some(e=>e.st==='attack'&&lt(e))||E.some(lt))&&A.filter(e=>!(e.bless>now)).length>=Math.max(1,A.length/2))prPow(u,'b')}

/* il prete u è legato alle truppe? */
const prDa=u=>!!u.sg||units.some(o=>o.sg===u.id&&!o.dead&&!!UT[o.type].mil);

/* ---------- tasto e tocchi ---------- */
const sgNome=e=>e.type==='hero'?e.hd.n:haNome(e)?nomeV(e):uName(e.type,players[e.ow],uSet(e)).toLowerCase();
/* chi è selezionato segue qualcuno, o qualcuno segue lui */
const sgLeg=()=>{const s=sgSel(),L=s.filter(u=>u.sg);for(const u of units)if(u.sg&&u.ow===ME&&!u.dead&&!L.includes(u)&&sel.some(e=>e.id===u.sg))L.push(u);return L};
function sgBtns(){const r=[{a:'cancel',l:'Annulla',c:'lascia com\'è'}],n=sgLeg().length;if(n)r.push({a:'sgoff',l:'Non seguire più',c:n>1?'in '+n+' si fermano':'si ferma'});return r}
/* la persona più vicina al dito: in mezzo a un gruppo basta toccare lì attorno */
function sgCerca(sx,sy,touch){const e=tcPick(sx,sy,touch,false);if(e&&e.kind==='u')return e;let b=null,m=touch?34:20;for(const u of units){if(u.dead||foe(u.ow,ME))continue;const p=iso(u.x,u.y),d=Math.hypot((p[0]-cam.x)*Z-sx,(p[1]-16-cam.y)*Z-sy);if(d<m){m=d;b=u}}return b||e}
function sgPro(e){const M=sgSel();if(e&&e.kind==='b'&&!foe(e.ow,ME)&&scMil(M).length){SGU=0;scPro(e);return}
 if(!e||e.kind!=='u'||foe(e.ow,ME)){toast('Tocca un compagno: un soldato, l\'eroe, il prete...');S('error');return}
 e=sgTop(e,M);const L=M.filter(u=>u!==e);if(!L.length){toast('Tocca qualcun altro da seguire');S('error');return}SGU=PRO=0;
 if(!issue({c:'follow',u:ids(L),e:e.id}))return;if(NET.role==='guest')for(const u of L)u.sg=e.id;FL={e,t0:performance.now(),c:'166,255,143'};S('ack');
 toast((L.length>1?'In '+L.length+' seguono ':sgNome(L[0])+' segue ')+sgNome(e)+(e.ow===ME?': ora basta muovere chi guida':''));if(e.ow===ME)sel=[e]}
function sgTap(a){if(a==='sgu'){SGU=1;PRO=RLY=0;S('click');return}const L=sgLeg();SGU=0;if(!L.length)return;issue({c:'follow',u:ids(L)});if(NET.role==='guest')for(const u of L)u.sg=0;S('click');toast(L.length>1?'Non seguono più':'Non segue più')}
/* insegna sopra chi guida, con quanti lo seguono: si vede quando è selezionato lui o chi lo segue */
function sgDraw(){const G=new Map();for(const e of sel){if(e.kind!=='u')continue;const id=e.sg&&e.ow===ME?e.sg:e.id;if(!G.has(id))G.set(id,0)}if(!G.size)return;for(const u of units)if(u.sg&&!u.dead&&G.has(u.sg))G.set(u.sg,G.get(u.sg)+1);
 for(const[id,n]of G){if(!n)continue;const e=units.find(o=>o.id===id);if(!e||e.dead||!visTo(e,ME))continue;const[x,y]=P(e.x,e.y),h=y-(e.type==='hero'?96:e.type==='cart'?70:60);
  ctx.save();ctx.translate(x,h);ctx.lineCap='round';ctx.lineJoin='round';ctx.strokeStyle='#2a180c';ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(-12,-11);ctx.lineTo(12,-11);ctx.stroke();ctx.strokeStyle='#b98a52';ctx.lineWidth=2.5;ctx.stroke();
  ctx.fillStyle=players[e.ow].color;ctx.strokeStyle='#2a180c';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(-10,-9.5);ctx.lineTo(10,-9.5);ctx.lineTo(10,9);ctx.lineTo(0,5);ctx.lineTo(-10,9);ctx.closePath();ctx.fill();ctx.stroke();
  ctx.font='700 12px Rubik,system-ui,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineWidth=3;ctx.strokeStyle='#2a180c';ctx.strokeText(n,0,-1.5);ctx.fillStyle='#fff6df';ctx.fillText(n,0,-1.5);ctx.restore()}}
/* SEGUI fine */
