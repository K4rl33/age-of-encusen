/* SCHIERAMENTI inizio — schieramenti storici delle truppe, atteggiamento, protezione di un edificio e punto di raduno di Centro e caserme. Blocco gestito da tools/patch_schieramenti.py: modifica tools/schieramenti.js e rilancia lo script. */
/* Fonti: falange e distanze tra gli uomini da Asclepiodoto IV (4, 2 e 1 cubito); arcieri dietro le file da Arriano, Schieramento contro gli Alani;
   cuneo da Vegezio III («testa di porco», stretto davanti e largo dietro); testuggine da Cassio Dione XLIX 30 (truppe leggere al centro, scudi fuori);
   triplice schiera a scacchiera e veliti davanti dalla legione manipolare; cerchio (orbis) da Cesare, Guerra gallica IV 37 e V 33. */
const scP=l=>rpSvg(l.map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r||2}" fill="#f4e6c8" stroke="none"/>`).join('')),scG=(X,Y,r)=>Y.flatMap(y=>X.map(x=>[x,y,r]));
const SCH={falange:{l:'Falange',t:'Falange: file serrate. Forte davanti, debole ai fianchi',i:[...scG([3,7.5,12,16.5,21],[6,10.5]),...scG([5.2,12,18.8],[18],1.6)]},
 triplice:{l:'Triplice',t:'Triplice schiera romana a scacchiera: attacco migliore',i:[...scG([3,7,17,21],[5]),...scG([10,14],[12]),...scG([3,7,17,21],[19])]},
 cuneo:{l:'Cuneo',t:'Cuneo: sfonda le linee, ma si espone',i:[[12,4],[9.5,9],[14.5,9],[7,14],[12,14],[17,14],[4.5,19],[9.5,19],[14.5,19],[19.5,19]]},
 testuggine:{l:'Testuggine',t:'Testuggine: scudi contro frecce e torri, ma lenta',i:scG([6,10,14,18],[6,10,14,18],2.2)},
 cerchio:{l:'Cerchio',t:'Cerchio: si difende da ogni lato, arcieri dentro',i:[[12,3.5],[18,6],[20.5,12],[18,18],[12,20.5],[6,18],[3.5,12],[6,6],[10,12,1.6],[14,12,1.6]]},
 veliti:{l:'Veliti',t:'Veliti: tiratori sparsi davanti, guerrieri in riserva',i:[...scG([4,12,20],[4],1.6),...scG([8,16],[9],1.6),...scG([4,8,12,16,20],[18])]}};
