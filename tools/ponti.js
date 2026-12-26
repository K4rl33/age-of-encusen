/* PONTI inizio — ponti costruibili sui fiumi: di legno, dalla Romana di pietra, dall'Ottocento di ferro. Blocco gestito da tools/patch_ponti.py: modifica tools/ponti.js e rilancia lo script. */
/* Ponte = edificio 'bridge' largo 1 casella e lungo quanto il fiume (b.w×b.h, solo caselle d'acqua), da riva a riva. Finito, ci passano tutti,
   amici e nemici, a velocità piena (i guadi invece rallentano). Se cade o viene cancellato chi è sopra finisce sulla riva più vicina.
   Coordinate del ponte: s lungo il fiume da attraversare (0..L), v di traverso (0..1, 1 = lato verso chi guarda). */
const BRMAX=7,BRZ=7,brOn=k=>{const b=bAt[k];return!!b&&b.type==='bridge'&&b.built>=1};
/* tratto d'acqua da riva a riva che passa per la casella (i,j); a: 1 = lungo i, 2 = lungo j; rd = ponte di una strada: anche sopra guadi e torrenti */
function brRun(i,j,a,o,rd){const di=a===1?1:0,dj=1-di,wet=(x,y)=>inb(x,y)&&(T[y*MW+x]===WA||(!!rd&&T[y*MW+x]===FD));if(!wet(i,j))return null;let x=i,y=j,n=1;
 while(wet(x-di,y-dj)){x-=di;y-=dj;if(++n>BRMAX)return null}while(wet(x+di*n,y+dj*n))if(++n>BRMAX)return null;
 for(let k=-1;k<=n;k++){const p=x+di*k,q=y+dj*k;if(!inb(p,q)||(o===ME&&!vis[q*MW+p]))return null;if(k<0||k===n){if(T[q*MW+p]===FD||!pas(p,q))return null}else if(bAt[q*MW+p])return null}
 if(brSame(x-di,y-dj,x+di*n,y+dj*n,2*n+8))return null;return{x,y,w:di?n:1,h:dj?n:1,n,a}}
/* le due "rive" sono la stessa (un'ansa o un angolo di fiume): a piedi, restando sulla terra, ci si arriva in pochi passi */
function brSame(x0,y0,x1,y1,m){const e=y1*MW+x1,S=new Set([y0*MW+x0]);let q=[y0*MW+x0];for(let d=0;d<m&&q.length;d++){const z=[];for(const k of q){const i=k%MW,j=(k/MW)|0;for(const[a,b]of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]]){if(!inb(a,b))continue;const n=b*MW+a;if(n===e)return true;if(S.has(n)||T[n]===WA||T[n]===FD)continue;S.add(n);z.push(n)}}q=z}return false}
function brAt(i,j,o){const A=brRun(i,j,1,o),B=brRun(i,j,2,o);return A&&B?(B.n<A.n?B:A):A||B}
/* il ponte è tutto dentro lo schermo? Mentre si trascina si preferiscono quelli in vista */
const brSee=q=>{const p=iso(q.x+q.w/2,q.y+q.h/2),x=(p[0]-cam.x)*Z,y=(p[1]-cam.y)*Z;return x>40&&x<cv.clientWidth-40&&y>60&&y<cv.clientHeight-90};
/* il posto buono più vicino al punto indicato: il ponte si aggancia da solo alle due rive */
let BRC={k:''};
function brNear(x,y,R=9){const k=[x.toFixed(1),y.toFixed(1),R,blds.length,now*2|0,ME,cam.x|0,cam.y|0,Z.toFixed(2)].join();if(BRC.k===k)return BRC.v;let best=null,bd=1e9;
 for(let j=Math.floor(y-R);j<=y+R;j++)for(let i=Math.floor(x-R);i<=x+R;i++){if(!inb(i,j)||T[j*MW+i]!==WA)continue;const d0=Math.hypot(i+.5-x,j+.5-y);if(d0>R||(d0>bd+BRMAX/2))continue;const q=brAt(i,j,ME);if(!q)continue;const d=Math.hypot(q.x+q.w/2-x,q.y+q.h/2-y)+q.n*.4+(R<10&&!brSee(q)?20:0);if(d<bd){bd=d;best=q}}
 BRC={k,v:best};return best}
