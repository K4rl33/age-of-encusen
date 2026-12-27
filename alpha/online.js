/* Encüsen: Anvil of Heroes — profili online (Supabase). Nessuna chiave segreta qui: quella sotto è pubblica per natura.
   Il gioco parla con questo file tramite window.ENC (creato in index.html) e window.ONL (creato qui). */
(function(){
'use strict';
const U='https://utbttuexxugelfqkjfjo.supabase.co',K='sb_publishable_mP-dP47ggS1FxtHOGzt9kQ_7CkCsKzh';
const E=window.ENC;if(!E)return;
const KP=E.KP,SK=KP+'sess',PK=KP+'pend',VK=KP+'pkce',BK=KP+'prof_local',LK=KP+'legato',MK=KP+'unione'; /* LK: account a cui è legato questo dispositivo; MK: progressi ancora da unire */
const APP=!!window.EncusenApp||location.protocol==='file:';
/* le app Android prima della 1.9 non sanno tornare dal browser dopo l'accesso: lì si chiede di aggiornare */
const VECCHIA=!!window.EncusenApp&&(()=>{try{return !(+EncusenApp.guscio()>=2)}catch(e){return true}})();
/* RIS: canale riservato, si entra solo con un account in elenco (dal 25/12 solo l'alpha: in beta l'account è facoltativo e aperto a tutti, deciso da Carlo).
   MAIL: accesso con email, da accendere per tutti quando Supabase ha un servizio di posta (SMTP): senza, le mail non partono */
const RIS=E.CH==='alpha',MAIL=E.CH==='alpha';
const HOME=location.protocol==='https:'?location.origin+location.pathname:'https://k4rl33.github.io/age-of-encusen/';
const ls={g:k=>{try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},s:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}},d:k=>{try{localStorage.removeItem(k)}catch(e){}}};
let S=ls.g(SK),busy=false,softT=0,lastSoft='',step='';
const MSG={non_basta:'Non hai abbastanza gloria o vittorie',troppo_presto:'',non_valido:'Operazione non valida',codice_non_valido:'Codice non valido o già usato',non_tuo:'Questa carta non è tua',troppi_eroi:'Hai già creato troppi eroi',troppi_punti:'Troppi punti assegnati',foto_troppo_grande:'Foto troppo grande',gia_aperto:null,troppe_unioni:'Hai già unito troppi dispositivi'};
const on=()=>!!(S&&S.refresh_token);
const umd=(j,k)=>{const m=j&&j.user&&j.user.user_metadata;return m&&typeof m[k]==='string'?m[k]:''};
function setS(j){if(j&&j.access_token){S={access_token:j.access_token,refresh_token:j.refresh_token,exp:Date.now()+((j.expires_in||3600)-60)*1000,email:(j.user&&j.user.email)||(S&&S.email)||'',name:umd(j,'full_name')||umd(j,'name')||(S&&S.name)||'',pic:umd(j,'avatar_url')||umd(j,'picture')||(S&&S.pic)||''};ls.s(SK,S)}else{S=null;ls.d(SK)}}
async function http(path,body,tok){const r=await fetch(U+path,{method:'POST',headers:Object.assign({apikey:K,'Content-Type':'application/json'},tok?{Authorization:'Bearer '+tok}:{}),body:JSON.stringify(body||{})});let j=null;try{j=await r.json()}catch(e){}if(!r.ok){const m=(j&&(j.message||j.msg||j.error_description||j.error_code||j.error))||('errore '+r.status);const er=new Error(m);er.status=r.status;throw er}return j}
let refP=null;
async function token(){if(!on())throw new Error('non_autenticato');if(S.access_token&&Date.now()<S.exp)return S.access_token;
 if(!refP)refP=http('/auth/v1/token?grant_type=refresh_token',{refresh_token:S.refresh_token}).then(j=>{setS(j)},e=>{if(e.status===400||e.status===401||e.status===403){setS(null);ui();gate()}throw e}).finally(()=>{refP=null});
 await refP;if(!on())throw new Error('non_autenticato');return S.access_token}