for(const k in SCH)SCH[k].sv=scP(SCH[k].i);
const scMil=us=>us.filter(u=>UT[u.type].mil),scFar=u=>!UT[u.type].mil||(u.rng||UT[u.type].range)>2,scV=u=>u.hd?u.hd.spd*(hasTr(u,'mount')?1.2:1):UT[u.type].speed;
/* posti [avanti, di lato]: i primi nm per chi combatte da vicino, gli altri per i tiratori. g stringe il fronte quando lo spazio è poco */
function scSlots(k,nm,nf,g=1){const n=nm+nf,out=[];let f=0;const row=(c,dl,o=0)=>{for(let i=0;i<c;i++)out.push([-f,(i-(c-1)/2)*dl+o])},block=(m,w,dl,df)=>{for(let a=0;a<m;a+=w){row(Math.min(w,m-a),dl);f+=df}};
 const wid=(m,d)=>Math.max(2,Math.min(12,Math.round(Math.ceil(m/d)*g))),dep=m=>m<=3?1:Math.max(2,Math.min(8,Math.round(Math.sqrt(m/1.8)))); // la falange vera era profonda 8 file: qui in proporzione
 if(k==='falange'){const w=wid(nm||nf,dep(nm||nf));block(nm,w,.78,.78);if(nm)f+=.35;block(nf,Math.max(2,Math.ceil(w*.78/.95)),.95,.95)}
 else if(k==='triplice'){/* tre linee 2:2:1 di manipoli affiancati, la seconda copre i vuoti della prima */
  const a=Math.ceil(nm*.4),b=Math.min(nm-a,a),L=[a,b,nm-a-b],mw=nm>=24?3:2,md=nm>=40?3:2,per=mw*.75+1.05;
  const q1=Math.max(1,Math.round(a/mw/md*g)),ln=(m,q)=>{let h=0;for(let c=0;c<q;c++){const z=Math.floor(m/q)+(c<m%q?1:0);for(let i=0;i<z;i++){const y=(i/mw)|0,w=Math.min(mw,z-y*mw);out.push([-f-y*.75,(c-(q-1)/2)*per+(i%mw-(w-1)/2)*.75]);h=Math.max(h,y+1)}}f+=h*.75+.65};
  L.forEach((m,i)=>m&&ln(m,Math.min(m,i===1?q1+1:q1)));if(nf)block(nf,wid(nf,dep(nf)),1.1,1)}
 else if(k==='cuneo'){for(let r=1;out.length<nm;r++){row(Math.min(r,nm-out.length),.85);f+=.8}if(nf){f+=nm?.3:0;block(nf,Math.max(2,Math.ceil(Math.sqrt(nm*2))),.95,.95)}}
 else if(k==='testuggine'){const c=Math.max(2,Math.ceil(Math.sqrt(n)*Math.max(.8,g))),R=Math.ceil(n/c),A=[];for(let i=0;i<n;i++){const y=(i/c)|0,w=y===R-1?n-y*c:c,x=i%c;A.push([-y*.62,(x-(w-1)/2)*.62,y===0||y===R-1||x===0||x===w-1?0:1])}A.sort((a,b)=>a[2]-b[2]);for(const q of A)out.push([q[0],q[1]])}
 else if(k==='cerchio'){const inn=nm?nf:0,ring=n-inn,ri=[];for(let r=0;ri.length<inn;r++){const c=r?Math.min(inn-ri.length,Math.floor(6.28*r)):inn>3?1:inn,rr=!r&&inn>1&&inn<4?.5:r*.85;for(let j=0;j<c;j++)ri.push([Math.cos(j/c*6.283)*rr,Math.sin(j/c*6.283)*rr])}
  const R=Math.max(ring>1?1:0,ring*.85/6.283,inn?Math.hypot(...ri[inn-1])+.95:0);for(let i=0;i<ring;i++)out.push([Math.cos(i/ring*6.283)*R,Math.sin(i/ring*6.283)*R]);out.push(...ri)}
 else{/* veliti: tiratori in ordine aperto davanti, il resto serrato dietro */const op=nf||nm,w=wid(op,op>3?2:1),F=[];for(let a=0,y=0;a<op;a+=w,y++){const c=Math.min(w,op-a);for(let i=0;i<c;i++)F.push([-y*1.1,(i-(c-1)/2)*1.4+(y%2?.7:0)]);f=(y+1)*1.1}
  if(!nf)return F;f+=.5;block(nm,wid(nm,dep(nm)),.9,.9);out.push(...F)}
 return out}
/* mette us in (x,y) nello schieramento k, rivolti a dir o verso la meta. Direzione solo su 8 lati, così le file sono dritte;
   se non ci sta intero si sposta di poco o stringe il fronte; tutti al passo del più lento. P0 = posti già pronti (cerchio attorno a un edificio) */