function brPlace(cmd,us,p,o){if(FG.on)return 'In questa missione non si costruiscono ponti';const q=brRun(cmd.x|0,cmd.y|0,cmd.a===2?2:1,o),c=costOf('bridge',p);if(!q)return 'Qui non si può fare un ponte';if(!afford(p,c))return 'Risorse insufficienti';
 const b=brMake(q,p,o,c);for(const u of us)if(u.type==='villager')setBuild(u,b)}
function brMake(q,p,o,c){pay(p,c);const b=addB('bridge',o,q.x,q.y,false);b.w=q.w;b.h=q.h;for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)bAt[j*MW+i]=b;return b}
function brFall(b){for(const u of units)if(u.x>=b.x&&u.x<b.x+b.w&&u.y>=b.y&&u.y<b.y+b.h){const t=freeNear(u.x|0,u.y|0);u.x=t[0]+.5;u.y=t[1]+.5;u.path=[]}}
/* ---------- piazzamento ---------- */
function brStart(){const x=cv.clientWidth/2,y=($('#top').getBoundingClientRect().bottom+$('#panel').getBoundingClientRect().top)/2;ghSet(x,y);const q=brNear(GP.x,GP.y)||brNear(GP.x,GP.y,30);
 if(!q){toast('Nessun fiume conosciuto qui vicino: porta la mappa su un fiume');return}
 GP={x:q.x+q.w/2,y:q.y+q.h/2};const[sx,sy]=ghScr();if(sx<50||sx>cv.clientWidth-50||sy<y-cv.clientHeight*.3||sy>y+cv.clientHeight*.22)centerOn(GP.x,GP.y)}
/* prima di prenderla col dito, la sagoma torna al centro del ponte mostrato */
function brSnap(){const q=GP&&brNear(GP.x,GP.y);if(q)GP={x:q.x+q.w/2,y:q.y+q.h/2}}
function brTry(fx,fy){const q=brNear(fx,fy),p=players[ME];if(!q){toast('Il ponte va da una riva all\'altra: avvicinalo al fiume');S('error');return}
 if(!afford(p,costOf('bridge',p))){toast('Risorse insufficienti');S('error');placing=null;return}
 if(issue({c:'place',t:'bridge',x:q.x,y:q.y,a:q.a,u:ids(sel.filter(s=>s.kind==='u'&&s.type==='villager'))}))S('place');placing=null;renderPanel(true)}
function brGhost(){if(!GP)ghStart();const q=brNear(GP.x,GP.y);
 if(!q){const i=Math.floor(GP.x),j=Math.floor(GP.y);ctx.globalAlpha=.6;poly([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],'#e5533d','#fff');ctx.globalAlpha=1;return}
 const e=q.a===1?[[q.x-1,q.y],[q.x+q.n,q.y]]:[[q.x,q.y-1],[q.x,q.y+q.n]];ctx.globalAlpha=.5;for(const[i,j]of e)poly([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],'#7ee36a','#fff');
 ctx.globalAlpha=.85;brPaint(ctx,q,1,players[ME].color);ctx.globalAlpha=1;ctx.save();ctx.lineWidth=3;ctx.strokeStyle='#a6ff8f';brPath(ctx,brCorn(q));ctx.stroke();ctx.restore()}
/* ---------- disegno: le assi sono quelle delle passerelle del gioco (terrain.webp), su pali e con il parapetto ---------- */
const brDry=(i,j)=>{const t=T[j*MW+i];return t!==WA&&t!==FD};
const brCorn=b=>[P(b.x,b.y),P(b.x+b.w,b.y),P(b.x+b.w,b.y+b.h),P(b.x,b.y+b.h)];
function brPath(g,l){g.beginPath();l.forEach((q,n)=>n?g.lineTo(q[0],q[1]):g.moveTo(q[0],q[1]));g.closePath()}
/* punto dello schermo sul ponte: fra le due rive la quota è una retta, così va bene anche dove il terreno ha i livelli */
/* epoca del ponte: quella di chi lo possiede (in cantiere e finché mancano i materiali è di legno) */
const brEp=b=>{if(b.built<1)return 0;const e=rdLv(b.ow==null?ME:b.ow);return mImg('',e)?e:0};
/* quota del piano al centro del ponte, per epoca (0 = passerella di legno piana) */
const BRQ=[0,10,10,22,22,22,22,22];
function brF(b,at=iso,E=brEp(b)){const I=b.w>b.h||(b.w===b.h&&brDry(b.x-1,b.y)&&brDry(b.x+1,b.y)),L=I?b.w:b.h,W=(s,v)=>I?at(b.x+s,b.y+v):at(b.x+v,b.y+s);
/* dal foglio di Astra: schiena d'asino, sale e scende in una casella */const H=BRQ[E];
 return{I,L,z:s=>{if(s<=0||s>=L)return 0;if(!H)return BRZ*Math.min(1,s/.5,(L-s)/.5);const d=1-Math.min(1,s,L-s);return H*(1-d*d)},p(s,v,z=0){let q;if(s<0||s>L)q=W(s,v);else{const f=s/L,a=W(0,v),c=W(L,v);q=[a[0]+(c[0]-a[0])*f,a[1]+(c[1]-a[1])*f]}return[q[0],q[1]-this.z(s)-z]}}}
