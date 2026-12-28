/* FEDE inizio — chiesa, risorsa fede e prete (Carlo, 27/12/2026). Blocco gestito da tools/patch_fede.py: modifica tools/fede.js e rilancia lo script.
   La chiesa si costruisce dalla prima epoca e cambia nome e disegno con il tempo. Fino a PRAYMAX abitanti per chiesa pregano e la fede sale piano; non si scambia al mercato.
   Il prete si crea alla chiesa e va in campo: Benedici, Guarisci e Ispira partono da lui e costano fede. Non combatte. */
const CHN=['Rocce incise','Santuario','Tempio','Pieve','Chiesa','Parrocchiale','Cappella al fronte'],PRN=['Sciamano','Sacerdote','Flamine','Monaco','Curato','Parroco','Cappellano'];
EP.forEach((e,i)=>{e.b.church=CHN[i]});
const PRAYMAX=5,PRAYRATE=.15,FEMAX=300,PRMAX=3,PRR=6,ISPT=90,BLDUR=30,BLATK=1.25,BLDEF=.8;
/* poteri del prete: c = fede che costano */
const PW={b:{l:'Benedici',c:60,t:'Le truppe entro '+PRR+' caselle attaccano di più (+25%) e subiscono meno danni (-20%) per '+BLDUR+' secondi'},
 g:{l:'Guarisci',c:40,t:'I feriti entro '+PRR+' caselle recuperano metà della vita'},
 i:{l:'Ispira',c:50,t:'Il potere dell\'eroe torna subito pronto; se è caduto, puoi rievocarlo subito. Poi tutti i preti aspettano '+ISPT+' secondi'}};
const prN=p=>PRN[Math.max(1,Math.min(7,p.age))-1];
/* icone a linea dei comandi, come quelle delle truppe */
const FDI={p:rpSvg('<circle cx="9.5" cy="6" r="2.700"/><path d="M4.500 20.500c0-6.500 1.800-9.500 5-9.500s5 3 5 9.500z"/><path d="M18.500 4v16.500M16 7.500h5"/>'),
 b:rpSvg('<path d="M12 7.500V19M8.800 16h6.400M12 19v2"/><path d="M12 2v2.200M5.200 4.800l1.700 1.900M18.800 4.800l-1.700 1.900M2.800 11h2.600M18.600 11h2.600"/>'),
 g:rpSvg('<path d="M9.500 3.500h5v6h6v5h-6v6h-5v-6h-6v-5h6z"/>'),
 i:rpSvg('<path d="M12.500 2.800c.6 4.200 5.300 5.700 5.300 10.700a5.800 5.800 0 0 1-11.600 0c0-2.600 1.500-3.600 2-5.800 1.200.900 1.700 2 1.800 3.200 1.600-1.900 2.800-4.700 2.500-8.100z"/>'),
 h:rpSvg('<path d="M12 3.500c-2 4-4.600 6.800-5 10.300l1.200 6.700M12 3.500c2 4 4.600 6.800 5 10.300l-1.200 6.700M12 3.500v13"/>'),
 l:rpSvg('<path d="M4 12h12M11.500 7l5 5-5 5M20.500 4v16"/>')};
/* icona della fede: file a parte, stessa misura delle altre risorse */
const fdIc=sz=>`background:url(assets/chiesa/fede.webp) 0 0/${sz}px ${sz}px no-repeat`;

/* ---------- disegni ----------
   assets/chiesa/e{N}.webp = tre riquadri uguali (finita, in cantiere, in rovina) in px doppi, chiesti la prima volta che servono; CHC = riquadro in px di gioco [l, h, appoggio x, y].
   Valgono sia con la grafica nuova sia con quella di prima. Finché il foglio di un'epoca non è arrivato si vede quello più vicino già pronto. */