function scGo(us,x,y,k,dir,P0,near=4,dai){PO=us[0].ow;let cx=0,cy=0;for(const u of us){cx+=u.x/us.length;cy+=u.y/us.length}
 if(!P0&&(!inb(x|0,y|0)||!pas(x|0,y|0))){const q=formation(x,y,1)[0];x=q[0];y=q[1]}
 let dx=x-cx,dy=y-cy;if(dir||Math.hypot(dx,dy)<1.5)[dx,dy]=dir||us[0].fd||[1,1];const an=Math.round(Math.atan2(dy,dx)/(Math.PI/4))*Math.PI/4;dx=Math.cos(an);dy=Math.sin(an);
 const A=us.filter(u=>!scFar(u)),B=us.filter(scFar),n=us.length,mid=P=>P.reduce((m,q)=>Math.min(m,q[0]),0)/2,ok=(a,b)=>inb(a|0,b|0)&&pas(a|0,b|0);
 const abs=(P,X,Y)=>{const m=P0||k==='cerchio'?0:mid(P);return P.map(q=>[X+dx*(q[0]-m)-dy*q[1],Y+dy*(q[0]-m)+dx*q[1]])};
 let S=null;if(P0)S=abs(P0,x,y);else{let bv=-9;const C=[],seen=new Set([(y|0)*MW+(x|0)]),Q=[[x|0,y|0,0]];for(let h=0;h<Q.length;h++){const[i,j,d]=Q[h];C.push(h?[i+.5,j+.5,d]:[x,y,0]);if(d<near)for(const[a,b]of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]]){const c=b*MW+a;if(inb(a,b)&&!seen.has(c)&&pas(a,b)){seen.add(c);Q.push([a,b,d+1])}}}
  for(const g of[1,.75,.5]){const P=scSlots(k,A.length,B.length,g);for(const[a,b,d]of C){const q=abs(P,a,b),v=q.reduce((t,z)=>t+(ok(z[0],z[1])?1:0),0)/n-d*.01-(1-g)*.1;if(v>bv){bv=v;S=q}}}}
 /* solo terreno collegato alla meta, mai due nello stesso punto */
 const s0=formation(x,y,1)[0],con=new Set([(s0[1]|0)*MW+(s0[0]|0)]),Q=[[s0[0]|0,s0[1]|0,0]],free=[];for(let h=0;h<Q.length;h++){const[i,j,d]=Q[h];if(pas(i,j))free.push([i+.5,j+.5]);if(d<18)for(const[a,b]of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]]){const c=b*MW+a;if(inb(a,b)&&!con.has(c)&&psVa(i,j,a,b)){con.add(c);Q.push([a,b,d+1])}}}
 const took=[],busy=(a,b)=>took.some(q=>Math.hypot(q[0]-a,q[1]-b)<.55),bad=[];S.forEach((q,i)=>{if(inb(q[0]|0,q[1]|0)&&con.has((q[1]|0)*MW+(q[0]|0))&&pas(q[0]|0,q[1]|0))took.push(q);else bad.push(i)});
 for(const i of bad){let m=1e9,r=null;for(const t of free){const d=Math.hypot(t[0]-S[i][0],t[1]-S[i][1]);if(d<m&&!busy(t[0],t[1])){m=d;r=t}}S[i]=r||[x,y];took.push(S[i])}
 /* chi va dove: scambi finché i percorsi non si incrociano più */
 const all=A.concat(B),D=(u,q)=>(u.x-q[0])**2+(u.y-q[1])**2,cl=i=>i<A.length;for(let t=0,mo=1;mo&&t<8;t++){mo=0;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(cl(i)===cl(j)&&D(all[i],S[j])+D(all[j],S[i])<D(all[i],S[i])+D(all[j],S[j])-.01){[S[i],S[j]]=[S[j],S[i]];mo=1}}
 if(dai){dai(all,S);return}
 const v=Math.min(...us.map(scV))*(k==='testuggine'?.6:k==='falange'?.85:1),ro=P0||k==='cerchio';
 all.forEach((u,i)=>{const r=S[i];moveG(u,r[0],r[1],r);
  u.gv=v/scV(u);u.fd=ro&&Math.hypot(r[0]-x,r[1]-y)>.6?[r[0]-x,r[1]-y]:[dx,dy];u.fa=1;u.post=r})}
