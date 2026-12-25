/* MERCATO inizio — mercato, carretto e scambi tra paesi alleati o con un Centro conquistato. Blocco gestito da tools/patch_mercato.py: modifica tools/mercato.js e rilancia lo script.
   Un patto sta sul carretto: u.dl={to,g,w,r,ok,t,ph,n}. to = alleato, g = risorsa mandata, w = risorsa chiesta ('' = regalo), r = si ripete da solo,
   ok = accettato, t = quando è stato proposto, n = giri fatti, ph: load (carica a casa) → go → give (carica dall'alleato) → back. Il carico è u.carry/u.ck.
   Con un proprio Centro conquistato: to = sé stesso, c = id del Centro, h = id del mercato di partenza, nm = nome del paese; si danno 100 e se ne riportano TRCQ.
   Con a:1 (bilancia da solo) g e w si scelgono a ogni giro: la risorsa più abbondante per la più scarsa, se tra le due c'è almeno TRBAL. */
const TRQ=100,TRCQ=80,TRBAL=200,TRFAR=10,TRMAX=3,TRASK=60,TRWAIT=20,RKS=['food','wood','gold','stone'],RIC={food:'cibo',wood:'legno',gold:'oro',stone:'pietra'};
const alliesOf=o=>players.filter(p=>p.id!==o&&p.alive&&!foe(p.id,o));
/* Centri conquistati (non quello del proprio paese) e mercato da cui partire: il più lontano dal Centro, almeno TRFAR caselle */
const colsOf=o=>FG.on||RZ.on?[]:blds.filter(b=>{const c=b.ow===o&&!b.dead&&b.built>=1&&tcCiv(b);return c&&c!==players[o].civ});
const canTrade=o=>alliesOf(o).length>0||colsOf(o).length>0;
function colMkt(o,c){let best=null,bd=TRFAR;for(const b of blds){if(b.ow!==o||b.type!=='market'||b.built<1||b.dead)continue;const d=Math.hypot(b.x-c.x,b.y-c.y);if(d>=bd){bd=d;best=b}}return best}
/* bilanciamento: conta anche quello che gli altri carretti stanno già riportando; null = risorse già pari */
function balPick(o){const e={...players[o].res};for(const u of cartsOf(o)){const d=u.dl;if(u.carry>0&&!(d&&d.c&&d.ph==='go'))e[u.ck]+=u.carry;else if(d&&d.c&&d.ph==='go')e[d.w]+=TRCQ}
 const L=RKS.slice().sort((a,b)=>e[b]-e[a]),g=L[0],w=L[3];return e[g]-e[w]>=TRBAL&&players[o].res[g]>=TRQ?{g,w}:null}
const own=(o,id)=>{const b=byId(id);return b&&!b.dead&&b.ow===o&&b.built>=1?b:null};
const dNm=d=>d.nm||players[d.to].civ.name;
const cartsOf=o=>units.filter(u=>u.ow===o&&u.type==='cart'&&!u.dead);
const cartQ=o=>blds.reduce((n,b)=>n+(b.ow===o?b.queue.filter(q=>q.type==='cart').length:0),0);
const freeCart=o=>cartsOf(o).find(u=>!u.dl&&!(u.carry>0));
/* dove si carica e si scarica: il mercato più vicino di quel paese, altrimenti il suo Centro */
function trStop(o,x,y){for(const t of['market','tc']){let best=null,bd=1e9;for(const b of blds){if(b.ow!==o||b.type!==t||b.built<1||b.dead)continue;const d=distRect(x,y,b.x,b.y,b.w,b.h);if(d<bd){bd=d;best=b}}if(best)return best}return null}
const dealTxt=d=>d.a?'bilancia le risorse':d.w?TRQ+' '+RN[d.g]+' per '+(d.c?TRCQ:TRQ)+' '+RN[d.w]:TRQ+' '+RN[d.g]+' in regalo';
function trGo(u){u.st='trade';u.path=[];u.tgt=null;u.lp=-9;u.hold=0;u.iw=0;u.nb=0}
function trOk(u){const d=u.dl;d.ok=1;d.ph='load';d.wt=0;trGo(u)}
/* il computer accetta se gli restano almeno 50 della risorsa chiesta */
const aiYes=(p,d)=>!d.w||p.res[d.w]>=TRQ+50;
function colDeal(p,m){const o=p.id,b=colsOf(o).find(b=>b.id===m.b);if(!b)return 'Quel Centro non è più tuo';
 if(!m.a&&(!RKS.includes(m.g)||!RKS.includes(m.w)||m.g===m.w))return 'Scegli due risorse diverse';
 if(!blds.some(b=>b.ow===o&&b.type==='market'&&b.built>=1))return 'Serve un mercato';const h=colMkt(o,b);if(!h)return 'Serve un mercato più lontano da '+tcCiv(b).name;
 const u=freeCart(o);if(!u)return 'Serve un '+cV(o)+' libero';if(!m.a&&p.res[m.g]<TRQ)return 'Ti servono '+TRQ+' '+RN[m.g];
 u.dl={to:o,c:b.id,h:h.id,nm:tcCiv(b).name,g:m.a?'wood':m.g,w:m.a?'gold':m.w,r:m.a||m.r?1:0,...(m.a?{a:1}:{}),ok:0,t:now,ph:'load',n:0,wt:0};trOk(u);say(o,cM(o)+' per '+u.dl.nm+': '+dealTxt(u.dl))}
