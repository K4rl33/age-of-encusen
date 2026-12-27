/* PIAZZA inizio — sagoma dell'edificio da trascinare, cancellare edifici, tieni premuto e trascina = riquadro. Blocco gestito da tools/patch_piazza.py: modifica tools/piazza.js e rilancia lo script. */
/* GP = centro (in caselle) dell'edificio che si sta piazzando o spostando; resta fermo sulla mappa finché non lo si trascina */
let GP=null,DEM=null;
const ghOn=()=>!!moving||(!!placing&&placing!=='wall'&&placing!=='road'),ghSz=()=>moving?moving.w:BT[placing].size;
const ghAt=()=>{const s=ghSz();return[Math.round(GP.x-s/2),Math.round(GP.y-s/2)]};
const ghHome=()=>{const[x,y]=ghAt();return!!moving&&x===moving.x&&y===moving.y};
const ghOk=()=>{const[x,y]=ghAt();return moving?!moving.dead&&validMove(moving,x,y,ME):valid(x,y,ghSz(),ME)};
const ghScr=()=>{const s=ghSz(),[x,y]=ghAt(),p=iso(x+s/2,y+s/2);return[(p[0]-cam.x)*Z,(p[1]-cam.y)*Z]};
function ghSet(sx,sy){const[fx,fy]=inv(cam.x+sx/Z,cam.y+sy/Z);GP={x:Math.max(0,Math.min(MW,fx)),y:Math.max(0,Math.min(MH,fy))}}
/* parte dal posto libero più vicino al centro della parte di mappa visibile; un edificio da spostare parte da dov'è */
function ghStart(){$('#tip').hidden=true;if(moving){GP={x:moving.x+moving.w/2,y:moving.y+moving.h/2};return}
 const t=$('#top').getBoundingClientRect().bottom,b=$('#panel').getBoundingClientRect().top,cx=cv.clientWidth/2,cy=(t+b)/2;ghSet(cx,cy);
 const s=ghSz(),[x0,y0]=ghAt();let best=null,bd=1e9;for(let j=-9;j<=9;j++)for(let i=-9;i<=9;i++){const p=iso(x0+i+s/2,y0+j+s/2),px=(p[0]-cam.x)*Z,py=(p[1]-cam.y)*Z;if(px<50||px>cv.clientWidth-50||py<t+60||py>b-40)continue;const d=Math.hypot(px-cx,py-cy);if(d<bd&&valid(x0+i,y0+j,s,ME)){bd=d;best=[x0+i,y0+j]}}
 if(best)GP={x:best[0]+s/2,y:best[1]+s/2}}
/* il dito prende la sagoma anche se tocca poco fuori */
function ghHit(sx,sy){if(!ghOn()||!GP)return false;const s=ghSz(),[x,y]=ghScr(),w=s*48*Z+30,h=s*24*Z+30;return Math.abs(sx-x)<w&&sy>y-h-(BT[moving?moving.type:placing].H||0)*Z*.6&&sy<y+h}
function ghGrab(d){const[x,y]=ghScr();d.gh=true;d.ox=x-d.sx;d.oy=y-d.sy}
/* mentre si trascina col dito la sagoma sale sopra il dito, così la base si vede sempre */
function ghDrag(d){const k=d.type==='mouse'?0:Math.min(1,(d.gk||0)),up=-(ghSz()*24*Z+44),oy=d.oy>up?d.oy+(up-d.oy)*k:d.oy;ghSet(d.x+d.ox,d.y+oy)}
/* trascinando verso il bordo dello schermo la mappa scorre da sola */
function ghTick(dt){const d=drag;if(!d||!d.gh||!d.moved||!ghOn())return;const top=$('#top').getBoundingClientRect().bottom,bot=$('#panel').getBoundingClientRect().top,m=46,v=520*dt/Z;
 if(d.x<m)cam.x-=v;else if(d.x>cv.clientWidth-m)cam.x+=v;if(d.y<top+m)cam.y-=v;else if(d.y>bot-m)cam.y+=v;clampCam();ghDrag(d)}