function brPaint(g,b,built,col,at,E=built<1?0:brEp(b)){if(E>0)return brArt(g,b,col,at||iso,E);const F=brF(b,at,E),L=F.L,V0=.17,V1=.83,d=D.tiles[F.I?'ponte-01':'ponte-03'],im=IMG.terrain,ln=(a,c,w,s)=>{g.lineWidth=w;g.strokeStyle=s;g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(c[0],c[1]);g.stroke()};g.save();g.lineCap='butt';
 /* ombra sull'acqua, verso destra-basso */
 if(built>=1){g.fillStyle='rgba(31,19,11,.42)';brPath(g,[F.p(0,V0),F.p(L,V0),F.p(L,V1),F.p(0,V1)].map(q=>[q[0]+9,q[1]+13]));g.fill()}
 const pile=(s,v)=>{const q=F.p(s,v);g.fillStyle='#3b2616';g.fillRect(q[0]-3,q[1],6,BRZ+7);g.fillStyle='#6d4a2b';g.fillRect(q[0]-3,q[1],2.2,BRZ+6)};
 for(const v of[V0,V1])for(let s=v===V0?1:.5;s<L;s+=1)pile(s,v);
 if(built<1)for(const v of[V0+.04,V1-.04])for(let s=0;s<L;s+=.5)ln(F.p(s,v),F.p(s+.5,v),4,'#5a3b20');
 const rail=v=>{const S=[];for(let s=0;s<=L+.01;s+=.5)S.push(s);for(const s of S){const q=F.p(s,v);g.fillStyle='#3f2917';g.fillRect(q[0]-2,q[1]-14,4,15);g.fillStyle='#8a6238';g.fillRect(q[0]-2,q[1]-14,1.6,14)}
  for(const[h,w,c]of[[12,3.4,'#3f2917'],[12.7,1.8,'#94693d'],[6,2,'#4a301b']])for(let n=1;n<S.length;n++)ln(F.p(S[n-1],v,h),F.p(S[n],v,h),w,c)};
 if(built>=1)rail(V0);
 /* assi: pezzi da mezza casella; in cantiere arrivano dalle due rive verso il centro */
 const lim=built>=1?1e9:L/2*built;for(let s=-.5;s<L+.5;s+=.5){const s0=Math.max(-.3,s),s1=Math.min(L+.3,s+.5);if(Math.min(s,L-s-.5)+.25>=lim)continue;const c=Math.floor(s+1e-6),f=s-c;
  const o=F.p(s0,0),e=F.p(s1,0),t=F.p(s0,1),k=1/(s1-s0),U=[(e[0]-o[0])*k,(e[1]-o[1])*k],Y=[t[0]-o[0],t[1]-o[1]],O=[o[0]-U[0]*(s0-c),o[1]-U[1]*(s0-c)],Di=F.I?U:Y,Dj=F.I?Y:U;
  g.save();brPath(g,[F.p(s0-.012,V0),F.p(s1+.012,V0),F.p(s1+.012,V1),F.p(s0-.012,V1)]);g.clip();const a=(Di[0]-Dj[0])/192,m=(Di[1]-Dj[1])/192,h=(Di[0]+Dj[0])/96,n=(Di[1]+Dj[1])/96;g.transform(a,m,h,n,O[0]-96*a,O[1]-96*m);if(im&&im.ok)g.drawImage(im,d[0],d[1],192,96,0,0,192,96);else{g.fillStyle='#7a5530';g.fillRect(0,0,192,96)}g.restore();
  if(built>=1&&s0>=0&&s1<=L){g.fillStyle='#4a301b';brPath(g,[F.p(s0,V1),F.p(s1,V1),F.p(s1,V1,-5),F.p(s0,V1,-5)]);g.fill();ln(F.p(s0,V1),F.p(s1,V1),1.4,'#a0743f')}}
 if(built>=1){rail(V1);for(const s of[0,L]){const q=F.p(s,V1,14);g.fillStyle=col;g.beginPath();g.moveTo(q[0]+1,q[1]-7);g.lineTo(q[0]+13,q[1]-3.5);g.lineTo(q[0]+1,q[1]);g.fill();g.fillStyle='#3f2917';g.fillRect(q[0]-1,q[1]-8,2.4,9)}}
 g.restore()}