function newDeal(p,m){if(m.b!=null)return colDeal(p,m);const o=p.id,q=players[m.to];if(!q||!alliesOf(o).includes(q))return 'Non è un paese alleato';
 if(!RKS.includes(m.g)||(m.w&&!RKS.includes(m.w))||m.g===m.w)return 'Scegli due risorse diverse';
 if(!blds.some(b=>b.ow===o&&b.type==='market'&&b.built>=1))return 'Serve un mercato';const u=freeCart(o);if(!u)return 'Serve un '+cV(o)+' libero';
 if(p.res[m.g]<TRQ)return 'Ti servono '+TRQ+' '+RN[m.g];
 const d={to:q.id,g:m.g,w:m.w||'',r:m.r?1:0,ok:0,t:now,ph:'load',n:0,wt:0};
 if(q.ai&&!aiYes(q,d))return q.civ.name+' rifiuta: ha poco '+RN[d.w];
 u.dl=d;if(q.ai||!d.w){trOk(u);say(o,q.civ.name+(d.w?' accetta: ':' riceverà ')+dealTxt(d));if(!d.w)say(q.id,p.civ.name+' ti manda '+dealTxt(d))}else say(o,'Proposta mandata a '+q.civ.name)}
function ansDeal(o,id,y){const u=byId(id),d=u&&u.dl;if(!d||d.ok||d.to!==o||u.dead)return;if(y){trOk(u);say(u.ow,players[o].civ.name+' accetta: '+dealTxt(d))}else{u.dl=null;say(u.ow,players[o].civ.name+' rifiuta lo scambio')}}
/* ferma: prima di consegnare il carretto torna indietro; uno scambio già a metà finisce il giro */
function stopDeal(o,id){const u=byId(id),d=u&&u.dl;if(!d||u.dead||(u.ow!==o&&d.to!==o))return;const other=u.ow===o?d.to:u.ow;
 if(!d.ok||d.ph==='load'||(d.ph==='go'&&!d.r)){u.dl=null;if(u.carry>0)trGo(u);else{u.st='idle';u.path=[]}}else d.r=0;
 if(other!==o)say(other,players[o].civ.name+' ferma lo scambio: '+dealTxt(d))}