const scK=us=>{const m=scMil(us);return m.length>1&&(m.find(u=>u.fm)||{}).fm||0};
/* ordine di movimento di un gruppo: se ha uno schieramento lo mantiene */
function scMove(us,x,y){const k=scK(us);if(k){for(const u of scMil(us))u.fm=k;scGo(us,x,y,k);return}const f=formation(x,y,us.length);us.forEach((u,n)=>{moveG(u,f[n][0],f[n][1]);u.post=f[n]})}
function scForm(us,k){let m=scMil(us);if(k&&!Object.hasOwn(SCH,k))return;for(const u of m)u.fm=k||0;m=m.filter(u=>!u.sg);if(!k||m.length<2)return;const g=m[0].gd&&byId(m[0].gd);if(g){scGuard(m,g);return}
 let x=0,y=0;for(const u of m){x+=u.x/m.length;y+=u.y/m.length}const e=rpNear({x,y},rpFoes(m[0].ow).filter(e=>Math.hypot(e.x-x,e.y-y)<14));scGo(m,x,y,k,e?[e.x+(e.w||0)/2-x,e.y+(e.h||0)/2-y]:null,null,10)}
/* attacco ordinato: un gruppo schierato arriva compatto a pochi passi dal nemico e poi carica */
function scAttack(us,e){const k=scK(us),m=scMil(us);let x=0,y=0;for(const u of us){x+=u.x/us.length;y+=u.y/us.length}const ex=e.x+(e.w||0)/2,ey=e.y+(e.h||0)/2,d=Math.hypot(ex-x,ey-y),st=3.8+(e.w||0)/2;
 if(k&&m.length>2&&d>st+2){for(const u of m)u.fm=k;scGo(m,ex-(ex-x)/d*st,ey-(ey-y)/d*st,k,[ex-x,ey-y]);for(const u of m){u.nx=e.id;u.nt=0}for(const u of us)if(!m.includes(u))setAttack(u,e)}else for(const u of us)setAttack(u,e);for(const u of us){u.fo=1;u.kill=e.type==='hero'&&e.kind==='u'&&e.hp<=e.maxhp*.1}}

/* ---------- atteggiamento e protezione ---------- */
/* u.at='d' difensivo: tiene il posto e colpisce solo chi arriva a tiro. Altrimenti offensivo: assale chi vede e insegue. u.gd = edificio protetto */
const GDR=7,scBD=(b,e)=>distRect(e.x,e.y,b.x,b.y,b.w,b.h);
function scEye(u){const r=u.rng||UT[u.type].range;if(u.gd){const b=byId(u.gd);if(b&&!b.dead){let t=null,m=1e9;for(const e of units){if(e.dead||!foe(e.ow,u.ow)||!visTo(e,u.ow)||scBD(b,e)>GDR)continue;const d=Math.hypot(e.x-u.x,e.y-u.y);if(d<m){m=d;t=e}}return t}}
 return u.at==='d'?findEnemy(u.x,u.y,u.ow,r>2?r:2.4,false):findEnemy(u.x,u.y,u.ow,sightOf(u)+(isHum(u.ow)?2:0),true)}
function scTick(u,dt){if(u.nx){/* in marcia verso l'attacco */const e=byId(u.nx);if(!e||e.dead||!foe(e.ow,u.ow)){u.nx=0;return}const c=u.st==='move'&&findEnemy(u.x,u.y,u.ow,3,false);if(c){u.nx=0;setAttack(u,c);return}if(u.st==='idle'){u.nt+=dt;if(u.nt>2.5||!units.some(o=>o.nx===u.nx&&o.ow===u.ow&&o.st==='move'&&!o.dead)){const t=u.nx;for(const o of units)if(o.nx===t&&o.ow===u.ow&&o.st==='idle'){if(visTo(e,o.ow)){o.nx=0;setAttack(o,e)}else{o.nt=0;moveG(o,e.x,e.y);if(!o.path.length&&!PV.Q.has(o))o.nx=0}}}}else if(u.st!=='move')u.nx=0;return}
 if(u.gd){const b=byId(u.gd);if(!b||b.dead||foe(b.ow,u.ow)){u.gd=0;return}}
 if(u.fo){if(u.st==='idle'){u.fo=0;u.post=null}else return}if(u.st==='idle'&&!u.post)u.post=[u.x,u.y];if(!u.post)return;
 if(u.st==='attack'&&u.tgt){const e=u.tgt,far=u.gd?e.kind==='u'&&scBD(byId(u.gd),e)>GDR+2:Math.hypot(u.x-u.post[0],u.y-u.post[1])>3.2;if(far){u.st='idle';u.tgt=null;u.path=[];u.sc=1}else return}
 if(u.st==='idle'&&Math.hypot(u.x-u.post[0],u.y-u.post[1])>.3){u.bk=(u.bk||0)-dt;if(u.bk<=0){u.bk=1;if(scEye(u))return;const q=u.post;moveU(u,q[0],q[1]);const z=u.path[u.path.length-1];if(z&&(z[0]|0)===(q[0]|0)&&(z[1]|0)===(q[1]|0))u.path[u.path.length-1]=q;else if(!z)u.path=[q];u.fa=u.fd?1:0}}}
