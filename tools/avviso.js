/* AVVISO inizio — «Nuova versione disponibile»: si controlla all'apertura, a fine partita e quando si torna su una pagina rimasta aperta (gioco nella schermata Home, scheda in sottofondo), che da sola terrebbe la versione vecchia.
   Compare solo nel menu, mai in partita né in una stanza con gli amici: in partita basta una scritta, una volta sola. Blocco gestito da tools/patch_carica.py */
let updInfo=null,updQ=0,updD=0;
const updLib=()=>!$('#menu').hidden&&NET.role==='local';
function updMostra(){if(!updInfo)return;$('#upd').hidden=!updLib();if($('#menu').hidden&&!updD){updD=1;toast('C\'è una versione nuova: la installi quando torni al menu')}}
setInterval(updMostra,1500);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&Date.now()-updQ>6e4)checkUpdate()});addEventListener('pageshow',e=>{if(e.persisted)checkUpdate()});
function checkUpdate(){if(!/^https?:|^file:/.test(location.protocol))return;updQ=Date.now();fetch(UPDATE_URL+'?t='+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.json():null).then(j=>{if(!j||!j.version)return;if(!verGt(String(j.version),APP_VERSION)&&!(BETA&&String(j.version)===APP_VERSION&&(j.build|0)>BETA_N))return;j.version=String(j.version)+(BETA&&j.build?' '+CH+' '+j.build:'');try{if(localStorage.getItem(KP+'skip')===j.version&&!j.required)return}catch(e){}updInfo=j;$('#updT').textContent='Nuova versione '+j.version+' disponibile'+(j.note?': '+j.note:'');updMostra()}).catch(()=>{})}
/* «Installa»: prima si completa la copia nuova (sw.js scarica solo i file cambiati), poi si ricarica una volta sola, già con tutto nuovo */
$('#updGo').onclick=async()=>{if(!updInfo)return;const j=updInfo;updInfo=null;if(window.EncusenApp&&j.apk){window.EncusenApp.openUrl(j.apk);$('#upd').hidden=true;return}
 $('#updT').textContent='Scarico la versione nuova…';$('#updGo').hidden=$('#updNo').hidden=true;const max=t=>new Promise(k=>setTimeout(k,t));
 try{const r=await navigator.serviceWorker.getRegistration();await Promise.race([r.update(),max(8e3)]);const w=r.installing||r.waiting;
  if(w)await Promise.race([new Promise(k=>w.addEventListener('statechange',()=>{if(w.state==='activated'||w.state==='redundant')k()})),max(6e4)])}catch(e){}
 if(updLib())location.reload();else{$('#upd').hidden=true;$('#updGo').hidden=$('#updNo').hidden=false}};
$('#updNo').onclick=()=>{try{localStorage.setItem(KP+'skip',updInfo.version)}catch(e){}updInfo=null;$('#upd').hidden=true};
/* AVVISO fine */