function trEnd(u,m){u.dl=null;u.path=[];if(!(u.carry>0))u.st='idle';if(m)say(u.ow,m)}
/* un passo del carretto in viaggio (solo host o partita in singolo) */
function updTrade(u,dt){const p=players[u.ow],d=u.dl;if(d&&!d.ok){u.st='idle';return}
 if(!d&&!(u.carry>0)){u.st='idle';return}
 const out=d&&(d.ph==='go'||d.ph==='give'),q=d&&players[d.to],nm=d?dNm(d):'';
 if(d&&d.c&&!own(u.ow,d.c)){trEnd(u,nm+' non è più tuo: '+cI(u.ow)+' torna a casa');return}
 if(d&&(!q.alive||foe(q.id,u.ow))){trEnd(u,q.civ.name+' non può più ricevere: '+cI(u.ow)+' torna indietro');return}
 const b=d&&d.c?own(u.ow,out?d.c:d.h)||(out?null:colMkt(u.ow,byId(d.c))):trStop(out?q.id:u.ow,u.x,u.y);
 if(!b&&d&&d.c){trEnd(u,cU(u.ow)+' non ha più un mercato da cui partire');return}if(!b){if(out)trEnd(u,q.civ.name+' non ha più un mercato né un Centro');else{u.st='idle';u.hold=1}return}
 if(distRect(u.x,u.y,b.x,b.y,b.w,b.h)>1.05){if(u.mv)u.nb=0;else if(!u.path.length){u.nb=(u.nb||0)+dt;goTo(u,adjG(b.x,b.y,b.w,b.h),b.x+b.w/2,b.y+b.h/2);
   if(u.nb>12){u.nb=0;if(out)trEnd(u,'Strada bloccata verso '+nm+': '+cI(u.ow)+' torna indietro');else{u.st='idle';u.hold=1;say(u.ow,cU(u.ow)+' non trova la strada di casa')}}}return}
 u.path=[];u.nb=0;
 if(!d){p.res[u.ck]+=u.carry;u.carry=0;u.st='idle';return}
 if(d.ph==='load'){if(u.carry>0){p.res[u.ck]+=u.carry;u.carry=0}
  if(d.a){const k=balPick(u.ow);if(!k){d.wt=d.wt||now;return}d.g=k.g;d.w=k.w}
  if(p.res[d.g]>=TRQ){p.res[d.g]-=TRQ;u.carry=TRQ;u.ck=d.g;d.ph='go';d.wt=0}else if(!d.wt){d.wt=now;say(u.ow,cU(u.ow)+' aspetta: servono '+TRQ+' '+RN[d.g])}return}
 if(d.c&&out){u.carry=TRCQ;u.ck=d.w;d.ph='back';d.wt=0;return}
 if(d.ph==='go'){q.res[u.ck]+=u.carry;say(q.id,'Da '+p.civ.name+' arrivano '+Math.floor(u.carry)+' '+RN[u.ck]);u.carry=0;d.ph=d.w?'give':'back';d.wt=now;return}
 if(d.ph==='give'){const h=Math.min(TRQ,Math.floor(q.res[d.w]));if(h<TRQ&&now-d.wt<TRWAIT)return;q.res[d.w]-=h;u.carry=h;u.ck=d.w;d.ph='back';if(h<TRQ){say(u.ow,q.civ.name+' aveva solo '+h+' '+RN[d.w]);say(q.id,cU(u.ow)+' di '+p.civ.name+' ha trovato solo '+h+' '+RN[d.w])}return}
 if(u.carry>0){p.res[u.ck]+=u.carry;if(!d.r||!d.n)say(u.ow,cU(u.ow)+' è tornato con '+Math.floor(u.carry)+' '+RN[u.ck])}
 u.carry=0;d.n++;d.wt=0;if(d.r)d.ph='load';else trEnd(u,d.w?'':'Regalo consegnato a '+q.civ.name)}
/* carretto fermo: riparte da solo 4 s dopo uno spostamento, le proposte scadono */
function updCart(u,dt){const d=u.dl;if(d&&!d.ok){const q=players[d.to];if(!q.alive||now-d.t>TRASK){trEnd(u,q.civ.name+' non ha risposto alla proposta');return}
  if(q.ai){if(aiYes(q,d))trOk(u);else trEnd(u,q.civ.name+' rifiuta lo scambio')}return}
 if(u.st!=='idle'||u.hold||!(d||u.carry>0)){u.iw=0;return}u.iw=(u.iw||0)+dt;if(u.iw>4)trGo(u)}
/* carretto distrutto: chi l'ha colpito prende metà del carico */
function cartLoot(e,src){if(e.kind!=='u'||e.type!=='cart')return;const c=e.carry||0,g=src&&foe(src.ow,e.ow)?Math.floor(c/2):0;
 if(g>0){players[src.ow].res[e.ck]+=g;say(src.ow,cM(e.ow)+' assalito: prendi '+g+' '+RN[e.ck])}
 say(e.ow,cM(e.ow)+' distrutto'+(c>0?': persi '+Math.floor(c)+' '+RN[e.ck]:''));if(e.dl&&e.dl.ok)say(e.dl.to,cU(e.ow)+' di '+players[e.ow].civ.name+' è stato distrutto')}