const CHC=__CHC__,CHI={},CHS=['completo','costruzione','distrutto'];
for(const s of CHS)D.b1['chiesa--'+s]=[0,0,...CHC];
/* finché non c'è il foglio del prete (o con la grafica di prima) si vede un abitante che alza le mani quando usa un potere */
D.u.prete={...D.u.uomo};for(const d of['sud-est','nord-ovest'])D.u.prete[d+'|attacco']=D.u.prete[d+'|tiro']=D.u.uomo[d+'|raccoglie'];
function chImg(e){let i=CHI[e];if(!i){i=CHI[e]=new Image();i.onload=()=>{i.ok=true;if(running)renderPanel(true)};i.onerror=()=>setTimeout(()=>delete CHI[e],4000);i.src='assets/chiesa/e'+e+'.webp'}return i.ok?i:null}
function chSpr(e,nome,ow){const st=CHS.indexOf(nome.split('--')[1]);let q=0,im=null;for(const k of[e,e-1,e+1,e-2,e+2,e-3,e+3])if(k>0&&k<8&&(k===e?chImg(k):CHI[k]&&CHI[k].ok)){q=k;im=CHI[k];break}if(!im)return null;
 const k='ch'+q+st+ow;if(TINT[k])return TINT[k];const w=CHC[0]*2,h=CHC[1]*2,c=TINT[k]=tintCanvas(im,st*w,0,w,h,players[ow].color,1);c.ng=[CHC[2],CHC[3],CHC[0],CHC[1]];return c}
const chIc=a=>`background:url(assets/chiesa/icone.webp) ${-(a-1)*24}px 0/168px 24px no-repeat;width:24px;height:24px`;
/* segno sopra chi è benedetto: la rosa incisa, piccola e chiara */
function blDraw(u,x,y){const h=u.type==='hero'?84:50,a=Math.min(1,(u.bless-now)/2);ctx.save();ctx.globalAlpha=a*.95;ctx.translate(x,y-h);ctx.beginPath();for(let n=0;n<=32;n++){const t=n*Math.PI/16,r=3.6+1.5*Math.cos(4*t);n?ctx.lineTo(Math.cos(t)*r,Math.sin(t)*r):ctx.moveTo(r,0)}ctx.closePath();ctx.lineWidth=2.2;ctx.strokeStyle='#2b2a45';ctx.stroke();ctx.fillStyle='#f3e8cc';ctx.fill();ctx.restore()}

/* ---------- preghiera ---------- */
/* chi sta pregando in questa chiesa; l'ospite non riceve l'edificio di ognuno, quindi guarda chi è lì accanto */
const chPray=b=>units.filter(u=>u.st==='pray'&&!u.dead&&u.ow===b.ow&&(NET.role==='guest'?dEnt(u,b)<=1.6:u.tgt===b));
const chFree=b=>b.type==='church'&&b.built>=1&&chPray(b).length<PRAYMAX;
/* posti in fila davanti alla facciata (lato sud-ovest); se un posto è occupato da altro si prega dove si riesce, purché accanto */
const chPos=(b,n)=>[b.x+.12+n*.44,b.y+b.h+.5];
const chPs=(u,b)=>{const L=chPray(b);let n=0;while(L.some(v=>v!==u&&v.ps===n))n++;return n};
function setPray(u,b){if(u.st==='pray'&&u.tgt===b)return true;if(!chFree(b)||b.ow!==u.ow)return false; if(u.st==='gather'||u.st==='ret'||u.st==='farm')u.rj={st:u.st,tgt:u.tgt,gk:u.gk,prev:u.prev};u.ps=chPs(u,b);u.st='pray';u.tgt=b;u.path=[];u.lp=-9;return true}
function prayTick(u,dt,p){const b=u.tgt;if(!b||b.dead||b.ow!==u.ow||b.type!=='church'){u.tgt=null;if(!backToWork(u))u.st='idle';return}if(b.built<1){setBuild(u,b);return}
 if(u.ps==null)u.ps=chPs(u,b);/* dopo un cambio di host */
 const[x,y]=chPos(b,u.ps||0),d=Math.hypot(x-u.x,y-u.y),ok=pas(x|0,y|0);
 if(d<.12||!ok&&distRect(u.x,u.y,b.x,b.y,b.w,b.h)<=1.05){u.path=[];u.work=true;setDir(u,Math.max(b.x+.3,Math.min(b.x+b.w-.3,u.x))-u.x,b.y+b.h/2-u.y);const v=Math.min(PRAYRATE*p.gm*dt,FEMAX-(p.res.faith||0));
  if(v>0){p.res.faith=(p.res.faith||0)+v;if(p.res.faith>=FEMAX-1e-6)say(u.ow,'Fede al massimo: '+FEMAX)}return}
 if(u.path.length)return;if(ok&&d<1.6&&Math.abs(y-u.y)<.75){u.path=[[x,y]];return}
 goTo(u,ok?(i,j)=>i===(x|0)&&j===(y|0):adjG(b.x,b.y,b.w,b.h),x,y)}
