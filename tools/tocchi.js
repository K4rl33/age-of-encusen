/* TOCCHI inizio — risposta visibile a ogni tocco, tocco su un proprio edificio = selezione, cantieri in sospeso costruiti da soli. Blocco gestito da tools/patch_tocchi.py: modifica tools/tocchi.js e rilancia lo script. */
/* ---------- cosa c'è sotto il dito ---------- */
const TCA=new WeakMap();
/* trasparenza di un disegno, letta una volta sola; null se il browser non la lascia leggere */
function tcAlpha(im){let a=TCA.get(im);if(a!==undefined)return a;a=null;try{const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);const d=g.getImageData(0,0,c.width,c.height).data;a=new Uint8Array(c.width*c.height);for(let k=0;k<a.length;k++)a[k]=d[k*4+3]}catch(e){}TCA.set(im,a);return a}
/* il punto (sulla mappa disegnata) è sul disegno dell'edificio? L'ombra (45%) non conta */
function tcOn(b,wx,wy){const[fx,fy]=inv(wx,wy);if(fx>=b.x&&fx<b.x+b.w&&fy>=b.y&&fy<b.y+b.h)return true;if(b.type==='bridge')return false;
 const nm=BN[b.type]+'--'+(b.built<1?'costruzione':'completo'),d=b.type!=='market'&&D.b1[nm],im=d&&bSpr(drawEp(players[b.ow].age),nm,b.ow),a=im&&tcAlpha(im);
 if(a){const k=MAPK==='vg'&&b.type!=='farm'?.75:1,[x,y]=iso(b.x+b.w/2,b.y+b.h/2),px=Math.floor(((wx-x)/k+d[4])*im.width/d[2]),py=Math.floor(((wy-y)/k+d[5])*im.height/d[3]);return px>=0&&py>=0&&px<im.width&&py<im.height&&a[py*im.width+px]>150}
 for(const off of b.type==='wall'?[20,40]:[30,60,90]){const[i,j]=inv(wx,wy+off);if(i>=b.x&&i<b.x+b.w&&j>=b.y&&j<b.y+b.h)return true}return false}
/* il punto è sul disegno della risorsa (albero, roccia, cespuglio)? */
const TCS={};
function tcRes(r,wx,wy){if(r.vg){const[i,j]=inv(wx,wy);return Math.floor(i)===r.x&&Math.floor(j)===r.y}const n=r.sp+(r.amt<r.max*.35?'--quasi-esaurita':'--piena'),d=D.res[n],im=d&&(d[6]?IMG.vres:IMG.res);if(!im||!im.ok)return false;
 let c=TCS[n];if(!c){c=TCS[n]=document.createElement('canvas');c.width=d[2];c.height=d[3];c.getContext('2d').drawImage(im,d[0],d[1],d[2],d[3],0,0,d[2],d[3])}
 const a=tcAlpha(c),[x,y]=iso(r.x+.5,r.y+.5),px=Math.floor((wx-x)*2+d[4]),py=Math.floor((wy-y)*2+d[5]);return!!a&&px>=0&&py>=0&&px<d[2]&&py<d[3]&&a[py*d[2]+px]>150}
/* tra edificio e albero vince quello disegnato davanti */
function pickAt(sx,sy){const wx=cam.x+sx/Z,wy=cam.y+sy/Z,m=Math.max(1,.8/Z);let best=null,bd=1e9;
 for(const u of units){if(u.ow!==ME&&!visTo(u,ME))continue;const[x,y]=brXY(u);const dx=Math.abs(wx-x),dy=Math.abs(wy-(y-16));if(dx<18*m&&dy<24*m&&dx+dy<bd){bd=dx+dy;best=u}}if(best)return best;
 if(FG.on){const f=FG.hit(wx,wy);if(f)return f}
 bd=-1;for(const b of blds){if(b.ow!==ME&&!visTo(b,ME))continue;const k=b.type==='bridge'?0:b.x+b.y+b.w+b.h;if(k>bd&&tcOn(b,wx,wy)){bd=k;best=b}}
 for(const off of[0,25,50]){const[fx,fy]=inv(wx,wy+off);const i=Math.floor(fx),j=Math.floor(fy);if(!inb(i,j))continue;const r=resAt[j*MW+i];if(r&&vis[j*MW+i]){if(!best){best=r;break}if(i+j+2>bd&&tcRes(r,wx,wy)){best=r;break}}}return best}
