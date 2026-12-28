/* AMICI inizio — le leggende della Forgia con gli amici (Carlo, 28/12/2026: «fattibili con un amico alleato, solo se è un amico, se esce si perde la sfida, difficoltà a salire», «non solo in due anche più di due», «da solo non più difficile di oggi»).
   Blocco gestito da tools/patch_amici.py: modifica tools/amici.js e rilancia lo script.
   Da soli non cambia niente: tutto quello che sta qui vale solo con AM.on, cioè quando cfg.mis (numero della leggenda) è nella partita.
   Giocatori: 0 = chi ospita, con il paese della leggenda; 1 = il nemico, come da soli; da 2 in su gli amici, ognuno con il suo campo vicino a quel paese. Mai il computer.
   Chi ospita simula tutto; lo stato della missione va agli ospiti dentro l'istantanea (campo F: FG.rete/RZ.rete → FG.leggi/RZ.leggi).
   Se un amico esce la sfida è persa per tutti, subito ('bye' con v:1). Se gli cade la rete o si chiude il gioco si aspetta ATT secondi, poi è persa. Lo stesso se cade chi ospita: qui nessuno prende il suo posto.
   Messaggi in più: 'mf' (fine: w vinta, r motivo, o chi, tm secondi, u unità che diventa l'eroe). In 'room' e in cfg c'è mis. */
