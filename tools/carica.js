/* CARICA inizio — una sola schermata di caricamento per volta (Carlo, 28/12/2026: «a volte il gioco si carica 2 volte»). Blocco gestito da tools/patch_carica.py.
   Prima la pagina, già nuova, si ricaricava appena finiva di scaricarsi la copia senza rete: seconda schermata a ogni versione, e anche passando dalla RELEASE alla BETA.
   Ora sw.js dice se i disegni sono cambiati. Alla prima apertura di una versione (la copia salvata, KP+'copia', è di un'altra) si aspetta la risposta sulla schermata iniziale, al massimo nove secondi:
   se non è cambiato niente si va al menu, se no si ricarica lì, con la barra che riparte da dov'era (CAR.da). Più tardi si ricarica solo dal menu, se nessuno lo ha ancora toccato, e senza schermata (CAR.salta): mai in partita, in una stanza o mentre si sceglie qualcosa. */
const CAR=window.CARICA||{};
/* «Gioca», «Riprendi» e missioni toccati mentre la grafica sta ancora arrivando: partono da soli appena è pronta. Un altro tocco annulla */
const attendi=f=>{toast('Sto caricando la grafica…');clearInterval(attendi.k);attendi.k=setInterval(()=>{if(!pronti())return;clearInterval(attendi.k);if(!running&&NET.role==='local')f()},100)};
addEventListener('pointerdown',()=>clearInterval(attendi.k),true);
{const sp=$('#splash'),bi=$('#lbi'),nt=sp.querySelector('small'),t0=performance.now(),da=CAR.da||0,ATT=9e3;let done=false,agg=0,visto=0,tocco=0,bar=da;const IO=APP_VERSION+'/'+BETA_N;
 const ses=(k,v)=>{try{return v===undefined?sessionStorage.getItem(KP+k):sessionStorage.setItem(KP+k,v)}catch(e){return null}};
 const fin=()=>{if(done)return;done=true;if(NGON&&VG.sup())setTimeout(()=>VG.need(()=>{}),500);bi.style.width='100%';sp.classList.add('out');setTimeout(()=>sp.remove(),700)};
 const attesa=()=>agg&&performance.now()<ATT;
 const tick=()=>{if(done)return;const at=attesa(),f=Math.min(da?1:(performance.now()-t0)/1800,pronti()?1:quota(),at?.92:1);if(at)nt.textContent='Aggiorno il gioco…';
  bar=Math.max(bar,f);bi.style.width=(bar*100)+'%';if(f>=1)setTimeout(()=>attesa()?tick():fin(),da?60:350);else requestAnimationFrame(tick)};
 if(CAR.salta){fin();sp.remove()}else{const im=sp.querySelector('img');if(im.complete)requestAnimationFrame(tick);else{im.onload=()=>requestAnimationFrame(tick);im.onerror=fin}sp.addEventListener('click',()=>{if(!attesa())fin()})}
 /* copia senza rete e versioni nuove (sw.js) */
 if("serviceWorker" in navigator&&location.protocol==="https:"){const SW=navigator.serviceWorker,mio=!!SW.controller&&SW.controller.scriptURL===new URL('sw.js',location.href).href;
  const copia=v=>{try{return v?localStorage.setItem(KP+'copia',v):localStorage.getItem(KP+'copia')}catch(e){return IO}};if(mio&&!da&&copia()!==IO)agg=1;
  for(const e of['pointerdown','keydown'])addEventListener(e,()=>{if(done)tocco=1},true);
  /* la copia nuova w si mette in uso solo quando la pagina non sta caricando niente da mezzo secondo (perché: sw.js) */
  let ult=0;try{new PerformanceObserver(()=>{ult=performance.now()}).observe({type:'resource'})}catch(e){}
  const quiete=w=>{const k=setInterval(()=>{if(document.readyState!=='complete'||!pronti()||performance.now()-ult<500)return;clearInterval(k);w.postMessage('usa')},100)};
  /* d: ciò che racconta sw.js, {ver, cambiati, attiva}: se è tutto come nella pagina basta che la copia sia completa, se no si aspetta che sia in uso; null se è di una versione che non lo sa dire */
  const arriva=d=>{if(d)copia(d.ver);if(visto||!mio)return;visto=1;agg=0;if(d&&d.ver===IO&&!d.cambiati)return;
   if(Date.now()-(+ses('ric')||0)<3e5)return; /* mai due volte di fila, anche se il sito ridà per un po' la versione di prima */
   if(done&&(tocco||$('#menu').hidden||NET.role!=='local'))return;
   ses('ric',Date.now());if(!done)ses('barra',Math.max(.05,bar).toFixed(3));location.reload()};
  SW.addEventListener('message',e=>{const d=e.data;if(!d||!d.copia)return;if(!d.attiva&&mio)quiete(e.source);if(d.attiva||d.ver===IO&&!d.cambiati)arriva(d)});SW.addEventListener('controllerchange',()=>setTimeout(arriva,1500,null));
  /* n: la copia nuova che si sta installando. Se fallisce, o se resta pronta ma in attesa (succede di rado), la schermata non aspetta oltre: servirà dall'apertura dopo */
  SW.register("sw.js",{updateViaCache:"none"}).then(r=>{const w=()=>{const n=r.installing;if(!n||!mio||visto)return;agg=1;n.addEventListener('statechange',()=>{if(n.state==='redundant')agg=0;else if(n.state==='installed')setTimeout(()=>{if(n.state==='installed')agg=0},2e3)})};
   r.addEventListener('updatefound',w);w();return r.update().then(()=>{if(r.installing||r.waiting)return;agg=0;if(mio)copia(IO)})}).catch(()=>{agg=0})}}
/* CARICA fine */