/* il dito è grosso: se non prende niente di preciso si guarda poco intorno. Con unità selezionate vale solo per i nemici, altrimenti un passo vicino a un albero diventerebbe un ordine di raccolta */
function tcPick(sx,sy,touch,myU){const e=pickAt(sx,sy);if(e||!touch)return e;for(const r of[12,22])for(let n=0;n<8;n++){const q=pickAt(sx+Math.cos(n*Math.PI/4)*r,sy+Math.sin(n*Math.PI/4)*r);if(q&&(!myU||(q.ow!=null&&foe(q.ow,ME))))return q}return null}

/* ---------- risposta al tocco: UN segno solo (Carlo, 27/12). Ciò che si è preso si illumina e, se è selezionato, il suo cerchio si stringe;
   un ordine sul terreno mostra il segno di arrivo; il cerchietto chiaro c'è solo dove non c'è altro. n = effetti che c'erano prima del tocco ---------- */
let TCR=null;
const tcSu=(f,e)=>e.kind==='b'?distRect(f.x,f.y,e.x,e.y,e.w,e.h)<=0:e.kind==='r'?f.x>=e.x&&f.x<=e.x+1&&f.y>=e.y&&f.y<=e.y+1:Math.hypot(f.x-e.x,f.y-e.y)<1;
function tcFx(sx,sy,e,n){const t=performance.now();TCR=null;let m=0;for(let k=fxs.length-1;k>=n;k--)if(fxs[k].k==='mark'){if(e&&tcSu(fxs[k],e))fxs.splice(k,1);else m=1}
 if(!e){if(!m&&!(e===null&&sel[0]&&sel[0].kind==='rd'))TCR={x:cam.x+sx/Z,y:cam.y+sy/Z,t};return}
if(FL&&FL.e===e&&t-FL.t0<60)return;
 FL={e,t0:t,d:600,c:e.ow==null?'255,214,80':e.ow===ME?'166,255,143':foe(e.ow,ME)?'255,80,64':'127,200,255'}}
/* quanto è fresco il tocco su e: 1 appena toccato, 0 dopo un terzo di secondo */
function selQ(e){return FL&&FL.e===e?Math.max(0,1-(performance.now()-FL.t0)/330)**2:0}
function selRing(u,x,y,r){const q=selQ(u),k=r*(1+Math.min(1,16/r)*q);ctx.save();ctx.filter='none';ctx.strokeStyle=selC(u);ctx.lineWidth=2+2*q;ctx.beginPath();ctx.ellipse(x,y,k,k/2,0,0,7);ctx.stroke();ctx.restore()}
function tcDraw(){if(!TCR)return;const q=(performance.now()-TCR.t)/420;if(q>=1){TCR=null;return}const x=(TCR.x-cam.x)*Z,y=(TCR.y-cam.y)*Z,r=9+20*Math.sqrt(q);
 ctx.save();ctx.globalAlpha=1-q*q;ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.lineWidth=6;ctx.strokeStyle='#2a1a0ccc';ctx.stroke();ctx.lineWidth=3;ctx.strokeStyle='#ffe9b0';ctx.stroke();ctx.restore()}
/* tasti, schede e minimappa: lo stesso cerchietto sopra l'interfaccia */
document.addEventListener('click',e=>{if(!e.isTrusted||!e.detail||e.target===cv)return;const i=document.createElement('i');i.className='tcr';i.style.left=e.clientX+'px';i.style.top=e.clientY+'px';document.body.appendChild(i);setTimeout(()=>i.remove(),420)},true);