async function rpc(fn,args){return http('/rest/v1/rpc/'+fn,args||{},await token())}
const pend=()=>{const p=ls.g(PK);return p&&typeof p==='object'?p:{w:0,l:0}};

/* stato del server -> profilo del gioco */
function apply(st,first){if(!st||!st.profile)return;const p=st.profile,P=E.P,q=pend();
 if(first&&p.soft&&typeof p.soft==='object')for(const k of ['xp','lvl','streak','loss','day','mis','chest','chestOpened','bonusDay','supply','active','fg','rz','ric'])if(p.soft[k]!==undefined)P[k]=p.soft[k];
 if(!(p.soft&&p.soft.ric))P.ricv=0;if(p.lvl_paid)lvl.paid=p.lvl_paid;P.wins=p.wins+q.w;P.glory=p.glory+q.w;P.spent=p.spent;P.adm=!!p.admin;
 P.cards={};for(const n of p.legends||[])P.cards[n]=true;if(P.fg&&typeof P.fg==='object')for(const n in P.fg)if(P.fg[n]&&P.fg[n].done&&+n>=0&&+n<7)P.cards[n]=true;
 P.heroes=(st.heroes||[]).map(h=>{const c=E.cleanHero(h,true);if(c&&h.extra&&(h.extra.img||h.extra.desc))ls.s(KP+'hx_'+c.id,{img:h.extra.img,desc:h.extra.desc,mine:1});return c}).filter(Boolean);
 if(!P.active||typeof P.active!=='object')P.active={};const ids=new Set(P.heroes.map(h=>h.id));
 for(const k in P.active){const a=P.active[k];if(a==='base'?!P.cards[k]:!ids.has(a))delete P.active[k]}
 for(const h of P.heroes)if(!P.active[h.civ])P.active[h.civ]=h.id;
 E.store();E.redraw();try{chip()}catch(e){}}
const softOf=()=>{const P=E.P,o={};for(const k of ['xp','lvl','streak','loss','day','mis','chest','chestOpened','bonusDay','supply','active','fg','rz','ric'])if(P[k]!==undefined)o[k]=P[k];return o};
function dirty(){if(!on())return;clearTimeout(softT);softT=setTimeout(pushSoft,4000)}
async function pushSoft(){if(!on())return;const s=JSON.stringify(softOf());if(s===lastSoft)return;try{await rpc('save_soft',{p_soft:JSON.parse(s)});lastSoft=s}catch(e){}}

/* primo collegamento dopo l'accesso.
   - account nuovo: carica i progressi di questo dispositivo;
   - account già usato altrove: i progressi fatti qui prima dell'accesso si sommano a quelli online, una volta sola;
   - dispositivo già legato a un altro account: qui c'è la copia dell'altro profilo, quindi non si carica. */
const extraOf=P=>{const ex={};for(const h of P.heroes||[]){const x=ls.g(KP+'hx_'+h.id);if(x&&(x.img||x.desc))ex[h.id]={img:x.img,desc:x.desc}}return ex};
const vuoto=P=>!(P.wins||P.glory||P.xp||(P.lvl||1)>1||(P.heroes||[]).length||Object.keys(P.cards||{}).length||Object.keys(P.fg||{}).length||P.rz);
function azzera(){const P=E.P;for(const k of ['fg','rz','chestOpened','ric','ricv'])delete P[k];Object.assign(P,{wins:0,glory:0,spent:0,cards:{},heroes:[],active:{},xp:0,lvl:1,streak:0,loss:{},day:'',mis:[],chest:false,bonusDay:'',supply:null,adm:false});ls.d(PK)}
/* dati non critici di due dispositivi: livello più alto, leggende compiute da entrambi, record migliore; per il resto vale l'online */
function uniSoft(on1,qui){const o=Object.assign({},on1||{}),q=qui||{},n=x=>+x||0;
 if(n(q.lvl)>n(o.lvl)||(n(q.lvl)===n(o.lvl)&&n(q.xp)>n(o.xp))){o.lvl=q.lvl;o.xp=q.xp}
 o.active=Object.assign({},q.active,o.active);if(Array.isArray(o.ric))o.ric=[...new Set(o.ric.concat(q.ric||[]))].slice(-200);
 const f=Object.assign({},o.fg);for(const k in q.fg||{}){const a=f[k],b=q.fg[k];if(!b||!b.done)continue;f[k]=a&&a.done?{done:1,at:Math.min(a.at||1e15,b.at||1e15),best:Math.min(a.best||1e9,b.best||1e9),runs:Math.max(n(a.runs),n(b.runs))}:b}o.fg=f;
 if(q.rz&&(!o.rz||q.rz.w>o.rz.w||(q.rz.w===o.rz.w&&q.rz.k>o.rz.k)))o.rz=q.rz;
 return o}