/* ponte di Astra a pezzi da una casella: testata, campate, testata (foglio delle mura, tools/mura.js). Dove le due rive hanno quote diverse i pezzi si inclinano */
function brArt(g,b,col,at,E){const F=brF(b,at,E),L=F.L,x=F.I?'b':'a',im=mImg('',E),sx=F.I?48:-48,A=F.p(0,.5),B=F.p(L,.5),k=((B[1]-A[1])/L-24)/sx,put=(n,s,clip)=>{const q=F.p(s+.5,.5,-F.z(s+.5)),c=MUC['ponte-'+n+'-'+x];g.save();g.transform(1,k,0,1,q[0],q[1]);if(clip){/* un ponte di una casella: mezza testata per parte, tagliate di traverso al piano */const e=Math.sign(sx),y=-F.z(.5),X=clip*e*120;g.beginPath();g.moveTo(X,-200);g.lineTo(e*24,-200);g.lineTo(e*24,y-12);g.lineTo(-e*24,y+12);g.lineTo(-e*24,100);g.lineTo(X,100);g.clip()}g.drawImage(im,...c,-96,-184,192,240);g.restore()};
 if(L===1){put('testa1',0,-1);put('testa2',0,1)}else for(let s=0;s<L;s++)put(s?s===L-1?'testa2':'campata':'testa1',s);
 for(const s of[0,L]){const q=F.p(s,.95,13);g.fillStyle=col;g.beginPath();g.moveTo(q[0]+1,q[1]-9);g.lineTo(q[0]+13,q[1]-5.5);g.lineTo(q[0]+1,q[1]-2);g.fill();g.fillStyle='#3f2917';g.fillRect(q[0]-1,q[1]-10,2.2,11)}}
/* i ponti stanno sotto a tutto: si disegnano subito dopo il terreno */
function brDraw(x0,y0,x1,y1){for(const b of blds){if(b.type!=='bridge'||(b.ow!==ME&&!visTo(b,ME)))continue;const c=P(b.x+b.w/2,b.y+b.h/2);if(c[0]<x0-250||c[0]>x1+250||c[1]<y0-150||c[1]>y1+150)continue;
  const hl=FL&&FL.e===b;brPaint(ctx,b,b.built,players[b.ow].color);if(sel.includes(b)||hl){ctx.save();ctx.lineWidth=2;ctx.strokeStyle=hl?'rgb('+FL.c+')':selC(b);brPath(ctx,brCorn(b));ctx.stroke();ctx.restore()}
  if(b.built<1)bar(c[0],c[1]-34,b.built,'#f2c14e');else if(b.hp<b.maxhp||sel.includes(b))bar(c[0],c[1]-34,b.hp/b.maxhp)}}
/* posizione sullo schermo di un'unità: sul ponte sta all'altezza delle assi */
function brXY(u){const i=u.x|0,j=u.y|0,b=inb(i,j)&&bAt[j*MW+i];if(!b||b.type!=='bridge'||b.built<1)return iso(u.x,u.y);const F=brF(b);return F.I?F.p(u.x-b.x,u.y-b.y):F.p(u.y-b.y,u.x-b.x)}
/* ---------- tasto e scheda ---------- */
let BRI={};
function brIc(){const E=brEp({built:1});if(BRI[E]||!IMG.terrain||!IMG.terrain.ok)return BRI[E];const c=document.createElement('canvas');c.width=c.height=72;const g=c.getContext('2d');g.scale(.46,.46);brPaint(g,{x:0,y:0,w:2,h:1},1,'#b8452f',(x,y)=>[(x-y)*48+54,(x+y)*24+50],E);return BRI[E]='background:url('+c.toDataURL()+') 50% 50%/112% auto no-repeat'}
function brBtn(btns,p){if(FG.on)return;const c=costOf('bridge',p);btns.push({a:'b:bridge',l:BT.bridge.name,c:cIc(c),no:!afford(p,c),st:brIc()})}
const brUse='Ci passano anche i nemici.';
/* PONTI fine */