function ghDraw(){if(!ghOn())return;if(!GP)ghStart();const s=ghSz(),[x,y]=ghAt(),ok=ghOk(),home=ghHome(),type=moving?moving.type:placing;
 const free=(i,j)=>inb(i,j)&&(valid(i,j,1,ME)||(!!moving&&bAt[j*MW+i]===moving));
 ctx.lineWidth=1;ctx.globalAlpha=.3;for(let j=y-2;j<y+s+2;j++)for(let i=x-2;i<x+s+2;i++){if(i>=x&&i<x+s&&j>=y&&j<y+s)continue;if(free(i,j))poly([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],null,'#fff')}
 ctx.globalAlpha=.6;for(let j=y;j<y+s;j++)for(let i=x;i<x+s;i++)poly([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],home?'#f2c14e':free(i,j)?'#7ee36a':'#e5533d','#fff');
 const nm=(BN[type]||BN.house)+'--completo',d=D.b1[nm],im=d&&bSpr(drawEp(players[ME].age),nm,ME),c=P(x+s/2,y+s/2);
 if(im){ctx.globalAlpha=ok||home?.78:.5;ctx.drawImage(im,c[0]-d[4],c[1]-d[5])}
 ctx.globalAlpha=1;ctx.save();ctx.lineWidth=3;ctx.strokeStyle=home?'#f2c14e':ok?'#a6ff8f':'#ff6b5a';ctx.beginPath();[P(x,y),P(x+s,y),P(x+s,y+s),P(x,y+s)].forEach((q,n)=>n?ctx.lineTo(q[0],q[1]):ctx.moveTo(q[0],q[1]));ctx.closePath();ctx.stroke();ctx.restore()}
function ghBtns(p){if(trOn())return trBtns(p);if(!GP)ghStart();
 const ok=ghOk(),c=moving?movCost(moving):costOf(placing,p),af=afford(p,c);
 return[{a:'ghok',l:moving?'Sposta qui':'Costruisci qui',c:ghHome()?'prima trascinalo':!ok?'posto non valido':af?costStr(c)||'gratis':'risorse insufficienti',no:!ok||!af},{a:'cancel',l:'Annulla',c:moving?'resta dov\'è':'non costruire'}]}
function ghConfirm(){if(!GP)return;if(ghHome()){toast('Trascina l\'edificio nel nuovo posto');return}if(moving)tryMove(GP.x,GP.y);else if(placing)tryPlace(GP.x,GP.y)}

/* CANCELLARE (Carlo, 27/12: ciò che nessuno ha ancora toccato non deve costare niente). Che cosa si annulla:
   sito = cantiere: rende tutto; porta = porta in costruzione: torna il muro e rende la porta; trasloco = spostamento che nessuno ha iniziato: l'edificio torna dov'era e rende lo spostamento;
   '' = edificio finito, o trasloco già iniziato: rende metà del costo, meno se è danneggiato */
const canDem=(b,o)=>!!b&&b.kind==='b'&&!b.dead&&b.ow===o&&b.type!=='tc'&&b.type!=='rocca';
const demKind=b=>b.built>=1?'':b.gate?'porta':b.mvg?b.mv0&&b.built<=.5?'trasloco':'':'sito';
function demBack(b){const p=players[b.ow],t=demKind(b);if(t==='porta')return b.gate===2?{wood:60,stone:30}:{wood:20};if(t==='trasloco')return movCost(b);
 const c=costOf(b.type,p),f=t?Math.min(1,b.hp/(b.maxhp*b.built+1)):.5*Math.min(1,b.hp/(b.maxhp*(b.built<1?b.built:1)||1)),o={};for(const k in c)o[k]=Math.floor(c[k]*f+.02);return o}
const demSum=L=>{const o={};for(const c of L)for(const k in c)o[k]=(o[k]||0)+c[k];return o};
/* mura ancora da finire attaccate a b: si cancellano anche tutte insieme */
function demGrp(b){if(b.type!=='wall'||demKind(b)!=='sito')return[b];const S0=new Set([b]),q=[b];while(q.length){const a=q.pop();for(const[i,j]of RD8){const x=a.x+i,y=a.y+j,n=inb(x,y)&&bAt[y*MW+x];if(n&&!S0.has(n)&&n.type==='wall'&&n.ow===b.ow&&!n.dead&&demKind(n)==='sito'){S0.add(n);q.push(n)}}}return[...S0]}
/* edificio da cancellare: quello selezionato, oppure il cantiere a cui lavorano i villici selezionati */
function demT(){const e=sel[0];if(!e||e.ow!==ME)return null;if(e.kind==='b')return canDem(e,ME)?e:null;const u=sel.find(x=>x.kind==='u'&&x.ow===ME&&x.st==='build'&&x.tgt&&x.tgt.built<1&&canDem(x.tgt,ME));return u?u.tgt:null}
/* tasti: ciò che rende tutto si cancella con un tocco, un edificio fatto chiede conferma */
const demNota='<small>Se cancelli riprendi tutto</small>';
function demBtns(){const X={st:'background:none;font:700 22px/26px Rubik,system-ui,sans-serif;color:#ff9c8a',ch:'✕'},piu=c=>{const t=cIc(c);return t?'+'+t:'non rende nulla'},L=[],g=rdDa();
 if(g)L.push({a:'demR',l:sel[0].kind==='u'?'Cancella':'Cancella strada',c:piu(rdRende(g)),...X});const b=demT();if(!b)return L;const t=demKind(b),G=demGrp(b),c=piu(demBack(b));
 if(!t){const two=DEM&&DEM.id===b.id&&performance.now()-DEM.t<4000;if(DEM&&!two)DEM=null;L.push(two?{a:'dem2:'+b.id,l:'Sicuro?',c:'tocca ancora'}:{a:'dem:'+b.id,l:'Cancella',c,...X});return L}
 if(sel[0].kind==='u'){/* con i villici scelti lo spazio serve agli edifici: un tasto solo */L.push({a:(G.length>1?'demA:':'dem1:')+b.id,l:t==='sito'?'Cancella':t==='porta'?'Togli porta':'Rimetti',t:G.length>1?'Cancella tutte le mura di questo tratto':'',c:piu(demSum(G.map(demBack))),...X});return L}
 if(G.length>1)L.push({a:'demA:'+b.id,l:'Cancella tutte',t:'Cancella tutte le mura di questo tratto',c:piu(demSum(G.map(demBack))),...X});
 L.push({a:'dem1:'+b.id,l:t==='sito'?G.length>1?'Solo questa':'Cancella':t==='porta'?'Togli porta':'Annulla spostamento',c,...X});return L}
