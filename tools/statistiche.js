/* STATISTICHE inizio — numeri anonimi: codice casuale del dispositivo, nessun dato personale. Blocco gestito da tools/patch_statistiche.py: modifica tools/statistiche.js e rilancia lo script.
   Eventi (server/schema4.sql): STAT('avvio'), STAT('inizio',tipo), STAT('fine',esito). Se cambiano i dati mandati va aggiornata la pagina privacy/.
   Partita (server/schema6.sql): una riga sola per ogni partita, aggiornata mentre si gioca con minuti, epoca, abitanti ed esito. Se l'app viene chiusa resta l'ultimo stato, cioè il punto
   in cui si è smesso. Il codice è MID in singolo (resta uguale nei salvataggi) e il codice della stanza con gli amici (resta uguale quando si rientra). */
const STAT=(()=>{const U='https://utbttuexxugelfqkjfjo.supabase.co/rest/v1/rpc/',K='sb_publishable_mP-dP47ggS1FxtHOGzt9kQ_7CkCsKzh',QK='enc-statq',DK='enc-statid',PK='enc-statp';
 const off=navigator.webdriver||/[?&]nostat/.test(location.search);let dev='';
 try{dev=localStorage.getItem(DK)||'';if(!/^[a-z0-9]{8,40}$/.test(dev)){const a=new Uint8Array(12);(window.crypto&&crypto.getRandomValues)?crypto.getRandomValues(a):a.forEach((_,i)=>a[i]=Math.random()*256);dev=Array.from(a,b=>(b%36).toString(36)).join('')+Date.now().toString(36);localStorage.setItem(DK,dev)}}catch(e){dev=''}
 const ua=navigator.userAgent||'',pl=(window.EncusenApp||location.protocol==='file:')?'apk':/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1)?'iphone':/Android/.test(ua)?'android':'pc';
 const ch=CH||'stabile',ver=APP_VERSION+(CH?'.'+BETA_N:'');
 const leggi=k=>{try{const v=JSON.parse(localStorage.getItem(k));return Array.isArray(v)?v:[]}catch(e){return[]}},scrivi=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
 /* coda: senza rete i dati aspettano qui. Voci {f: funzione, b: dati, i: numero}; quelle senza f vengono dalle versioni vecchie */
 const post=x=>fetch(U+(x.f||'stat_log'),{method:'POST',keepalive:true,headers:{apikey:K,Authorization:'Bearer '+K,'Content-Type':'application/json'},body:JSON.stringify(x.b||x)}).then(r=>{if(r.status>=500||r.status===429||r.status===408)throw 0});
 let busy=false,num=0;
 async function flush(){if(busy)return;busy=true;try{let v=leggi(QK);while(v.length){const x=v[0],t=JSON.stringify(x);await post(x);v=leggi(QK);const i=v.findIndex(y=>JSON.stringify(y)===t);if(i>=0)v.splice(i,1);scrivi(QK,v)}}catch(e){}busy=false}
 function metti(f,b,subito){const x={f,b,i:Date.now()+'.'+(++num)};let v=leggi(QK);if(f==='stat_partita')v=v.filter(y=>!(y.f===f&&y.b.p_id===b.p_id));v.push(x);scrivi(QK,v.slice(-30));
  if(subito&&busy)post(x).catch(()=>{});else flush()}
 const evento=(ev,info)=>metti('stat_log',{p_dev:dev,p_ev:ev,p_ch:ch,p_ver:ver,p_pl:pl,p_info:info||null});
 /* P = partita in corso. In PK le ultime 12 [codice, tipo, secondi, cadute, esito], per continuare il conto di una partita ripresa */
 let P=null,tl=0;const ora=()=>performance.now(),nota=id=>leggi(PK).find(x=>x[0]===id);
 const poi=s=>[60,120,180,300,480,720].find(x=>x>s)||(Math.floor(s/300)+1)*300;
 function manda(subito){if(!P||!P.id)return;P.ul=P.sec;P.pr=poi(P.sec);scrivi(PK,leggi(PK).filter(x=>x[0]!==P.id).concat([[P.id,P.tipo,Math.round(P.sec),P.cad,P.es||0]]).slice(-12));
  metti('stat_partita',{p_dev:dev,p_id:P.id,p_tipo:P.tipo,p_sec:Math.round(P.sec),p_es:P.es||null,p_ch:ch,p_ver:ver,p_pl:pl,p_dk:P.dk,p_ep:P.ep,p_ab:P.ab,p_cad:P.cad},subito)}
 function stato(){const me=players[ME];if(!me)return;if(NET.role!=='local'&&P.tipo==='pc')P.tipo='amici';P.dk=P.tipo==='pc'?curDiff:null;P.ep=me.age;P.ab=popOf(ME)}
 function chiudi(es){if(P&&!P.id&&players.length)apriId();if(P&&P.id){P.es=es;manda()}P=null}
 /* a.nuova: partita appena iniziata; se no è ripresa da un salvataggio, da un traguardo della Forgia o rientrando con il codice */
 function apri(tipo,nuova){if(P)chiudi('uscita');P={id:'',tipo,nuova,sec:0,cad:0,es:null,ul:0,pr:0,giu:''}}
 function apriId(){let id=NET.role!=='local'?'m'+NET.code:MID;const o=nota(id);
  if(o&&!o[4]||o&&!/^(vittoria|sconfitta)$/.test(o[4])){P.tipo=o[1];P.sec=o[2]||0;P.cad=o[3]||0;P.nuova=false}
  else if(o){id+='-'+Date.now().toString(36).slice(-6);P.tipo=o[1];P.nuova=true}/* già vinta o persa: è un altro tentativo */
  else if(!P.nuova){if(P.tipo==='amici')P.nuova=true;else{P.sec=Math.round(now);P.tipo=FG.on?'forgia':typeof RZ!=='undefined'&&RZ.on?(RZ.snap().m?'forgia':'resistenza'):'pc'}}
  P.id=id;stato();if(P.nuova)evento('inizio',P.tipo);manda()}
 const visto=q=>{const e=document.querySelector(q);return!!e&&!e.hidden};
 if(!off&&dev){
  /* un errore qui non deve mai fermare il gioco */
  const sicuro=f=>()=>{try{f()}catch(e){console.warn('statistiche',e)}};
  setInterval(sicuro(()=>{const t=ora(),d=Math.min(2,(t-tl)/1000);tl=t;if(!P)return;
   /* tornati al menu: usciti, o rimasti fuori perché la rete è caduta (rete) o un amico mancava (attesa) */
   if(visto('#menu')){chiudi(P.giu||'uscita');return}
   if(!players.length)return;if(!P.id)apriId();
   const g=visto('#mpLost')?'rete':visto('#mpWait')?'attesa':'';if(g&&!P.giu)P.cad++;P.giu=g&&P.giu==='rete'?'rete':g;
   if(running&&!over&&!document.hidden)P.sec+=d;stato();if(P.sec>=P.pr)manda()}),1000);
  document.addEventListener('visibilitychange',sicuro(()=>{if(document.hidden&&P&&P.id&&P.sec-P.ul>=5)manda(true)}))}
 return function(ev,info){if(off||!dev)return;try{
  if(ev==='inizio')apri(info,true);else if(ev==='ripresa'||ev==='rientro')apri(info||'pc',false);else if(ev==='esci')chiudi(info);
  else{if(ev==='fine')chiudi(info);evento(ev,info)}}catch(e){console.warn('statistiche',e)}};
})();
STAT('avvio',(matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone||window.EncusenApp||location.protocol==='file:'?'installata':'browser');
/* STATISTICHE fine */
