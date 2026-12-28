/* FORGIA inizio: La Forgia delle Leggende (solo alpha). Missioni in singolo che sbloccano i 7 eroi delle leggende.
   Grafica di Codex in assets/forgia/ (luoghi, oggetti, interfaccia, storie), caricata solo quando serve.
   Storie a fumetti in assets/forgia/fumetti/ (Bettinzone e Fabbro, tabella FUM). Per le leggende senza fumetto: filmato facoltativo in assets/forgia/video/<sprite>.mp4, altrimenti finale animato.
   Progressi in PROF.fg[n]={done,at,best,runs}; la carta si dà una volta (o di nuovo solo se persa per cattura).
   Agganci nel resto del file: setupMatch (FG.stop), checkWin (FG.check), loop e __dbg.step (FG.tick), render (FG.props/FG.drawP/FG.hud),
   drawU (FG.unitU), drawShadows, snapState/loadState (FG.snap/FG.resume), renderCards0 e hzAnim (FG.unl/FG.seal), #bNew. */
const FG=(()=>{
 const A='assets/forgia/',FI={};
 const fimg=p=>{let im=FI[p];if(!im){im=new Image();im.onload=()=>{im.ok=true};im.src=A+p+'.png';FI[p]=im}return im.ok?im:null};
 const FOE={name:'Sgherri del castellano',tag:'',bonus:'',fx:{},cx:-50,cy:-50};
 /* schede delle sette leggende, nell'ordine di HERO */
 const MIS=[
  {st:'bettinzone',play:1,res:1,seq:'Le orde scendono dall\'Aprica e dal Tonale. Difendi la Rocca di Mu fino alla decima ondata.',/* si gioca con RZ (tools/resistenza.js) */
   intro:"Nell'inverno del 1428 l'alta valle è quasi tutta perduta. A Edolo resta in piedi la Rocca di Mu. Le orde salgono dall'Aprica e scendono dal Tonale, ogni volta più numerose. Chi resterà sulle mura fino all'ultimo prenderà il nome di Bettinzone.",
   steps:[{t:"Prepara la difesa: soldati, torri e mura"},{t:"Respingi le orde dall'Aprica e dal Tonale"},{t:'Resisti a 10 ondate: la rocca non deve cadere'}]},
  {st:'fabbro',play:1,seq:'Recupera il ferro alla miniera, torna alla forgia e libera i prigionieri dalla gabbia prima dei rinforzi.',
   intro:"Gli sgherri del castellano hanno portato via i migliori uomini di Incudine e li tengono in catene, chiusi in una gabbia lungo l'Oglio. Nessuna lima morde quel ferro. Serve un martello battuto col ferro della vecchia miniera, oltre il fiume. Scegli un abitante del paese: sarà lui, o lei, a diventare il Fabbro.",
   props:[{k:'miniera',x:24,y:11,vg:[63,62]},{k:'forgia',x:37,y:21,vg:[56,31]},{k:'gabbia',x:52,y:24,vg:[85,30]}],/* vg = posto sull'Alta Valcamonica: il monte di fronte a Incudine, il paese, la riva dell'Oglio verso Vezza */
   steps:[
    {t:'Scegli il prescelto',d:'Tocca un abitante di Incudine, poi premi «Scegli».',pick:1},
    {t:'Recupera il ferro',d:"Porta il prescelto alla vecchia miniera, oltre l'Oglio. È dentro un avamposto degli sgherri, con torri e caserma: abbattile o passa con la scorta.",at:0,dur:7,lab:'Estrae il ferro',sfx:'pick'},
    {t:'Torna alla forgia',d:'Porta il ferro alla forgia di Incudine e batti il martello.',at:1,dur:9,lab:'Batte il martello',sfx:'clang',spark:1},
    {t:'Libera i prigionieri',d:'Raggiungi la gabbia e spezza le catene prima dei rinforzi. Allontana le guardie.',at:2,dur:8,lab:'Spezza le catene',sfx:'clang',clear:4.5,spark:1}],
   alarm:90,wave:60,rf:[91,32],outpost:[[0,1],[2,2]]},/* rf = da dove arrivano i rinforzi sulla mappa grande: Vezza d'Oglio */
  {st:'duca',seq:'Raduna tre gruppi, attraversa la nebbia del Mortirolo e mantieni il presidio.'},
  {st:'stria',seq:'Salva gli abitanti e attiva tre rune al Sass prima che la piena chiuda i percorsi.'},
  {st:'astario',seq:"Scorta i superstiti, evita le pattuglie, spegni i bracieri e raggiungi il Blés prima dell'alba."},
  {st:'custode',seq:'Trasporta tre casse, nascondi il vitello e lascia la miniera prima del crollo.'},
  {st:'ecia',seq:'Mantieni accesi tre fuochi, recupera il bastone e supera la bufera del Tonale.'}];
 let ST=null,PR=[],ckMem=null;const F={on:false};
 const fgP=()=>{const o=PROF.fg;return o&&typeof o==='object'?o:(PROF.fg={})};
 F.unl=n=>!!(fgP()[n]&&fgP()[n].done);
 const presc=()=>units.find(u=>u.fgP&&!u.dead);
 const M_=()=>MIS[ST.id],step=()=>M_().steps[ST.step];
 /* --- luoghi della missione: blocco 2x2 (o 3x3 per i luoghi grandi) di terreno libero, risorse tolte intorno.
    Grafica come gli edifici: tela 192x240 appoggiata in (96,184) o 280x300 in (140,220), al centro del blocco. --- */
 const SZ={gabbia:1,falo:1,presidio:3,rocca:3,rifugio:3},szOf=k=>SZ[k]||2;
 /* bordo alto del disegno (per il segnalino della meta), calcolato una volta per immagine */
 const TOP=new WeakMap();function topOf(im){let t=TOP.get(im);if(t!=null)return t;t=0;try{const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const g=c.getContext('2d');g.drawImage(im,0,0);const a=g.getImageData(0,0,c.width,c.height).data;t=-1;for(let j=0;j<c.height&&t<0;j++)for(let i=0;i<c.width;i++)if(a[(j*c.width+i)*4+3]>40){t=j;break}if(t<0)t=0}catch(e){t=0}TOP.set(im,t);return t}
 /* sulla mappa grande i luoghi e gli edifici stanno solo in piano e mai sulla riva, come quelli che costruisce chi gioca */
 const piano=(x,y,s)=>{if(MAPK!=='vg')return true;if(!inb(x,y)||!inb(x+s-1,y+s-1)||(s>1&&!VG.flat(x,y,s)))return false;for(let j=y;j<y+s;j++)for(let i=x;i<x+s;i++)if(VG.noB(i,j))return false;return true};
 function site(p,s){if(MAPK==='vg'&&p.vg)p={x:p.vg[0],y:p.vg[1]};let best=null,bd=1e9;for(let j=p.y-5;j<=p.y+5;j++)for(let i=p.x-5;i<=p.x+5;i++){if(!inb(i-1,j-1)||!inb(i+s,j+s))continue;let ok=true;for(let b=j;b<j+s&&ok;b++)for(let a=i;a<i+s;a++){const k=b*MW+a;if((MAPK==='vg'?T[k]!==GR&&T[k]!==FO:VMAP[k]!=='0')||bAt[k]){ok=false;break}}if(!ok||!piano(i,j,s))continue;const d=Math.hypot(i+s/2-p.x,j+s/2-p.y);if(d<bd){bd=d;best=[i,j]}}return best||[p.x-1,p.y-1]}
 function block(p){for(let j=p.ty;j<p.ty+p.s;j++)for(let i=p.tx;i<p.tx+p.s;i++)T[j*MW+i]=RO}
 function placeProps(){PR=M_().props.map(p=>{const s=szOf(p.k),[tx,ty]=site(p,s);return{k:p.k,tx,ty,s,x:tx+s/2,y:ty+s/2}});
  for(const p of PR){for(let j=p.ty-3;j<=p.ty+p.s+2;j++)for(let i=p.tx-3;i<=p.tx+p.s+2;i++){if(Math.hypot(i+.5-p.x,j+.5-p.y)<=p.s/2+2.6)unres(i,j)}
   block(p)}}
 /* --- vie d'accesso: da Incudine a ogni luogo c'è sempre un passaggio libero (le risorse sul percorso più breve si tolgono, corridoio largo 2) --- */
 function unres(i,j){if(!inb(i,j))return;const k=j*MW+i,r=resAt[k];if(!r)return;if(r.vg)VG.gone(r);r.dead=true;resAt[k]=null;if(AM.on)resGone.push(k);const n=res.indexOf(r);if(n>=0)res.splice(n,1)}
 F.unres=unres;F.piano=piano;F.chiudi=()=>closeCard();F.st=n=>MIS[n].st;F.FOE=FOE;F.via=(x,y,s)=>{if(F.on)for(let j=y;j<y+s;j++)for(let i=x;i<x+s;i++)if(COR.has(j*MW+i))return true;return false};
 const COR=new Set();/* caselle delle vie d'accesso: gli avamposti non ci si costruiscono sopra */
 function corridors(sx,sy){COR.clear();const N=MW*MH;let D=new Int32Array(N).fill(1e9),PV=new Int32Array(N).fill(-1);const ok=k=>{const t=T[k];if((t===WA&&!brOn(k))||t===RO||t===SN)return false;const b=bAt[k];return !b||!!BT[b.type].walk},dq=[];
  const s0=sy*MW+sx;let h=0;const q2=[];if(MAPK==='vg')[D,PV]=F.valle(s0);else{D[s0]=0;dq.push(s0)}
  while(h<dq.length||q2.length){const k=h<dq.length?dq[h++]:q2.shift(),i=k%MW,j=(k/MW)|0;
   for(const[di,dj]of[[1,0],[-1,0],[0,1],[0,-1]]){const a=i+di,b=j+dj;if(!inb(a,b))continue;const m=b*MW+a;if(!ok(m))continue;const c=D[k]+(resAt[m]?1:0);if(c<D[m]){D[m]=c;PV[m]=k;(resAt[m]?q2:dq).push(m)}}}
  for(const p of PR){let best=-1,bd=1e9;for(let j=p.ty-1;j<=p.ty+p.s;j++)for(let i=p.tx-1;i<=p.tx+p.s;i++){if(!inb(i,j))continue;const m=j*MW+i;if(D[m]<bd){bd=D[m];best=m}}
   for(let m=best;m>=0;m=PV[m]){const i=m%MW,j=(m/MW)|0;COR.add(m);unres(i,j);unres(i+1,j);unres(i,j+1)}}}
 /* mappa grande: da una casella a tutte le altre per la strada che farebbe chi la conosce, salite e boschi costano (se no la più corta passa sulle cime). Torna [costi, casella di prima]; e = dove ci si può fermare */
 F.valle=(s,e)=>{const D=new Int32Array(N).fill(1e9),V=new Int32Array(N).fill(-1),Q=[[s]],z=k=>MAPK!=='vg'?0:VG.z(k%MW+.5,((k/MW)|0)+.5);D[s]=0;
  for(let d=0;d<Q.length;d++)for(const k of Q[d]||[]){if(D[k]!==d)continue;if(k===e)return[D,V];const i=k%MW,j=(k/MW)|0;
   for(const[a,b]of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]]){if(!inb(a,b))continue;const m=b*MW+a,t=T[m];if((t===WA&&!brOn(m))||t===RO||t===SN||(bAt[m]&&!BT[bAt[m].type].walk))continue;const q=resAt[m],n=d+1+(q?q.vg?2:6:0)+Math.round(Math.abs(z(m)-z(k))*8);if(n<D[m]){D[m]=n;V[m]=k;(Q[n]=Q[n]||[]).push(m)}}}
  return[D,V]};
 /* ponte già pronto, del giocatore, dove la strada a piedi da (ax,ay) a (bx,by) è più lunga di max: i guadi cambiano a ogni partita e sulla mappa grande il più vicino può essere lontanissimo */
 F.ponte=(ax,ay,bx,by,max)=>{const ok=k=>pas(k%MW,(k/MW)|0),da=(x,y)=>{const t=freeNear(x|0,y|0),D=new Int32Array(N).fill(-1);gFill(t[1]*MW+t[0],ok,D);return[D,t[1]*MW+t[0]]},[A]=da(ax,ay),[B,b0]=da(bx,by);if(A[b0]>=0&&A[b0]<=max)return null;
  let q=null,bd=1e9;for(let k=0;k<N;k++){if(T[k]!==WA||bAt[k])continue;const i=k%MW,j=(k/MW)|0;if(Math.hypot(i-(ax+bx)/2,j-(ay+by)/2)>40)continue;for(const a of[1,2]){const z=brRun(i,j,a,-1);if(!z||z.x!==i||z.y!==j)continue;const di=a===1?1:0,e=(j-1+di)*MW+i-di,f=(j+(1-di)*z.n)*MW+i+di*z.n;for(const[s,t]of[[e,f],[f,e]])if(A[s]>=0&&B[t]>=0){const d=A[s]+B[t]+z.n*2;if(d<bd){bd=d;q=z}}}}
  if(!q||(A[b0]>=0&&bd>=A[b0]))return null;const b=brMake(q,players[0],0,{});b.built=1;b.hp=b.maxhp;for(const[i,j]of q.a===1?[[q.x-1,q.y],[q.x+q.n,q.y]]:[[q.x,q.y-1],[q.x,q.y+q.n]])unres(i,j);return b};
 F.reach=()=>{const c=players[0].civ,out=[];for(const p of PR){let ok=false;for(let j=p.ty-1;j<=p.ty+p.s&&!ok;j++)for(let i=p.tx-1;i<=p.tx+p.s&&!ok;i++){if(!pas(i,j))continue;const r=astar(c.cx+.5,c.cy+2.5,(a,b)=>a===i&&b===j,i,j,60000),e=r[r.length-1];if(e&&(e[0]|0)===i&&(e[1]|0)===j)ok=true}out.push(p.k+':'+ok)}return out};
 /* raggiungibile abbattendo le porte degli sgherri (le porte nemiche contano come aperte) */
 F.reachW=()=>{if(typeof wallAt!=='function')return F.reach();let o;try{o=PO;PO=1;return F.reach()}finally{PO=o}};
 /* --- avvio --- */
 F.stop=()=>{F.on=false;ST=null;PR=[];hud(false);if(typeof sel!=='undefined'&&sel.some(q=>q.kind==='f')){sel=sel.filter(q=>q.kind!=='f')}};
 F.img=fimg;F.panel=h=>{if(h==null)ovlX();else ovl(h)};
 /* tutte le missioni si giocano sull'Alta Valcamonica, come la partita classica (Carlo, 28/12/2026: «vanno su quella nuova»). La mappa piccola resta solo se quella grande non si può disegnare o non si carica */
 let solo=false;const mappa=F.mappa=f=>{if(VG.ok||solo||VG.pick()!=='vg')return true;const via=v=>()=>{if(running||NET.role!=='local')return;solo=!v;f();solo=false};VG.go('vg',via(true),via(false));return false};F.mapk=()=>VG.ok?VG.pick():'vc';
 F.start=(n,co)=>{if(loaded<LIST.length){toast('Sto caricando la grafica…');return}const m=MIS[n];if(!m||!m.play)return;if(m.res){if(co)RZ.start(n,true,co);else startRes(n);return}if(!co){if(!mappa(()=>F.start(n)))return;netLeave()}closeCard();$('#menu').hidden=true;$('#end').hidden=true;
  for(const k of ['luoghi/'+m.props.map(p=>p.k).join(',luoghi/'),'interfaccia/anello','interfaccia/prescelto','interfaccia/obiettivo','oggetti/ferro','oggetti/catene','oggetti/martello','luoghi/gabbia-aperta'].join(',').split(','))fimg(k);
  STAT('inizio','forgia');setupMatch(co||{seed:(Math.random()*9999)|0,gv:1,mapk:F.mapk(),dk:'normale',ag:'equilibrata',civs:[n,n?0:1],ai:[false,false],teams:[0,1],me:0});
  const e=players[1];e.civ=FOE;e.ci=-1;e.fx=FOE.fx;e.alive=true;players[0].hdef=null;
  if(!co){ckMem=null;try{localStorage.removeItem(KP+'fg_ck')}catch(e){}}ST={id:n,step:0,pr:0,carry:null,alarm:0,rf:0,won:0,t0:0,stars:0};F.on=true;placeProps();
  const c=players[0].civ;addB('tc',0,c.cx-1,c.cy-1,true);if(MAPK==='vg')for(const p of PR)F.ponte(c.cx,c.cy+2,p.x,p.y+p.s/2+.5,34);corridors(c.cx,c.cy+2);Object.assign(players[0].res,n===1?{food:650,wood:300,gold:300,stone:100}:{food:300,wood:250,gold:150,stone:100});for(const dd of [[-5,-3],[3,-5]]){const sp=spot2(c.cx+dd[0],c.cy+dd[1]);if(sp)metti('house',0,sp[0],sp[1])}
  if(n===1){let sp=null;for(const[dx,dy]of[[-5,1],[-5,-3],[4,2],[0,5],[-3,-5],[5,-4]]){sp=bspot(c.cx+dx,c.cy+dy,3,1,true,3);if(sp)break}if(!sp)sp=bspot(c.cx,c.cy+2,3,0,true,8);if(sp)metti('barracks',0,sp[0],sp[1]);let h=0;for(const[dx,dy]of[[-6,-6],[5,-7],[-9,-2],[7,-3],[0,-9],[-3,6],[4,6],[-9,4],[9,1],[-1,-12]]){if(h>=3)break;const q=bspot(c.cx+dx,c.cy+dy,2,0,true,3);if(q){metti('house',0,q[0],q[1]);h++}}}/* missione difficile: prima ti prepari un esercito */
  for(let k=0;k<4;k++){const t=freeNear(c.cx+2+k%2,c.cy+2+(k>>1));addU('villager',0,t[0]+.5,t[1]+.5)}
  for(let k=0;k<(n===1?6:4);k++){const t=MAPK==='vg'?freeNear(c.cx-2-k%3,c.cy+2+(k/3|0)):freeNear(c.cx-2,c.cy+2+k);addU('warrior',0,t[0]+.5,t[1]+.5)}/* sulla mappa grande l'Oglio è subito sotto il paese: si schierano in due file */for(let k=0;k<(n===1?3:2);k++){const t=MAPK==='vg'?freeNear(c.cx-1+k,c.cy+3):freeNear(c.cx-3,c.cy+3+k);addU('archer',0,t[0]+.5,t[1]+.5)}
  if(co)AM.campi(c);setupFoes();finishStart();$('#tip').hidden=true;if(co){hud(true);AM.parti();return}running=false;if(F.seen[n])intro();else{F.seen[n]=1;F.pre(n,intro)}};
 const spot2=(cx,cy)=>{for(let r=0;r<8;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){if(Math.max(Math.abs(dx),Math.abs(dy))!==r)continue;const x=cx+dx,y=cy+dy;let ok=true;for(let j=y-1;j<=y+2&&ok;j++)for(let i=x-1;i<=x+2;i++)if(!pas(i,j)||(inb(i,j)&&bAt[j*MW+i])){ok=false;break}if(ok&&piano(x,y,2))return[x,y]}return null};
 /* edificio già pronto: sulla mappa grande gli alberi sotto e subito attorno se ne vanno */
 const metti=(t,ow,x,y)=>{const s=BT[t].size;if(MAPK==='vg')for(let j=y-1;j<=y+s;j++)for(let i=x-1;i<=x+s;i++)unres(i,j);return addB(t,ow,x,y,true)};
 const guard=(type,x,y,r)=>{const t=freeNear(x|0,y|0),u=addU(type,1,t[0]+.5,t[1]+.5);u.fgR=r||'g';u.fgH=[u.x,u.y];return u};
 function setupFoes(){const[mi,,ga]=PR;
  /* molto più difficile dall'alpha 44 (Carlo): miniera e gabbia dentro avamposti degli sgherri (torri che tirano e caserma che manda guardie),
     più guardie con arcieri, una pattuglia tra forgia e gabbia, allarme presto e ondate che crescono e cacciano il prescelto */
  for(const[dx,dy,t]of[[1.5,1.5,'warrior'],[-1.5,2,'warrior'],[.5,2.5,'warrior'],[2.5,-.5,'archer'],[-2,-1,'archer']])guard(t,mi.x+dx,mi.y+dy);
  for(const[dx,dy,t]of[[-2,1.5,'warrior'],[1.5,1.5,'warrior'],[-1,2.5,'warrior'],[.5,3,'archer']])guard(t,ga.x+dx,ga.y+dy);
  const fo=PR[1];for(let k=0;k<3;k++){const u=guard('warrior',fo.x*.3+ga.x*.7+k*.8,fo.y*.3+ga.y*.7+1,'p');u.fgW=[[(fo.x*.2+ga.x*.8),(fo.y*.2+ga.y*.8)+1],[(fo.x*.5+ga.x*.5),(fo.y*.5+ga.y*.5)+1]];u.fgWi=k%2}
  for(const[i,nt]of M_().outpost||[])outpost(PR[i],nt);if(AM.on)AM.guardie(guard,ga,mi)}
 /* avamposto: due torri ai lati del luogo e una caserma dietro (lato lontano da Incudine). Sono edifici nemici normali: si possono abbattere. */
 function bfree(x,y,s,m=1,cor=true){for(let j=y-m;j<y+s+m;j++)for(let i=x-m;i<x+s+m;i++){if(!pas(i,j)||(inb(i,j)&&(bAt[j*MW+i]||(cor&&COR.has(j*MW+i)))))return false}return piano(x,y,s)}
 function bspot(cx,cy,s,m=1,cor=true,R=9){for(let r=0;r<R;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){if(Math.max(Math.abs(dx),Math.abs(dy))!==r)continue;const x=Math.round(cx+dx-s/2),y=Math.round(cy+dy-s/2);if(bfree(x,y,s,m,cor))return[x,y]}return m?bspot(cx,cy,s,0,cor,R):null}
 function outpost(p,nt){const c=players[0].civ,vx=p.x-c.cx,vy=p.y-c.cy,n=Math.hypot(vx,vy)||1,ux=vx/n,uy=vy/n;
  if(typeof makeGate==='function'&&BT.wall){/* alpha 44: avamposto cintato da una palizzata, porta cittadina sulla via d'accesso, torri ai lati della porta */
   const R=4,cx=Math.floor(p.x),cy=Math.floor(p.y),ring=[];for(let j=cy-R;j<=cy+R;j++)for(let i=cx-R;i<=cx+R;i++)if(Math.max(Math.abs(i-cx),Math.abs(j-cy))===R)ring.push([i,j]);
   const W=[];if(MAPK==='vg')for(let j=cy-R-1;j<=cy+R+1;j++)for(let i=cx-R-1;i<=cx+R+1;i++)unres(i,j);/* spiazzo tra gli alberi, se no il luogo non si vede */
   for(const[i,j]of ring){if(!inb(i,j)||!pas(i,j)||bAt[j*MW+i])continue;W.push(addB('wall',1,i,j,true))}
   const gs=W.filter(b=>COR.has(b.y*MW+b.x)),dc=b=>Math.hypot(b.x-c.cx,b.y-c.cy);gs.sort((a,b)=>dc(a)-dc(b));
   const g0=gs[0];let tw=[];if(g0){const d=wallDir(g0),pl=gatePlan(g0);if(pl)makeGate(g0,pl,true);else g0.gate=1;
    if(d){const[dx,dy]=d==='i'?[1,0]:[0,1],o=pl&&pl.big?2:1;tw=[[g0.x+(d==='i'&&pl&&pl.big?1:0)-dx*0,0]];tw=[];const gx=pl&&pl.big?(d==='i'?g0.x+1:g0.x):g0.x,gy=pl&&pl.big?(d==='j'?g0.y+1:g0.y):g0.y;
     for(const sd of nt>1?[1,-1]:[1]){const q=wallAt(gx+dx*sd*(o+1),gy+dy*sd*(o+1));if(q&&!q.gate){kill0(q);addB('tower',1,q.x,q.y,true);tw.push(1)}}}}
   for(const b of gs.slice(1))if(!b.dead&&!b.gate)b.gate=1;
   for(let k=tw.length;k<nt;k++){const sp=MAPK==='vg'?bspot(p.x+uy*(k?-1:1)*2.9,p.y-ux*(k?-1:1)*2.9,1,0):bspot(p.x+uy*(k?-1:1)*3.6-ux*.5,p.y-ux*(k?-1:1)*3.6-uy*.5,1);if(sp)addB('tower',1,sp[0],sp[1],true)}}/* sulla mappa grande contro il muro, se no copre il luogo */
  else for(const sd of nt>1?[1,-1]:[1]){const sp=bspot(p.x+uy*sd*3.6-ux*.5,p.y-ux*sd*3.6-uy*.5,1);if(sp)addB('tower',1,sp[0],sp[1],true)}
  let sp=null;for(const[a,r]of[[0,4.5],[.6,4.5],[-.6,4.5],[1.2,4.5],[-1.2,4.5],[0,6.5]]){if(sp)break;const cs=Math.cos(a),sn=Math.sin(a);sp=bspot(p.x+(ux*cs-uy*sn)*r,p.y+(uy*cs+ux*sn)*r,3)}if(sp){const b=metti('barracks',1,sp[0],sp[1]);b.fgC=now+25;b.fgN=[]}}
 function kill0(b){b.dead=true;blds.splice(blds.indexOf(b),1);for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)bAt[j*MW+i]=null}
 function reinforce(){const ga=PR[2],w=ST.wv=(ST.wv||0)+1,n=AM.on?AM.ondata(w,Math.min(10,2+2*w)):Math.min(10,2+2*w);let x=ga.tx+ga.s+2,y=ga.ty+ga.s+3;if(!inb(x+3,y+3))x=ga.tx-5;if(MAPK==='vg'&&M_().rf)[x,y]=M_().rf;
  for(let k=0;k<n;k++){const u=guard(k%3===2?'archer':'warrior',x+(k%4),y+(k/4|0),'rf');u.fgH=null}
  ST.alarm=now+M_().wave;ST.rf=0;AM.dico(w===1?'Sono arrivati i rinforzi degli sgherri! Ne arriveranno altri.':AM.on?'Nuova ondata di sgherri, da due parti!':'Nuova ondata di sgherri ('+n+')!');S('alarm');fxs.push({k:'ring',x:x+1,y:y+1,t:0,dur:1.2,r:3,c:'#e5533d'})}
 /* --- scelta del prescelto --- */
 F.pick=()=>{const u=sel.length===1&&sel[0];if(!u||u.ow!==ME||u.type!=='villager'||u.dead){toast('Tocca prima un tuo abitante');return}
  u.fgP=1;u.maxhp=u.hp=120;renderPanel(true);fxs.push({k:'ring',x:u.x,y:u.y,t:0,dur:1.2,r:2,c:'#ffd76a'});S('ageup');AM.dico(AM.on?'Il prescelto è scelto: proteggetelo!':'Hai scelto il tuo prescelto: proteggilo!');next()};
 function next(){ST.step++;ST.pr=0;if(ST.step>=M_().steps.length){ST.won=now+2.5;return}if(!AM.on)ckSave();hudSig=''}
 /* --- ciclo --- */
 let tSlow=0,tSnd=0;
 F.tick=dt=>{if(!F.on||!ST||over)return;if(NET.role==='guest'){hud(true);return}const s=step(),u=presc();
  if(ST.won){if(now>=ST.won)win();return}
  if(u&&u.hp<u.maxhp&&!units.some(e=>foe(e.ow,ME)&&Math.hypot(e.x-u.x,e.y-u.y)<6))u.hp=Math.min(u.maxhp,u.hp+2*dt);
  if(s&&s.at!=null&&u){const p=PR[s.at],d=Math.hypot(u.x-p.x,u.y-p.y);ST.blk=0;
   if(ST.lhp!=null&&u.hp<ST.lhp-.01&&ST.pr>0){ST.pr=0;if(now>(ST.it||0)){ST.it=now+4;AM.dico('Il prescelto è stato colpito: deve ricominciare!')}}ST.lhp=u.hp;
   if(d<2.4&&!u.path.length&&u.st!=='attack'){if(s.clear&&units.some(e=>e.ow!==ME&&foe(e.ow,ME)&&Math.hypot(e.x-p.x,e.y-p.y)<s.clear))ST.blk=1;
    else{ST.pr+=dt/s.dur;u.work=true;setDir(u,p.x-u.x,p.y-u.y);if(now>tSnd){tSnd=now+.7;S(s.sfx,.8)}if(s.spark&&Math.random()<dt*3)fxs.push({k:'spark',x:p.x,y:p.y,t:0,dur:.6})}
    if(ST.pr>=1)done(s)}else if(d>3.5)ST.pr=0}
  if(ST.alarm&&!ST.rf&&now>=ST.alarm){ST.rf=1;reinforce()}
  for(const e of units)if(e.fgR&&e.hid)e.hid=0;
  for(const b of blds)if(b.fgC&&!b.dead&&b.ow!==ME&&now>=b.fgC){b.fgC=now+40;b.fgN=(b.fgN||[]).filter(id=>units.some(q=>q.id===id&&!q.dead));if(b.fgN.length<2){const q=guard('warrior',b.x+b.w/2,b.y+b.h+.5);b.fgN.push(q.id)}}/* niente imboscata per le guardie: la missione deve essere leggibile */
  tSlow+=dt;if(tSlow>1){tSlow=0;for(const e of units){if(e.ow===ME||!e.fgR||e.dead)continue;
   const P=presc();
   if(e.fgR==='rf'){if(e.st==='idle'||(P&&e.tgt!==P&&Math.hypot(e.x-P.x,e.y-P.y)<7)){const t=P||units.find(q=>q.ow===ME);if(t)setAttack(e,t)}}
   else if(P&&ST.carry&&e.st!=='attack'&&Math.hypot(e.x-P.x,e.y-P.y)<9){setAttack(e,P)}/* chi porta il ferro o il martello attira le guardie */
   else if(e.fgR==='p'&&e.st==='idle'){const w=e.fgW[e.fgWi^=1];moveU(e,w[0],w[1])}
   else if(e.fgH){const dh=Math.hypot(e.x-e.fgH[0],e.y-e.fgH[1]);if((e.st==='idle'&&dh>1.5)||(e.st==='attack'&&dh>9)){moveU(e,e.fgH[0],e.fgH[1])}}}}
  if(AM.on)AM.tick(dt,ST,MAPK==='vg'&&M_().rf);hud(true)};
 function done(s){const p=PR[s.at];ST.pr=0;fxs.push({k:'ring',x:p.x,y:p.y,t:0,dur:1,r:2.5,c:'#ffd76a'});S('ageup');
  if(ST.id===1){if(ST.step===1){ST.carry='ferro';ST.alarm=now+M_().alarm;AM.dico("Hai il ferro! Gli sgherri danno l'allarme: rinforzi tra "+fmtT(M_().alarm));S('alarm')}
   else if(ST.step===2){ST.carry='martello';AM.dico('Il martello è pronto: ora spezza le catene!')}
   else if(ST.step===3){ST.carry=null;ST.freed=1;for(let k=0;k<5;k++){const t=freeNear(Math.floor(p.x)+(k%3)-1,p.ty+p.s+(k>2)),q=addU(k<3?'villager':'warrior',ME,t[0]+.5,t[1]+.5);fxs.push({k:'ring',x:q.x,y:q.y,t:-k*.1,dur:.9,r:1,c:'#ffe9a8'})}
    fxs.push({k:'spark',x:p.x,y:p.y,t:0,dur:1.2});AM.dico('Le catene sono spezzate: i prigionieri sono liberi!')}}
  next()}
 F.check=()=>{if(!F.on||!ST||over||ST.won||NET.role==='guest')return;if(ST.step>0&&!presc())lose()};
 /* --- salvataggio e traguardi --- */
 F.snap=()=>F.on&&ST?{st:JSON.parse(JSON.stringify(ST)),pr:PR}:undefined;
 F.resume=o=>{F.stop();if(!o||!o.st)return;ST=o.st;PR=(o.pr||[]).map(p=>p.s?p:{k:p.k,tx:p.x-1,ty:p.y-1,s:2,x:p.x,y:p.y});F.on=true;for(const p of PR)block(p);players[0].hdef=null;
  for(const k of PR)fimg('luoghi/'+k.k);hudSig='';hud(true)};
 function ckSave(){try{const s=snapState();if(s){ckMem=JSON.stringify(s);try{localStorage.setItem(KP+'fg_ck',ckMem)}catch(e){}}}catch(e){console.error(e)}}
 function ckLoad(){let s=ckMem;if(!s)try{s=localStorage.getItem(KP+'fg_ck')}catch(e){}if(!s)return false;try{return loadState(JSON.parse(s))}catch(e){console.error(e);return false}}
 /* --- interfaccia in partita --- */
 let hudSig='',hudOpen=false;
 function hud(show){let h=document.getElementById('fgHud');if(!show){if(h)h.hidden=true;return}
  if(!h)h=riq('fgHud',()=>{hudSig=''},b=>{if(b&&b.dataset.k==='pick'){F.pick();return}if(b&&b.dataset.k==='go'){const s=step(),u=presc();if(s&&s.at!=null)centerOn(PR[s.at].x,PR[s.at].y);else if(u)centerOn(u.x,u.y);return}hudOpen=!hudOpen;hudSig=''});
  h.hidden=!(running&&!over);
  const s=step(),m=M_(),u=presc(),tl=ST.alarm&&!ST.rf?Math.max(0,Math.ceil(ST.alarm-now)):-1,ni=AM.on&&!ST.alarm&&!ST.won?Math.max(0,Math.ceil((ST.nx||AM.nx())-now)):-1,canPick=s&&s.pick&&NET.role!=='guest'&&sel.length===1&&sel[0].ow===ME&&sel[0].type==='villager';
  const sig=[ST.step,hudOpen,tl,ni,canPick,ST.blk,Math.round(ST.pr*20),!!u,ST.won].join('|');if(sig===hudSig)return;hudSig=sig;
  const ic=k=>'<img src="'+A+'interfaccia/'+k+'.png" alt="">';
  /* chiuso: solo la targhetta, con quello che serve comunque (conto alla rovescia, avanzamento, «Scegli») */
  if(chiuso.fgHud){h.lastChild.innerHTML='<div class="fgh">'+ic(ST.won?'completato':'obiettivo')+'<b>'+(ST.won?'Leggenda compiuta!':tl>=0?'Rinforzi tra '+fmtT(tl):ni>0?'Incursione tra '+fmtT(ni):'Obiettivo')+'</b></div>'+(canPick?'<button class="go" data-k="pick">Scegli</button>':'')+(ST.pr>0&&!ST.won?'<div class="fgb"><i style="width:'+Math.round(ST.pr*100)+'%"></i></div>':'');return}
  let x='<div class="fgh">'+ic(ST.won?'completato':'obiettivo')+'<div><b>'+(ST.won?'Leggenda compiuta!':s.t)+'</b>'+(tl>=0?'<span class="fgt">Rinforzi tra '+fmtT(tl)+'</span>':ST.rf&&!ST.won?'<span class="fgt">I rinforzi sono qui!</span>':ni>0?'<span class="fgt">Incursione ai campi tra '+fmtT(ni)+'</span>':'')+'</div></div>';
  if(!ST.won){x+='<p>'+(s.pick&&NET.role==='guest'?'Chi guida '+CIVS[ST.id].name+' sceglie il prescelto. Intanto prepara i tuoi soldati.':s.d)+'</p>';if(ST.blk)x+='<p class="fgw">Le guardie sono troppo vicine alla gabbia.</p>';else if(ST.pr>0)x+='<div class="fgb"><i style="width:'+Math.round(ST.pr*100)+'%"></i></div><p class="fgw">'+s.lab+'…</p>';
   x+='<div class="fgr">'+(s.pick&&NET.role!=='guest'?'<button class="go" data-k="pick"'+(canPick?'':' disabled')+'>Scegli</button>':'')+(s.pick&&NET.role==='guest'?'':'<button class="sec" data-k="go">'+(s.at!=null?'Mostra la meta':'Mostra il prescelto')+'</button>')+'</div>'}
  if(hudOpen)x+='<ol class="fgl">'+m.steps.map((q,i)=>'<li class="'+(i<ST.step||ST.won?'ok':i===ST.step?'on':'')+'">'+ic(i<ST.step||ST.won?'completato':'aperto')+q.t+'</li>').join('')+'</ol>';
  h.lastChild.innerHTML=x}
 /* --- disegno sulla mappa --- */
 F.props=(L,vx0,vx1,vy0,vy1)=>{if(!F.on)return;for(const p of PR){const[x,y]=iso(p.x,p.y);if(x<vx0-120||x>vx1+120||y<vy0-60||y>vy1+200)continue;L.push([p.x+p.y,{kind:'f',p},x,y,[p.tx,p.ty,p.tx+p.s,p.ty+p.s]])}};
 /* --- luoghi selezionabili: un tocco mostra nome, a cosa serve e lo stato dell'obiettivo --- */
 const LN={miniera:['Miniera di ferro',"La vecchia miniera oltre il fiume: qui si prende il ferro per il martello."],
  forgia:['Forgia di Incudine',"Qui il ferro della miniera diventa il martello che spezza le catene."],
  gabbia:['Gabbia dei prigionieri',"Gli uomini di Incudine in catene. Allontana le guardie e spezza le catene."],
  presidio:['Presidio',"Un posto di guardia del castellano."],rocca:['Rocca',"La fortezza del nemico."],rifugio:['Rifugio',"Un riparo sicuro in montagna."],
  sass:['Sass',"Una pietra antica, carica di segni."],falo:['Falò',"Un fuoco di richiamo."],crollo:['Frana',"Un passaggio crollato."]};
 const SELO={};F.sel=p=>SELO[p.k]||(SELO[p.k]={kind:'f',k:p.k,id:'fg'+p.k,get p(){return PR.find(q=>q.k===this.k)}});
 F.hit=(wx,wy)=>{if(!F.on)return null;for(const off of[0,30,60,90]){const[fx,fy]=inv(wx,wy+off*mkZ());for(const p of PR)if(fx>=p.tx&&fx<p.tx+p.s&&fy>=p.ty&&fy<p.ty+p.s)return F.sel(p)}return null};
 function pstate(p){const n=PR.indexOf(p),st=M_().steps,k=st.findIndex(x=>x.at===n);if(k<0)return['',''];if(ST.won||ST.step>k)return['Fatto','fgok'];
  if(ST.step===k){const pc=ST.pr>0?' · '+Math.round(ST.pr*100)+'%':'';return['Obiettivo attuale: '+st[k].t+(ST.blk?' · guardie troppo vicine':pc),'fgnow']}return['Più avanti: '+st[k].t,'']}
 F.sig=e=>{const p=e&&e.p;if(!p||!ST)return'';const[a]=pstate(p);return a};
 F.info=e=>{const p=e.p;if(!p||!ST)return'<b>Luogo</b>';const l=LN[p.k]||[p.k,''],[a,c]=pstate(p);return '<b>'+l[0]+'</b><small>'+l[1]+(a?'<br><span class="'+c+'">'+a+'</span>':'')+'</small>'};
 F.drawP=(e,x,y)=>{const p=e.p,op=p.k==='gabbia'&&ST&&ST.freed,im=(op&&fimg('luoghi/gabbia-aperta'))||fimg('luoghi/'+p.k),big=im&&im.width>200,ax=big?140:96,ay=big?220:184,z=mkZ();
  if(sel.some(q=>q.kind==='f'&&q.k===p.k)){ctx.lineWidth=2;poly([P(p.tx,p.ty),P(p.tx+p.s,p.ty),P(p.tx+p.s,p.ty+p.s),P(p.tx,p.ty+p.s)],null,'#a6ff8f')}
  if(im)ctx.drawImage(im,x-ax*z,y-ay*z,im.width*z,im.height*z);
  const s=ST&&!ST.won&&step();if(s&&s.at!=null&&PR[s.at]===p){const o=fimg('interfaccia/obiettivo');if(o){const b=Math.sin(now*4)*5,top=im?y+(topOf(im)+6-ay)*z:y-120;ctx.drawImage(o,x-21,top-42+b,42,42*o.height/o.width)}}};
 F.unitU=(u,x,y,pre)=>{if(!u.fgP||MO)return;if(pre===1){const a=fimg('interfaccia/anello');if(a){const w=64,h=a.height*w/a.width;ctx.save();ctx.globalAlpha=.85+.15*Math.sin(now*5);ctx.drawImage(a,x-w/2,y-h/2,w,h);ctx.restore()}return}
  if(pre===0)return;const b=Math.sin(now*4)*3,pi=fimg('interfaccia/prescelto');if(pi){ctx.save();ctx.shadowColor='#000';ctx.shadowBlur=6;ctx.drawImage(pi,x-20,y-92+b,40,40*pi.height/pi.width);ctx.restore()}
  if(ST&&ST.carry){const c=fimg('oggetti/'+ST.carry);if(c)ctx.drawImage(c,x+8,y-62,26,26)}
  if(ST&&ST.pr>0){ctx.lineWidth=5;ctx.strokeStyle='#0009';ctx.beginPath();ctx.arc(x,y-100,11,0,7);ctx.stroke();ctx.strokeStyle='#ffd76a';ctx.beginPath();ctx.arc(x,y-100,11,-Math.PI/2,-Math.PI/2+ST.pr*Math.PI*2);ctx.stroke()}};
 F.over=()=>{if(MO){drawMorph();return}if(!F.on)return;const u=presc();if(!u||foe(u.ow,ME))return;const[x,y]=iso(u.x,u.y);F.unitU(u,x,y,2)};
 /* luoghi che si illuminano (come l'albero che si taglia): quando il prescelto ci va o ci lavora */
 F.go=(us,q)=>{const u=us.find(x=>x.fgP);if(u)u.fgTo=q.k};
 F.lit=e=>{const p=e.p;if(!p||!ST||ST.won)return false;const u=presc();if(!u)return false;const s=step(),cur=s&&s.at!=null&&PR[s.at]===p,d=Math.hypot(u.x-p.x,u.y-p.y);
  if(cur&&(ST.pr>0||d<2.6))return true;if(u.fgTo===p.k&&u.path.length)return true;if(u.fgTo===p.k&&d<2.6)return true;return false};
 /* trasformazione in partita: il prescelto diventa l'eroe sulla mappa (scintille opache e polvere, niente bagliori), poi il filmato */
 let MO=null;
 function morph(n,u,after){if(!u||u.dead){after();return}MO={u,n,t0:performance.now(),after,hd:baseDef(n),P:[],tl:0};u.tfA=1;centerOn(u.x,u.y);sel=[];renderPanel(true);
  for(const k of[.4,.95,1.5])setTimeout(()=>S('hammer'),k*1000);setTimeout(()=>S('ageup'),1900);
  setTimeout(()=>{const m=MO;MO=null;if(m)m.u.tfA=null;after()},4300)}
 function drawMorph(){const m=MO,u=m.u,k=(performance.now()-m.t0)/1000,[x,y]=iso(u.x,u.y),dt=Math.min(.05,k-m.tl);m.tl=k;
  const va=k<1.6?1:Math.max(0,1-(k-1.6)/1),ha=Math.max(0,Math.min(1,(k-1.6)/1));u.tfA=va;
  /* polvere a terra: due anelli marroni che si allargano */
  for(const t0 of[.35,1.7]){const q=(k-t0)/.9;if(q>0&&q<1){ctx.save();ctx.globalAlpha=(1-q)*.55;ctx.strokeStyle='#5a3c22';ctx.lineWidth=4*(1-q)+1;ctx.beginPath();ctx.ellipse(x,y,16+44*q,8+22*q,0,0,7);ctx.stroke();ctx.restore()}}
  /* scintille della forgia: piccole, opache, salgono e si spengono */
  if(k<2.9&&Math.random()<(k>1.2&&k<2.2?.9:.35))for(let n=0;n<(k>1.2&&k<2.2?2:1);n++)m.P.push({x:(Math.random()<.5?-1:1)*(10+Math.random()*12),y:-4-Math.random()*30,vx:(Math.random()-.5)*40,vy:-40-Math.random()*60,l:0,L:.6+Math.random()*.7,c:['#b5652a','#8c4a1c','#d08a3c','#6b3a1a'][n%4]});
  for(const q of m.P){q.l+=dt;q.x+=q.vx*dt;q.y+=q.vy*dt;q.vy+=40*dt}m.P=m.P.filter(q=>q.l<q.L);
  ctx.save();for(const q of m.P){ctx.globalAlpha=Math.max(0,1-q.l/q.L);ctx.fillStyle=q.c;ctx.fillRect(x+q.x-1,y+q.y-1.5,2,3)}ctx.restore();
  /* l'eroe compare dove c'era il villico */
  if(ha>0){const hu={kind:'u',type:'hero',hd:m.hd,ow:u.ow,x:u.x,y:u.y,id:u.id,north:false,flip:u.flip,mv:false,work:false,atkT:-9,st:'idle',hp:1,maxhp:1,tfA:ha};ctx.save();ctx.translate(x,y);const sc=.85+.15*ha;ctx.scale(sc,sc);ctx.translate(-x,-y);drawU(hu,x,y);ctx.restore()}
  if(k>2.5){const a=Math.min(1,(k-2.5)/.4),t='Il prescelto diventa '+HERO[m.n].n;ctx.save();ctx.globalAlpha=a;ctx.font='700 16px Georgia,serif';ctx.textAlign='center';ctx.lineWidth=5;ctx.strokeStyle='#3a2410';ctx.strokeText(t,x,y-96);ctx.fillStyle='#ffe9b0';ctx.fillText(t,x,y-96);ctx.restore()}}
 /* freccia sul bordo dello schermo verso la meta, se è fuori vista */
 F.hud=(W,H)=>{{const h=document.getElementById('fgHud'),v=F.on&&running&&!over;if(h&&h.hidden===v)h.hidden=!v}if(!F.on||!ST||ST.won)return;const s=step();let tx,ty;if(s&&s.at!=null){tx=PR[s.at].x;ty=PR[s.at].y}else return;
  const p=iso(tx,ty),sx=(p[0]-cam.x)*Z,sy=(p[1]-20-cam.y)*Z,m=40;if(sx>m&&sx<W-m&&sy>110&&sy<H-110)return;
  const cx=W/2,cy=H/2,dx=sx-cx,dy=sy-cy,k=Math.min((W/2-m)/Math.abs(dx||1),(dy<0?H/2-115:H/2-125)/Math.abs(dy||1)),ax=cx+dx*k,ay=cy+dy*k,an=Math.atan2(dy,dx);
  ctx.save();ctx.translate(ax,ay);ctx.rotate(an);ctx.fillStyle='#ffd76a';ctx.strokeStyle='#3a1a00';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(22,0);ctx.lineTo(6,-11);ctx.lineTo(6,11);ctx.closePath();ctx.fill();ctx.stroke();ctx.restore();
  const o=fimg('interfaccia/obiettivo');if(o)ctx.drawImage(o,ax-15-Math.cos(an)*10,ay-15-Math.sin(an)*10,30,30)};
 /* --- finestre: introduzione, vittoria, sconfitta --- */
 function ovl(html){let o=document.getElementById('fgOv');if(!o){document.body.insertAdjacentHTML('beforeend','<div id="fgOv" hidden><div class="fgo"></div></div>');o=$('#fgOv')}o.querySelector('.fgo').innerHTML=html;o.hidden=false;o.querySelector('.fgo').scrollTop=0;return o}
 const ovlX=()=>{const o=document.getElementById('fgOv');if(o)o.hidden=true};
 function intro(){const m=M_(),h=HERO[ST.id];
  const o=ovl('<img class="fgs" src="'+A+'storie/'+m.st+'.webp" alt=""><div class="fgx"><span class="fgk">La Forgia delle Leggende · '+CIVS[ST.id].name+'</span><h1>'+h.n+'</h1><p>'+m.intro+'</p><ol class="fgl">'+m.steps.map((q,i)=>'<li><em class="fgnu">'+(i+1)+'</em>'+q.t+'</li>').join('')+'</ol><p class="help">Se il prescelto cade puoi riprovare dall\'ultimo traguardo.</p><div class="row"><button class="go" id="fgGo">Vivi la leggenda</button><button class="sec" id="fgQ">Torna al menu</button></div></div>');
  $('#fgGo').onclick=()=>{ovlX();running=true;ST.t0=now;hud(true);toast('Tocca un abitante di Incudine e premi «Scegli»')};$('#fgQ').onclick=quit}
 /* missione a ondate (Bettinzone): filmato, storia, poi passa a RZ */
 function startRes(n){const m=MIS[n],h=HERO[n];netLeave();closeCard();$('#menu').hidden=true;$('#end').hidden=true;running=false;fimg('luoghi/rocca');
  const go=()=>{ovl('<img class="fgs" src="'+A+'storie/'+m.st+'.webp" alt=""><div class="fgx"><span class="fgk">La Forgia delle Leggende · '+CIVS[n].name+'</span><h1>'+h.n+'</h1><p>'+m.intro+'</p><ol class="fgl">'+m.steps.map((q,i)=>'<li><em class="fgnu">'+(i+1)+'</em>'+q.t+'</li>').join('')+'</ol><div class="row"><button class="go" id="fgGo">Vivi la leggenda</button><button class="sec" id="fgQ">Torna al menu</button></div></div>');
   $('#fgGo').onclick=()=>{ovlX();RZ.start(n,true)};$('#fgQ').onclick=quit};
  if(F.seen[n])go();else{F.seen[n]=1;F.pre(n,go)}}
 function quit(){ovlX();F.stop();running=false;$('#menu').hidden=false;renderProf();renderCards()}
 function lose(){if(AM.on){AM.fine(0,'presc');return}over=true;running=false;S('lose');hud(false);dropSave();STAT('fine','sconfitta');
  ovl('<img class="fgs" src="'+A+'storie/'+M_().st+'.webp" alt="" style="filter:grayscale(.7) brightness(.6)"><div class="fgx"><span class="fgk">'+HERO[ST.id].n+'</span><h1>Il prescelto è caduto</h1><p>La leggenda non è ancora scritta. Puoi riprovare dall\'ultimo traguardo raggiunto o ricominciare da capo.</p><div class="row"><button class="go" id="fgR">Riprova dal traguardo</button><button class="sec" id="fgN">Ricomincia</button><button class="sec" id="fgQ">Torna al menu</button></div></div>');
  const n=ST.id;$('#fgR').onclick=()=>{ovlX();if(!ckLoad()){F.start(n);return}running=true;toast('Si riparte dall\'ultimo traguardo')};$('#fgN').onclick=()=>{ovlX();F.start(n)};$('#fgQ').onclick=quit}
 /* con gli amici: lo stato che va agli ospiti, e come lo leggono */
 F.osp=n=>{ST={id:n,step:0,pr:0,carry:null,alarm:0,rf:0,won:0,t0:0,stars:0};PR=[];F.on=true;hudSig='';for(const k of['interfaccia/anello','interfaccia/prescelto','interfaccia/obiettivo','oggetti/ferro','oggetti/martello','luoghi/gabbia-aperta'])fimg(k)};
 F.rete=()=>{const u=presc();return{s:[ST.step,Math.round(ST.pr*20)/20,ST.carry,ST.alarm,ST.rf,ST.won,ST.freed?1:0,ST.blk?1:0,ST.wv||0,ST.t0,AM.nx()],u:u?u.id:0,p:PR.map(p=>[p.k,p.tx,p.ty,p.s])}};
 F.leggi=o=>{if(!ST||!Array.isArray(o.s))return;const a=o.s,st=ST.step,wv=ST.wv|0,al=ST.alarm;Object.assign(ST,{step:Math.min(M_().steps.length,a[0]|0),pr:+a[1]||0,carry:a[2]==='ferro'||a[2]==='martello'?a[2]:null,alarm:+a[3]||0,rf:a[4]|0,won:+a[5]||0,freed:a[6]|0,blk:a[7]|0,wv:a[8]|0,t0:+a[9]||0,nx:+a[10]||0,pu:o.u|0});
  if(!PR.length&&Array.isArray(o.p)){PR=o.p.map(([k,tx,ty,s])=>({k,tx,ty,s,x:tx+s/2,y:ty+s/2}));for(const p of PR){block(p);fimg('luoghi/'+p.k)}}
  if(ST.step>st)S('ageup');if(ST.wv>wv||ST.alarm&&!al)S('alarm');hudSig=''};
 F.segna=()=>{if(ST&&ST.pu!=null)for(const u of units)u.fgP=u.id===ST.pu?1:0};
 function win(){if(AM.on){AM.fine(1,'',0,presc(),Math.floor(now-(ST.t0||0)));return}award(ST.id,Math.floor(now-(ST.t0||0)),presc())}
 /* vittoria: registra lo sblocco, trasforma l'unità u nell'eroe, filmato e ritorno alla Forgia (usata anche da RZ) */
 F.award=award;function award(n,t,u){const P=fgP(),old=P[n],first=!(old&&old.done);over=true;running=false;hud(false);if(!AM.on)dropSave();STAT('fine','vittoria');
  P[n]={done:1,at:(old&&old.at)||Date.now(),best:Math.min(t,(old&&old.best)||1e9),runs:((old&&old.runs)||0)+1};
  let gave=false;if(!PROF.cards[n]){PROF.cards[n]=true;if(!PROF.active[n])PROF.active[n]='base';gave=true}saveProf();try{localStorage.removeItem(KP+'fg_ck')}catch(e){}ckMem=null;S('win');
  morph(n,u,()=>F.film(n,()=>{const h=HERO[n];ovl('<img class="fgs" src="'+A+'storie/'+MIS[n].st+'.webp" alt=""><img class="fgrit" src="assets/hr_'+MIS[n].st+'.webp" alt="'+h.n+'"><div class="fgx"><span class="fgk">Leggenda compiuta · '+fmtT(t)+'</span><h1>'+h.n+'</h1><p>'+(gave?(first?'La leggenda è forgiata: la carta di <b>'+h.n+'</b> è tua.':'Hai riconquistato la carta di <b>'+h.n+'</b>.'):'Hai rivissuto la leggenda. La carta è già tua: nessun nuovo premio.')+'</p>'+(gave&&!(PROF.wins>=10||PROF.adm)?'<p class="help">Potrai usarlo in partita dopo 10 vittorie (ora '+PROF.wins+').</p>':'')+'<div class="row"><button class="go" id="fgB">Torna alla Forgia</button></div></div>');
   $('#fgB').onclick=()=>{ovlX();AM.finito();F.stop();RZ.stop();$('#menu').hidden=false;renderProf();renderCards();for(const x of document.querySelectorAll('.tb'))if(x.dataset.t==='tabCards')x.click();F.open(n,gave)}}))}
 /* --- fumetti: storia illustrata prima della missione (tavole 1 e 2) e dopo la vittoria (dalla 3), con la musica della leggenda.
    Tavole e musica in assets/forgia/fumetti/. FUM[tavola]=[larghezza,altezza,riquadri delle vignette in pixel,parole di ogni vignetta]:
    lo scrive video/bettinzone/v4/riquadri.py. In verticale si vede la tavola intera e le vignette si scoprono una alla volta;
    in orizzontale si inquadra una vignetta alla volta, altrimenti il testo sarebbe illeggibile. Va avanti solo quando si tocca lo schermo, mai da solo (Carlo, 28/12/2026:
    «Volevo che facessi andare avanti i fumetti a pressione»); il tasto ‹ torna indietro. La scritta «Tocca per andare avanti» ricompare
    se per 6 secondi non si tocca. La musica ricomincia da capo se la lettura dura di più. --- */
 const FUM={"bettinzone-1":[887,1774,[[8,82,879,466],[8,473,438,1152],[446,473,879,1152],[8,1160,879,1764]],[14,10,6,4]],"bettinzone-2":[941,1672,[[7,82,470,602],[477,82,934,602],[7,609,934,1127],[7,1134,934,1664]],[8,13,7,10]],"bettinzone-3":[941,1672,[[7,80,934,488],[7,495,463,916],[469,495,934,916],[7,923,934,1664]],[4,3,6,15]],"bettinzone-4":[941,1672,[[7,80,934,843],[7,850,934,1158],[7,1165,934,1664]],[2,11,16]],"fabbro-1":[887,1774,[[8,82,879,476],[8,484,441,1112],[448,484,879,1112],[8,1121,879,1764]],[12,8,9,14]],"fabbro-2":[941,1672,[[7,80,464,642],[471,80,934,642],[7,649,934,1101],[7,1108,934,1664]],[5,3,7,17]],"fabbro-3":[940,1674,[[8,82,934,757],[8,764,466,1186],[472,764,934,1186],[8,1193,934,1664]],[4,5,7,11]]};
 const FUMA={bettinzone:[0,0],fabbro:[0,18.2]};/* secondo da cui parte la musica: introduzione, vittoria */
 const hasFum=m=>!!FUM[m.st+'-1'];
 function fumetto(m,fine,after,fail){const V=[];for(let i=fine?3:1;FUM[m.st+'-'+i]&&(fine||i<3);i++)FUM[m.st+'-'+i][2].forEach(q=>V.push({p:m.st+'-'+i,q}));
  document.body.insertAdjacentHTML('beforeend','<div id="fgFilm" class="fgfu"><div class="fgst"></div><p class="fghn">Tocca per andare avanti</p><i class="fgbar"></i><button class="sec fgind" aria-label="Vignetta precedente" hidden>‹</button><button class="sec fgskip">Salta ›</button>'+XCH+'</div>');
  const box=$('#fgFilm'),st=box.querySelector('.fgst'),sk=box.querySelector('.fgskip'),bar=box.querySelector('.fgbar'),hn=box.querySelector('.fghn'),ind=box.querySelector('.fgind'),PG={};let cur=-1,el=0,fin=false,iv=0,to=0,au=null,af=null;
  const music=()=>{if(au&&au.paused&&!au.ended&&!document.hidden)au.play().catch(()=>{})};
  const end=ok=>{if(fin)return;fin=true;clearInterval(iv);clearTimeout(to);removeEventListener('resize',lay);removeEventListener('keydown',key,true);box.remove();
   if(au){if(af)af.sfuma();else au.pause()}
   if(ok===false&&fail)fail();else if(after)after()};
  /* sistema la tavola: scala e spostamento per la vista corrente, vignette ancora da leggere coperte */
  function lay(){if(cur<0)return;const v=V[cur],f=FUM[v.p],W=innerWidth,H=innerHeight,ver=H>W,q=ver?[0,0,f[0],f[1]]:v.q,z=Math.min(W/(q[2]-q[0]),(H-(ver?0:8))/(q[3]-q[1]));
   for(const k in PG){const g=PG[k];g.classList.toggle('on',k===v.p);if(k!==v.p)continue;
    g.style.transform='translate('+(W/2-(q[0]+q[2])/2*z)+'px,'+(H/2-(q[1]+q[3])/2*z)+'px) scale('+z+')';g.style.clipPath='inset('+q[1]+'px '+(f[0]-q[2])+'px '+(f[1]-q[3])+'px '+q[0]+'px)';
    [...g.querySelectorAll('i')].forEach((c,i)=>c.classList.toggle('via',f[2].indexOf(v.q)>=i))}
   bar.style.width=(cur+1)/V.length*100+'%';sk.textContent=cur===V.length-1?'Continua ›':'Salta ›'}
  const go=k=>{if(k<0||fin)return;if(k>=V.length){end();return}hn.classList.toggle('via',cur>=0);ind.hidden=!k;cur=k;el=0;lay()};
  const key=e=>{const k=e.key;if(!['ArrowRight','ArrowLeft',' ','Enter','Escape'].includes(k))return;e.preventDefault();e.stopPropagation();if(k==='Escape')end();else go(cur+(k==='ArrowLeft'?-1:1))};
  sk.onclick=box.querySelector('.xch').onclick=e=>{e.stopPropagation();end()};
  ind.onclick=e=>{e.stopPropagation();go(cur-1)};
  box.onclick=()=>{if(cur<0)return;music();go(cur+1)};
  to=setTimeout(()=>end(false),12000);
  Promise.all([...new Set(V.map(v=>v.p))].map(k=>new Promise((y,n)=>{const f=FUM[k],g=document.createElement('div');g.className='fgpg';g.style.width=f[0]+'px';g.style.height=f[1]+'px';
   const im=new Image();im.alt='';im.onload=y;im.onerror=n;im.src=A+'fumetti/'+k+'.webp';g.append(im);for(const q of f[2]){const c=document.createElement('i');c.style.cssText='left:'+q[0]+'px;top:'+q[1]+'px;width:'+(q[2]-q[0])+'px;height:'+(q[3]-q[1])+'px';g.append(c)}st.append(g);PG[k]=g}))).then(()=>{if(fin)return;clearTimeout(to);
   if(!window.SND||SND.get('m')){au=new Audio(A+'fumetti/'+m.st+'.mp3');au.loop=true;if(window.SND)af=SND.media(au,'m',.8);const s=(FUMA[m.st]||[0,0])[fine?1:0];if(s)au.addEventListener('loadedmetadata',()=>{au.currentTime=s},{once:true});music()}
   addEventListener('resize',lay);addEventListener('keydown',key,true);go(0);
   iv=setInterval(()=>{if(document.hidden){if(au&&!au.paused)au.pause();return}music();if(cur<V.length-1&&(el+=.25)>=6)hn.classList.remove('via')},250)}).catch(()=>end(false))}
 F.fum={V:FUM};
 /* --- filmato d'introduzione (prima del pannello della missione): video locale se c'e', altrimenti si passa oltre --- */
 F.seen={};F.pre=(n,after)=>{const m=MIS[n];if(hasFum(m)){fumetto(m,false,after);return}let fin=false,url=null;
  const end=()=>{if(fin)return;fin=true;const b=document.getElementById('fgFilm');if(b)b.remove();if(url)URL.revokeObjectURL(url);if(after)after()};
  document.body.insertAdjacentHTML('beforeend','<div id="fgFilm"><div class="fgv"></div><button class="sec fgskip">Salta ›</button></div>');
  const box=$('#fgFilm'),v=box.querySelector('.fgv');box.querySelector('.fgskip').onclick=end;
  fetch(A+'video/'+m.st+'-intro.mp4').then(r=>{if(!r.ok||!/video|octet/.test(r.headers.get('content-type')||'video'))throw 0;return r.blob()}).then(x=>URL.createObjectURL(x)).catch(()=>A+'video/'+m.st+'-intro.mp4').then(bl=>{if(fin)return;url=bl;
   v.innerHTML='<video playsinline preload="auto"></video>';const vd=v.querySelector('video');vd.src=url;if(window.SND)SND.media(vd,'f');vd.onended=end;vd.onerror=end;
   vd.play().catch(()=>{vd.muted=true;vd.play().catch(()=>{});box.insertAdjacentHTML('beforeend','<button class="sec fgaud">Tocca per l\'audio</button>');box.querySelector('.fgaud').onclick=e=>{vd.muted=false;e.target.remove()}})
  }).catch(end)};
 /* --- filmato finale: video locale se esiste (anche offline dopo la prima volta), altrimenti finale animato --- */
 F.film=(n,after,noFum)=>{const m=MIS[n],h=HERO[n];if(!noFum&&hasFum(m)){fumetto(m,true,after,()=>F.film(n,after,true));return}let fin=false,url=null;
  document.body.insertAdjacentHTML('beforeend','<div id="fgFilm"><div class="fgv"></div><div class="fgn"><b>'+h.n+'</b><span>'+h.t+'</span></div><button class="sec fgskip">Salta ›</button></div>');
  const box=$('#fgFilm'),v=box.querySelector('.fgv'),nm=box.querySelector('.fgn');
  const end=()=>{if(fin)return;fin=true;box.remove();if(url)URL.revokeObjectURL(url);if(after)after()};box.querySelector('.fgskip').onclick=end;
  const anim=()=>{v.innerHTML='<img class="fgbg" src="'+A+'storie/'+m.st+'.webp" alt=""><img class="fgkb" src="'+A+'storie/'+m.st+'.webp" alt=""><img class="fgpr" src="assets/hr_'+m.st+'.webp" alt="">';box.classList.add('fga');S('clang');setTimeout(()=>{if(!fin){nm.classList.add('on');S('ageup')}},2600);setTimeout(end,7500)};
  fetch(A+'video/'+m.st+'.mp4').then(r=>{if(!r.ok||!/video|octet/.test(r.headers.get('content-type')||'video'))throw 0;return r.blob()}).then(x=>URL.createObjectURL(x)).catch(()=>A+'video/'+m.st+'.mp4').then(b=>{if(fin)return;url=b;
   v.innerHTML='<video playsinline preload="auto"></video>';const vd=v.querySelector('video');vd.src=url;if(window.SND)SND.media(vd,'f');vd.onended=end;vd.onerror=()=>{if(!fin){v.innerHTML='';anim()}};
   vd.ontimeupdate=()=>{if(vd.duration&&vd.currentTime>vd.duration-2)nm.classList.add('on')};
   vd.play().catch(()=>{vd.muted=true;vd.play().catch(()=>{});box.insertAdjacentHTML('beforeend','<button class="sec fgaud">Tocca per l\'audio</button>');box.querySelector('.fgaud').onclick=e=>{vd.muted=false;e.target.remove()}})
  }).catch(()=>{if(!fin)anim()})};
 /* --- menu: bacheca della Forgia e scheda della leggenda --- */
 F.row=()=>{const P=fgP();return MIS.map((m,n)=>{const d=P[n]&&P[n].done,ic=d?'forgiato':m.play?'forgiare':'sigillo';return '<button class="fgm'+(d?' ok':'')+(F.unl(n)?'':' lk')+(d&&PROF.cards[n]&&(PROF.wins>=10||PROF.adm)?' oro':'')+'" data-fg="'+n+'"><span class="fgp"><img src="'+(F.unl(n)?'assets/hr_'+m.st:A+'sagome/'+m.st)+'.webp" alt="" loading="lazy"><img class="fgi" src="'+A+'interfaccia/'+ic+'.png" alt=""></span><b>'+HERO[n].n+'</b><i>'+CIVS[n].name+'</i></button>'}).join('')+('<button class="fgm fgnew" data-mk="1" style="opacity:.7"><span class="fgp"><em>+</em></span><b>Il tuo eroe</b><i>In arrivo</i></button>')};
 let fgAn=0;
 function closeCard(){const b=document.getElementById('fgBox');if(b)b.hidden=true;cancelAnimationFrame(fgAn);fgAn=0}
 F.open=(n,reveal)=>{const m=MIS[n],h=HERO[n],P=fgP()[n],u=F.unl(n);let b=document.getElementById('fgBox');
  if(!b){document.body.insertAdjacentHTML('beforeend','<div id="fgBox" hidden><div class="fgo"></div></div>');b=$('#fgBox');b.onclick=e=>{if(e.target===b)closeCard()}}
  const DP=Math.min(3,Math.max(1,window.devicePixelRatio||1)),st=m.play?m.steps.map((q,i)=>'<li class="'+(P&&P.done?'ok':'')+'">'+(P&&P.done?'<img src="'+A+'interfaccia/completato.png" alt="">':'<em class="fgnu">'+(i+1)+'</em>')+q.t+'</li>').join(''):'';
  b.querySelector('.fgo').innerHTML='<button class="fgX" aria-label="Chiudi">✕</button><div class="fgc"><div class="fgcl"><img class="fgs" src="'+A+'storie/'+m.st+'.webp" alt=""><div class="fgtit"><span class="fgk">'+CIVS[n].name+'</span><h1>'+h.n+'</h1><span class="fgsot">'+h.t+'</span></div><div class="fgspr'+(reveal?' rv':'')+(u?'':' lk')+'">'+'<canvas width="'+Math.round(190*DP)+'" height="'+Math.round(230*DP)+'"></canvas>'+(u?'':'<img class="fgluc" src="'+A+'interfaccia/sigillo.png" alt="Eroe non ancora sbloccato">')+(reveal?'<img class="fgf1" src="'+A+'interfaccia/forgiare.png" alt=""><img class="fgf2" src="'+A+'interfaccia/forgiato.png" alt=""><i class="fgsp"></i>':'')+'</div></div>'
   +'<div class="fgx"><p class="lore">'+h.lore+'</p><p><b>La leggenda:</b> '+m.seq+'</p>'+(st?'<ol class="fgl">'+st+'</ol>':'')
   +(P&&P.done?'<p class="help">Leggenda compiuta'+(P.best<1e9?' · miglior tempo '+fmtT(P.best):'')+(P.runs>1?' · giocata '+P.runs+' volte':'')+'. Rigiocarla non dà altri premi'+(PROF.cards[n]?'':', ma ti ridà la carta persa')+'.</p>':m.play?'<p class="help">Vincendo la missione ottieni la carta dell\'eroe. Per usarlo in partita servono comunque 10 vittorie.</p>':'')
   +'<div class="fgact"></div><div class="row">'+(m.play&&hasFum(m)?'<button class="sec" data-fgiv="'+n+'"><img class="fgbi" src="'+A+'interfaccia/video.png" alt="">Rivedi l\'introduzione</button>':'')+(P&&P.done&&m.play?'<button class="sec" data-fgv="'+n+'"><img class="fgbi" src="'+A+'interfaccia/video.png" alt="">Rivedi il finale</button>':'')+'</div></div></div><div class="fgvai">'+(m.play?'<button class="go" data-fgp="'+n+'">'+(P&&P.done?'Rigioca la leggenda':'Vivi la leggenda')+'</button><button class="sec fgco" data-fgc="'+n+'">Con gli amici</button>':'<button class="sec" disabled>In preparazione</button>')+'</div>';/* il tasto principale resta sempre in vista in fondo alla scheda */
  b.hidden=false;b.querySelector('.fgo').scrollTop=0;
  {const cs=[...document.querySelectorAll('#cards>.hc:not(#mkCard)')],c=cs[n],a=b.querySelector('.fgact');if(c&&a)for(const x of c.querySelectorAll('.act>*:not([data-fg])')){if(x.tagName!=='BUTTON'&&!/^(In uso|Si usa)/.test(x.textContent))continue;const y=x.cloneNode(true);if(y.tagName==='BUTTON'){y.removeAttribute('data-f');y.removeAttribute('data-use');y.onclick=()=>{x.click();setTimeout(()=>F.open(n),60)}}a.append(y)}}
  b.querySelector('.fgX').onclick=closeCard;const pb=b.querySelector('[data-fgp]');if(pb)pb.onclick=()=>F.start(n);const cb=b.querySelector('[data-fgc]');if(cb)cb.onclick=()=>AM.apri(n);const vb=b.querySelector('[data-fgv]');if(vb)vb.onclick=()=>F.film(n,null);const ib=b.querySelector('[data-fgiv]');if(ib)ib.onclick=()=>F.pre(n,null);
  if(reveal)setTimeout(()=>S('clang'),500),setTimeout(()=>S('ageup'),1500);
  const cv2=b.querySelector('.fgspr canvas');cancelAnimationFrame(fgAn);if(cv2){const t0=performance.now(),sp=m.st;hzImg('h_'+sp+'_i');hzImg('h_'+sp);
   const fr=tm=>{if(b.hidden||!cv2.isConnected)return;fgAn=requestAnimationFrame(fr);const g=cv2.getContext('2d');g.setTransform(DP,0,0,DP,0,0);g.clearRect(0,0,190,230);const t=(tm-t0)/1000;if(reveal&&t<2.2)return;
    g.globalAlpha=reveal?Math.min(1,(t-2.2)/.6):1;g.save();g.translate(100,211);g.scale(1,.27);{const w=g.createRadialGradient(0,0,4,0,0,54);w.addColorStop(0,'#000c');w.addColorStop(1,'#0000');g.fillStyle=w}g.beginPath();g.arc(0,0,54,0,7);g.fill();g.restore();const ph=Math.floor(t/4)%2,im=hzImg(ph?'h_'+sp:'h_'+sp+'_i');if(!im)return;
    const f=ph?Math.floor(t*8)%4:Math.floor(t*4.5)%6;g.imageSmoothingQuality='high';g.drawImage(im,f*112,0,112,96,96-112*1.15,213-(ph?84:78.5)*2.3,112*2.3,96*2.3)/* piedi sull'ombra (Carlo): si abbassa l'eroe, non l'ombra */};fgAn=requestAnimationFrame(fr)}};
 /* nella scheda completa delle leggende: sigillo al posto dello sprite finché la leggenda non è vinta */
 F.seal=(c,n)=>{const box=document.createElement('div');box.className='hzs b fgseal';box.innerHTML='<img src="'+A+'interfaccia/sigillo.png" alt="Sigillo"><div><b>Eroe sigillato</b><span>Vivi la leggenda per vederlo e ottenerne la carta.</span></div>';c.append(box)};
 document.addEventListener('click',e=>{const mk=e.target.closest('[data-mk]');if(mk){e.stopPropagation();openMk();return}const b=e.target.closest('[data-fg]');if(!b)return;e.stopPropagation();const z=document.getElementById('hz');if(z&&!z.hidden&&b.closest('#hz')){z.hidden=true}F.open(+b.dataset.fg)},true);
 F.dbg={reach:()=>F.reach(),reachW:()=>F.reachW(),st:()=>ST,pr:()=>PR,win:()=>{ST.won=now},lose};
 return F})();
{const st=document.createElement('style');st.textContent=`
#info .fgok{color:#9be08a}#info .fgnow{color:#ffd76a}
#fgHud{position:fixed;left:8px;top:calc(92px + env(safe-area-inset-top));width:min(250px,42vw);z-index:6;border-style:solid;border-width:10px;border-image:url(assets/ui2_carta.webp) 26 fill/10px stretch;color:#f4e6c8;text-shadow:0 1px 2px #000;padding:0 2px;font-size:12px;cursor:pointer}
#fgHud .fgh{display:flex;gap:6px;align-items:center}#fgHud .fgh img{width:26px;height:26px;object-fit:contain;flex:none}#fgHud b{color:#ffd76a;font-size:14px;display:block;line-height:1.15}
#fgHud p{margin:3px 0}#fgHud .fgt{color:#ff9c8a;font-weight:700}#fgHud .fgw{color:#ffd76a;font-weight:600}
#fgHud .fgr{display:flex;gap:4px;flex-wrap:wrap;margin-top:4px}#fgHud .fgr button{min-height:34px;padding:2px 10px;font-size:13px}#fgHud .fgr button[disabled]{opacity:.5}
#fgHud .fgb{height:7px;background:#0008;border-radius:4px;overflow:hidden;margin-top:4px}#fgHud .fgb i{display:block;height:100%;background:linear-gradient(90deg,#c98a2e,#ffd76a)}
.fgrit{display:block;width:132px;aspect-ratio:4/5;object-fit:cover;margin:-96px auto 4px;position:relative;border:2px solid #a88645;border-radius:8px;box-shadow:0 6px 22px #000c}.fgl{list-style:none;padding:0;margin:6px 0}.fgl li{display:flex;align-items:center;gap:6px;margin:3px 0;opacity:.85}.fgl li img{width:22px;height:22px;object-fit:contain}.fgnu{flex:none;width:21px;height:21px;border-radius:50%;border:1px solid #8a7650;background:#2a2119;color:#ffe9b0;font:700 12px/19px Inter,sans-serif;text-align:center;box-sizing:border-box}.fgl li.on{opacity:1;color:#ffd76a;font-weight:700}.fgl li.ok{opacity:.7;text-decoration:line-through}
#fgOv,#fgBox{position:fixed;inset:0;z-index:40;background:#0b0705d9;display:grid;place-items:center;padding:10px}
#fgBox{z-index:35}
#fgOv .fgo,#fgBox .fgo{position:relative;width:min(720px,96vw);max-height:94%;overflow:auto;border-style:solid;border-width:24px;border-image:url(assets/ui2_bacheca.webp) 96 fill/28px stretch;padding:2px 6px 6px;color:#f4e6c8;text-shadow:0 1px 2px #000;display:flex;gap:12px;align-items:flex-start}
#fgBox .fgo{display:block}.fgc{display:flex;gap:12px;align-items:flex-start}.fgcl{flex:none;width:min(300px,40vw)}
#fgBox .fgcl{position:relative;padding-bottom:20px}#fgBox .fgcl::after{content:'';position:absolute;left:2px;right:2px;top:2px;bottom:22px;border-radius:5px;background:linear-gradient(90deg,#0e0a07d9,#0e0a0759 46%,#0e0a0700 70%),linear-gradient(0deg,#0e0a07b0,#0e0a0700 45%)}
.fgtit{position:absolute;left:12px;bottom:32px;width:52%;z-index:1}.fgtit h1{margin:2px 0;font-size:23px;line-height:1.08;color:#ffe9b0;overflow-wrap:break-word}.fgtit .fgsot{font-size:12.5px;line-height:1.2;display:block;color:#f4e6c8}
#fgBox .fgspr{position:absolute;right:-4px;bottom:0;width:190px;height:230px;z-index:2;pointer-events:none}#fgBox .fgspr canvas{width:190px;height:230px}
.fgluc{position:absolute;left:50%;top:52%;width:62px;height:62px;object-fit:contain;transform:translate(-50%,-50%);filter:drop-shadow(0 2px 5px #000)}
.fgvai{position:sticky;bottom:-7px;z-index:3;display:flex;justify-content:center;margin:0 -6px -6px;padding:16px 6px 8px;background:linear-gradient(#17110c00,#17110cf2 38%)}.fgvai .go,.fgvai .sec{font-size:17px;min-height:46px;padding:4px 30px;width:auto;flex:0 0 auto}
.fgs{width:min(300px,40vw);aspect-ratio:4/3;object-fit:cover;border-radius:6px;border:2px solid #0008;flex:none}
.fgx{flex:1;min-width:0}.fgx h1{margin:2px 0 4px;font-size:22px;color:#ffe9b0}.fgx p{margin:4px 0;font-size:14px}.fgk{font-size:12px;color:#d9b45a;letter-spacing:.03em}
.fgx .row{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}.fgx .lore{font-style:italic;opacity:.8;font-size:13px}
.fgX{position:sticky;top:0;float:right;z-index:2;width:38px;height:38px;border-radius:50%;border:2px solid #c9a24d;background:#1c130bee;color:#ffe7a6;font-weight:800;font-size:18px;margin:0 0 -38px}
.fgbi{width:22px;height:22px;vertical-align:middle;margin-right:4px}
.fgspr{position:relative;height:150px;display:grid;place-items:center}.fgspr canvas{width:200px;height:150px}.fgsig{width:110px;height:110px;object-fit:contain;filter:drop-shadow(0 4px 6px #000)}
.fgspr .fgf1,.fgspr .fgf2{position:absolute;width:120px;height:120px;object-fit:contain;left:50%;top:50%;transform:translate(-50%,-50%)}
.fgspr .fgf1{animation:fgOut 2.4s forwards}.fgspr .fgf2{opacity:0;animation:fgIn 2.4s forwards}
.fgspr .fgsp{position:absolute;left:50%;top:50%;width:6px;height:6px;border-radius:50%;background:#ffd76a;box-shadow:0 0 0 0 #ffd76a,20px -30px 0 -1px #ffe9a8,-26px -22px 0 -1px #ffb02e,34px 8px 0 -2px #ffe9a8,-32px 14px 0 -1px #ffd76a,8px -44px 0 -2px #fff3c0,-12px 38px 0 -2px #ffb02e,40px -16px 0 -2px #ffd76a;opacity:0;animation:fgSp 1.6s .8s 2}
@keyframes fgOut{0%,45%{opacity:1;transform:translate(-50%,-50%) scale(1)}55%{transform:translate(-50%,-50%) scale(1.12) rotate(-4deg)}75%,100%{opacity:0;transform:translate(-50%,-50%) scale(.9)}}
@keyframes fgIn{0%,50%{opacity:0;transform:translate(-50%,-50%) scale(1.25)}65%{opacity:1;transform:translate(-50%,-50%) scale(1)}85%{opacity:1}100%{opacity:0;transform:translate(-50%,-50%) scale(.8)}}
@keyframes fgSp{0%{opacity:0;transform:scale(.3)}25%{opacity:1}100%{opacity:0;transform:scale(2.2) translateY(-12px)}}
#tabCards .fgval{position:relative;height:86px;margin:10px 0 4px;border-style:solid;border-width:6px;border-image:url(assets/ui2_carta.webp) 26 fill/6px stretch;overflow:hidden}.fgval img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 40%}.fgval b{position:absolute;left:10px;bottom:6px;font-size:19px;color:#ffe9b0;text-shadow:0 2px 6px #000,0 0 2px #000;font-family:Georgia,serif}
#tabCards .fgrow{display:grid;grid-template-columns:repeat(auto-fill,minmax(92px,1fr));gap:6px;margin:6px 0 4px}
.fgm{border-style:solid;border-width:7px;border-image:url(assets/ui2_carta.webp) 26 fill/7px stretch;background:none;color:#f4e6c8;padding:2px;display:flex;flex-direction:column;align-items:center;gap:1px;text-shadow:0 1px 2px #000;cursor:pointer}
.fgm.ok{border-image-source:url(assets/ui2_carta-on.webp)}.fgm.oro{position:relative;isolation:isolate}.fgm.oro::before{content:'';position:absolute;inset:-6px;z-index:-1;border-radius:5px;pointer-events:none;opacity:.6;background:linear-gradient(160deg,#c9a24d,#9a7426 50%,#6f5016);box-shadow:inset 0 0 0 1.5px #e2c069}.fgm.oro i{color:#fff0c4}.fgm b{font-size:11px;line-height:1.1;color:#ffe9b0;text-align:center}.fgm i{font-size:10px;color:#d9b45a;font-style:normal}
.fgp{position:relative;width:62px;height:62px}.fgp img{width:62px;height:62px;border-radius:50%;object-fit:cover;object-position:50% 18%;border:2px solid #c9a24d}
.fgp .fgi{position:absolute;right:-8px;bottom:-6px;width:30px;height:30px;border:0;border-radius:0;object-fit:contain}
.fgm:not(.ok) .fgp img:first-child{filter:sepia(.5) brightness(.75)}
.fgseal{display:flex;gap:10px;align-items:center;padding:6px 0}.fgseal img{width:84px;height:84px;object-fit:contain;flex:none}.fgseal b{display:block;color:#ffd76a}.fgseal span{display:block;font-size:12px;margin-bottom:4px}
#tabCards #cards{display:none}
.fgnew .fgp img{filter:brightness(0) opacity(.55)!important}.fgm.lk .fgp img:first-child{filter:none;border-color:#6d5f47;object-position:50% 50%}.fgspr.lk canvas{filter:brightness(0) opacity(.9) drop-shadow(0 0 1.2px #d8c49a)} /* eroe non ancora sbloccato: solo la sagoma (Carlo) */.fgnew .fgp em{position:absolute;inset:0;display:grid;place-items:center;font:700 34px/1 Georgia,serif;color:#ffe9b0;text-shadow:0 2px 4px #3a2410;font-style:normal}
.fgx .row{justify-content:center}.fgx .row .go{font-size:15px;min-height:40px;padding:4px 22px;width:auto;flex:0 0 auto}
.fgact{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;align-items:center;margin-top:6px}.fgact .tag{font-size:12px}
#fgFilm{position:fixed;inset:0;z-index:60;background:#000;display:grid;place-items:center;overflow:hidden}
#fgFilm .fgv,#fgFilm video{width:100%;height:100%;object-fit:contain}#fgFilm .fgv{position:absolute;inset:0}
.fgfu{cursor:pointer;user-select:none;-webkit-user-select:none;touch-action:manipulation;background:#0b0704!important}.fgfu .fgst{position:absolute;inset:0;overflow:hidden}
.fgpg{position:absolute;left:0;top:0;transform-origin:0 0;opacity:0;transition:transform .55s ease,clip-path .55s ease,opacity .45s;will-change:transform}.fgpg.on{opacity:1}.fgpg:not(.on){transition:opacity .3s}
.fgpg img{display:block;width:100%;height:100%;pointer-events:none}.fgpg i{position:absolute;background:#0b0704;transition:opacity .6s}.fgpg i.via{opacity:0}
.fgbar{position:absolute;left:0;bottom:0;height:3px;background:#c9a24d;transition:width .4s;z-index:3}
.fghn{position:absolute;left:0;right:0;bottom:calc(62px + env(safe-area-inset-bottom));margin:0 auto;width:fit-content;padding:7px 14px;border-radius:16px;background:#0b0704c8;text-align:center;font:15px Georgia,serif;color:#f4e6c8;text-shadow:0 1px 3px #000,0 0 6px #000;z-index:3;pointer-events:none;animation:fgHn 1.1s ease-in-out infinite alternate}.fghn.via{display:none}@keyframes fgHn{from{opacity:.55}to{opacity:1}}
.fgfu .fgind{position:absolute;left:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:3;min-width:46px;min-height:40px;padding:4px 14px}.fgfu .fgind[hidden]{display:none}
#fgFilm .fgbg{position:absolute;inset:-40px;width:calc(100% + 80px);height:calc(100% + 80px);object-fit:cover;filter:blur(24px) brightness(.35)}
#fgFilm .fgkb{position:absolute;left:50%;top:50%;height:min(437px,100%);aspect-ratio:1;transform:translate(-50%,-50%);animation:fgKb 7.5s ease-out forwards;-webkit-mask:radial-gradient(closest-side,#000 75%,#0000);mask:radial-gradient(closest-side,#000 75%,#0000)}
#fgFilm .fgpr{position:absolute;left:50%;top:6%;height:min(320px,72%);aspect-ratio:4/5;transform:translateX(-50%);opacity:0;border-radius:8px;border:2px solid #c9a24d;box-shadow:0 0 40px #ffb02e66;animation:fgPr 7.5s forwards}
@keyframes fgKb{0%{transform:translate(-50%,-50%) scale(.92);opacity:0}10%{opacity:1}38%{opacity:1}55%,100%{opacity:.25;transform:translate(-50%,-50%) scale(1)}}
@keyframes fgPr{0%,38%{opacity:0;transform:translateX(-50%) scale(.94)}55%,100%{opacity:1;transform:translateX(-50%) scale(1)}}
#fgFilm .fgn{position:absolute;left:0;right:0;bottom:7%;text-align:center;opacity:0;transition:opacity 1s,transform 1s;transform:translateY(10px);text-shadow:0 2px 8px #000,0 0 2px #000;z-index:2}
#fgFilm .fgn.on{opacity:1;transform:none}#fgFilm .fgn b{display:block;font-size:clamp(24px,5vw,44px);color:#ffe9b0;font-family:Georgia,serif}#fgFilm .fgn span{color:#ffd76a;font-size:clamp(14px,2.4vw,20px)}
#fgFilm .fgskip{position:absolute;right:12px;top:calc(10px + env(safe-area-inset-top));z-index:3;min-height:40px;padding:4px 14px}
#fgFilm .fgaud{position:absolute;left:12px;top:calc(10px + env(safe-area-inset-top));z-index:3;min-height:40px;padding:4px 14px}
@media (max-height:500px){#fgOv .fgo,#fgBox .fgo{max-height:96%;border-width:18px;border-image-width:22px}.fgx h1{font-size:18px}.fgx p{font-size:13px}.fgs,.fgcl{width:min(280px,38vw)}#fgBox .fgspr{transform:scale(.86);transform-origin:100% 100%}.fgtit h1{font-size:19px}.fgvai{padding-top:10px}.fgvai .go{min-height:40px}}
@media (orientation:landscape){.fgtit h1{font-size:20px}.fgtit{width:56%}#fgBox .fgx>.lore{padding-right:42px}}
@media (orientation:portrait){#fgOv .fgo,.fgc{flex-direction:column;align-items:center}.fgcl,.fgs{width:min(340px,82vw)}.fgx{width:100%}#fgHud{width:min(230px,60vw)}}
`;document.head.append(st)}
$('#winsTxt').insertAdjacentHTML('afterend','<div class="fgval"><img src="'+'assets/forgia/storie/valle.webp" alt="" loading="lazy"><b>La Forgia delle Leggende</b></div><p class="help" style="margin:0">Vivi la leggenda di ogni paese con un tuo abitante: vincendo ottieni la carta dell\'eroe.</p><div class="fgrow" id="fgRow"></div>');{const h=$('#cards').previousElementSibling;if(h&&h.tagName==='H2')h.hidden=true}
/* FORGIA fine */