/* Proteggi: chi è schierato si mette davanti all'edificio, dal lato del nemico più vicino; gli altri tutt'intorno */
function scGuard(us,b){const m=scMil(us);if(!m.length)return;const k=scK(m),x=b.x+b.w/2,y=b.y+b.h/2,e=rpNear({x,y},rpFoes(m[0].ow));let d=e?[e.x+(e.w||0)/2-x,e.y+(e.h||0)/2-y]:[MW/2-x,MH/2-y];const L=Math.hypot(...d)||1;d=[d[0]/L,d[1]/L];
 if(k&&k!=='cerchio'){for(const u of m)u.fm=k;const R=Math.max(b.w,b.h)/2+2.5;scGo(m,x+d[0]*R,y+d[1]*R,k,d)}
 else{const n=m.length,R=Math.max(Math.max(b.w,b.h)/2+1.6,n*.8/6.283);scGo(m,x,y,'cerchio',d,Array.from({length:n},(_,i)=>[Math.cos(i/n*6.283)*R,Math.sin(i/n*6.283)*R]))}
 for(const u of m){u.gd=b.id;u.fo=0}}
function scAt(us,a){for(const u of scMil(us)){u.at=a==='d'?'d':'o';u.nx=0;u.fo=0;if(u.at==='d'&&!u.gd&&u.st!=='move')u.post=[u.x,u.y]}}
/* effetto in battaglia, solo finché si resta in formazione (almeno altri due vicini) */
function scOk(u){if(!u.fm||u.kind!=='u')return false;if(!(now-u.ft<1)){u.ft=now;let n=0;for(const o of units)if(o!==u&&o.fm===u.fm&&o.ow===u.ow&&!o.dead&&Math.hypot(o.x-u.x,o.y-u.y)<3)n++;u.fk=n>1}return u.fk}
function scHit(s,e){let k=1;const far=!!s&&(s.kind!=='u'||scFar(s));if(s&&scOk(s))k*={triplice:1.1,cuneo:1.2,testuggine:.7}[s.fm]||(s.fm==='veliti'&&far?1.15:1);
 if(e.fm&&scOk(e))switch(e.fm){case 'falange':if(s&&e.fd){const x=s.x+(s.w||0)/2-e.x,y=s.y+(s.h||0)/2-e.y,c=(x*e.fd[0]+y*e.fd[1])/((Math.hypot(x,y)||1)*(Math.hypot(...e.fd)||1));k*=c>.4?.75:1.15}break;case 'cuneo':k*=1.1;break;case 'testuggine':if(far)k*=.45;break;case 'cerchio':k*=.85;break;case 'veliti':if(far)k*=.75}return k}

/* ---------- punto di raduno ---------- */
let RLY=0,PRO=0;const rlT=b=>b.kind==='b'&&b.ow===ME&&!b.dead&&b.built>=1&&(b.type==='barracks'||b.type==='tc');
const rlB=()=>sel.filter(rlT),rlAll=()=>blds.filter(b=>rlT(b)&&b.type==='barracks');
/* chi esce si ferma sul primo posto libero intorno alla bandierina, senza ammucchiarsi */
function rlSpot(u,r){PO=u.ow;const L=units.filter(o=>o!==u&&o.ow===u.ow&&!o.dead).map(o=>o.path.length?o.path[o.path.length-1]:[o.x,o.y]);const p0=inb(r[0]|0,r[1]|0)&&pas(r[0]|0,r[1]|0)?r:formation(r[0],r[1],1)[0],Q=[[p0[0]|0,p0[1]|0]],S=new Set([Q[0].join()]);
 for(let h=0;h<Q.length&&h<400;h++){const[i,j]=Q[h],x=i+.5,y=j+.5;if(pas(i,j)&&!L.some(o=>Math.hypot(o[0]-x,o[1]-y)<.7))return[x,y];for(const q of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]]){const k=q.join();if(!S.has(k)&&inb(q[0],q[1])&&psVa(i,j,q[0],q[1])){S.add(k);Q.push(q)}}}return p0}