function cartsDie(p){for(const u of units.slice())if(u.ow===p.id&&u.type==='cart'&&!u.dead)kill(u)}
/* il computer con un alleato costruisce un mercato, così il carretto non deve arrivare fino al Centro */
function aiMarket(p,mb,nv,cx,cy){if(FG.on||RZ.on||p.age<BT.market.age||nv<10||p.res.wood<300||mb.some(b=>b.type==='market')||!alliesOf(p.id).length)return;aiBuild(p,'market',cx,cy,null,4)}

/* ---------- mercato: disegno ---------- */
const MKI={};function mkImg(n){let i=MKI[n];if(!i){i=MKI[n]=new Image();i.onload=()=>{i.ok=1};i.src='assets/mercato/'+n+'.png'}return i.ok?i:null}
/* il mezzo e il mercato cambiano con l'epoca del loro paese: 2 carretto con l'asino, 3 buoi, 4 carro coperto col mulo, 5 carro col cavallo, 6 carro con due cavalli, 7 autocarro */
const mkA=o=>Math.max(2,Math.min(7,players[o].age||2)),mkE=o=>mkA(o)>2?'e'+mkA(o)+'-':'';
const cV=o=>mkA(o)<3?'carretto':mkA(o)<7?'carro':'autocarro',cP=o=>cV(o).slice(0,-1)+'i',cM=o=>cV(o)[0].toUpperCase()+cV(o).slice(1),cI=o=>(mkA(o)<7?'il ':"l'")+cV(o),cU=o=>(mkA(o)<7?'Il ':"L'")+cV(o);
/* disegno dell'epoca a; finché non è arrivato si usa quello dell'Età del Ferro */
function mkEp(a,n,ow){return a>2&&mkTint('e'+a+'-'+n.replace('carretto','mezzo'),ow)||mkTint(n,ow)}
function mkTint(n,ow){const k='mk'+n+ow;if(TINT[k])return TINT[k];const im=mkImg(n);return im?TINT[k]=tintCanvas(im,0,0,im.naturalWidth,im.naturalHeight,players[ow].color):null}
const mkZ=()=>MAPK==='vg'?.75:1;/* sull'Alta Valcamonica gli edifici sono al 75% */
function drawMarket(b,x,y){const z=mkZ(),im=mkEp(mkA(b.ow),b.built<1?'mercato-cantiere':'mercato',b.ow),q=[P(b.x,b.y),P(b.x+b.w,b.y),P(b.x+b.w,b.y+b.h),P(b.x,b.y+b.h)];
 if(im)ctx.drawImage(im,x-96*z,y-184*z,192*z,240*z);else poly(q,'#7a5530',players[b.ow].color);
 if(sel.includes(b)){ctx.lineWidth=2;poly(q,null,selC(b))}
 const ty=y-104*z;if(b.built<1)bar(x,ty,b.built,'#f2c14e');else if(b.hp<b.maxhp||sel.includes(b))bar(x,ty,b.hp/b.maxhp);
 if(b.queue.length&&b.ow===ME)bar(x,ty+8,b.queue[0].t/UT[b.queue[0].type].time,'#7fc8ff')}
/* ombra di contatto sotto ruote, animali e mercante di ogni epoca: opacità, poi [dx,dy,raggio]; girata come il disegno */
const CSHD={2:[.64,[-13,-7,19],[9,4,13],[33,8,9]],3:[.66,[-22,-7,17],[-10,-3,15],[6,2,17],[22,7,13],[37,11,9]],4:[.66,[-22,-6,18],[-8,-1,15],[9,4,13],[21,8,10],[36,11,9]],5:[.7,[-31,-9,17],[-17,-2,19],[2,3,15],[20,9,15],[30,13,9]],6:[.7,[-27,-8,16],[-14,-3,17],[4,3,15],[20,8,17],[32,10,12]],7:[.8,[-20,-5,20],[-6,1,25],[10,8,24],[22,9,16]]};
function cartShd(u,x,y){const q=u.north?-1:1,f=u.flip?-1:1,[al,...L]=CSHD[mkA(u.ow)];ctx.globalAlpha=al;for(const[dx,dy,rx]of L)ctx.drawImage(SHD,x+dx*q*f+3-rx,y+dy*q+1.5-rx*.42,rx*2,rx*.84)}
function drawCart(u,x,y){const s=sel.includes(u);if(s){ctx.strokeStyle=selC(u);ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(x,y,30,15,0,0,7);ctx.stroke()}
 const im=mkEp(mkA(u.ow),'carretto-'+(u.north?'nord-ovest':'sud-est'),u.ow),W=224,H=160;ctx.save();ctx.translate(x,y);if(u.flip)ctx.scale(-1,1);
 if(im){const n=Math.max(1,Math.round(im.width/W));ctx.drawImage(im,(u.mv?Math.floor(now*11+u.id*3)%n:n>3?3:0)*W,0,W,H,-56,-54,112,80)}else{ctx.fillStyle='#7a5530';ctx.fillRect(-22,-22,44,14);ctx.fillStyle=players[u.ow].color;ctx.fillRect(-22,-26,44,4)}ctx.restore();
 if(u.carry>0){ctx.fillStyle=RC[u.ck];ctx.strokeStyle='#2b1d12';ctx.lineWidth=1.5;ctx.beginPath();ctx.arc(x,y-56,5,0,7);ctx.fill();ctx.stroke()}
 if(s||u.hp<u.maxhp)bar(x,y-68,u.hp/u.maxhp)}