/* manda i progressi messi da parte; se la rete cade restano in MK e si riprova al prossimo avvio (stessa chiave: non contano due volte) */
async function unisci(st){const m=ls.g(MK);if(!m||m.email!==S.email)return null;
 try{const r=await rpc('merge_local',{p_key:m.key,p_prof:m.prof,p_extra:m.ex,p_soft:uniSoft(st.profile.soft,m.prof)});ls.d(MK);return r}
 catch(e){if(e.message==='troppe_unioni'){ls.d(MK);E.toast(MSG.troppe_unioni)}return null}}
async function link(){let st=await rpc('get_state');const lg=ls.g(LK),altro=!!lg&&lg!==S.email;
 if(altro)azzera();
 if(!st.profile.migrated){const P=JSON.parse(JSON.stringify(E.P));st=await rpc('migrate_local',{p_prof:P,p_extra:extraOf(P)});ls.s(LK,S.email);apply(st,false);E.toast('Progressi salvati online')}
 else{if(!lg&&!vuoto(E.P)&&!ls.g(MK)){const P=JSON.parse(JSON.stringify(E.P));ls.s(BK,P);
   ls.s(MK,{key:'u'+Array.from(crypto.getRandomValues(new Uint8Array(12)),x=>x.toString(16).padStart(2,'0')).join(''),email:S.email,prof:P,ex:extraOf(P)})}
  ls.s(LK,S.email);const u=await unisci(st);apply(u||st,true);
  E.toast(u?'Progressi di questo dispositivo uniti al tuo profilo':ls.g(MK)?'Profilo caricato: unisco i progressi di qui appena possibile':'Progressi caricati dal tuo profilo')}
 lastSoft='';dirty();flush()}
/* aggiornamento a ogni avvio */
async function sync(){if(!on())return;if(!ls.g(LK)&&S.email)ls.s(LK,S.email);
 try{if(ls.g(MK))await pushSoft();const st=await rpc('get_state'),u=await unisci(st);if(u){apply(u,true);E.toast('Progressi di questo dispositivo uniti al tuo profilo')}else{const m=uniSoft(st.profile.soft,softOf());for(const k of ['lvl','xp','fg','rz','ric'])if(m[k]!==undefined)E.P[k]=m[k];apply(st,false);dirty()}await flush()}catch(e){}ui()}
/* partite finite senza rete: le manda appena può (il server ne accetta una ogni 2 minuti) */
let flT=0;
async function flush(){if(!on())return;const q=pend();if(!q.w&&!q.l){lvl();return}
 try{const win=q.w>0;const st=await rpc('report_match',{p_win:win});if(win)q.w--;else q.l--;ls.s(PK,q);apply(st,false)}catch(e){}
 const r=pend();clearTimeout(flT);if(r.w||r.l)flT=setTimeout(flush,125000);else lvl()}
async function lvl(){if(!on())return;try{const P=E.P;if(P.lvl>(lvl.paid||0)){const st=await rpc('level_reward',{p_lvl:P.lvl});lvl.paid=st.profile.lvl_paid;apply(st,false)}}catch(e){}}
function match(win){if(!on())return;const q=pend();if(win)q.w++;else q.l++;ls.s(PK,q);flush();dirty()}