function chLibera(b){for(const u of chPray(b))if(!backToWork(u)){u.st='idle';u.tgt=null;u.path=[]}}

/* ---------- prete ---------- */
const prOf=o=>units.filter(u=>u.ow===o&&u.type==='priest'&&!u.dead),prQ=o=>blds.reduce((n,b)=>n+(b.ow===o?b.queue.filter(q=>q.type==='priest').length:0),0);
const prMax=p=>'Massimo '+PRMAX+' alla volta: '+prN(p).toLowerCase();
/* ordine di attacco a un gruppo: il prete segue le truppe e si ferma a qualche passo dal nemico */
function prSep(us,e){const L=[];for(const u of us){if(u.type!=='priest'){L.push(u);continue}const ex=e.x+(e.w||0)/2,ey=e.y+(e.h||0)/2,d=Math.hypot(ex-u.x,ey-u.y),st=4+(e.w||0)/2;
  if(d>st){const t=freeNear((ex-(ex-u.x)/d*st)|0,(ey-(ey-u.y)/d*st)|0);moveU(u,t[0]+.5,t[1]+.5)}}return L}
/* un potere del prete u: testo se non si può, altrimenti niente */
function prPow(u,k){const o=u.ow,p=players[o],w=PW[k],x=u.x,y=u.y;if(!w)return;if((p.res.faith||0)<w.c)return 'Fede insufficiente: '+costStr({faith:w.c});
 const V=alliesNear(x,y,o,PRR);let c='#f3e8cc',m='';
 if(k==='b'){const L=V.filter(e=>UT[e.type].mil&&!(e.bless>now+BLDUR/2));if(!L.length)return V.some(e=>UT[e.type].mil)?'Le truppe qui vicino sono già benedette':'Nessuna truppa qui vicino da benedire';for(const e of V)if(UT[e.type].mil)e.bless=now+BLDUR;m='Truppe benedette per '+BLDUR+' s'}
 else if(k==='g'){const L=V.filter(e=>e.type!=='cart'&&e.hp<e.maxhp-.5);if(!L.length)return 'Nessun ferito qui vicino';for(const e of L)e.hp=Math.min(e.maxhp,e.hp+e.maxhp*.5);c='#b9cf8e';m=L.length>1?'Guariti '+L.length+' feriti':'Guarito un ferito'}
 else{if(p.isp>now)return 'Ispira di nuovo tra '+Math.ceil(p.isp-now)+' s: vale per tutti i preti';const h=units.find(e=>e.ow===o&&e.type==='hero'&&!e.dead);if(h){if(!((h.acd||0)>now))return 'Il potere dell\'eroe è già pronto';h.acd=now;fxs.push({k:'ring',x:h.x,y:h.y,t:0,dur:1,r:2,c:'#a9b8ee'});m=h.hd.pwn+': pronto'}
  else if(p.heroCd>now&&(p.ai||heroDefFor(o))){p.heroCd=now;m='L\'eroe può tornare subito'}else return 'Nessun eroe da ispirare';p.isp=now+ISPT;c='#a9b8ee'}
 p.res.faith-=w.c;u.atkT=now;u.path=[];u.st='idle';u.tgt=null;fxs.push({k:'ring',x,y,t:0,dur:1,r:k==='i'?1.5:PRR,c});{const v=onScr(x,y);if(v)S('magic',v)}say(o,m)}