/* ---------- mercato: comandi e finestra degli scambi ---------- */
let MKS={to:-1,g:'wood',w:'gold',r:0,a:0},mkSigL='';
const mkBld=()=>blds.find(b=>b.ow===ME&&b.type==='market'&&b.built>=1);
function mkBuildBtn(btns,p){if(FG.on||RZ.on||!canTrade(ME))return;const c=costOf('market',p),lk=p.age<BT.market.age;btns.push({a:'b:market',l:BT.market.name,c:lk?'2ª epoca':cIc(c),no:lk||!afford(p,c),st:mkIc(mkE(ME)+'icona-mercato')})}
const mkIc=n=>'background:url(assets/mercato/'+n+'.png) 50% 60%/contain no-repeat';
const MKSV='<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="#f4e6c8" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8.5h15M15 4.500l4 4-4 4M20 16H5M9 12l-4 4 4 4"/></svg>';
function mkBtns(btns,p){const n=cartsOf(ME).length+cartQ(ME),f=n>=TRMAX;btns.push({a:'mktr',l:'Scambi',c:n+' su '+TRMAX,hi:1,sv:MKSV},{a:'t:cart',l:cM(ME),c:f?'massimo':cIc(UT.cart.cost),st:mkIc(p.age>2?mkE(ME)+'icona-mezzo':'icona-carretto'),no:f||!afford(p,UT.cart.cost)})}
function cartBtns(btns,s){const c=s.filter(u=>u.type==='cart');if(!c.length)return;if(c.some(u=>u.hold&&(u.dl||u.carry>0)))btns.push({a:'cgo',l:'Riprendi',c:'',hi:1,sv:MKSV});if(mkBld())btns.push({a:'mktr',l:'Scambi',c:'',sv:MKSV})}
function cartTxt(u){const d=u.dl,q=d&&dNm(d);if(u.hold&&(d||u.carry>0))return 'Fermo';if(!d)return u.carry>0?'Torna a casa':'Libero';if(!d.ok)return 'Aspetta '+q;
 return (d.ph==='load'?(d.a&&d.wt?'Risorse già bilanciate, aspetta':d.wt?'Aspetta '+TRQ+' '+RN[d.g]:'Va a caricare'):d.ph==='go'?'Verso '+q:d.ph==='give'?'Carica da '+q:'Torna da '+q)+(d.a&&d.ph==='go'?': '+RN[d.g]+' per '+RN[d.w]:'')}