/* azioni sulle carte: decide il server */
async function act(fn,args,ok){if(busy)return;if(!navigator.onLine){E.toast('Serve la connessione a internet');return}busy=true;
 try{const st=await rpc(fn,args);if(st&&st.profile)apply(st,false);if(ok)ok(st)}
 catch(e){const m=MSG[e.message];if(m!==null)E.toast(m!==undefined?(m||'Riprova tra poco'):(e.message==='non_autenticato'?'Accesso scaduto: entra di nuovo':'Non riesco a contattare il server: riprova'));if(e.message==='non_autenticato')ui()}
 finally{busy=false}}

/* accesso */
const b64u=a=>btoa(String.fromCharCode.apply(null,new Uint8Array(a))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
async function pkce(){const v=b64u(crypto.getRandomValues(new Uint8Array(48)));ls.s(VK,v);return b64u(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(v)))}
async function google(){const ch=await pkce();
 const url=U+'/auth/v1/authorize?provider=google&redirect_to='+encodeURIComponent(APP?'encusen://auth':HOME)+'&code_challenge='+ch+'&code_challenge_method=s256';
 if(APP&&window.EncusenApp&&EncusenApp.openUrl){EncusenApp.openUrl(url);step='wait';ui()}else location.href=url}
async function code(c){const v=ls.g(VK);if(!c||!v)return;ls.d(VK);
 try{setS(await http('/auth/v1/token?grant_type=pkce',{auth_code:c,code_verifier:v}));step='';gate();await link()}catch(e){E.toast(on()?'Accesso fatto, ma non riesco a caricare il profilo: riprova':'Accesso non riuscito: riprova')}ui()}