function rlSet(x,y){const L=rlB();RLY=0;if(!L.length)return;const own=L.find(b=>x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h);if(own){rlOff();return}
 PO=ME;if(!inb(x|0,y|0))return;if(!pas(x|0,y|0)&&!resAt[(y|0)*MW+(x|0)])[x,y]=formation(x,y,1)[0];
 for(const b of L)issue({c:'rally',b:b.id,x,y});marker(x,y,'#7fc8ff');S('ack');toast(L.length>1?'Raduno impostato per '+L.length+' caserme':'Punto di raduno impostato')}
function rlOff(){RLY=0;for(const b of rlB())issue({c:'rally',b:b.id});S('click');toast('Punto di raduno tolto')}
/* con più caserme si addestra in quella con la coda più corta */
const rlPick=e=>{const L=rlB();return L.length>1?L.reduce((a,b)=>b.queue.length<a.queue.length?b:a):e};
function rlInfo(L){if(RLY)return '<b>Tocca la mappa dove vuoi il raduno</b>';const q=L.reduce((n,b)=>n+b.queue.length,0);return '<b>'+L.length+' caserme</b><small>'+(q?q+' in addestramento':'nessuno in addestramento')+'</small>'}
/* tasti in più: seconda riga delle truppe e raduno degli edifici */
function rlBtns(btns,s){const e=s[0],L=rlB();if(RLY&&!L.length)RLY=0;if(PRO&&!scMil(s.filter(u=>u.kind==='u'&&u.ow===ME)).length)PRO=0;if(!e||e.ow!==ME)return btns;
 if(SGU&&!sgSel().length)SGU=0;if(SGU)return sgBtns();
 if(PRO)return[{a:'cancel',l:'Annulla',c:'lascia com\'è'}];
 if(RLY){const r=[{a:'cancel',l:'Annulla',c:'lascia com\'è'}];if(L.some(b=>b.rally))r.push({a:'rloff',l:'Togli raduno',c:'restano lì'});return r}
 if(e.kind==='u'){const us=s.filter(u=>u.kind==='u'&&u.ow===ME),m=scMil(us);if(m.length>1&&m.length===us.length)for(const k in SCH)btns.push({a:'fm:'+k,l:SCH[k].l,t:SCH[k].t,sv:SCH[k].sv,hi:m.every(u=>u.fm===k),r:1});return btns}
 if(!rlT(e))return btns;if(L.length>1)btns=btns.filter(b=>b.a.startsWith('t:'));
 let i=btns.findIndex(b=>b.r);if(i<0)i=btns.length;const add=[{a:'rl',l:'Raduno',t:'Punto di raduno',sv:RPI.rad,hi:L.some(b=>b.rally)}],n=rlAll().length;
 if(e.type==='barracks'&&n>1)add.push({a:'rlall',l:'Tutte le caserme',c:'sono '+n,st:epIc(players[ME].age,EIC.barracks||'caserma',21),hi:L.length>1});btns.splice(i,0,...add);return btns}