/* ---------- mandare villici dalla scheda dell'edificio ---------- */
/* PRV = villici che erano selezionati quando si è toccato l'edificio: sono i primi a essere mandati */
let PRV=null;
const tcSel=e=>{const v=sel.filter(u=>u.kind==='u'&&u.ow===ME&&u.type==='villager');PRV=v.length?{b:e.id,u:ids(v)}:null};
const tcPrv=b=>PRV&&PRV.b===b.id?PRV.u.map(byId).filter(u=>u&&!u.dead&&u.ow===ME):[];
const tcCrew=b=>units.reduce((n,u)=>n+(u.st==='build'&&u.tgt===b&&!u.dead?1:0),0);
const tcFarmFree=b=>b.type==='farm'&&b.built>=1&&(!b.worker||b.worker.dead||b.worker.tgt!==b)&&!(NET.role==='guest'&&units.some(u=>u.ow===ME&&u.st==='farm'&&distRect(u.x,u.y,b.x,b.y,b.w,b.h)<=0));
/* villici selezionati e tocco su un proprio edificio: se è danneggiato lo riparano, se è un cantiere lo costruiscono, se è una fattoria libera uno la coltiva.
   Le truppe selezionate vanno lì accanto e restano selezionate; in un gruppo misto i villici senza niente da fare restano dove sono.
   Falso se non ci sono truppe e i villici non hanno niente da farci o ci lavorano già tutti: allora il tocco seleziona l'edificio */
function tcOwn(b){const m=sel.filter(u=>u.kind==='u'&&u.ow===ME&&UT[u.type].mil),w=tcWork(b);if(!m.length)return w;const t=freeNear(b.x+b.w,b.y+b.h);issue({c:'move',u:ids(m),x:t[0]+.5,y:t[1]+.5});if(!w)FL={e:b,t0:performance.now(),d:600,c:'166,255,143'};marker(t[0]+.5,t[1]+.5,'#a6ff8f');return true}
function tcWork(b){const V=sel.filter(u=>u.kind==='u'&&u.ow===ME&&u.type==='villager'),w=b.built<1?'build':needRep(b)?'repair':tcFarmFree(b)?'farm':'';if(!V.length||!w)return false;
 let L=V.filter(u=>!(u.st===w&&(u.tgt===b||(NET.role==='guest'&&dEnt(u,b)<=1.1))));if(!L.length)return false;if(w==='farm')L=[abNear(L,u=>dEnt(u,b))];
 if(!issue({c:w==='repair'?'repair':'use',u:ids(L),b:b.id}))return true;
 FL={e:b,t0:performance.now(),c:'255,214,80'};const n=L.length>1;toast((w==='repair'?n?'Riparano':'Ripara':w==='build'?n?'Costruiscono':'Costruisce':'Coltiva')+': '+(b.type==='wall'?wallName(b):bName(b.type,players[ME])));return true}
function tcBtn(e){if(e.built<1){const n=tcCrew(e);return{a:'snd',l:'Costruisci',c:n?n+' al lavoro':'manda villici',st:icSt('villico',21)}}return tcFarmFree(e)?{a:'snd',l:'Coltiva',c:'manda un villico',st:icSt('villico',21)}:null}
function tcSend(b){const n=b.type==='farm'&&b.built>=1?1:2;let L=tcPrv(b).filter(u=>!(u.st==='build'&&u.tgt===b));
 if(!L.length){const k=u=>dEnt(u,b)+(u.st==='idle'?0:12);L=units.filter(u=>u.ow===ME&&u.type==='villager'&&!u.dead&&!u.fgP&&u.st!=='build'&&u.st!=='repair').sort((x,y)=>k(x)-k(y)).slice(0,n)}
 if(!L.length){toast('Nessun villico disponibile');S('error');return}if(n===1)L=L.slice(0,1);
 if(issue({c:'use',u:ids(L),b:b.id})){S('ack');FL={e:b,t0:performance.now(),c:'255,214,80'};toast(L.length>1?L.length+' villici in arrivo':'Un villico in arrivo')}}