/* chiamata dall'app Android quando il browser torna con encusen://auth?code=... */
function cb(u){try{const m=String(u).match(/[?&#]code=([^&#]+)/);if(m)code(decodeURIComponent(m[1]));else{step='';ui();E.toast('Accesso annullato')}}catch(e){}}
let mail='';
async function sendMail(x){const v=(x||'').trim().toLowerCase();if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)){E.toast('Scrivi la tua email');return}
 try{const b={email:v,create_user:true};if(APP){b.code_challenge=await pkce();b.code_challenge_method='s256'} /* nell'app il link della mail deve riaprire l'app, non il sito */
  await http('/auth/v1/otp?redirect_to='+encodeURIComponent(APP?'encusen://auth':HOME),b);mail=v;step='code';ui();E.toast('Ti ho mandato una mail')}catch(e){E.toast(e.status===429?'Troppe richieste: riprova tra qualche minuto':'Non riesco a mandare la mail: riprova')}}
async function checkCode(x){const c=(x||'').replace(/\D/g,'');if(c.length<6){E.toast('Scrivi il codice ricevuto');return}
 try{setS(await http('/auth/v1/verify',{type:'email',email:mail,token:c}));step='';gate();await link()}catch(e){E.toast(on()?'Accesso fatto, ma non riesco a caricare il profilo: riprova':'Codice sbagliato o scaduto')}ui()}
async function out(){clearTimeout(softT);await pushSoft();try{await http('/auth/v1/logout',{},S&&S.access_token)}catch(e){}setS(null);step='';ui();gate();E.toast('Sei uscito: i progressi restano salvati online')}

/* elimina account: il server cancella tutto subito; su questo dispositivo resta la copia locale per giocare senza account */
async function elimina(){if(busy)return;if(!navigator.onLine){E.toast('Serve la connessione a internet');return}busy=true;clearTimeout(softT);clearTimeout(flT);
 try{await rpc('delete_account');for(const k of [LK,MK,PK,BK,GK])ls.d(k);const P=E.P;if(P.adm){P.adm=false;P.cards={};P.active={}}E.store();setS(null);step='';lastSoft='';E.redraw();gate();E.toast('Account eliminato')}
 catch(e){E.toast('Non riesco a eliminare l\'account: riprova')}
 finally{busy=false;ui()}}

/* riquadro di accesso: nella scheda Profilo (#onl) e, sui canali riservati, nel cancello (#gate) */
const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const IN='width:100%;box-sizing:border-box;font:16px inherit;border-radius:10px;padding:10px;margin:6px 0;background:#0b1714;color:#fff;border:1px solid #fff4';
function draw(b){const q=s=>b.querySelector(s);
 if(on()&&step==='del'){b.innerHTML='<h2>Elimina account</h2><div class="help">Cancello subito e per sempre da internet: email, vittorie, gloria, carte ed eroi di <b>'+esc(S.email||'questo account')+'</b>. Non si può annullare.<br>Su questo dispositivo restano i progressi per giocare senza account.</div><div class="row"><button class="sec" data-o="back">Annulla</button><button class="sec" data-o="del" style="color:#ff9d8a">Elimina per sempre</button></div>';
  q('[data-o=back]').onclick=()=>{step='';ui()};q('[data-o=del]').onclick=e=>{e.target.disabled=true;elimina()};return}
 if(on()){const p=pend();b.innerHTML='<h2>Profilo online</h2><div class="help">Connesso come <b>'+esc(S.email||'giocatore')+'</b>'+(E.P.adm?' · <b style="color:#ffd76a">profilo speciale</b>':'')+'<br>'+(p.w||p.l?'Partite da inviare: '+(p.w+p.l):'Progressi salvati online ✓')+'</div><div class="row"><button class="sec" data-o="out">Esci</button><button class="sec" data-o="del">Elimina account</button></div>';q('[data-o=del]').onclick=()=>{step='del';ui()};
  q('[data-o=out]').onclick=out;return}
 if(step==='wait'){b.innerHTML='<h2>Profilo online</h2><div class="help">Completa l\'accesso nel browser: poi torni qui da solo.</div><div class="row"><button class="sec" data-o="back">Annulla</button></div>';q('[data-o=back]').onclick=()=>{step='';ui()};return}
 if(step==='code'){b.innerHTML='<h2>Profilo online</h2><div class="help">Ho scritto a <b>'+esc(mail)+'</b>. Apri la mail e tocca il link per entrare. Se nella mail trovi un codice, scrivilo qui sotto.</div><input data-o="code" inputmode="numeric" autocomplete="one-time-code" maxlength="8" placeholder="Codice" style="'+IN+';letter-spacing:4px;text-align:center"><div class="row"><button class="go" data-o="go">Entra</button><button class="sec" data-o="back">Indietro</button></div>';
  q('[data-o=go]').onclick=()=>checkCode(q('[data-o=code]').value);q('[data-o=back]').onclick=()=>{step='';ui()};return}
 if(VECCHIA){b.innerHTML='<h2>Profilo online</h2><div class="help">Per accedere serve la versione nuova dell\'app. Aggiornala e torna qui: i tuoi progressi restano.</div>';return}
 b.innerHTML='<h2>Profilo online</h2><div class="help">Accedi per non perdere mai vittorie, gloria ed eroi: li ritrovi su ogni telefono e dopo ogni reinstallazione.</div><div class="row"><button class="go" data-o="g">Accedi con Google</button></div>'+(MAIL?'<input data-o="mail" type="email" autocomplete="email" placeholder="oppure la tua email" style="'+IN+'"><div class="row"><button class="sec" data-o="m">Mandami il link</button></div>':'');
 q('[data-o=g]').onclick=()=>{google().catch(()=>E.toast('Accesso non riuscito: riprova'))};if(MAIL)q('[data-o=m]').onclick=()=>sendMail(q('[data-o=mail]').value)}
/* targhetta del profilo nel menu: legno come i pulsanti, medaglione con foto o iniziale, nome e stato. Un tocco apre la scheda Profilo */
const CSS=`#menu #onlChip{position:absolute;z-index:6;display:flex;align-items:center;gap:7px;box-sizing:border-box;height:36px;min-height:36px!important;max-width:260px!important;margin:0;padding:0 5px 0 0!important;border:0 solid;border-width:5px 8px;border-image:url(assets/ui2_puls.webp) 26 fill/5px 8px stretch;background:none;color:#f4e6c8;font-family:Georgia,'Times New Roman',serif;text-shadow:0 1px 2px #000;white-space:nowrap;cursor:pointer}
#menu #onlChip:active{border-image-source:url(assets/ui2_puls-on.webp)}
#onlChip .av{width:24px;height:24px;flex:none;box-sizing:border-box;border-radius:50%;border:2px solid #8a6a35;background:#3a2410;color:#ffe9b0;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;line-height:1;object-fit:cover}
#onlChip .tx{min-width:0;display:flex;align-items:baseline;gap:7px;line-height:1.3}#onlChip .tx b{min-width:0;overflow:hidden;text-overflow:ellipsis;font-size:15px;color:#ffe9b0}#onlChip .tx i{flex:none;font-size:12px;font-style:normal;color:#cdb88f}
@media(orientation:portrait){#menu #onlChip{top:calc(37vw + env(safe-area-inset-top) + 17px)!important;right:auto!important;left:50%!important;transform:translateX(-50%)}}
@media(orientation:portrait) and (max-width:480px){#menu #onlChip{max-width:110px!important}#onlChip .tx i{display:none}#menu>.mz>h1:first-child small{font-size:9px!important;letter-spacing:0;padding:1px 5px!important;white-space:nowrap}}
@media(orientation:portrait) and (max-width:375px){#menu #onlChip{max-width:92px!important;gap:5px;padding:0!important}#onlChip .av{width:20px;height:20px;font-size:11px}#onlChip .tx b{font-size:13px}#menu>.mz>h1:first-child small{font-size:8px!important;padding:1px 3px!important}}
@media(orientation:landscape){#menu #onlChip{top:auto!important;right:auto!important;left:18vw!important;bottom:calc(10px + env(safe-area-inset-bottom))!important;transform:translateX(-50%);max-width:min(260px,34vw)!important}}`;
/* nome da mostrare: il primo nome; se e' solo un'iniziale (es. "C") si usa il nome intero o la prima parte dell'email */
function nick(){const f=(S.name||'').trim(),w=f.split(/\s+/)[0]||'',m=(S.email||'').split('@')[0];return w.replace(/\W/g,'').length>2?w:f.length>3?f:m||f||'Profilo'}
function chip(){const m=document.getElementById('menu');if(!m)return;let c=document.getElementById('onlChip');
 if(!c){const st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);
  c=document.createElement('button');c.id='onlChip';c.type='button';
  c.onclick=()=>{const t=document.querySelector('.tb[data-t=tabProf]');if(t)t.click();const o=document.getElementById('onl');if(o&&o.scrollIntoView)o.scrollIntoView({block:'start'})};
  if(getComputedStyle(m).position==='static')m.style.position='relative';m.appendChild(c)}
 const ini=t=>'<span class="av">'+esc(t)+'</span>',tx=(a,b)=>'<span class="tx"><b>'+esc(a)+'</b><i>'+esc(b)+'</i></span>';
 if(on()){const n=nick();
  c.innerHTML=(S.pic&&/^https:\/\//.test(S.pic)?'<img class="av" alt="" referrerpolicy="no-referrer" src="'+esc(S.pic)+'">':ini(n.charAt(0).toUpperCase()))+tx(n,E.P.adm?'Profilo speciale':'Connesso');
  const im=c.querySelector('img');if(im)im.onerror=()=>{S.pic='';ls.s(SK,S);chip()}}
 else c.innerHTML=ini('?')+tx('Accedi','Non connesso')}
function ui(){for(const b of document.querySelectorAll('#onl,#gateBox'))draw(b);try{chip()}catch(e){}}

/* cancello dei canali riservati: alpha solo per chi è nell'elenco alpha, beta per chi è nell'elenco.
   È un controllo di cortesia (il sito è pubblico): i dati veri sono protetti dal server. */
const GK=KP+'gate';let gst='';
function gateShow(why){gst=why||'';let g=document.getElementById('gate');
 if(!g){g=document.createElement('div');g.id='gate';g.style.cssText='position:fixed;inset:0;z-index:99999;background:linear-gradient(#0b171455,#0b1714aa 60%,#0b1714dd),#0b1714 url(assets/menu.jpg) center top/cover;color:#fff;overflow:auto;display:flex;align-items:center;justify-content:center;padding:18px;box-sizing:border-box';
  g.innerHTML='<div style="max-width:380px;width:100%;box-sizing:border-box;border-style:solid;border-width:20px;border-image:url(assets/ui2_bacheca.webp) 96 fill/24px stretch;padding:6px 8px 10px;text-shadow:0 1px 3px #000"><h1 style="font-size:24px;margin:0 0 4px;color:#ffd76a;text-align:center">Encüsen: Anvil of Heroes · '+E.CH.toUpperCase()+'</h1><p class="help" id="gateMsg" style="text-align:center"></p><div id="gateBox"></div><p class="help" style="text-align:center;margin-top:14px"><a href="https://k4rl33.github.io/age-of-encusen/" style="color:#ffd76a">Vai alla versione per tutti</a></p></div>';document.body.appendChild(g)}
 g.hidden=false;g.style.display='flex';
 document.getElementById('gateMsg').textContent=gst==='no'?'Questo account non è autorizzato per questa versione di prova.':gst==='net'?'Non riesco a verificare l\'accesso: controlla la connessione e riapri.':gst==='chk'?'Controllo l\'accesso…':'Versione di prova riservata: accedi con l\'account autorizzato.';ui()}
function gateHide(){const g=document.getElementById('gate');if(g){g.hidden=true;g.style.display='none'}}
async function gate(){if(!RIS)return;const known=on()&&ls.g(GK)===S.email&&!!S.email;
 if(!on()){gateShow('');return}
 if(known)gateHide();else gateShow('chk');
 try{const ok=await rpc('channel_ok',{p_ch:E.CH});if(ok){ls.s(GK,S.email);gateHide()}else{ls.d(GK);gateShow('no')}}
 catch(e){if(!on())gateShow('');else if(!known)gateShow('net')}}

window.ONL={on,act,match,dirty,cb,sync,ui};
/* se l'accesso arriva da un'altra scheda (link nella mail), questa si aggiorna da sola */
addEventListener('storage',e=>{if(e.key===SK){S=ls.g(SK);step='';ui();gate();if(on())sync()}});
/* ritorno dal link o da Google sul sito */
(function(){const q=new URLSearchParams(location.search),h=new URLSearchParams(location.hash.replace(/^#/,''));
 const clean=()=>{try{history.replaceState(null,'',location.pathname)}catch(e){}};
 if(RIS&&!on())gateShow('');
 if(q.get('code')&&ls.g(VK)){const c=q.get('code');clean();ui();code(c);return}
 if(h.get('access_token')&&h.get('refresh_token')){setS({access_token:h.get('access_token'),refresh_token:h.get('refresh_token'),expires_in:+h.get('expires_in')||3600});clean();ui();
  fetch(U+'/auth/v1/user',{headers:{apikey:K,Authorization:'Bearer '+S.access_token}}).then(r=>r.json()).then(u=>{if(u&&u.email&&S){S.email=u.email;ls.s(SK,S)}}).catch(()=>{}).then(()=>{gate();return link()}).catch(()=>{}).then(ui);return}
 if(q.get('error')||h.get('error')){clean();setTimeout(()=>E.toast('Accesso non riuscito: riprova'),800)}
 ui();gate();if(on())sync()})();
addEventListener('online',()=>{if(on())flush()});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&on()){clearTimeout(softT);pushSoft()}});
})();
