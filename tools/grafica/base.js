/* GRAFICA NUOVA inizio — aspetto da foto di un modellino (Carlo, 27/12/2026). Blocco gestito da tools/patch_grafica.py: modifica tools/grafica/*.js e rilancia lo script, sempre per ultimo.
   NGC = il canale ce l'ha (alpha e beta), NGON = accesa: dove c'è lo è sempre, senza tasto per tornare indietro (Carlo, 27/12/2026: «non voglio che ci sia questa cosa»); la vecchia scelta salvata si cancella. Chi non ha ancora il disegno nuovo tiene quello di oggi, con i colori avvicinati (vecchio). */
const NGC=CH==='alpha'||CH==='beta',NGON=NGC;try{localStorage.removeItem(KP+'gr')}catch(e){}
const NGJ=__J__,NGI={},NGB={'centro-villaggio':'centro',casa:'casa',fattoria:'orto',deposito:'deposito',caserma:'caserma',torre:'torre',mercato:'mercato'},NGH=['casa','casa2','casa3','casa4'];
/* immagini nuove: si chiedono solo se la grafica nuova è accesa */
function ngLoad(){if(!NGON||NGI.edifici)return;for(const n of['edifici','edifici2','campi','natura',...NGJ.ep[0].orto_c?['campi2']:[]]){const i=new Image();i.onload=()=>{i.ok=true;BRI={}};i.src='assets/ng/'+n+'.webp';NGI[n]=i}if(players.length){ngE(players[ME].age);ngE(players[ME].age,'m')}OM.via()}
/* foglio di un'epoca (e = edifici, m = mura e porte, p = ponti, c = mezzi dei mercanti), chiesto la prima volta che serve; appena arriva quello dell'epoca del giocatore si chiede anche il prossimo */
const NGT={e:'ep',m:'mu',p:'po',c:'ca'};
function ngE(e,t='e'){const k=t+e;let i=NGI[k];if(!i&&(NGJ[NGT[t]]||{})[e]){i=NGI[k]=new Image();i.onload=()=>{i.ok=true;if(running)renderPanel(true)};i.onerror=()=>setTimeout(()=>delete NGI[k],4000);i.src='assets/ng/'+k+'.webp'}if(!i||!i.ok)return null;if(e<7&&!NGI[t+(e+1)]&&players.length&&players[ME].age===e)ngE(e+1,t);return i}
/* disegno nuovo di un edificio (finito, in cantiere o in rovina), a risoluzione doppia e col suo punto d'appoggio in .ng = [ax,ay,larghezza,altezza] in px di gioco; null se quell'epoca non ce l'ha ancora.
   Quattro case diverse e più campi: la scelta dipende solo dalla casella, quindi resta sempre quella. Finché il foglio di un'epoca non è arrivato si vede l'epoca prima. */
function ngP(e,nome,ow,b){let[p,st]=nome.split('--');p=NGB[p];if(!p)return null;st=st==='costruzione'?'_c':st==='distrutto'?'_r':'';
 if(p==='orto'){e=0;if(!st&&b)p=NGJ.orti[(b.x*7+b.y*3+(b.x*b.y>>1))%NGJ.orti.length]}else if(p==='casa'&&!st&&b)p=NGH[(b.x*5+b.y*3+(b.x*b.y>>1))&3];p+=st;
 for(let q=e;q>=0;q--){const Q=NGJ.ep[q],r=Q&&(Q[p]||p==='casa'&&Q.casa1);if(!r){if(q===e&&!st)return null;continue}/* cantieri e rovine che mancano sono quelli dell'epoca prima */const k='ng'+q+p+ow;if(TINT[k])return TINT[k];const im=r[6]?r[6]==='m'+q?ngE(q,'m'):NGI[r[6]]&&NGI[r[6]].ok&&NGI[r[6]]:ngE(q);if(!im)continue;
  const c=TINT[k]=tintCanvas(im,r[0],r[1],r[2],r[3],players[ow].color,1);c.ng=[r[4]/2,r[5]/2,r[2]/2,r[3]/2];return c}return null}