/* ---------- cantieri in sospeso ----------
   Una volta al secondo, per ogni giocatore umano (lo fa chi ospita la partita). Da soli si va SOLO nei cantieri dove non c'è nessuno, neanche in arrivo (Carlo, 27/12);
   se il giocatore ne manda diversi a mano lavorano tutti. Prima vanno i villici inattivi; chi finisce un cantiere passa al prossimo;
   se non basta si stacca chi raccoglie (al massimo ABMAX insieme), che poi torna al suo lavoro. Non parte chi è stato fermato con «Fermi» (u.sh) né verso un cantiere vicino a nemici o a un loro Centro o torre; se chi è partito da solo viene ucciso, quel cantiere aspetta un minuto. */
const ABMAX=2,ABNEAR=8,ABGIRO=60;
const abSafe=b=>!units.some(e=>foe(e.ow,b.ow)&&UT[e.type].mil&&visTo(e,b.ow)&&dEnt(e,b)<ABNEAR)&&!blds.some(e=>BT[e.type].shoot&&e.built>=1&&foe(e.ow,b.ow)&&visTo(e,b.ow)&&distRect(b.x+b.w/2,b.y+b.h/2,e.x,e.y,e.w,e.h)<BT[e.type].shoot.range+3);
const abOpen=o=>blds.filter(b=>b.ow===o&&!b.dead&&b.built<1&&!((b.abT||0)>now)&&abSafe(b));
const abCrew=(o,x)=>units.filter(u=>u!==x&&u.ow===o&&!u.dead&&u.st==='build'&&u.tgt&&!u.tgt.dead&&u.tgt.built<1);
/* cantieri senza nessuno e non in fila per qualcuno (filDi). Le mura attaccate tra loro contano come un lavoro solo: chi ci lavora fa da sé gli altri tratti */
function abFree(o,crew){const S=new Set(crew.map(u=>u.tgt).concat(filDi(o)));for(const b of S)if(b.type==='wall')for(let j=b.y-1;j<=b.y+b.h;j++)for(let i=b.x-1;i<=b.x+b.w;i++){const c=inb(i,j)&&bAt[j*MW+i];if(c&&c.type==='wall'&&c.ow===o)S.add(c)}return abOpen(o).filter(b=>!S.has(b))}
const abNear=(L,k)=>L.reduce((m,x)=>!m||k(x)<k(m)?x:m,null);
/* strada del villico fino al cantiere: null se non ci si arriva, se il giro è troppo lungo (oltre ABGIRO caselle, più per i cantieri lontani) o se passa vicino a nemici conosciuti */
function abWay(u,b){PO=u.ow;const d=dEnt(u,b),L=d<=1.05?[]:astar(u.x,u.y,adjG(b.x,b.y,b.w,b.h),b.x+b.w/2,b.y+b.h/2),e=L.length?L[L.length-1]:[u.x,u.y];if(distRect(e[0],e[1],b.x,b.y,b.w,b.h)>1.05||L.length>Math.max(ABGIRO,d*2+12))return null;
 const F=units.filter(x=>foe(x.ow,u.ow)&&UT[x.type].mil&&visTo(x,u.ow)).map(x=>[x.x,x.y,0,0,5]).concat(blds.filter(x=>BT[x.type].shoot&&x.built>=1&&foe(x.ow,u.ow)&&visTo(x,u.ow)).map(x=>[x.x,x.y,x.w,x.h,BT[x.type].shoot.range+1]));
 return L.some(q=>F.some(f=>distRect(q[0],q[1],f[0],f[1],f[2],f[3])<f[4]))?null:L}