function fedeCmd(cmd,us,o,b){const p=players[o];
 if(cmd.c==='pfree'){if(b&&b.type==='church')chLibera(b);return}
 const L=us.filter(u=>u.type==='priest');let e='Serve un prete';/* con più preti selezionati fa il potere quello che serve a più gente */
 if(cmd.k!=='i'&&L.length>1){const n=u=>alliesNear(u.x,u.y,o,PRR).filter(a=>cmd.k==='b'?UT[a.type].mil&&!(a.bless>now):a.hp<a.maxhp).length;L.sort((a,c)=>n(c)-n(a))}
 for(const u of L){e=prPow(u,cmd.k);if(!e)return}return e}

/* ---------- barra comandi ---------- */
function chBuildBtn(btns,p){const c=costOf('church',p);btns.push({a:'b:church',l:'Chiesa',t:bName('church',p),c:cIc(c),no:!afford(p,c),st:chIc(p.age)})}
function chBtns(btns,p,e){const n=chPray(e).length;if(n)btns.push({a:'lib',l:'Libera',t:'Rimanda al lavoro chi prega',c:n+' su '+PRAYMAX,sv:FDI.l});
 if(typeof OM!=='undefined')OM.ha('prete',p.age);const c=UT.priest.cost;btns.push({a:'t:priest',l:prN(p),c:cIc(c),no:!afford(p,c)||prOf(ME).length+prQ(ME)>=PRMAX,sv:FDI.p})}
function prBtns(btns,s,p){if(!s.some(u=>u.type==='priest'&&u.ow===ME))return;const h=units.some(u=>u.ow===ME&&u.type==='hero'&&!u.dead)||!!heroDefFor(ME),L=[];
 const cd=Math.max(0,Math.ceil((p.isp||0)-now)),da=s.some(u=>u.type==='priest'&&prDa(u));
 for(const k in PW)if(k!=='i'||h){const w=k==='i'?cd:0;L.push({a:'pw:'+k,l:PW[k].l,t:PW[k].l+(da&&k!=='i'?' (lo fa anche da solo)':'')+': '+PW[k].t,c:w?'tra '+w+' s':cIc({faith:PW[k].c}),no:w>0||(p.res.faith||0)<PW[k].c,hi:da&&k!=='i',sv:FDI[k]})}btns.unshift(...L)}
/* truppe e prete insieme: i poteri nella prima riga, gli ordini delle truppe nella seconda */
const prRighe=L=>{if(L.some(b=>b.a.startsWith('pw:'))&&L.some(b=>b.a==='at:o'))for(const b of L)if(/^(at:|pro$|sgu$|expl$|stop$)/.test(b.a))b.r=1;return L};
const chInfo=e=>e.ow!==ME?'':'<small>'+(e.built<1?'Qui i tuoi abitanti pregheranno e la fede salirà':'Pregano '+chPray(e).length+' su '+PRAYMAX+' · +'+(chPray(e).length*PRAYRATE*60|0)+'/min')+'</small>';
const prInfo=e=>'<br>'+(e.ow===ME?prDa(e)?'benedice e guarisce da solo':'aiuta chi è entro '+PRR+' caselle':'cura e benedice le truppe');
const fedeSig=e=>!e||e.ow!==ME?'':e.type==='church'?'ch'+chPray(e).length+'|'+prOf(ME).length+prQ(ME):e.type==='priest'?'pr'+(prDa(e)?1:0):'';
let fdV=-1;function fedeTop(p){const v=p.res.faith|0;if(v!==fdV){fdV=v;$('#rfe').textContent=v}}