/* k: '' primo tocco, 2 conferma (vale solo dopo un attimo, così un doppio tocco non demolisce), 1 subito, A tutto il tratto di mura */
function demTap(id,k){const b=byId(id);if(!canDem(b,ME)){DEM=null;return}const t=performance.now(),q=demKind(b);
 if(!q){if(k!=='2'||!DEM||DEM.id!==id){DEM={id,t};S('click');return}if(t-DEM.t<450)return}DEM=null;
 const G=k==='A'?demGrp(b):[b],c=costStr(demSum(G.map(demBack))),n=G.length>1?G.length+' tratti di mura cancellati':q==='porta'?'Porta tolta, resta il muro':q==='trasloco'?'Spostamento annullato':(b.type==='wall'?wallName(b):bName(b.type,players[ME]))+': cancellato';
 if(issue(G.length>1?{c:'demol',b:id,bs:ids(G)}:{c:'demol',b:id})){if(q!=='porta'&&q!=='trasloco')sel=sel.filter(s=>!G.includes(s));toast(n+(c?' · riprendi '+c:''))}}
function demol(b,p){const c=demBack(b),t=demKind(b),via=()=>{for(const u of units)if(u.tgt===b){u.path=[];u.sc=0;if(u.st==='build')filPerso(u);else{u.tgt=null;u.st='idle'}}};
 if(t==='trasloco'){const[x,y]=b.mv0;if(!validMove(b,x,y,b.ow))return 'Non può tornare indietro: al vecchio posto ora c\'è altro';pay(p,c,-1);moveB(b,x,y);b.built=1;b.mvg=0;b.mv0=0;via();return}
 pay(p,c,-1);
 if(t==='porta'){/* la vita del muro di prima: la porta ne aveva tre decimi */const f=Math.max(.05,Math.min(1,(b.hp-b.maxhp*(b.built-.3))/(b.maxhp*.3))),A=[];if(b.gate===2){const i=b.w>1;A.push([b.x,b.y],[b.x+(i?2:0),b.y+(i?0:2)]);if(i)b.x++;else b.y++;b.w=b.h=1}
  b.gate=0;b.built=1;b.maxhp=BT.wall.hp;b.hp=b.maxhp*f;for(const[x,y]of A){const w=addB('wall',b.ow,x,y,true);w.hp=w.maxhp*f}via();return}
 for(const q of b.queue)pay(p,q.type==='age'?q.c:UT[q.type].cost,-1);
 kill(b,t);via();if(b.built<1&&!filiOn(b)&&decals.length&&decals[decals.length-1].k==='ruin')decals.pop()}

/* tenere premuto un terzo di secondo con un dito fermo: toglie la selezione; se poi si trascina disegna il riquadro */
const HOLD_MS=333;
function holdStart(d){clearTimeout(d.ht);d.ht=setTimeout(()=>{if(drag!==d||d.moved||d.gh||d.wall||ptrs.size!==1||!running||placing||moving)return;d.held=true;d.hs=sel.length>0;d.moved=false;d.sx=d.x;d.sy=d.y;if(d.hs){sel=[];renderPanel(true);S('select')}try{navigator.vibrate&&navigator.vibrate(25)}catch(e){}},HOLD_MS)}
/* PIAZZA fine */