/* bacche, ceppo, oro e pietra: casella del foglio natura; oro e pietra hanno più forme, scelte dalla posizione */
const NGRV={'filone-oro':4,'cava-pietra':3};
function ngR(sp,x,y){if(!NGON||!NGI.natura||!NGI.natura.ok)return null;const n=NGRV[sp]||1,k=n>1&&x!==undefined?(x*7+y*13+(x*y%5))%n:0;return NGJ.res[sp+(k?'-'+k:'')+'--piena']}
const ngRq=e=>(.88+((e.x*7+e.y*13)%7)*.04)*(e.amt<e.max*.35?.72:1);/* grandezza un po' diversa; quasi finita = più piccola */
/* luoghi e oggetti delle leggende: ngL(luogo) o ngL('',oggetto) = [foglio,x,y,l,h,appoggio x,y] in px doppi; la prima chiamata chiede i fogli. ngLd lo disegna */
function ngL(k,o){if(!NGON||!NGJ.lu)return null;const g=(n,T,q)=>{let i=NGI[n];if(!i&&T){i=NGI[n]=new Image();i.onload=()=>{i.ok=true};i.onerror=()=>setTimeout(()=>delete NGI[n],4000);i.src='assets/ng/'+n+'.webp'}return i&&i.ok&&T[q]?[i,...T[q]]:null};const a=g('luoghi',NGJ.lu,k),b=g('oggetti',NGJ.og,o);return o?b:a}
const ngLd=(l,x,y,k=1)=>ctx.drawImage(l[0],l[1],l[2],l[3],l[4],x-l[5]/2*k,y-l[6]/2*k,l[3]/2*k,l[4]/2*k);
/* disegna un edificio, nuovo o di prima (d = cella del foglio di prima), con l'appoggio in x,y */
const ngD=(im,x,y,d,k)=>{const q=im.ng||[d[4],d[5],d[2],d[3]];ctx.drawImage(im,x-q[0]*k,y-q[1]*k,q[2]*k,q[3]*k)},NGM=[0,0,192,240,96,184];
/* scala di un edificio: 75% sull'Alta Valcamonica; i campi hanno la loro, così restano dentro le quattro caselle */
const ngK=(t,im)=>t!=='farm'?(MAPK==='vg'?.75:1):NGON?(im&&im.ng?.72:.80)*(MAPK==='vg'?1:1.15):1;
/* mura e porte nuove: ngM = un pezzo nel colore del giocatore (null se la sua epoca non le ha ancora), ngWn = nome preciso del tratto: quattro tratti dritti che si susseguono senza ripetersi, incroci a tre e a quattro */
function ngM(n,ow){if(!NGON||!players[ow])return null;const e=players[ow].age,M=NGJ.mu[e];if(!M)return null;if(!M[n]&&M[n+'1'])n+='1';const r=M[n];if(!r)return null;const k='nm'+e+n+ow;if(TINT[k])return TINT[k];const im=ngE(e,'m');if(!im)return null;
 const c=TINT[k]=tintCanvas(im,r[0],r[1],r[2],r[3],players[ow].color,1);c.ng=[r[4]/2,r[5]/2,r[2]/2,r[3]/2];return c}
function ngWn(b,n){if(!ngM(n,b.ow))return n;if(n==='dritto-b')return n+(b.x&3);if(n==='dritto-a')return n+(b.y&3);
 if(n==='pilastro'){const[E,W,S,N]=wNb(b);return E&&W&&S&&N?'incrocio':E&&W&&S?'t-sud':E&&W&&N?'t-nord':S&&N&&E?'t-est':S&&N&&W?'t-ovest':n}return n}
/* testa del muro verso chi guarda, dove il tratto finisce */
function ngCapo(b,n,x,y){if(!n.startsWith('dritto-'))return;const i=n[7]==='b';if(wNb(b)[i?0:2])return;const c=ngM('capo-'+n[7],b.ow);if(c)ngD(c,x,y,NGM,1)}
/* ponti nuovi: p{N}.webp, stessi tagli in ogni epoca; NPH = altezza del piano di ognuno */
const NPH=[0,10,10,13,14,13,13,13],ngPo=E=>NGON?ngE(E,'p'):null;
const NGG=[0,0,280,300,140,220];
/* mezzi dei mercanti: c{N}.webp = 2 versi x 8 momenti (le gambe e le ruote seguono la strada percorsa), sotto le ombre lunghe dei 4 versi; NGV = caselle per un giro completo */
const NGV=[0,0,.58,.5,.5,.5,.5,.36],NGW=new WeakMap();
function ngCa(u,x,y,om){const e=mkA(u.ow),j=NGON&&NGJ.ca&&NGJ.ca[e],im=j&&ngE(e,'c');if(!im)return false;const n=u.north?1:0;
 if(om){ctx.globalAlpha=1;ctx.drawImage(im,(u.flip?3-n:n)*j[4],j[1]*2,j[4],j[5],x-j[6],y-j[7],j[4],j[5]);return true}
 let s=NGW.get(u);if(!s)NGW.set(u,s={x:u.x,y:u.y,p:(u.id*.37)%1});const d=Math.hypot(u.x-s.x,u.y-s.y);if(d<1)s.p=(s.p+d/NGV[e])%1;s.x=u.x;s.y=u.y;
 const k='ca'+e+u.ow,t=TINT[k]||(TINT[k]=tintCanvas(im,0,0,j[0]*8,j[1]*2,players[u.ow].color,1));
 ctx.save();ctx.translate(x,y);if(u.flip)ctx.scale(-1,1);ctx.drawImage(t,Math.floor(s.p*8)*j[0],n*j[1],j[0],j[1],-j[2]/2,-j[3]/2,j[0]/2,j[1]/2);ctx.restore();return true}
