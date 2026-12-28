// Questo codice sta in tools/sw_codice.js, uguale in tutti i canali: si cambia lì e si rilancia tools/patch_carica.py. H sono le impronte dei file (tools/copia.py).
// Ogni canale usa e pulisce solo la sua copia. La cartella principale contiene anche /alpha/ e /beta/: il suo sw non li tocca,
// e i file di un canale finiti per sbaglio nella copia di un altro (vecchie schermate comprese) si cancellano all'attivazione.
const QUI=new URL('./',self.location).pathname,MIO=p=>p.startsWith(QUI)&&!/^(alpha|beta)\//.test(p.slice(QUI.length));
const RAD=QUI.replace(/(alpha|beta)\/$/,''),CASA=k=>k.startsWith('encusen-alpha-')?RAD+'alpha/':k.startsWith('encusen-beta-')?RAD+'beta/':RAD;
const impronta=async r=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',await r.clone().arrayBuffer())).subarray(0,6)].map(x=>x.toString(16).padStart(2,'0')).join('');
let pronta=0,nuovi=0,ver='';
// Copia nuova: i file con la stessa impronta si riprendono dalle copie che ci sono già (prima quella iniziata, poi quella di prima, poi gli altri canali), dalla rete vengono solo i file cambiati.
// nuovi = quanti file la pagina aperta può aver già preso, diversi, dalla copia di prima di questo canale. Quelli che prima non c'erano le arrivano dalla rete e non contano.
async function installa(){const c=await caches.open(C),k=await caches.keys(),mie=k.filter(x=>x.startsWith(P)&&x!==C).reverse(),v=await Promise.all([C,...mie,...k.filter(x=>!x.startsWith(P)&&x.startsWith('encusen-'))].map(async x=>[x,await caches.open(x)]));
const prendi=async(f,come)=>{const r=await fetch(f,come);if(!r.ok)throw new Error(f+' '+r.status);return r};
const uno=async f=>{let h=H.n===C.slice(P.length)&&H[f],da='',r;
if(h){for(const[x,o]of v){r=await o.match(CASA(x)+f);if(r&&await impronta(r)===h){da=x;break}}
if(!da){r=await prendi(f);if(await impronta(r)!==h)r=await prendi(f,{cache:'reload'})}}
else{r=await prendi(f,{cache:/\.js$/.test(f)?'no-cache':'default'});h=await impronta(r)}// online.js, e tutti i file se le impronte non sono di questa copia
if(da!==C)await c.put(f,r);
if(!mie.includes(da))for(const[x,o]of v)if(mie.includes(x)){const q=await o.match(CASA(x)+f);if(q&&await impronta(q)!==h)nuovi++;if(q)break}};
const pag=async()=>{const r=await prendi('./',{cache:'no-cache'}),t=await r.clone().text();ver=((/APP_VERSION='([^']+)'/.exec(t)||[])[1]||'')+'/'+((/BETA_N=(\d+)/.exec(t)||[])[1]||'');await c.put('index.html',r)};
const l=F.filter(f=>f!=='./'&&f!=='index.html'),fila=async()=>{while(l.length)await uno(l.shift())};await Promise.all([pag(),...Array.from({length:6},fila)]);pronta=Date.now()}
// Si racconta alla pagina aperta che versione c'è e quanti file sono cambiati: tools/carica.js decide se ricaricare. attiva: 0 = copia completa, 1 = in uso.
const racconta=attiva=>self.clients.matchAll({type:'window',includeUncontrolled:true}).then(l=>{for(const w of l)if(MIO(new URL(w.url).pathname))w.postMessage({copia:C,ver,cambiati:nuovi,attiva})});
// Se il cambio arriva mentre la pagina sta ancora chiedendo file alla copia di prima, Chrome lascia la copia nuova in attesa fino all'apertura dopo (riprodotto 8 volte su 9).
// Perciò si aspetta che la pagina dica «usa», quando ha finito di caricare; dopo otto secondi si cambia comunque (pagine di prima, che non sanno dirlo).
let usa;const via=new Promise(k=>{usa=k});self.addEventListener('message',e=>{if(e.data==='usa')usa()});
self.addEventListener('install',e=>{e.waitUntil(installa().then(()=>racconta(0)).then(()=>self.registration.active?Promise.race([via,new Promise(k=>setTimeout(k,8000))]):0).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith(P)&&x!==C).map(x=>caches.delete(x)))).then(()=>caches.keys()).then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.open(x).then(c=>c.keys().then(q=>Promise.all(q.filter(y=>MIO(new URL(y.url).pathname)).map(y=>c.delete(y)))))))).then(()=>self.clients.claim())
.then(()=>racconta(1)))});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||e.request.url.includes('version.json'))return;const U=new URL(e.request.url);if(U.origin===location.origin&&!MIO(U.pathname))return;
// La pagina si prende sempre dalla rete (cosi' la beta si aggiorna da sola); la copia in cache serve solo senza rete, oppure se è stata scaricata in questo momento.
if(e.request.mode==='navigate'||(U.origin===location.origin&&/\/(index\.html)?$/.test(U.pathname))){if(Date.now()-pronta<15e3){e.respondWith(caches.open(C).then(c=>c.match('index.html')).then(r=>r||fetch(e.request)));return}
let salva;const rete=fetch(U.origin+U.pathname,{cache:'no-cache'}).then(n=>{if(!n.ok)throw 0;const cp=n.clone();salva=caches.open(C).then(c=>c.put('index.html',cp));return n});
// Oltre i 5 secondi si apre la copia salvata, ma quella nuova si finisce di scaricare: vale dall'apertura dopo.
e.waitUntil(rete.then(()=>salva).catch(()=>{}));e.respondWith(Promise.race([rete,new Promise((_,j)=>setTimeout(j,5000))]).catch(()=>caches.open(C).then(c=>c.match('index.html')).then(v=>v||rete)));return}
e.respondWith(caches.open(C).then(c=>c.match(e.request,{ignoreSearch:true})).then(r=>r||fetch(e.request).then(n=>{if(n.ok&&new URL(e.request.url).origin===location.origin){const cp=n.clone();caches.open(C).then(c=>c.put(e.request,cp))}return n}).catch(()=>caches.open(C).then(c=>c.match('index.html')))))});