/* il più vicino tra V che ci arriva bene (se ne provano tre); se nessuno ci arriva il cantiere aspetta mezzo minuto */
function abPick(V,b){const L=V.map(u=>[dEnt(u,b),u]).sort((x,y)=>x[0]-y[0]).slice(0,3);for(const[,u]of L){const w=abWay(u,b);if(w){u.abP=w;return u}}if(L.length)b.abT=now+30;return null}
const abGo=(u,b)=>{setBuild(u,b);if(u.abP&&u.abP.length){u.path=u.abP;u.lp=now}u.abP=null};
function abSend(u,b){u.rj=/^(gather|farm|ret)$/.test(u.st)?{st:u.st,tgt:u.tgt,gk:u.gk,prev:u.prev}:null;u.fl=null;abGo(u,b);u.ab=1}
function abTick(p){const V=units.filter(u=>u.ow===p.id&&u.type==='villager'&&!u.dead&&!u.fgP);if(!V.length)return;let crew=abCrew(p.id);
 /* era partito da solo ma intanto il giocatore ci ha mandato qualcun altro: torna al suo lavoro */
 for(const u of crew)if(u.ab&&dEnt(u,u.tgt)>1.1&&crew.some(x=>!x.ab&&x.tgt===u.tgt)){u.ab=0;u.path=[];if(!backToWork(u)){u.st='idle';u.tgt=null}}
 crew=crew.filter(u=>u.st==='build');let free=abFree(p.id,crew);const idle=V.filter(u=>u.st==='idle'&&!u.sh&&!u.exp);
 for(const b of blds)if(b.abW!=null&&!free.includes(b))b.abW=null;
 let pulled=crew.filter(u=>u.ab&&u.rj).length;for(const b of free.slice()){if(!free.includes(b))continue;let u=null;
  /* se nessun inattivo ci arriva (per mezzo minuto non si riprova con loro) tocca a chi raccoglie */
  if(idle.length&&!(b.abI>now)){u=abPick(idle,b);if(!u){b.abT=0;b.abI=now+30}}if(u)idle.splice(idle.indexOf(u),1);
  else{if(b.abW==null)b.abW=now;if(pulled>=ABMAX||now-b.abW<(crew.length?20:3))continue;u=abPick(V.filter(x=>/^(gather|farm|ret)$/.test(x.st)),b);if(!u)continue;pulled++}
  abSend(u,b);crew.push(u);if(b.type==='wall')free=abFree(p.id,crew)}}
/* finito un cantiere: prima quelli ancora senza nessuno, poi il lavoro di prima (o quello che avrebbe iniziato: la fattoria appena fatta, la risorsa vicino al deposito) */
function afterBuild(u,b){if(b.rd&&u.st==='build'&&rdNext(u)>=0){u.ab=0;rdGo(u);return}if(u.st!=='build'||!isHum(u.ow)){afterBuild0(u,b);return}
 if(b.type==='wall'){const w=u.ab?abNear(abFree(u.ow,abCrew(u.ow,u)).filter(x=>x.type==='wall'&&dEnt(u,x)<10),x=>dEnt(u,x)):nextWall(u);if(w&&(!u.ab||abPick([u],w))){abGo(u,w);return}}
 const f=filDopo(u);if(f){setBuild(u,f);return}
 let n=abNear(abFree(u.ow,abCrew(u.ow,u)),x=>dEnt(u,x));if(n&&!abPick([u],n))n=null;
 /* chi era stato mandato dal giocatore coltiva il campo appena fatto, raccoglie vicino al deposito, prega: come sempre. Altrimenti il lavoro di prima */
 if(u.rj&&(u.ab||u.fl&&!/^(farm|depot|church)$/.test(b.type))){if(n){u.fl=null;abGo(u,n);u.ab=1;return}u.ab=0;u.fl=null;if(backToWork(u))return}
 u.fl=null;
 u.ab=0;afterBuild0(u,b);if(n)abSend(u,n)}
/* bloccato da 8 secondi (posto non raggiungibile): quel cantiere aspetta mezzo minuto e il villico torna al suo lavoro */
function abStuck(u){if(u.st!=='build'||!isHum(u.ow))return false;if(u.tgt)u.tgt.abT=now+30;if(u.fl){filPerso(u);return true}if(!u.ab)return false;u.ab=0;return backToWork(u)}
/* TOCCHI fine */