function scPro(e){if(e&&e.kind==='u'&&!foe(e.ow,ME)){sgPro(e);return}const m=scMil(sel.filter(u=>u.kind==='u'&&u.ow===ME));if(!e||e.kind!=='b'||foe(e.ow,ME)){toast('Tocca un edificio tuo o di un alleato');S('error');return}PRO=0;if(m.length&&issue({c:'guard',u:ids(m),b:e.id})){FL={e,t0:performance.now(),c:'166,255,143'};S('ack');toast('Proteggono: '+nameOf(e))}}
function rlTap(a){const M=scMil(sel.filter(u=>u.kind==='u'&&u.ow===ME));if(a==='pro'){PRO=1;S('click');toast('Tocca l\'edificio da proteggere')}
 else if(a.startsWith('at:')){const q=a.slice(3);issue({c:'at',u:ids(M),a:q});if(NET.role==='guest')for(const u of M)u.at=q;S('click');toast(q==='d'?'Difensivo: tengono il posto e colpiscono chi si avvicina':'Offensivo: assalgono chi vedono e lo inseguono')}
 else if(a==='rl'){RLY=1;S('click');toast('Tocca la mappa dove vuoi il raduno')}else if(a==='rloff')rlOff();
 else if(a==='rlall'){const e=sel[0];sel=rlB().length>1?[e]:[e].concat(rlAll().filter(b=>b!==e));S('select')}
 else{const m=scMil(sel.filter(u=>u.kind==='u'&&u.ow===ME)),k=a.slice(3),on=m.every(u=>u.fm===k);if(!m.length)return;issue({c:'form',u:ids(m),f:on?0:k});if(NET.role==='guest')for(const u of m)u.fm=on?0:k;S('click');toast(on?'Senza schieramento':SCH[k].t)}}
/* bandierina e linea tratteggiata degli edifici selezionati */
function rlDraw(){{const G=new Set();for(const u of sel)if(u.gd&&u.ow===ME)G.add(u.gd);for(const id of G){const b=byId(id);if(!b||b.dead)continue;const p=P(b.x+b.w/2,b.y+b.h/2),y=p[1]-(BT[b.type].H||30)*.6-34;ctx.save();ctx.translate(p[0],y);ctx.fillStyle='#e9d9b4';ctx.strokeStyle='#2a180c';ctx.lineWidth=2.5;ctx.beginPath();ctx.moveTo(0,-13);ctx.lineTo(12,-9);ctx.lineTo(12,0);ctx.quadraticCurveTo(11,10,0,15);ctx.quadraticCurveTo(-11,10,-12,0);ctx.lineTo(-12,-9);ctx.closePath();ctx.fill();ctx.stroke();ctx.fillStyle=players[ME].color;ctx.fillRect(-1.5,-8,3,17);ctx.fillRect(-7,-2.5,14,3);ctx.restore()}}
 const L=sel.filter(b=>b.kind==='b'&&b.ow===ME&&b.rally&&!b.dead);if(!L.length)return;const seen=new Set();ctx.save();ctx.lineCap='round';
 for(const b of L){const a=P(b.x+b.w/2,b.y+b.h/2),p=P(b.rally[0],b.rally[1]);ctx.setLineDash([7,7]);ctx.lineWidth=2.5;ctx.strokeStyle='#0008';ctx.beginPath();ctx.moveTo(a[0],a[1]+1.5);ctx.lineTo(p[0],p[1]+1.5);ctx.stroke();ctx.strokeStyle='#cfe8ff';ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(p[0],p[1]);ctx.stroke()}
 ctx.setLineDash([]);for(const b of L){const k=b.rally.join();if(seen.has(k))continue;seen.add(k);const[x,y]=P(b.rally[0],b.rally[1]);
  ctx.strokeStyle='#cfe8ff';ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(x,y,13,6.5,0,0,7);ctx.stroke();ctx.strokeStyle='#2a180c';ctx.lineWidth=5;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x,y-46);ctx.stroke();ctx.strokeStyle='#b98a52';ctx.lineWidth=2.5;ctx.stroke();
  ctx.fillStyle=players[ME].color;ctx.strokeStyle='#2a180c';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(x+1,y-46);ctx.quadraticCurveTo(x+12,y-51,x+27,y-42);ctx.quadraticCurveTo(x+14,y-37,x+1,y-28);ctx.closePath();ctx.fill();ctx.stroke()}ctx.restore()}
/* SCHIERAMENTI fine */