const AM=(()=>{
 const F={on:false,n:1,m:0,MAX:6},ATT=60,ATTO=75;/* chi è ospite aspetta un po' di più: decide chi ospita */
 let C=null,fin=false,wt={},sW=-1,dl=0,tS=0,G=null;
 const CON=()=>Object.values(NET.conns||{}).filter(c=>c&&c.open&&!c.gone),nome=o=>players[o]?players[o].civ.name:'Un amico';
 F.stop=()=>{F.on=false;F.n=1;C=null;fin=false;wt={};sW=-1;dl=0;tS=0;G=null};
 /* ---- la stanza ---- */
 /* dalla scheda della leggenda: prima la mappa grande, poi la stanza nella scheda Multiplayer */
 F.apri=n=>{if(!pronti()){attendi(()=>F.apri(n));return}if(!FG.mappa(()=>F.apri(n)))return;FG.chiudi();scheda();mpHost(n);$('#mpGo').textContent='Inizia'};
 const scheda=()=>{const b=document.querySelector('.tb[data-t="tabMp"]');if(b)b.click()};
 F.civ=()=>NET.mis!=null?NET.mis:pick;
 F.pieno=()=>NET.mis!=null&&(NET.lob||[]).length>=F.MAX-1;
 /* nella leggenda il paese di chi ospita è fissato: chi ne porta uno già preso ne riceve uno libero */
 F.paese=m=>{if(NET.mis==null||!isI(m.civ,0,CIVS.length-1))return;const u=new Set([NET.mis,...NET.lob.map(x=>x.info.civ)]);if(u.has(m.civ))m.civ=CIVS.findIndex((c,n)=>!u.has(n))};
 const HN=n=>HERO[n]?HERO[n].n:'';
 F.stanza=(L,me,mis)=>{const li=Math.max(0,Math.min(1,F.MAX-L.length));
  $('#mpRoom').innerHTML='<div class="amt"><b>Leggenda: '+HN(mis)+'</b><span>Tutti alleati, da 2 a '+F.MAX+' giocatori. Più siete, più nemici arrivano, e a ogni ondata sono più forti. Se uno esce, la sfida è persa per tutti. Se vincete, l\'eroe è di tutti.</span></div>'
   +L.map((r,k)=>`<div class="pr${k===me?' me':''}"><i class="em" style="${emSt(r.civ,34)}"></i><div><b>${esc(r.n)}</b><span>${CIVS[r.civ].name}${k===me?' · tu':k===0?' · ospita':''}</span></div></div>`).join('')+(li?'<div class="pr free"><i class="dot"></i>Posto libero: aspetto un amico…</div>':'')};
 F.stato=k=>k?'Nella stanza siete in '+(k+1)+'. Quando ci sono tutti, tocca Inizia.'+(k+1<F.MAX?' Altri amici possono entrare con il codice '+NET.code+'.':''):'Stanza aperta. Manda il codice '+NET.code+' agli amici: devono toccare «Entra con un codice».';
 /* ---- avvio ---- */
 F.avvia=()=>{const L=NET.lob=(NET.lob||[]).filter(x=>!x.gone&&x.open&&x.info).slice(0,F.MAX-1);if(!L.length){roomUpd();mpStatus('Nessun amico collegato.');return}
  const n=NET.mis,cv=[n,...L.map(c=>c.info.civ)],nem=CIVS.findIndex((c,k)=>!cv.includes(k)),H=L.map(()=>0);
  NET.cfg={seed:(Math.random()*9999)|0,gv:1,mapk:VG.ok&&FG.mapk()==='vg'&&L.every(c=>c.info.vg)?'vg':'vc',dk:'normale',ag:'equilibrata',civs:[n,nem,...cv.slice(1)],ai:[false,false,...H.map(()=>false)],teams:[0,1,...H],me:0,mis:n};
  NET.started=true;NET.conns={};NET.wl=[];FG.start(n,NET.cfg)};
 /* in coda a setupMatch, da chi ospita e dagli ospiti */
 F.prep=cfg=>{if(cfg.mis!==0&&cfg.mis!==1)return;C=cfg;F.on=true;F.m=cfg.mis;F.n=cfg.civs.length-1;const e=players[1];e.civ=F.m?FG.FOE:RZ.ORDA;e.ci=-1;e.fx={};
  for(const p of players)p.hdef=null;
  if(NET.role==='host')(NET.lob||[]).forEach((c,k)=>{const p=players[k+2];if(p){p.remote=true;p.tok=String(c.info.tok||'').slice(0,40)}});
  else{for(const[o,x,y]of cfg.cp||[])if(players[o])players[o].civ={...players[o].civ,cx:x|0,cy:y|0};for(const r of cfg.rs||[])addRes(...r);FG.panel(null);FG.chiudi();(F.m?FG:RZ).osp(F.m)}};
 /* ---- campi degli amici: chi ospita li sceglie, gli altri li ricevono in cfg (cp = posti, rs = risorse aggiunte) ---- */
 const buono=(i,j)=>{if(!inb(i,j))return false;const k=j*MW+i;return!bAt[k]&&(T[k]===GR||T[k]===FO)};
 const libero=(x,y,s,m,D)=>{for(let j=y-m;j<y+s+m;j++)for(let i=x-m;i<x+s+m;i++)if(!buono(i,j))return false;return FG.piano(x,y,s)&&D[y*MW+x]>=0};
 const passi=(x,y)=>{const D=new Int32Array(N).fill(-1),t=freeNear(x,y);gFill(t[1]*MW+t[0],k=>pas(k%MW,(k/MW)|0),D);return D};
 /* n posti attorno al paese: in piano, con spazio per costruire, raggiungibili a piedi, lontani tra loro e dai luoghi dei nemici */
 function posti(n,c,D){const pi=new Uint8Array(N);for(let k=0;k<N;k++){const i=k%MW,j=(k/MW)|0;if(D[k]>=0&&buono(i,j)&&FG.piano(i,j,1))pi[k]=1}
  const E=FG.on?FG.dbg.pr().map(p=>[p.x,p.y,p.k==='forgia'?6:15]):[...blds.filter(b=>b.type==='rocca').map(b=>[b.x+1.5,b.y+1.5,7]),...Object.values(RZ.dbg.pass).map(p=>[...(MAPK==='vg'?p.vg:[p.x,p.y]),18])],V=[];
  for(let y=c.cy-28;y<=c.cy+28;y++)for(let x=c.cx-28;x<=c.cx+28;x++){const d=Math.hypot(x-c.cx,y-c.cy);if(d<9.5||d>28||!inb(x-3,y-3)||!inb(x+3,y+3)||!libero(x-1,y-1,3,1,D))continue;
   if(E.some(e=>Math.hypot(x-e[0],y-e[1])<e[2]))continue;let a=0;for(let j=-7;j<=7;j++)for(let i=-7;i<=7;i++)if(inb(x+i,y+j))a+=pi[(y+j)*MW+x+i];
   if(a>=45)V.push([d+Math.max(0,D[y*MW+x]-d*1.6)+Math.max(0,95-a)*.35,x,y])}
  V.sort((a,b)=>a[0]-b[0]);const P=[];for(const dm of[11,9,7])for(const[,x,y]of V){if(P.length>=n)break;if(P.every(p=>Math.hypot(p[0]-x,p[1]-y)>=dm))P.push([x,y])}return P}
 const posa=(t,o,cx,cy,m,D)=>{const s=BT[t].size;for(let r=0;r<13;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx++){if(Math.max(Math.abs(dx),Math.abs(dy))!==r)continue;const x=cx+dx,y=cy+dy;if(!libero(x,y,s,m,D)||FG.via(x,y,s))continue;
   for(let j=y-m;j<y+s+m;j++)for(let i=x-m;i<x+s+m;i++)FG.unres(i,j);return addB(t,o,x,y,true)}return null};
 /* gruppo di risorse vicino al campo, nella direzione a */
 function gruppo(rt,x,y,a,n,amt,D){for(let r=6;r<13;r++)for(let z=0;z<8;z++){const b=a+(z%2?-1:1)*Math.ceil(z/2)*.7,i=Math.round(x+Math.cos(b)*r),j=Math.round(y+Math.sin(b)*r),L=[];
   for(const[p,q]of[[0,0],[1,0],[0,1],[1,1],[2,0],[2,1]])if(L.length<n&&buono(i+p,j+q)&&!resAt[(j+q)*MW+i+p]&&D[(j+q)*MW+i+p]>=0&&!FG.via(i+p,j+q,1)&&!blds.some(b=>i+p>=b.x-2&&i+p<=b.x+b.w+1&&j+q>=b.y-2&&j+q<=b.y+b.h+1))L.push([rt,i+p,j+q,amt]);
   if(L.length>=Math.min(n,3)){for(const e of L){addRes(...e);if(resAt[e[2]*MW+e[1]])C.rs.push(e)}return}}}
 F.campi=c=>{const D=passi(c.cx,c.cy+2),P=posti(F.n-1,c,D);C.cp=[];C.rs=[];
  for(let o=2;o<players.length;o++){const p=players[o],[x,y]=P[o-2]||(()=>{const t=freeNear(c.cx-6+o*2,c.cy+6);return t})();p.civ={...p.civ,cx:x,cy:y};C.cp.push([o,x,y]);
   for(let j=y-3;j<=y+3;j++)for(let i=x-3;i<=x+3;i++)FG.unres(i,j);addB('tc',o,x-1,y-1,true)}
  for(let o=2;o<players.length;o++){const p=players[o],x=p.civ.cx,y=p.civ.cy,a=Math.atan2(y-c.cy,x-c.cx);for(const[t,i,j]of[['barracks',-5,-1],['house',3,-4],['house',-3,-5]])posa(t,o,x+i,y+j,1,D)||posa(t,o,x+i,y+j,0,D);
   gruppo('berry',x,y,a,5,160,D);gruppo('gold',x,y,a+1.9,4,400,D);gruppo('stone',x,y,a-1.9,3,350,D);
   const put=(t,n,dx)=>{for(let k=0;k<n;k++){const q=freeNear(x+dx+k%2,y+2+(k>>1));addU(t,o,q[0]+.5,q[1]+.5)}};put('villager',5,1);put('warrior',4,-2);put('archer',2,-1);
   Object.assign(p.res,{food:players[0].res.food,wood:players[0].res.wood,gold:players[0].res.gold,stone:players[0].res.stone})}
  if(F.m)G={k:0,ov:ovest(c)||prigione()}};
 /* in coda all'avvio: gli amici ricevono la partita */
 F.parti=()=>{const L=NET.lob;NET.lob=[];L.forEach((c,k)=>{c.o=k+2;NET.conns[c.o]=c;c.rgi=0;c.notes=[]});mpLast(NET.code);$('#mpBox').hidden=true;$('#menu').hidden=true;
  L.forEach(c=>{csend(c,{t:'start',cfg:NET.cfg,me:c.o,g:0});snapSend(c,true)});F.ciao()};
 F.ciao=()=>{$('#tip').hidden=true;toast(F.m?NET.role==='guest'?'Il tuo campo è vicino a Incudine: proteggete insieme il prescelto':'Tocca un abitante di Incudine e premi «Scegli»':NET.role==='guest'?'Il tuo campo è vicino a Edolo: difendete insieme la Rocca di Mu':'Preparatevi: difendete insieme la Rocca di Mu')};
 /* ---- difficoltà, solo con gli amici: nemici in proporzione a quanti siete, poi un po' di più a ogni ondata ---- */
 F.quanti=(w,base)=>Math.round(base*Math.pow(F.n,K.ex)*(1+K.su*(w-1)));
 const K=F.K={ex:.8,su:.02,hp:.03,atk:5};
 F.tetto=()=>Math.min(150,70+20*(F.n-1));
 F.fx=w=>({hp:1+K.hp*(w-1),atk:Math.floor((w-1)/K.atk)});
 F.capi=w=>w%3&&w!==10?0:1+(F.n>3?1:0)+(w>=9?1:0);
 const capo=(x,y,w,n)=>{const u=addU('hero',1,x+.5,y+.5),h=350+60*w;u.hd={spr:'ascia',n,base:'guerriero',rng:.9,hp:h,atk:12+w,spd:1.35,pw:1,pm:1,pwn:'',tr:[],col:'#e5533d'};u.hi=0;u.rng=.9;u.hp=u.maxhp=h;u.acd=1e9;return u};
 F.capo=capo;
 /* Bettinzone: i nemici si dividono in parti uguali tra la rocca, Edolo e i campi. Così ognuno ha la sua difesa e la rocca è di tutti */
 F.meta=u=>{const r=RZ.dbg.rocca(),V=vittime(),k=u.id%(V.length+1);if(!k&&r||!V.length)return r||units.find(q=>q.ow!==1&&!q.dead);const o=V[Math.max(0,k-1)].id;let g=null,d=1e9;for(const b of blds)if(b.ow===o&&b!==r&&!b.dead&&b.type!=='wall'&&b.type!=='bridge'){const q=dEnt(u,b);if(q<d){d=q;g=b}}return g||r};
 /* ---- Fabbro con gli amici: più guardie, incursioni ai campi finché non scatta l'allarme, poi ondate da due parti ---- */
 const PRIMA=200,OGNI=75;/* secondi della prima incursione e tra una e l'altra */
 /* da dove arriva la seconda parte dei nemici: la strada di fondovalle verso Edolo, lontano da tutti i campi */
 function ovest(c){const t=freeNear(c.cx,c.cy+2),e=freeNear(CIVS[0].cx,CIVS[0].cy+2),[A,V]=FG.valle(t[1]*MW+t[0]),L=[];if(A[e[1]*MW+e[0]]>=1e9)return null;for(let m=e[1]*MW+e[0];m>=0;m=V[m])L.push(m);
  const Q=players.filter(p=>p.id!==1).map(p=>[p.civ.cx,p.civ.cy]);for(const[a,dm]of[[45,22],[24,13]])for(let r=a;r<L.length;r+=3){const m=L[L.length-1-r],x=m%MW,y=(m/MW)|0;if(Q.every(q=>Math.hypot(q[0]-x,q[1]-y)>dm))return[x,y]}return null}
 /* mappa piccola piena di campi: il secondo gruppo parte da dove arrivano i rinforzi, accanto alla prigione */
 const prigione=()=>{const g=FG.dbg.pr()[2];return g?freeNear(Math.min(MW-6,g.tx+g.s+2),Math.min(MH-6,g.ty+g.s+3)):null};
 F.guardie=(guard,ga,mi)=>{for(let k=1;k<F.n;k++)for(const[p,a]of[[mi,k*1.3],[ga,k*1.3+.6]])for(const[t,r]of[['warrior',2.4],['warrior',3],['archer',2]])guard(t,p.x+Math.cos(a+r)*r,p.y+Math.sin(a+r)*r)};
 const vittime=()=>players.filter(p=>p.id!==1&&blds.some(b=>b.ow===p.id&&!b.dead));
 function branco(n,x,y,w){const V=vittime();for(let k=0;k<n;k++){const t=freeNear((x|0)+k%5,(y|0)+(k/5|0)),u=addU(k%3===2?'archer':'warrior',1,t[0]+.5,t[1]+.5);u.am=V.length?V[(G.k+(k*V.length/n|0))%V.length].id:0}
  if(F.capi(w)){const t=freeNear(x|0,y|0),u=capo(t[0],t[1],w,'Capo degli sgherri');u.am=V.length?V[G.k%V.length].id:0}fxs.push({k:'ring',x:x+1,y:y+1,t:0,dur:1.2,r:3,c:'#e5533d'})}
 const nemici=()=>units.filter(u=>u.ow===1&&!u.dead).length;
 /* ondata dopo l'allarme: torna quanti cacciano il prescelto (li mette FG), gli altri vanno ai campi */
 F.ondata=(w,base)=>{players[1].fx=F.fx(w+G.k/2);const e=Math.min(NAGE,1+Math.floor(w/3));if(e>players[1].age){players[1].age=e;loadEp(e)}const n=Math.max(0,Math.min(F.quanti(w,base),F.tetto()-nemici())),c=G.ov?Math.round(n*.45):0;if(c)branco(c,...G.ov,w);G.k++;return n-c};
 F.tick=(dt,ST,rf)=>{/* FG, solo chi ospita */
  if(!ST.alarm&&!ST.won){if(!G.nx)G.nx=PRIMA;if(now>=G.nx){G.k++;G.nx=now+OGNI;players[1].fx=F.fx(1+G.k/2);const n=Math.min(Math.round(F.n*(1+G.k*.5)),F.tetto()-nemici()),q=G.k%2&&G.ov?G.ov:rf||G.ov;if(n>0&&q){branco(n,q[0],q[1],1);sayAll('Incursione degli sgherri ai campi: sono in '+n);S('alarm')}}}
  tS+=dt;if(tS<1)return;tS=0;
  for(const u of units){if(u.am==null||u.dead||u.ow!==1)continue;if(u.hid)u.hid=0;const t=u.tgt,rg=u.rng||UT[u.type].range;
   if(!t||dEnt(u,t)<rg+1||Math.hypot(u.x-(u.qx||0),u.y-(u.qy||0))>.1)u.qn=0;else u.qn=(u.qn||0)+1;u.qx=u.x;u.qy=u.y;if(u.qn>=10){u.qn=0;for(let j=-1;j<2;j++)for(let i=-1;i<2;i++)FG.unres((u.x|0)+i,(u.y|0)+j)}
   if(u.st==='attack'&&t&&!t.dead&&t.kind==='u')continue;const e=findEnemy(u.x,u.y,1,Math.max(3.5,rg+.5),false);if(e){setAttack(u,e);continue}
   if(u.st!=='attack'||!t||t.dead){let g=null,d=1e9;for(const mio of[1,0]){for(const b of blds)if(b.ow!==1&&!b.dead&&b.type!=='wall'&&b.type!=='bridge'&&(!mio||b.ow===u.am)){const q=dEnt(u,b);if(q<d){d=q;g=b}}if(g)break}if(!g)g=units.find(q=>q.ow!==1&&!q.dead);if(g)setAttack(u,g)}}
  cadute()};
 /* un campo caduto si dice a tutti: la sfida va avanti finché regge l'obiettivo */
 let giu={};const cadute=F.cadute=()=>{for(const p of players){if(p.id<2)continue;const v=blds.some(b=>b.ow===p.id&&b.type==='tc'&&!b.dead);if(!v&&giu[p.id]!==MID){giu[p.id]=MID;sayAll('Il campo di '+p.civ.name+' è caduto!')}}};
 F.nx=()=>G&&G.nx||0;
 /* ---- rete: stato della missione nell'istantanea ---- */
 F.snap=(s,c,full)=>{if(!F.on||fin)return;const o=(F.m?FG:RZ).rete(),j=JSON.stringify(o);if(full||c.sF!==j){c.sF=j;s.F=o}};
 F.leggi=s=>{if(!F.on||NET.role!=='guest')return;dl=0;if(s.F)(F.m?FG:RZ).leggi(s.F);if(F.m)FG.segna()};
 /* un avviso per tutti: da soli è il solito toast */
 F.dico=m=>{if(F.on&&NET.role==='host')sayAll(m);else toast(m)};
 /* ---- chi cade, chi esce ---- */
 /* L = chi manca adesso; torna i secondi che restano (0 se non è una leggenda) */
 F.att=L=>{if(!F.on)return 0;const t=performance.now();for(const o in wt)if(!L.includes(+o))delete wt[o];for(const o of L)if(!wt[o])wt[o]=t+ATT*1000;const s=L.length?Math.max(0,(Math.min(...L.map(o=>wt[o]))-t)/1000):0;NET.wf=t+s*1000;return Math.round(s*10)/10};
 F.testo=()=>{$('#mpW1').hidden=F.on;if(!F.on||!waiting())return;sW=Math.max(0,Math.ceil((NET.wf-performance.now())/1000));$('#mpWP').textContent=(NET.wl.length>1?'Possono':'Può')+' rientrare dalla scheda Multiplayer con il codice '+NET.code+'. Se non '+(NET.wl.length>1?'rientrano':'rientra')+' entro '+fmtT(sW)+' la sfida è persa.'};
 F.giro=t=>{if(!F.on||over||fin)return;if(NET.role==='host'&&NET.started)for(const o in wt)if(t>wt[o]){F.fine(0,'rete',+o);return}
  if(waiting()&&Math.max(0,Math.ceil((NET.wf-t)/1000))!==sW)F.testo()};
 /* chi ospita aveva il gioco in secondo piano: se è passato troppo tempo gli altri hanno già perso */
 F.sveglia=gap=>{if(gap>(ATTO-5)*1000){F.fine(0,'io',0);return}for(const o in NET.conns){const c=NET.conns[o];c.gone=true;try{c.close()}catch(e){}}NET.conns={};wt={};keepRoom(true);waitUpd()};
 /* ospite rimasto senza chi ospita: cerca solo quella stanza, poi è persa */
 F.cerca=async bye=>{if(bye){F.mia('host');return}setWait([]);running=false;const rc=NET.rc=(NET.rc||0)+1,ok=()=>NET.rc===rc&&NET.role==='guest'&&F.on&&!fin&&!over;if(!dl)dl=performance.now()+ATTO*1000;
  const dire=()=>{if(!ok()){clearInterval(iv);return}lostBox('Collegamento perso: provo a rientrare. Se non riesco entro '+fmtT(Math.max(0,Math.ceil((dl-performance.now())/1000)))+' la sfida è persa.')},iv=setInterval(dire,1000);dire();
  while(ok()){const z=dl-performance.now();if(z<=0){F.mia('io');return}if(document.hidden){await pausa(500);continue}
   const r=await tryRoom(roomsG(0,0),Math.max(3000,Math.min(9000,z)),rc);if(r==='ok'||!ok())return;if(r==='no'){F.mia('io');return}await pausa(1000)}};
 /* due tocchi per uscire: chi esce fa perdere tutti */
 F.sicuro=b=>{if(b.dataset.si){clearTimeout(+b.dataset.si);b.textContent=b.dataset.tx;delete b.dataset.si;return true}b.dataset.tx=b.textContent;b.textContent='Sicuro? Perdete tutti';b.dataset.si=setTimeout(()=>{if(b.dataset.si){b.textContent=b.dataset.tx;delete b.dataset.si}},4000);return false};
 F.esci=b=>{if(!F.on||over)return false;if(!F.sicuro(b))return true;for(const c of[NET.conn,...CON()])if(c)csend(c,{t:'bye',v:1});over=true;const rc=NET.rc;NET.started=false;setTimeout(()=>{if(NET.rc===rc)netLeave()},300);F.via();return true};
 /* si torna al menu */
 F.via=()=>{FG.panel(null);FG.stop();RZ.stop();F.stop();running=false;mpLast('');for(const q of['#pause','#mpWait','#mpLost','#end','#mpBox'])$(q).hidden=true;$('#menu').hidden=false;renderProf();renderCards()};
 F.pausa=()=>{$('#pzCode').hidden=false;$('#pzInv').hidden=true;$('#pzCode').textContent='Codice della sfida: '+NET.code+'. Se qualcuno esce, la sfida è persa per tutti.'};
 /* ---- fine ---- */
 /* chi ospita: vale per tutti */
 F.fine=(w,r,o,u,tm)=>{if(!F.on||fin||NET.role!=='host')return;const m={t:'mf',w:w?1:0,r:r||'',o:o|0,tm:tm|0,u:u?u.id:0,k:F.m?0:RZ.wave()};for(const c of CON())csend(c,m);mostra(m)};
 F.fineOsp=m=>{if(!F.on||fin)return;mostra({w:m.w?1:0,r:String(m.r||''),o:isI(m.o,0,players.length-1)?m.o:0,tm:m.tm|0,u:m.u|0,k:m.k|0})};
 /* ospite che decide da solo: chi ospita non c'è più, o non si riesce a rientrare */
 F.mia=r=>{if(!F.on)return;if(fin){const a=$('#amA');if(a)a.textContent='Chi ospitava è uscito dalla stanza.';return}mostra({w:0,r,o:0});netLeave()};
 const PERCHE={presc:()=>['Il prescelto è caduto','Restategli vicino con i soldati di tutti: gli sgherri cercano lui.'],
  rocca:()=>['La rocca è caduta','Le orde hanno sfondato. Dividetevi le due strade, con torri e mura, e tenete soldati alla rocca.'],edolo:()=>['Edolo è caduta','Le orde hanno sfondato. Dividetevi le due strade, con torri e mura, e aiutate chi è più attaccato.'],
  esce:o=>[nome(o)+' ha lasciato la sfida','Le leggende con gli amici si vincono solo restando insieme fino alla fine.'],rete:o=>[nome(o)+' non è rientrato in tempo','Il collegamento è caduto e il minuto di attesa è finito.'],
  host:()=>['Chi ospitava è uscito','Le leggende con gli amici si vincono solo restando insieme fino alla fine.'],io:()=>['Collegamento perso','Il tempo per rientrare è finito: la sfida è persa.']};
 function mostra(m){fin=true;wt={};setWait([]);for(const q of['#pause','#mpLost','#mpWait','#tip'])$(q).hidden=true;mpLast('');const osp=NET.role==='guest';if(osp)NET.started=false;
  if(m.w){FG.award(F.m,m.tm,units.find(u=>u.id===m.u));return}
  over=true;running=false;S('lose');STAT('fine','sconfitta');const[t,d]=(PERCHE[m.r]||PERCHE.host)(m.o),solo=m.r==='host'||m.r==='io';
  FG.panel('<img class="fgs" src="assets/forgia/storie/'+FG.st(F.m)+'.webp" alt="" style="filter:grayscale(.7) brightness(.6)"><div class="fgx"><span class="fgk">'+HN(F.m)+' con gli amici'+(F.m?'':' · ondata '+m.k+' di 10')+'</span><h1>'+esc(t)+'</h1><p>'+d+'</p>'+(osp&&!solo?'<p class="help" id="amA">Se chi ospita riprova, riparti anche tu: resta qui.</p>':'')+'<div class="row">'+(osp||solo?'':'<button class="go" id="amR">Riprova insieme</button>')+'<button class="sec" id="amQ">Torna al menu</button></div></div>');
  if($('#amR'))$('#amR').onclick=F.ancora;$('#amQ').onclick=()=>{netLeave();F.via()}}
 /* stessi amici, stesso codice: se ci sono ancora tutti si riparte subito, se no si torna nella stanza */
 F.ancora=()=>{const L=CON(),tutti=L.length===F.n-1&&L.length>0,n=F.m;for(const c of L)c.o=null;Object.assign(NET,{conns:{},lob:L,started:false,cfg:null,wl:[],mis:n});
  const p=NET.peer;try{if(!p||p.destroyed){const q=NET.peer=new Peer(roomId(NET.code),peerOpts());q.on('error',()=>{});hostPeer(q)}else if(p.disconnected)p.reconnect()}catch(e){}
  if(tutti){FG.panel(null);F.avvia();return}F.via();scheda();$('#mpHostV').hidden=false;$('#mpJoinV').hidden=true;$('#mpBox').hidden=false;$('#mpGo').hidden=false;$('#mpGo').textContent='Inizia';roomUpd()};
 /* dopo la vittoria si lascia la stanza */
 F.finito=()=>{if(!F.on)return;netLeave();mpLast('');F.stop()};
 /* nome sopra i campi degli amici, come sopra i paesi */
 F.nomi=()=>{for(const p of players){if(p.id<2)continue;const q=P(p.civ.cx+.5,p.civ.cy+.5,175),t='Campo di '+p.civ.name;ctx.lineWidth=5;ctx.strokeStyle=NGON?'#110f0dcc':'#0d1c18cc';ctx.strokeText(t,q[0],q[1]);ctx.fillStyle=PC[p.id][2];ctx.fillText(t,q[0],q[1])}};
 F.dbg={g:()=>G,posti,wt:()=>wt,cfg:()=>C};
 return F})();
{const e=document.createElement('style');e.textContent=`
#mpRoom .amt{margin:2px 0 6px}#mpRoom .amt b{display:block;color:#ffd76a;font-size:16px}#mpRoom .amt span{font-size:13px;line-height:1.3;display:block;opacity:.9}
#fgBox .fgvai{flex-wrap:wrap;gap:6px 8px}#fgBox .fgvai .fgco{padding:4px 18px}
@media (max-width:560px){#fgBox .fgvai{gap:6px}#fgBox .fgvai .go{font-size:14.5px;padding:4px 2px}#fgBox .fgvai .fgco{font-size:14.5px;padding:4px 6px}}`;document.head.append(e)}
/* AMICI fine */
