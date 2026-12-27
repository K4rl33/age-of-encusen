/* SCHERMO inizio — la pagina non si ingrandisce, e se succede si torna sempre indietro (Carlo, 27/12/2026: «spariscono i numeri in alto e non si possono
   fare più villici», «il mio amico ha ancora problemi con lo zoom (iphone)»).
   Blocco gestito da tools/patch_schermo.py: modifica tools/schermo.js e rilancia lo script.
   iPhone, Samsung Internet e Chrome con lo zoom forzato non rispettano user-scalable=no: due dita ingrandivano la PAGINA e i numeri finivano fuori.
   1) Le regole touch-action stanno su OGNI elemento: Safari, dentro un riquadro che scorre (menu, pausa), non guarda più quelle di html.
   2) preventDefault ferma chi non le rispetta, ma non quando uno scorrimento è già cominciato.
   3) Pagina già ingrandita (l'iPhone la ripresenta così anche dopo un ricaricamento): le due dita tornano libere, si prova a rimetterla a posto da soli
      e, se non basta, compare «Torna alla misura normale».
   Le due dita sulla mappa ingrandiscono il GIOCO con gli eventi pointer, che restano come prima. */
{const V=window.visualViewport,larga=()=>!!V&&V.scale>1.01,f=e=>{if(!larga()&&e.cancelable&&(!e.touches||e.touches.length>1))e.preventDefault()};
for(const k of['touchstart','touchmove','gesturestart','gesturechange'])document.addEventListener(k,f,{passive:false});
/* su iPhone innerWidth e innerHeight si rimpiccioliscono con la pagina ingrandita: la mappa rifatta in quel momento veniva di misura sbagliata */
if(V)for(const[k,q]of[['innerWidth','width'],['innerHeight','height']]){const d=Object.getOwnPropertyDescriptor(window,k);
 if(d&&d.get&&d.configurable)Object.defineProperty(window,k,{configurable:true,enumerable:true,set:d.set,get:()=>larga()?Math.round(V[q]*V.scale):d.get.call(window)})}
const M=document.querySelector('meta[name=viewport]');
if(V&&M&&navigator.maxTouchPoints>0){const D=document.documentElement,M0=M.content,MB='width=device-width,initial-scale=1,viewport-fit=cover,';
 let on=false,dita=0,provato=false,tm=0;
 const st=document.createElement('style');st.textContent=`html.ingr,html.ingr *{touch-action:pan-x pan-y pinch-zoom!important}html.ingr #g,html.ingr #mini,html.ingr #dock{touch-action:pinch-zoom!important}
#ingr{position:fixed;left:0;top:0;width:100vw;z-index:999;transform-origin:0 0;pointer-events:none;display:flex;justify-content:center;padding:calc(12px + env(safe-area-inset-top)) 12px 0;box-sizing:border-box}
#ingr div{pointer-events:auto;background:#241a11;border:2px solid var(--mus);border-radius:14px;padding:12px 14px;text-align:center;max-width:340px;box-shadow:0 8px 30px #000a}
#ingr b,#ingr small{display:block}#ingr small{margin-top:8px;font-size:13px}#ingr .go{margin-top:8px;min-height:46px;padding:8px 16px;font-size:16px;width:100%}
#ingr.man .go{display:none}#ingr.man small{font-size:15px;font-weight:700}
#ingrT{position:fixed;width:2px;height:2px;padding:0;border:0;opacity:0;font-size:16px;pointer-events:none}`;document.head.append(st);
 const S=document.createElement('div');S.id='ingr';S.hidden=true;S.innerHTML='<div role="alert"><b>La pagina si è ingrandita</b><button class="go" type="button">Torna alla misura normale</button><small>Per rimpicciolirla puoi anche avvicinare due dita sullo schermo.</small></div>';document.body.append(S);
 const posa=()=>{if(on)S.style.transform='translate('+V.offsetLeft+'px,'+V.offsetTop+'px) scale('+1/V.scale+')'};
 /* gli iPhone più recenti: se la misura minima sale fino a quella di adesso e poi scende, la pagina la segue */
 const daSola=()=>{const c=V.scale;M.content=MB+'minimum-scale='+c+',maximum-scale='+c;setTimeout(()=>{M.content=M0},50)};
 /* tutti gli altri: Safari porta a misura normale la pagina quando si entra in una casella da 16 px che non si vede. Senza tastiera, e solo da un tocco */
 const tocco=()=>{const t=document.createElement('input');t.id='ingrT';t.type='text';t.inputMode='none';t.tabIndex=-1;t.setAttribute('aria-hidden','true');
  t.style[V.offsetLeft>1?'left':'right']=0;t.style[V.offsetTop>1?'top':'bottom']=0;document.body.append(t);M.content=MB+'maximum-scale=1,user-scalable=yes';t.focus();
  setTimeout(()=>{t.blur();t.remove();M.content=M0;if(larga()){daSola();S.classList.add('man')}},600)};
 const vedi=()=>{clearTimeout(tm);if(!larga()){if(on){on=false;D.classList.remove('ingr');S.classList.remove('man');S.hidden=true;dispatchEvent(new Event('resize'))}return}
  if(!on){on=true;provato=false;D.classList.add('ingr')}posa();if(dita)return;
  tm=setTimeout(()=>{if(!larga())return vedi();if(provato){S.hidden=false;return}provato=true;daSola();tm=setTimeout(vedi,250)},200)};
 S.querySelector('button').onclick=tocco;
 for(const k of['touchstart','touchend','touchcancel'])document.addEventListener(k,e=>{dita=e.touches.length;if(!dita)vedi()},{passive:true,capture:true});
 V.addEventListener('resize',vedi);V.addEventListener('scroll',posa);vedi()}}
/* SCHERMO fine */
