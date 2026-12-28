/* ===== PERSONAGGI NUOVI (solo grafica, le regole del gioco non cambiano) =====
   Ogni persona è una foto di Astra mossa da un manichino: 8 direzioni vere, passi legati alla strada percorsa.
   om-*.webp = persona, fa-*.webp = la sola fascia (si colora per squadra), omini.json = dove sta ogni fotogramma. */
const OM=(()=>{let J=null;const I={},TI={},SI={},S=new WeakMap(),NM=['uomo','donna','guerriero','arciere'],GR=Math.PI/180;
const carica=(k,f)=>{const i=new Image();i.onload=()=>i.ok=true;i.onerror=()=>setTimeout(()=>delete I[k],4000);i.src='assets/ng/'+f+'.webp';I[k]=i};
/* le posizioni dei fotogrammi: omini.json = eroi e Romani, omini-e{N}.json = abitanti e soldati di quell'epoca; ogni file si chiede la prima volta che serve */
const PJ={},posti=e=>{const k=e===3||!e?'':'-e'+e;if(PJ[k])return;PJ[k]=1;fetch('assets/ng/omini'+k+'.json').then(r=>r.json()).then(j=>{for(const n in j)if(j[n].m)for(const a in j[n].m){const e=j[n].m[a];e.k=a==='carico'?15:12}J=Object.assign(J||{},j)}).catch(()=>{setTimeout(()=>{PJ[k]=0},4000)})};
let vi=0;const via=()=>{if(vi)return;vi=1;carica('carichi','carichi');posti(0);prepara(players.length?players[ME].age:1,1)};
const nome=set=>set[1]==='_'?set.slice(2):set;
/* c'è la persona nuova per questa unità? Gli eroi sono uguali in ogni epoca; abitanti e soldati hanno un foglio per epoca (NGJ.om = epoche pronte: uomo5, arciere6..., i Romani senza numero).
   Finché il foglio dell'epoca non è arrivato (o non è ancora disegnato) si tiene quello più vicino fra quelli già pronti, dove ha senso (EPO) */
const EPO={uomo:[1,4],donna:[1,4],arciere:[1,4],guerriero:[3,3],prete:[3,3]},US={},chiave=(n,e)=>e===3?n:(NGJ.om[e]||[]).includes(n)?n+e:null,base=n=>n.replace(/\d$/,'');
const pronta=(k,e)=>{US[k]=now;if(!J||!J[k])posti(e);if(!I[k]){carica(k,'om-'+k);carica('f'+k,'fa-'+k)}return J&&J[k]&&I[k].ok&&I['f'+k]&&I['f'+k].ok?k:null};
const prepara=(e,solo)=>{for(const n of NM)for(const q of solo?[e]:[e,e+1]){const k=chiave(n,q);if(k)pronta(k,q);else if(q>=EPO[n][0]&&q<=EPO[n][1])pronta(n,3)}};
/* il prete ha un foglio per epoca; finché non c'è si vede un abitante */
const ha=(set,ep)=>ha0(set,ep)||(set==='prete'?ha0('uomo',ep):null);
const ha0=(set,ep)=>{if(!NGON||!J)return null;const n=nome(set);if(set[1]==='_')return J[n]?pronta(n,0):null;/* gli eroi si caricano solo quando entrano in campo */
 const E=EPO[n];if(!E)return null;ep=ep||1;const k=chiave(n,ep),q=k&&pronta(k,ep);if(q)return q;
 for(let d=1;d<7;d++)for(const e of[ep-d,ep+d]){const z=e>0&&e<8&&chiave(n,e);if(z&&I[z]&&I[z].ok&&I['f'+z]&&I['f'+z].ok&&J[z]){US[z]=now;return z}}
 return ep>=E[0]&&ep<=E[1]?pronta(n,3):null};
/* memoria leggera: i fogli che nessuno usa da un minuto si lasciano andare (restano nella copia locale) */
let tP=-99;const pulizia=()=>{if(now-tP<9)return;tP=now;const a=players.length?players[ME].age:0;prepara(a);for(const k in US)if(now-US[k]>60){delete US[k];delete I[k];delete I['f'+k];delete SI[k];for(const t in TI)if(t.startsWith(k+'#'))delete TI[t]}};
const giro=a=>a-Math.PI*2*Math.round(a/(Math.PI*2));
/* angolo sullo schermo del terreno: 0 = destra, 90° = verso chi guarda */
const VE=[90,45,0,-45,-90,-135,180,135].map(a=>a*GR),verso=u=>u.vd!=null?u.vd:u.north?(u.flip?-45:-135)*GR:(u.flip?135:45)*GR;
function stato(u){let s=S.get(u);if(!s){const a=verso(u);s={x:u.x,y:u.y,a,d:0,v:0,ph:(u.id*.37)%1,t:now,tI:now,tN:0,ox:0,oy:0,p:{x:u.x,y:u.y}};S.set(u,s);volta(s,1)}return s}
/* la figura cambia direzione solo quando il corpo ha girato abbastanza: niente scatti avanti e indietro fra due versi */
function volta(s,su){if(!su&&Math.abs(giro(s.a-VE[s.d]))<29*GR)return;let b=9;for(let i=0;i<8;i++){const q=Math.abs(giro(s.a-VE[i]));if(q<b){b=q;s.d=i}}}
/* posizione morbida: chi parte prende velocità, chi arriva rallenta, le svolte si arrotondano; il gioco sotto non cambia di un millimetro */
function pos(u){const s=stato(u);muovi(u,s);s.p.x=s.x+s.ox;s.p.y=s.y+s.oy;return s.p}
/* chi finisce nello stesso punto si fa un po' di posto (al massimo un terzo di casella): niente persone una dentro l'altra */
let tS=0;function spazio(L){pulizia();fogli();const dt=Math.min(.1,Math.max(0,now-tS));tS=now;if(!dt)return;const G=new Map(),q=[];for(const u of L){if(u.type==='cart'||u.dead)continue;const s=stato(u),b=bAt[(s.y|0)*MW+(s.x|0)];s.fx=s.fy=0;s.po=b&&b.type==='bridge';if(s.po)continue;const k=(s.x|0)+(s.y|0)*1e3;let c=G.get(k);if(!c)G.set(k,c=[]);c.push(s);s.id=u.id;q.push(s)}
 for(const s of q)for(let j=-1;j<=1;j++)for(let i=-1;i<=1;i++){const c=G.get((s.x|0)+i+((s.y|0)+j)*1e3);if(c)for(const z of c){if(z===s)continue;let X=s.x+s.ox-z.x-z.ox,Y=s.y+s.oy-z.y-z.oy,d=Math.hypot(X,Y);if(d>.46)continue;if(d<.02){const a=s.id*2.4;X=Math.cos(a);Y=Math.sin(a);d=1;s.fx+=X*.23;s.fy+=Y*.23}else{const f=(.46-d)/2/d;s.fx+=X*f;s.fy+=Y*f}}}
 const k=1-Math.exp(-dt*7),r=Math.exp(-dt*1.2);for(const u of L){const s=S.get(u);if(!s)continue;s.ox=(s.ox+(s.fx||0)*k)*(s.fx||s.fy?1:r);s.oy=(s.oy+(s.fy||0)*k)*(s.fx||s.fy?1:r);const m=Math.hypot(s.ox,s.oy),M=s.po?0:.34;if(m>M){const f=1-(1-M/m)*k;s.ox*=f;s.oy*=f}}}
function muovi(u,s){const dt=Math.min(.12,Math.max(0,now-s.t));s.t=now;if(dt<=0)return;
 const X=u.x-s.x,Y=u.y-s.y,D=Math.hypot(X,Y);if(D>1.5){s.x=u.x;s.y=u.y;s.v=0;s.a=verso(u);volta(s,1);return}
 const k=1-Math.exp(-dt/.10),dx=X*k,dy=Y*k,d=Math.hypot(dx,dy);s.x+=dx;s.y+=dy;s.v+=(d/dt-s.v)*(1-Math.exp(-dt/.07));
 const j=J&&J[s.n];if(j){const G=s.corre?j.gc:j.gp;s.ph=(s.ph+d/G)%1}
 let t=verso(u);if(s.v>.35&&D>.03)t=Math.atan2(X+Y,X-Y);const da=giro(t-s.a),mx=11*dt;s.a=giro(s.a+Math.max(-mx,Math.min(mx,da*(1-Math.exp(-dt/.06)))));volta(s)}
/* quale movimento, quale fotogramma */
const COLPO={guerriero:[.5,.92],arciere:[.585,1.25],astario:[.585,1.35],arco:[.585,1.35],fionda:[.65,1.3],lancia:[.48,.95],fabbro:[.5,1.1],custode:[.5,1.15],stria:[.54,1.2],ecia:[.54,1.2],bastone:[.54,1.2]};
/* il prete benedice: alza bastone e mano (7 fotogrammi), tiene (4), riposa (7) */
const BENE=2.3,benF=t=>t<.62?t/.62*7|0:t<1.72?7+((t-.62)/.275|0):11+((t-1.72)/.58*7|0);
/* chi prega ha un foglio piccolo a parte (uomop, donna5p...), chiesto solo quando serve */
const inGinocchio=(u,n,s)=>{if(!u.work||u.st!=='pray'||s.v>.10)return null;const k=pronta(n+'p',+n.slice(-1)||3);if(!k)return null;s.n=n;s.corre=false;const e=J[k].m.prega,p=now/5.5+u.id*.37;return[k,e,(p-Math.floor(p))*e.n|0]};
function posa(u,n,s){const m=J[n].m,vil=u.type==='villager',f=(a,p)=>[m[a],Math.min(m[a].n-1,Math.floor((p-Math.floor(p))*m[a].n))];s.n=n;
 if(s.v>.10){const lento=s.corre?s.v<.85:s.v<1.0;s.corre=vil&&u.carry>0?true:!lento;return f(vil&&u.carry>0?'carico':s.corre?'corsa':'passo',s.ph)}
 s.corre=false;
 if(u.work&&u.st==='pray')return f('raccogli',.30+.08*Math.sin(now*.7+u.id*1.9));/* in ginocchio, quasi fermi */
 if(u.work&&vil){const rt=u.tgt&&u.tgt.rt,a=u.st==='build'||u.st==='repair'?'martella':u.st==='farm'||u.st==='road'?'zappa':rt==='tree'?'taglia':rt==='berry'?'raccogli':'scava';
  if(a==='raccogli')return f(a,now/2.2+u.id*.37);const im=a==='zappa'?.34:.38;/* il colpo cade quando si sente il rumore */
  if(u.snd&&u.snd!==s.tN){s.tI=now;s.tN=u.snd}if(s.tN>now-.02&&s.tN-s.tI>.3)return f(a,im+Math.min(.999,(now-s.tI)/(s.tN-s.tI)));return f(a,now/.95+u.id*.37)}
 if(vil){const t=now-u.atkT;if(t>=0&&t<.6)return f('taglia',.38+t)}
 else if(u.type==='priest'){const t=now-u.atkT;if(m.colpo&&t>=0&&t<BENE)return[m.colpo,Math.min(m.colpo.n-1,benF(t))]}
 else if(m.colpo){const[im,D0]=COLPO[base(n)]||[.5,.95],cd=UT[u.type].cd,D=Math.min(D0,cd*.97),t=now-u.atkT;
  if(t>=0&&im+t/D<1)return f('colpo',im+t/D);
  if(u.st==='attack'&&t<cd+.6)return f('colpo',Math.max(0,Math.min(im-.001,im-(cd-t)/D)))}
 return f('fermo',now/5.2+u.id*.137)}
const tinta=(n,ow)=>{const c=typeof ow==='string'?ow:players[ow].color,k=n+c;if(TI[k])return TI[k];const i=I['f'+n],q=document.createElement('canvas');q.width=i.width;q.height=i.height;const g=q.getContext('2d');g.drawImage(i,0,0);g.globalCompositeOperation='multiply';g.fillStyle=c;g.fillRect(0,0,q.width,q.height);g.globalCompositeOperation='destination-in';g.drawImage(i,0,0);return TI[k]=q};
const sagoma=n=>{if(SI[n])return SI[n];const i=I[n],q=document.createElement('canvas');q.width=i.width>>1;q.height=i.height>>1;const g=q.getContext('2d');g.filter='blur(.9px)';g.drawImage(i,0,0,q.width,q.height);g.filter='none';g.globalCompositeOperation='source-in';g.fillStyle='#0c0f18';g.fillRect(0,0,q.width,q.height);return SI[n]=q};
/* disegna un fotogramma col punto a terra in 0,0 */
function foto(c,n,ow,e,d,j,ck,ombra){const F=e.f,p=(d*e.n+j)*e.k,x=F[p+4]/2,y=F[p+5]/2,w=F[p+2],h=F[p+3];
 if(ombra){const a=c.globalAlpha;c.save();c.globalAlpha=a*.55;c.transform(1,0,-1.5,-.40,0,0);c.drawImage(sagoma(n),F[p]/2-1,F[p+1]/2-1,w/2+2,h/2+2,x-1,y-1,w/2+2,h/2+2);c.restore()}
 const q=e.k===15&&ck&&J.carichi[ck],ca=()=>c.drawImage(I.carichi,q[0],q[1],q[2],q[3],F[p+12]/2-q[2]/4,F[p+13]/2-q[3]*.31,q[2]/2,q[3]/2);
 if(q&&!F[p+14])ca();c.drawImage(I[n],F[p],F[p+1],w,h,x,y,w/2,h/2);if(F[p+8]>1)c.drawImage(tinta(n,ow),F[p+6],F[p+7],F[p+8],F[p+9],F[p+10]/2,F[p+11]/2,F[p+8]/2,F[p+9]/2);if(q&&F[p+14])ca()}
const disegna=(c,u,n)=>{const s=stato(u),g=inGinocchio(u,n,s);if(g)return foto(c,g[0],u.ow,g[1],s.d,g[2],null,1);const[e,j]=posa(u,n,s);foto(c,n,u.ow,e,s.d,j,u.ck,1)};
const caduto=(c,g,n)=>{const e=J[n].m.caduta;if(g.dv==null){const a=verso(g);let b=9;for(let i=0;i<8;i++){const q=Math.abs(giro(a-VE[i]));if(q<b){b=q;g.dv=i}}}foto(c,n,g.ow,e,g.dv,Math.min(e.n-1,Math.floor(g.t/.72*e.n)),null,0)};
/* ---------- FOGLI COMPLETI (28/12/2026, Carlo: «Secondo me anche le truppe facevano scattare») ----------
   Una persona si disegnava in quattro pezzi (ombra ai piedi, sagoma d'ombra inclinata, corpo, fascia di squadra) presi da quattro immagini. Quando in vista ce ne sono almeno GENTE dello stesso tipo e della stessa squadra
   si prepara un foglio solo, con la fascia già sul corpo e le due ombre già unite e inclinate: due pezzi a testa, dalla stessa immagine. Il foglio si prepara un po' per quadro, prima di disegnare, e finché non è pronto si usa il modo di prima.
   Al massimo FOGLI in memoria; chi non serve da mezzo minuto si lascia andare. */
const GENTE=8,FOGLI=8,FC=new Map(),CONTA=new Map(),CER=[1,2,3.5];let LAV=null;
/* passi di preparazione: corpo, fasce, ombre, cerchi di selezione */
function* prepFoglio(k,n,ow){const im=I[n],fa=tinta(n,ow),sg=sagoma(n),W=im.width,L=[],o=new Map();let X=0,Y=im.height+2,R=0;
 for(const a in J[n].m){const e=J[n].m[a],F=e.f,m=F.length/e.k,O=new Float32Array(m*6);o.set(e,O);for(let i=0;i<m;i++){const p=i*e.k,x=F[p+4]/2-1,y=F[p+5]/2-1,w=F[p+2]/2+2,h=F[p+3]/2+2,x0=Math.floor(Math.min(x-1.5*(y+h),-8))-1,x1=Math.ceil(Math.max(x+w-1.5*y,14))+1,y0=Math.floor(Math.min(-.4*(y+h),-3.2))-1,y1=Math.ceil(Math.max(-.4*y,6.2))+1,A=x1-x0,B=y1-y0;
   if(X+A>W){X=0;Y+=R;R=0}O.set([X,Y,A,B,x0,y0],i*6);L.push([e,p,X,Y,x,y,w,h,x0,y0,A,B]);X+=A;R=Math.max(R,B)}}
 Y+=R+2;const CY=Y;for(const q of CER)Y+=Math.ceil(17*q)+2;const c=document.createElement('canvas');c.width=W;c.height=Y;const g=c.getContext('2d');g.drawImage(im,0,0);yield;
 const col=selC({ow});let cy=CY;const ce=[];for(const q of CER){const w=Math.ceil(31*q),h=Math.ceil(17*q);g.strokeStyle=col;g.lineWidth=2*q;g.beginPath();g.ellipse(w/2,cy+h/2,14*q,7*q,0,0,7);g.stroke();ce.push([0,cy,w,h,w/q,h/q]);cy+=h+2}
 let t=0;for(const[e,p,X,Y,x,y,w,h,x0,y0,A,B]of L){const F=e.f;if(F[p+8]>1)g.drawImage(fa,F[p+6],F[p+7],F[p+8],F[p+9],F[p]+F[p+10]-F[p+4],F[p+1]+F[p+11]-F[p+5],F[p+8],F[p+9]);
  g.save();g.beginPath();g.rect(X,Y,A,B);g.clip();g.translate(X-x0,Y-y0);g.globalAlpha=.352;g.drawImage(SHD,3-11,1.5-4.62,22,9.24);g.globalAlpha=.55;g.transform(1,0,-1.5,-.40,0,0);g.drawImage(sg,F[p]/2-1,F[p+1]/2-1,w,h,x,y,w,h);g.restore();if(++t%28===0)yield}
 const f=FC.get(k);if(f){f.c=c;f.o=o;f.ce=ce;f.ok=1}}
/* a ogni quadro, prima di disegnare: chi merita un foglio, quale lasciare andare, avanti con quello in preparazione */
function fogli(){for(const[k,q]of CONTA){if(q[2]>=GENTE&&!FC.has(k)&&!LAV){if(FC.size>=FOGLI){let v=null;for(const[z,f]of FC)if(!v||f.t<v[1])v=[z,f.t];if(now-v[1]<6)continue;FC.delete(v[0])}FC.set(k,{t:now,ok:0});LAV=[k,prepFoglio(k,q[0],q[1])]}q[2]=0}
 if(LAV){let r;try{r=LAV[1].next()}catch(e){r={done:1};FC.delete(LAV[0])}if(r.done)LAV=null}
 for(const[k,f]of FC)if(now-f.t>30||now<f.t-1){if(LAV&&LAV[0]===k)LAV=null;FC.delete(k)}if(CONTA.size>60)CONTA.clear()}
/* questa persona si può disegnare dal foglio completo? Si decide una volta per quadro (prima delle ombre). Eroi e chi ha qualcosa addosso (nascosto, stordito, benedetto...) restano al modo di prima */
function scelta(u){const s=stato(u);s.fo=null;if(u.type==='hero'||u.fgP||u.tfA!=null||u.hid>now||u.bless>now||u.stun>now||u.root>now||u.work&&u.st==='pray')return false;
 const n=ha(uSet(u),drawEp(players[u.ow].age));if(!n)return false;const k=n+players[u.ow].color;let q=CONTA.get(k);if(!q)CONTA.set(k,q=[n,u.ow,0]);q[2]++;const f=FC.get(k);if(!f)return false;f.t=now;if(!f.ok)return false;s.fo=f;s.fn=n;return true}
function presto(u,x,y){const s=S.get(u),f=s&&s.fo;if(!f)return false;const n=s.fn,c=ctx,sl=sel.includes(u);
 if(sl){if(selQ(u)>0)selRing(u,x,y,14);else{const z=dpr*Z,q=f.ce[z<=1.1?0:z<=2.1?1:2];c.drawImage(f.c,q[0],q[1],q[2],q[3],x-q[4]/2,y-q[5]/2,q[4],q[5])}}
 const[e,j]=posa(u,n,s),F=e.f,m=s.d*e.n+j,p=m*e.k,i=m*6,O=f.o.get(e),w=F[p+2],h=F[p+3];c.drawImage(f.c,O[i],O[i+1],O[i+2],O[i+3],x+O[i+4],y+O[i+5],O[i+2],O[i+3]);
 const q=e.k===15&&u.ck&&J.carichi[u.ck],ca=()=>c.drawImage(I.carichi,q[0],q[1],q[2],q[3],x+F[p+12]/2-q[2]/4,y+F[p+13]/2-q[3]*.31,q[2]/2,q[3]/2);if(q&&!F[p+14])ca();
 c.drawImage(f.c,F[p],F[p+1],w,h,x+F[p+4]/2,y+F[p+5]/2,w/2,h/2);if(q&&F[p+14])ca();if(sl||u.hp<u.maxhp)bar(x,y-46,u.hp/u.maxhp);return true}
/* l'eroe grande nelle schede del menu: k = 0 riposo, 1 cammina, 2 attacco; row = girato dall'altra parte */
/* eroi grandi e nitidi per le schede del menu: fogli a parte (gr-/gf-<nome>.webp, grandi.json), presi solo quando la scheda si apre; ne restano in memoria tre */
let GJ=null,GQ=0;const GL=[];
const grande=k=>{if(!GQ){GQ=1;fetch('assets/ng/grandi.json').then(r=>r.json()).then(j=>GJ=j).catch(()=>{setTimeout(()=>GQ=0,4000)})}
 const n='G'+k;if(GL[0]!==n){const i=GL.indexOf(n);if(i>=0)GL.splice(i,1);GL.unshift(n);while(GL.length>6){const v=GL.pop();delete I[v];delete I['f'+v];for(const t in TI)if(t.startsWith(v+'#'))delete TI[t]}}
 if(!GJ||!GJ[k])return null;if(!I[n]){carica(n,'gr-'+k);carica('f'+n,'gf-'+k)}return I[n].ok&&I['f'+n]&&I['f'+n].ok?n:null};
const scheda=(g,h,k,t,row,x,y,S)=>{const n=ha('h_'+h,0),mo=['fermo','passo','colpo'][k],p=k===2?t/1.05:k?t/1.0:t/5.2,fr=p-Math.floor(p),K=h+(row?'-r':''),q=NGON&&grande(K);
 if(q){const E=GJ[K],e=E.m[mo],F=e.f,i=Math.floor(fr*e.n)%e.n*12,z=S/E.s;g.save();g.translate(x,y);g.imageSmoothingQuality='high';g.drawImage(I[q],F[i],F[i+1],F[i+2],F[i+3],F[i+4]*z,F[i+5]*z,F[i+2]*z,F[i+3]*z);if(F[i+8]>1)g.drawImage(tinta(q,'#3a78d8'),F[i+6],F[i+7],F[i+8],F[i+9],F[i+10]*z,F[i+11]*z,F[i+8]*z,F[i+9]*z);g.restore();return true}
 if(!n)return false;const e=J[n].m[mo];g.save();g.translate(x,y);g.scale(S,S);g.imageSmoothingQuality='high';foto(g,n,'#3a78d8',e,row?5:1,Math.floor(fr*e.n),null,0);g.restore();return true};
return{ha,via,scheda,pos,spazio,disegna,caduto,foto,scelta,presto,J:()=>J,S,FC}})();
/* il bersaglio toccato o dell'ultimo ordine si illumina con un alone già pronto, prima e dopo la figura. Mai con ctx.filter: la sfumatura si rifaceva a ogni quadro in una tela a parte e pesava proprio mentre si danno gli ordini.
   e = figura, x,y = dove sta, c = colore (r,g,b), a = forza, su = passata sopra la figura */
const ALO={};function illumina(e,x,y,c,a,su){let q=ALO[c];if(!q){q=ALO[c]=document.createElement('canvas');q.width=q.height=96;const g=q.getContext('2d'),r=g.createRadialGradient(48,48,0,48,48,48);r.addColorStop(0,'rgba('+c+',.8)');r.addColorStop(.45,'rgba('+c+',.42)');r.addColorStop(1,'rgba('+c+',0)');g.fillStyle=r;g.fillRect(0,0,96,96)}
 const b=e.kind==='b',w=b?(e.w||1)*36+14:e.kind==='u'?24:e.kind==='f'?70:38,h=b?(e.w||1)*30+22:e.kind==='u'?34:e.kind==='f'?56:36,k=su?.8:1.15;ctx.save();ctx.globalAlpha=Math.max(0,Math.min(1,a*(su?.38:.6)));if(su)ctx.globalCompositeOperation='lighter';ctx.drawImage(q,x-w*k,y-h*.5-h*k,w*2*k,h*2*k);ctx.restore()}