const cartInfo=u=>u.ow===ME?'<br>'+esc(cartTxt(u))+(u.carry>0?' · '+Math.floor(u.carry)+' '+RN[u.ck]:''):'';
const cartSig=u=>u&&u.type==='cart'?'c'+(u.hold||0)+cartInfo(u):'';
/* con chi: un alleato (numero) o un Centro conquistato ('c'+id) */
function mkWho(){const L=[...alliesOf(ME).map(q=>({k:q.id,n:q.civ.name,c:q.color})),...colsOf(ME).map(b=>({k:'c'+b.id,n:tcCiv(b).name,c:players[ME].color,b:b.id}))];if(L.length&&!L.some(q=>q.k===MKS.to))MKS.to=L[0].k;const q=L.find(q=>q.k===MKS.to);if(q&&q.b!=null&&!MKS.w)MKS.w=RKS.find(k=>k!==MKS.g);return L}
function mkOpen(){if(!mkWho().length){toast('Ti serve un paese alleato o un Centro conquistato');return}$('#trBox').hidden=false;mkDraw()}
const mkRes=(k,cur,at)=>'<button data-'+at+'="'+k+'" class="mkr'+(cur===k?' on':'')+'"><i class="ic" style="'+icSt(RIC[k],22)+'"></i>'+RN[k]+'</button>';
function mkDraw(){const L=mkWho(),p=players[ME],s=MKS,col=(L.find(q=>q.k===s.to)||{}).b!=null,cs=cartsOf(ME),free=!!freeCart(ME),nc=cs.length+cartQ(ME),bal=col&&s.a,en=bal||p.res[s.g]>=TRQ;
 const inc=units.filter(u=>u.type==='cart'&&!u.dead&&u.ow!==ME&&u.dl&&u.dl.ok&&u.dl.to===ME);
 const row=(u,mine)=>{const d=u.dl;return '<li><span><b>'+esc(mine?dNm(d):players[u.ow].civ.name)+'</b> · '+(d.a?'':mine?'dai ':'ricevi ')+dealTxt(d)+(d.r&&!d.a?' · automatico':'')+'<small>'+esc(mine?cartTxt(u):'Il suo '+cV(u.ow)+' è in viaggio')+(d.n?' · giri fatti: '+d.n:'')+'</small></span>'+(!d.ok||d.r||d.ph==='load'||d.ph==='go'?'<button class="sec" style="flex:none;min-width:92px;padding:4px 0;text-align:center;justify-content:center" data-x="'+u.id+'">Ferma</button>':'')+'</li>'};
 $('#trIn').innerHTML='<h2>Scambi</h2><div class="mkl">Con chi</div><div class="mkc c2">'+L.map(q=>'<button data-to="'+q.k+'" class="mkr'+(q.k===s.to?' on':'')+'"><i class="dot" style="background:'+q.c+'"></i><span>'+esc(q.n)+(q.b!=null?'<small style="display:block;font-size:11px">conquistato</small>':'')+'</span></button>').join('')+'</div>'
 +(col?'<div class="mkl">Che cosa fa</div><div class="mkc c2"><button data-a="0" class="mkr'+(s.a?'':' on')+'">Cambia risorse</button><button data-a="1" class="mkr'+(s.a?' on':'')+'">Bilancia da solo</button></div>':'')
 +(bal?'<p class="help">A ogni viaggio porta '+TRQ+' della risorsa che hai di più e torna con '+TRCQ+' di quella che hai di meno. Si ferma quando sono quasi pari e riparte da solo.</p>':'<div class="mkl">Mando '+TRQ+'</div><div class="mkc">'+RKS.map(k=>mkRes(k,s.g,'g')).join('')+'</div><div class="mkl">In cambio di '+(col?TRCQ:TRQ)+'</div><div class="mkc">'+RKS.filter(k=>k!==s.g).map(k=>mkRes(k,s.w,'w')).join('')+(col?'':'<button data-w="" class="mkr'+(s.w?'':' on')+'">regalo</button>')+'</div>'
 +'<div class="mkl">Quante volte</div><div class="mkc c2"><button data-r="0" class="mkr'+(s.r?'':' on')+'">Una volta</button><button data-r="1" class="mkr'+(s.r?' on':'')+'">Automatico</button></div>')
 +(free?'<button class="go" data-go="1"'+(en?'':' disabled')+'>'+(en?(col?'Scambia':s.w?'Proponi lo scambio':'Manda il regalo'):'Ti servono '+TRQ+' '+RN[s.g])+'</button>':nc<TRMAX&&mkBld()?'<button class="go" data-buy="1"'+(afford(p,UT.cart.cost)?'':' disabled')+'>'+(cartQ(ME)?'Compra un altro '+cV(ME):'Compra un '+cV(ME))+'<small>'+costStr(UT.cart.cost)+'</small></button>':'<p class="help">'+(players[ME].age>6?'Tutti gli autocarri':'Tutti i '+cP(ME))+' sono già in viaggio.</p>')
 +'<ul>'+cs.filter(u=>u.dl).map(u=>row(u,true)).join('')+inc.map(u=>row(u,false)).join('')+'</ul><button class="sec" data-cl="1">Chiudi</button>'}