/* disegni di oggi accanto ai nuovi: stessi segni, colori da foto (meno accesi, luci più fredde) */
function vecchio(a,i){const r=a[i],g=a[i+1],b=a[i+2],L=r*.3+g*.59+b*.11,k=.60,q=L<128?L/128:1;a[i]=(L+(r-L)*k)*.98;a[i+1]=(L+(g-L)*k)*.955;a[i+2]=(L+(b-L)*k)*(.93+.05*(1-q))}
const GIM={};const gI=n=>gV(n,IMG[n]);const gV=(n,im)=>{if(!NGON||!im||!im.ok&&!im.complete)return im;if(GIM[n])return GIM[n];const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);try{const d=g.getImageData(0,0,c.width,c.height),a=d.data;for(let i=0;i<a.length;i+=4)if(a[i+3])vecchio(a,i);g.putImageData(d,0,0)}catch(e){}c.ok=true;c.naturalWidth=c.width;c.naturalHeight=c.height;return GIM[n]=c};
/* interfaccia: ogni foglio di stile ha il suo gemello con i colori spenti (legno stagionato, ferro, corda) e i disegni di assets/nu/; si accende l'uno o l'altro */
const UIG=(()=>{const T=new Map(),lim=v=>Math.max(0,Math.min(1,v));
 const tono=(r,g,b)=>{r/=255;g/=255;b/=255;const L=.3*r+.59*g+.11*b,mx=Math.max(r,g,b),mn=Math.min(r,g,b),m=Math.max(mx,1e-3),cal=r>=g*.98?lim((r-b)/m*1.6):0,ar=cal*lim((mx-mn)/m*1.4-.35),k=.5-.2*ar,f=1+.16*lim(1-L*3);
  return[(L+(r-L)*k-.045*ar*L)*f,(L+(g-L)*k-.012*cal*L)*f*.995,(L+(b-L)*k)*f*.965].map(v=>Math.round(lim(v)*255))};
 const hex=(t,h)=>{const q=h.length<5?[...h].map(c=>parseInt(c+c,16)):h.match(/../g).map(c=>parseInt(c,16));return'#'+[...tono(q[0],q[1],q[2]),...q.slice(3)].map(v=>v.toString(16).padStart(2,'0')).join('')};
 const css=t=>t.replace(/#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])(?=[^{}]*\})/g,hex).replace(/(rgba?)\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)/g,(t,f,r,g,b)=>f+'('+tono(+r,+g,+b).join()).replace(/assets\/((?:ui2?_[\w-]+|icons|icone-ep|stemmi)\.webp)/g,'assets/nu/$1');
 return()=>{if(NGON)for(const e of document.querySelectorAll('style:not([data-ui])')){if(T.has(e))continue;const g=document.createElement('style');g.dataset.ui='nuova';g.textContent=css(e.textContent);T.set(e,g);e.after(g)}for(const[e,g]of T){e.media=NGON?'not all':'all';g.media=NGON?'all':'not all'}document.documentElement.classList.toggle('ng',NGON)}})();
/* caselle da scrivere e cancello dell'alpha: stesso legno scuro del resto (prima erano rimasti verdi) */
{const e=document.createElement('style');e.dataset.ui='nuova';e.textContent="#onlChip,#onlChip *{font-family:Rubik,system-ui,sans-serif!important}#gate{align-items:safe center!important}@media (orientation:portrait){html.ng body:has(#rzHud:not([hidden])) #tip{bottom:calc(var(--pl,0px) + 148px)}}html.ng input:not([type=range]):not([type=checkbox]):not([type=radio]):not([type=file]),html.ng textarea{background:#1a140e!important;color:#f1e8d6!important;border:1px solid #7b6a4c!important;border-radius:5px!important}html.ng #gate{background:linear-gradient(#120c0722,#120c07aa 60%,#120c07ee),#120c07 url(assets/menu.jpg) center top/100% auto no-repeat!important}html.ng #gate>div{border-image-source:url(assets/nu/ui2_bacheca.webp)!important}html.ng input::placeholder,html.ng textarea::placeholder{color:#a89878}";document.head.append(e)}
function ngVia(){ngLoad();UIG();if(NGC)new MutationObserver(l=>{if(l.some(m=>[...m.addedNodes].some(n=>n.tagName==='STYLE'&&!n.dataset.ui)))UIG()}).observe(document.head,{childList:true})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ngVia);else ngVia();
/* GRAFICA NUOVA fine (il resto sono agganci nei punti dove si disegna) */
