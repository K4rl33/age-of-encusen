/* RESISTENZA inizio — modalità Resistenza (orde dall'Aprica e dal Tonale). Blocco gestito da tools/patch_resistenza.py: modifica tools/resistenza.js e rilancia lo script.
   Due usi: missione di Bettinzone nella Forgia (RZ.start(0,true): difendi la Rocca di Mu per 10 ondate, poi FG.award) e modalità libera (RZ.start(paese,false): ondate senza fine, record in PROF.rz).
   Il nemico è il giocatore 1, senza IA: lo muove RZ.tick. Agganci: setupMatch (stop), checkWin (check), loop e __dbg.step (tick), render (FG.over per la trasformazione), snapState/loadState (snap/resume), #bNew, drawB/kill (rocca). */
BT.rocca={name:'Rocca di Mu',size:3,hp:2600,cost:{},time:90,sight:8,shoot:{range:6,atk:6,cd:2},H:120};
const RZ=(()=>{
 const F={on:false},ORDA={name:"L'orda",tag:'',bonus:'',fx:{},cx:-50,cy:-50};
 /* valichi: punto della mappa da cui entrano le orde */
 const PASS={a:{n:"dall'Aprica",x:2,y:31,vg:[1,57]},t:{n:'dal Tonale',x:94,y:29,vg:[190,86]}};/* vg = dove le due strade escono dalla mappa grande: Val di Corteno e oltre Ponte di Legno */
 /* sulla mappa grande la valle è lunga il doppio: l'orda compare sulla sua strada a LONT passi dal paese, come dal bordo della mappa piccola, e mai dove chi gioca sta guardando */
 const LONT=110,posto=(k,fisso)=>{if(ST&&ST.pz&&ST.pz[k])return{x:ST.pz[k][0],y:ST.pz[k][1]};const p=PASS[k],V=ST&&ST.via&&ST.via[k];if(!V)return p;let i=Math.max(0,V.length-1-LONT);while(!fisso&&i>0&&vis[V[i]]===2)i--;return{x:V[i]%MW,y:(V[i]/MW)|0}};
 const WIN=10,GAP=80,MAXU=70;/* ondate della missione, secondi tra un'ondata e l'altra, nemici in campo al massimo */
 let ST=null,sig='',tS=0;
 /* prime due dall'Aprica, due dal Tonale, poi da entrambi */
 const from=w=>AM.on?w<2?['a']:['a','t']:w<3?['a']:w<5?['t']:['a','t'];
 const fromT=w=>from(w).map(k=>PASS[k].n).join(' e ');
 const count=w=>Math.min(40,Math.round(2+1.5*w)),bosses=w=>AM.on?AM.capi(w):w%5?0:Math.min(3,Math.ceil(w/10));
 const horde=()=>units.filter(u=>u.ow===1&&!u.dead),rocca=()=>blds.find(b=>b.type==='rocca'&&!b.dead);
 F.stop=()=>{F.on=false;ST=null;sig='';hud()};
 F.wave=()=>ST?ST.w:0;F.ORDA=ORDA;
 /* --- avvio --- */
 function base(c){addB('tc',0,c.cx-1,c.cy-1,true);
  const put=(t,n,dx)=>{for(let k=0;k<n;k++){const q=freeNear(c.cx+dx,c.cy+2+(k>>1));addU(t,0,q[0]+.5,q[1]+.5)}};
  put('villager',5,2);put('warrior',ST.m?4:2,-2);if(ST.m)put('archer',2,-3)}
 /* D = passi dal paese: l'edificio non finisce di là dal fiume */
 function putB(t,cx,cy,m=1,D=null){const s=BT[t].size;for(let r=0;r<12;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){if(Math.max(Math.abs(dx),Math.abs(dy))!==r)continue;const x=cx+dx,y=cy+dy;let ok=true;
   for(let j=y-m;j<y+s+m&&ok;j++)for(let i=x-m;i<x+s+m;i++)if(!inb(i,j)||bAt[j*MW+i]||(T[j*MW+i]!==GR&&T[j*MW+i]!==FO)){ok=false;break}
   if(!ok||!FG.piano(x,y,s)||(D&&!(D[y*MW+x]>=0&&D[y*MW+x]<=30)))continue;for(let j=y-m;j<y+s+m;j++)for(let i=x-m;i<x+s+m;i++){FG.unres(i,j)}return addB(t,0,x,y,true)}return null}
 F.start=(ci,mission,co)=>{if(loaded<LIST.length){toast('Sto caricando la grafica…');return}if(!co){if(!FG.mappa(()=>F.start(ci,mission)))return;netLeave()}FG.panel(null);$('#menu').hidden=true;$('#end').hidden=true;STAT('inizio',mission?'forgia':'resistenza');
  if(mission)FG.img('luoghi/rocca');
  setupMatch(co||{seed:(Math.random()*9999)|0,gv:1,mapk:FG.mapk(),dk:'normale',ag:'equilibrata',civs:[ci,ci?0:1],ai:[false,false],teams:[0,1],me:0});
  ST={m:mission?1:0,ci,w:0,next:mission?150:180,won:0};F.on=true;
  const e=players[1],p=players[0],c=p.civ;e.civ=ORDA;e.ci=-1;e.fx={};
  base(c);
  if(mission){p.hdef=null;Object.assign(p.res,{food:500,wood:400,gold:300,stone:250});
   if(MAPK==='vg'){/* la rocca sta dov'era davvero: sopra Mu, di là dall'Oglio. Un ponte la unisce a Edolo */
    const D=new Int32Array(N).fill(-1),t=freeNear(c.cx,c.cy+2);gFill(t[1]*MW+t[0],k=>pas(k%MW,(k/MW)|0),D);const r=putB('rocca',25,65);if(r){for(let j=-2;j<5;j++)for(let i=-2;i<5;i++)FG.unres(r.x+i,r.y+j);FG.ponte(c.cx,c.cy+2,r.x-1,r.y+1,20)}putB('barracks',c.cx-3,c.cy-6,1,D);putB('house',c.cx+2,c.cy-5,1,D);putB('house',c.cx+2,c.cy-8,1,D)}
   else{putB('rocca',c.cx+7,c.cy-3);putB('barracks',c.cx-1,c.cy+6);putB('house',c.cx+4,c.cy+4);putB('house',c.cx+7,c.cy+4)}}
  /* modalità libera: partenza uguale per tutti (niente premi di livello), così i record si confrontano */
  else Object.assign(p.res,{food:400,wood:350,gold:200,stone:200});
  if(co)AM.campi(c);if(MAPK==='vg'){ST.via={};for(const k in PASS)ST.via[k]=valle(PASS[k].vg,c)}else for(const k in PASS)road(PASS[k],c);
  finishStart();$('#tip').hidden=true;hud();if(co)AM.parti();else if(mission)toast('Preparati: difendi la Rocca di Mu')};
 /* strada sempre aperta: dal valico al centro del paese si tolgono alberi e rocce sul percorso più breve (corridoio largo 2) */
 const unres=(i,j)=>{if(!inb(i,j))return;const g=resAt[j*MW+i];if(g&&!g.vg){/* tra gli alberi della mappa grande si passa già */resAt[j*MW+i]=null;g.dead=true;if(AM.on)resGone.push(j*MW+i);const n=res.indexOf(g);if(n>=0)res.splice(n,1)}};
 function road(p,c){const D=new Int32Array(N).fill(1e9),V=new Int32Array(N).fill(-1),Q=[[],[]],s=p.y*MW+p.x,e=(c.cy+3)*MW+c.cx;D[s]=0;Q[0].push(s);
  while(Q[0].length||Q[1].length){if(!Q[0].length){Q[0]=Q[1];Q[1]=[]}const k=Q[0].shift(),i=k%MW,j=(k/MW)|0;if(k===e)break;
   for(const[a,b]of[[i+1,j],[i-1,j],[i,j+1],[i,j-1]]){if(!inb(a,b))continue;const m=b*MW+a,t=T[m];if((t===WA&&!brOn(m))||t===RO||t===SN||(bAt[m]&&!BT[bAt[m].type].walk))continue;const d=D[k]+(resAt[m]?4:1);if(d<D[m]){D[m]=d;V[m]=k;Q[resAt[m]?1:0].push(m)}}}
  for(let m=e;m>=0;m=V[m]){const i=m%MW,j=(m/MW)|0;unres(i,j);unres(i+1,j);unres(i,j+1)}}
 /* mappa grande: la strada dal valico al paese segue il fondovalle (salite e boschi costano, se no la più corta passa sulle cime); torna le caselle in ordine. Sul percorso si tolgono solo le risorse che bloccano, i boschi restano */
 function valle(p,c){const at=(x,y)=>{const t=freeNear(x,y);return t[1]*MW+t[0]},e=at(c.cx,c.cy+2),[,V]=FG.valle(at(...p),e),L=[];for(let m=e;m>=0;m=V[m]){const i=m%MW,j=(m/MW)|0;unres(i,j);unres(i+1,j);unres(i,j+1);L.push(m)}return L.reverse()}
 /* n caselle libere collegate al valico: nessuno nasce in una sacca chiusa */
 function gate(p,n){const Q=[freeNear(p.x,p.y)],S=new Set([Q[0]+'']),o=[];while(Q.length&&o.length<n){const q=Q.shift();o.push(q);for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const t=[q[0]+a,q[1]+b];if(!S.has(t+'')&&pas(t[0],t[1])){S.add(t+'');Q.push(t)}}}return o}
 /* --- ondate --- */
 function launch(){const w=++ST.w,e=players[1],age=Math.min(NAGE,1+Math.floor((w-1)/3)),D=from(w);if(age>e.age){e.age=age;loadEp(age)}
  if(AM.on)e.fx=AM.fx(w);else if(w>10)e.fx={hp:1+.07*(w-10),atk:Math.floor((w-10)/3)};
  const n=Math.max(0,AM.on?Math.min(AM.quanti(w,count(w)),AM.tetto()-horde().length):Math.min(count(w),MAXU-horde().length));
  const G=D.map(k=>gate(posto(k),AM.on?40:14));
  for(let k=0;k<n;k++){const L=G[k%G.length],q=L[(k/G.length|0)%L.length],u=addU(w>1&&k%3===2?'archer':'warrior',1,q[0]+.5,q[1]+.5);u.rz=1}
  for(let k=0;k<bosses(w);k++){const q=G[k%G.length][0],u=addU('hero',1,q[0]+.5,q[1]+.5),h=350+60*w;
   u.hd={spr:'ascia',n:"Capo dell'orda",base:'guerriero',rng:.9,hp:h,atk:12+w,spd:1.35,pw:1,pm:1,pwn:'',tr:[],col:'#e5533d'};u.hi=0;u.rng=.9;u.hp=u.maxhp=h;u.acd=1e9;u.rz=1}
  /* aiuto della valle: ogni ondata respinta (tranne la prima) porta viveri, così si può ricostruire */
  if(w>1)for(const p of players){if(p.id===1)continue;const R=p.res,b=20+10*w;R.food+=b*2;R.wood+=b;R.gold+=b;R.stone+=b>>1}
  ST.next=now+GAP;S('alarm');AM.dico('Ondata '+w+' '+fromT(w)+'!'+(bosses(w)>1?' Ci sono '+bosses(w)+' capi.':bosses(w)?" C'è un capo.":w>1?' La valle ti manda viveri.':''))}
 /* bersaglio: due su tre vanno alla rocca (missione) o al centro, uno su tre saccheggia l'edificio più vicino */
 function goal(u){if(AM.on)return AM.meta(u);const B=blds.filter(b=>b.ow===0&&!b.dead&&b.type!=='wall');if(!B.length)return units.find(q=>q.ow===0&&!q.dead);
  const near=L=>L.reduce((a,b)=>!a||dEnt(u,b)<dEnt(u,a)?b:a,null);
  if(u.id%3)return(ST.m&&rocca())||near(B.filter(b=>b.type==='tc'))||near(B);return near(B)}
 F.tick=dt=>{if(!F.on||!ST||over)return;if(NET.role==='guest'){hud();return}
  if(ST.won){if(now>=ST.won)win();return}
  if(now>=ST.next&&!(ST.m&&ST.w>=WIN))launch();
  tS+=dt;if(tS<1)return;tS=0;
  const H=horde();for(const u of H){if(u.hid)u.hid=0;const t=u.tgt;
   /* bloccato lontano dal bersaglio: dopo 4 s se la prende con la costruzione più vicina, dopo 10 s si apre la strada tra gli alberi */
   if(!t||dEnt(u,t)<(u.rng||UT[u.type].range)+1||Math.hypot(u.x-(u.qx||0),u.y-(u.qy||0))>(MAPK==='vg'?.1:.3))u.qn=0;else u.qn=(u.qn||0)+1;u.qx=u.x;u.qy=u.y;
   if(u.qn>=10){u.qn=0;for(let j=-1;j<2;j++)for(let i=-1;i<2;i++)unres((u.x|0)+i,(u.y|0)+j)}
   else if(u.qn===4){let g=null,d=1e9;for(const b of blds)if((AM.on?b.ow!==1:b.ow===0)&&!b.dead){const q=dEnt(u,b);if(q<d){d=q;g=b}}if(g&&g!==t){setAttack(u,g);continue}}
   if(u.st==='attack'&&t&&!t.dead&&(t.kind==='u'||t.type==='wall'))continue;
   const e=findEnemy(u.x,u.y,1,Math.max(3.5,(u.rng||UT[u.type].range)+.5),false);if(e){setAttack(u,e);continue}
   if(u.st!=='attack'||!t||t.dead){const g=goal(u);if(g)setAttack(u,g)}}
  if(ST.m&&ST.w>=WIN&&!H.length&&!ST.won){ST.won=now+2;AM.dico('La Rocca di Mu ha resistito!');S('ageup')}
  if(AM.on)AM.cadute();hud()};
 F.check=()=>{if(!F.on||!ST||over||ST.won||NET.role==='guest')return;if(!blds.some(b=>b.ow===0&&b.type==='tc')||(ST.m&&!rocca()))lose()};
 /* --- fine --- */
 const leave=()=>{FG.panel(null);F.stop();FG.stop();running=false;$('#menu').hidden=false;renderProf();renderCards();F.menu()};
 function win(){over=true;running=false;hud();if(!AM.on)dropSave();const r=rocca(),d=q=>Math.hypot(q.x-r.x-1.5,q.y-r.y-1.5),L=units.filter(u=>u.ow===0&&!u.dead&&u.type!=='hero'&&u.type!=='priest'&&u.type!=='cart').sort((a,b)=>(a.type==='villager'?0:99)+d(a)-(b.type==='villager'?0:99)-d(b));
  if(AM.on)AM.fine(1,'',0,L[0],Math.floor(now));else FG.award(0,Math.floor(now),L[0])}
 /* con gli amici: lo stato che va agli ospiti, e come lo leggono. pz = da dove arrivano le orde (la strada la conosce solo chi ospita) */
 F.osp=ci=>{ST={m:1,ci,w:0,next:150,won:0};F.on=true;sig='';FG.img('luoghi/rocca')};
 F.rete=()=>{if(!ST.p0&&ST.via){ST.p0={};for(const k in PASS){const q=posto(k,1);ST.p0[k]=[q.x,q.y]}}return{s:[ST.w,ST.next,ST.won],pz:ST.p0||0}};
 F.leggi=o=>{if(!ST||!Array.isArray(o.s))return;const w=ST.w;Object.assign(ST,{w:o.s[0]|0,next:+o.s[1]||0,won:+o.s[2]||0});if(o.pz)ST.pz=o.pz;if(ST.w>w)S('alarm');sig=''};
 function lose(){if(AM.on){AM.fine(0,rocca()?'edolo':'rocca');return}const w=ST.w,k=M.kills||0,t=Math.floor(now),ci=ST.ci,m=ST.m;over=true;running=false;S('lose');hud();dropSave();STAT('fine','sconfitta');
  if(m){FG.panel('<img class="fgs" src="assets/forgia/storie/bettinzone.webp" alt="" style="filter:grayscale(.7) brightness(.6)"><div class="fgx"><span class="fgk">Bettinzone · ondata '+w+' di '+WIN+'</span><h1>'+(blds.some(b=>b.type==='rocca')?'Edolo è caduta':'La rocca è caduta')+'</h1><p>Le orde hanno sfondato. Prova con torri e mura sulle strade dei due valichi, e fai riparare la rocca ai villici.</p><div class="row"><button class="go" id="rzR">Riprova</button><button class="sec" id="rzQ">Torna al menu</button></div></div>')}
  else{const o=PROF.rz,rec=!o||w>o.w||(w===o.w&&k>o.k);if(rec){PROF.rz={w,k,t,c:ci,at:Date.now()};saveProf()}
   FG.panel('<div class="fgx"><span class="fgk">Resistenza · '+CIVS[ci].name+'</span><h1>'+(rec?'Nuovo record: ondata '+w:'Sei arrivato all\'ondata '+w)+'</h1><p>Nemici sconfitti: <b>'+k+'</b> · tempo <b>'+fmtT(t)+'</b></p>'+(rec?'':'<p>Il tuo record: ondata <b>'+o.w+'</b>, '+o.k+' nemici sconfitti.</p>')+'<div class="row"><button class="go" id="rzR">Riprova</button><button class="sec" id="rzQ">Torna al menu</button></div></div>')}
  $('#rzR').onclick=()=>{FG.panel(null);F.start(ci,!!m)};$('#rzQ').onclick=leave}
 /* --- salvataggio --- */
 F.snap=()=>F.on&&ST?{...ST}:undefined;
 F.resume=o=>{F.stop();if(!o)return;ST=o;F.on=true;if(o.m){FG.img('luoghi/rocca');players[0].hdef=null}hud()};
 F.saveName=()=>ST.m?'Leggenda: '+HERO[0].n:'Resistenza: '+players[0].civ.name+', ondata '+ST.w;
 /* --- rocca: edificio vero (si seleziona, si ripara, tira frecce) con il disegno della Forgia --- */
 F.drawRocca=(b,x,y)=>{const im=FG.img('luoghi/rocca');const z=mkZ();if(im)ctx.drawImage(im,x-140*z,y-220*z,im.width*z,im.height*z);const s=sel.includes(b);
  if(s){ctx.lineWidth=2;poly([P(b.x,b.y),P(b.x+3,b.y),P(b.x+3,b.y+3),P(b.x,b.y+3)],null,'#a6ff8f')}if(s||b.hp<b.maxhp)bar(x,y-150*z,b.hp/b.maxhp)};
 /* --- riquadro in partita: ondata, prossimo arrivo e direzione. Un tocco porta la visuale sul valico --- */
 function hud(){let h=document.getElementById('rzHud');const v=F.on&&ST&&running&&!over;if(!v){if(h)h.hidden=true;return}
  if(!h)h=riq('rzHud',()=>{sig='';hud()},()=>{if(!ST)return;const L=from(ST.w&&horde().length?ST.w:ST.w+1),p=posto(L[(ST.v=(ST.v|0)+1)%L.length]);centerOn(p.x,p.y)});
  h.hidden=false;const n=horde().length,last=ST.m&&ST.w>=WIN,tl=Math.max(0,Math.ceil(ST.next-now)),r=ST.m&&rocca(),rp=r?Math.ceil(r.hp/r.maxhp*100):0,s=[ST.w,n,last,tl,rp,ST.won].join('|');if(s===sig)return;sig=s;
  if(chiuso.rzHud){h.lastChild.innerHTML='<b>'+(ST.won?'Hai resistito!':last?'Ultima ondata':'Ondata '+(ST.w+1)+' tra <span class="rzt'+(tl<=15?' on':'')+'">'+fmtT(tl)+'</span>')+'</b>';return}
  h.lastChild.innerHTML='<b>'+(ST.won?'Hai resistito!':ST.w?'Ondata '+ST.w+(ST.m?' di '+WIN:''):'Preparati')+'</b>'+(last?'<p>Ultima ondata: sconfiggi tutti.</p>':'<p>Prossima <em>'+fromT(ST.w+1)+'</em> tra <span class="rzt'+(tl<=15?' on':'')+'">'+fmtT(tl)+'</span></p>')+(n?'<p>Nemici in campo: '+n+'</p>':'')+(r?'<p>Rocca di Mu: '+rp+'%</p>':'')}
 F.hud=()=>{const h=document.getElementById('rzHud');if(h){const v=F.on&&running&&!over;if(h.hidden===v)hud()}};
 /* --- menu: scelta Classica / Resistenza nella scheda Gioca --- */
 let mode='c';
 F.menu=()=>{for(const b of document.querySelectorAll('#rzSel button'))b.classList.toggle('on',b.dataset.k===mode);$('#clOpt').hidden=mode==='r';$('#rzOpt').hidden=mode!=='r';
  const o=PROF.rz;$('#rzRec').innerHTML=o?'Il tuo record: <b>ondata '+o.w+'</b>, '+o.k+' nemici sconfitti ('+CIVS[o.c].name+', '+fmtT(o.t)+')':'Nessun record: gioca la prima partita.'};
 /* --- trailer (assets/promo/resistenza.mp4, verticale, fatto da Astra): si apre solo col pulsante «Guarda il trailer» in Gioca > Resistenza.
    All'avvio non parte più (Carlo, 26/12/2026). --- */
 F.trailer=()=>{if(document.getElementById('fgFilm'))return;let fin=false;
  document.body.insertAdjacentHTML('beforeend','<div id="fgFilm"><div class="fgv"><video playsinline preload="auto" src="assets/promo/resistenza.mp4"></video></div><button class="sec fgskip">Salta ›</button></div>');
  const box=$('#fgFilm'),vd=box.querySelector('video');
  const end=()=>{if(fin)return;fin=true;vd.pause();vd.removeAttribute('src');vd.load();box.remove()};
  box.querySelector('.fgskip').onclick=end;vd.onended=end;vd.onerror=end;if(window.SND)SND.media(vd,'f');
  vd.play().catch(()=>{if(fin)return;vd.muted=true;vd.play().catch(()=>{});box.insertAdjacentHTML('beforeend','<button class="sec fgaud">Tocca per l\'audio</button>');box.querySelector('.fgaud').onclick=e=>{vd.muted=false;e.target.remove()}})};
 F.go=()=>{if(mode!=='r')return false;F.start(pick,false);return true};
 F.init=()=>{if(!$('#rzTr'))$('#rzRec').insertAdjacentHTML('afterend','<button class="sec" id="rzTr">Guarda il trailer</button>');$('#rzTr').onclick=()=>F.trailer();$('#rzSel').onclick=e=>{const b=e.target.closest('button');if(b){mode=b.dataset.k;S('click');F.menu()}};F.menu()};
 F.dbg={st:()=>ST,launch,pass:PASS,horde,rocca,posto};
 return F})();
{const st=document.createElement('style');st.textContent=`
#rzHud{position:fixed;left:8px;top:calc(92px + env(safe-area-inset-top));width:min(210px,42vw);z-index:6;border-style:solid;border-width:10px;border-image:url(assets/ui2_carta.webp) 26 fill/10px stretch;color:#f4e6c8;text-shadow:0 1px 2px #000;padding:0 2px;font-size:12px;cursor:pointer}
#rzHud[hidden]{display:none}#rzHud b{color:#ffe9b0;font-size:15px;display:block;font-family:Georgia,serif}#rzHud p{margin:2px 0}#rzHud em{font-style:normal;color:#ffd76a}#rzHud .rzt{font-weight:700}#rzHud .rzt.on{color:#ff9c8a}
#rzSel{display:flex;gap:8px;margin:4px 0 6px}#rzSel button{flex:1;min-height:42px;font:700 15px Georgia,serif;color:#f4e6c8;text-shadow:0 1px 2px #3a2410;background:none;border-style:solid;border-width:9px;border-image:url(assets/ui2_carta.webp) 26 fill/9px stretch;cursor:pointer}
#rzSel button.on{border-image-source:url(assets/ui2_carta-on.webp);color:#ffe9b0}#rzOpt p{margin:4px 0}
`;document.head.append(st)}
RZ.init();
/* RESISTENZA fine */