$('#trBox').addEventListener('click',e=>{if(e.target.id==='trBox'){$('#trBox').hidden=true;return}const b=e.target.closest('button');if(!b||b.disabled)return;const d=b.dataset,s=MKS;
 if(d.cl){$('#trBox').hidden=true;return}
 if(d.to!=null)s.to=d.to[0]==='c'?d.to:+d.to;else if(d.a!=null)s.a=+d.a;else if(d.g){if(s.w===d.g)s.w=s.g;s.g=d.g}else if(d.w!=null)s.w=d.w;else if(d.r!=null)s.r=+d.r;
 else if(d.x)issue({c:'dstop',id:+d.x});else if(d.buy){const m=mkBld();if(m)issue({c:'train',b:m.id,t:'cart'})}
 else if(d.go)issue({c:'deal',...(typeof s.to==='string'?{b:+s.to.slice(1)}:{to:s.to}),g:s.g,w:s.w,r:s.r,...(s.a&&typeof s.to==='string'?{a:1}:{})});
 mkDraw()});
$('#trReq').addEventListener('click',e=>{const b=e.target.closest('button');if(b){issue({c:'dealr',id:+b.dataset.id,y:+b.dataset.y});$('#trReq').hidden=true}});
/* ogni quarto di secondo: aggiorna la finestra aperta e mostra le proposte degli alleati */
function mkTick(){const box=$('#trBox'),rq=$('#trReq');if(!players[ME]||over||meDone||!players[ME].alive||!$('#menu').hidden){box.hidden=true;rq.hidden=true;return}
 if(!box.hidden){if(!canTrade(ME))box.hidden=true;else{const p=players[ME],g=cartsOf(ME).map(u=>u.id+cartSig(u)+(u.dl?u.dl.r+'n'+u.dl.n:'')).join()+units.filter(u=>u.type==='cart'&&u.dl&&u.dl.to===ME).map(u=>u.id+'k'+u.dl.ok+u.dl.r+u.dl.ph+u.dl.n).join()+cartQ(ME)+(p.res[MKS.g]>=TRQ)+afford(p,UT.cart.cost)+alliesOf(ME).length+colsOf(ME).map(b=>b.id);if(g!==mkSigL){mkSigL=g;mkDraw()}}}
 const u=units.find(u=>u.type==='cart'&&!u.dead&&u.ow!==ME&&u.dl&&!u.dl.ok&&u.dl.to===ME);if(!u){rq.hidden=true;return}
 if(rq.hidden||rq.dataset.id!==String(u.id)){const d=u.dl;rq.dataset.id=u.id;rq.innerHTML='<span><b>'+esc(players[u.ow].civ.name)+'</b> ti manda '+TRQ+' '+RN[d.g]+' e vuole '+TRQ+' '+RN[d.w]+(d.r?', in automatico':'')+'</span><button class="go" data-id="'+u.id+'" data-y="1">Accetta</button><button class="sec" data-id="'+u.id+'" data-y="0">No</button>';rq.hidden=false;S('select')}}
/* menu: modalità «Con un alleato» */
let ally=-1;
function allyFill(){const on=$('#mode').value==='ally';$('#alBox').hidden=!on;if(!on)return;if(ally<0||ally===pick)ally=CIVS.findIndex((c,n)=>n!==pick&&!foes.has(n));if(ally<0)ally=CIVS.findIndex((c,n)=>n!==pick);
 foes.delete(ally);if(!foes.size)foes.add(CIVS.findIndex((c,n)=>n!==pick&&n!==ally));
 $('#allyL').innerHTML=CIVS.map((c,n)=>{if(n===pick)return '';const p=D.stemmi[SK[n]],k=34/128;return '<button class="fo al'+(n===ally?' alon':'')+'" data-al="'+n+'"><i class="em" style="background-position:'+-p[0]*k+'px '+-p[1]*k+'px;background-size:'+528*k+'px '+264*k+'px"></i>'+c.name+'</button>'}).join('');
 const f=document.querySelector('#foes .fo[data-n="'+ally+'"]');if(f)f.remove();for(const b of document.querySelectorAll('#foes .fo'))b.classList.toggle('on',foes.has(+b.dataset.n))}
$('#allyL').addEventListener('click',e=>{const b=e.target.closest('[data-al]');if(b){ally=+b.dataset.al;fillFoe()}});$('#mode').addEventListener('change',()=>fillFoe());
/* MERCATO fine */