/* ---------- computer ---------- */
/* dove il computer mette la chiesa: prima il posto comodo come gli altri edifici; se il paese è già pieno, più in là, purché ci si arrivi e davanti resti libero */
function chSpot(o,cx,cy){const a=findSpot(o,'church',cx,cy,4);if(a)return a;const c=players[o].civ,R=new Set(),q=[freeNear(c.cx+2,c.cy+2)];
 while(q.length){const[i,j]=q.pop(),k=j*MW+i;if(R.has(k)||!pas(i,j)||Math.abs(i-cx)>30||Math.abs(j-cy)>30)continue;R.add(k);q.push([i+1,j],[i-1,j],[i,j+1],[i,j-1])}
 for(let r=3;r<27;r++)for(let dy=-r;dy<=r;dy++)for(let dx=-r;dx<=r;dx+=Math.abs(dy)===r?1:2*r){const x=cx+dx,y=cy+dy;if(!valid(x,y,2,o,0)||![0,1].every(n=>R.has((y+2)*MW+x+n)&&R.has((y+3)*MW+x+n)))continue;
  let n=0;for(let j=y-1;j<y+3;j++)for(let i=x-1;i<x+3;i++)if(R.has(j*MW+i))n++;if(n>=8)return[x,y]}return null}
function aiFede(p,mb,vill,army,cx,cy){const o=p.id,ch=mb.find(b=>b.type==='church');
 if(!ch){if(vill.length>=11&&now>300&&now>(p.cht||0)&&mb.some(b=>b.type==='barracks')&&!mb.some(b=>b.built<1&&b.type!=='farm')&&afford(p,costOf('church',p))){const s=chSpot(o,cx,cy);p.cht=now+20;if(s){pay(p,costOf('church',p));const b=addB('church',o,s[0],s[1],false),v=vill.filter(v=>v.st!=='build').sort((a,c)=>dEnt(a,b)-dEnt(c,b))[0];if(v)setBuild(v,b)}}return}if(ch.built<1)return;
 const F=p.res.faith||0,n=chPray(ch).length,q=F>200?0:Math.min(4,Math.floor(vill.length/6));
 if(n<q){const v=vill.filter(v=>(v.st==='idle'||v.st==='gather')&&!v.carry&&v.gk!=='food').sort((a,b)=>dEnt(a,ch)-dEnt(b,ch))[0];if(v)setPray(v,ch)}else if(n>q&&F>200)chLibera(ch);
 const P=prOf(o);if(!P.length&&!prQ(o)&&!ch.queue.length&&army.length>=4&&popOf(o)<capOf(o)&&afford(p,UT.priest.cost)){pay(p,UT.priest.cost);ch.queue.push({type:'priest',t:0})}
 for(const u of P){const L=army.filter(a=>a.st==='attack'),N=alliesNear(u.x,u.y,o,PRR),S=N.filter(a=>UT[a.type].mil);
  if(N.filter(a=>a.hp<a.maxhp*.6).length>=3&&F>=PW.g.c&&!prPow(u,'g'))continue;
  if(S.filter(a=>a.st==='attack'&&now-a.atkT<3&&!(a.bless>now)).length>=3&&F>=PW.b.c&&!prPow(u,'b'))continue;
  const h=S.find(a=>a.type==='hero');if(h&&h.st==='attack'&&(h.acd||0)>now+12&&F>=PW.i.c+30&&!prPow(u,'i'))continue;
  if(now<(u.ait||0))continue;u.ait=now+2.5;let x=ch.x+3,y=ch.y+3;if(L.length>=3&&u.hp>u.maxhp/2){x=0;y=0;for(const a of L){x+=a.x/L.length;y+=a.y/L.length}}
  if(Math.hypot(x-u.x,y-u.y)>3.5){const t=freeNear(x|0,y|0);moveU(u,t[0]+.5,t[1]+.5)}}}
/* FEDE fine */
