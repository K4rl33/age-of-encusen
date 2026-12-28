/* SUBITO inizio — dove c'è la grafica nuova i disegni di prima non si caricano più, e la partita si apre solo quando i nuovi sono pronti (Carlo, 27/12/2026: «quando lancio il gioco è come se la nuova grafica si costruisse su quella vecchia»). Blocco gestito da tools/patch_leggero.py.
   I disegni di prima restano per la stabile (NGON spenta) e si chiedono uno a uno solo se servono davvero: telefoni senza WebGL2 (LIST), pezzi che la grafica nuova non ha (gI). */
const NUO=CH==='alpha'||CH==='beta';/* come NGON, che nasce più sotto */
/* quanto è pronto, da 0 a 1, ciò che si vede appena si comincia nell'epoca e: edifici, natura, abitanti e soldati */
const quota=(e=1)=>{if(!NGON)return LIST.length?loaded/LIST.length:1;let n=0,t=0;for(const k of['edifici','edifici2','campi','natura']){t++;if(NGI[k]&&NGI[k].ok)n++}t++;if(ngE(e))n++;for(const k of['uomo','donna','guerriero']){t++;if(OM.ha(k,e)===(e===3?k:k+e))n++}for(const k of LIST){t++;if(IMG[k]&&IMG[k].done)n++}return n/t};
/* si può cominciare? Dopo venti secondi sì comunque: ciò che manca arriva a partita aperta */
const pronti=()=>quota()>=1||performance.now()>2e4;
/* partita salvata: strade, ponti e mura che ci sono già si aspettano come gli edifici */
const vie=()=>players.every(p=>!(rdC[p.id]>0)||rdIm(p.age))&&blds.every(b=>b.type==='bridge'?ngPo(rdLv(b.ow)):b.type!=='wall'&&b.type!=='gate'||ngE(rdLv(b.ow),'m'));
/* sipario sulla mappa finché l'epoca di chi gioca e la mappa piccola (Forgia, Resistenza, multiplayer) non sono pronte; da soli intanto la partita aspetta */
let sipE=null,sipM='',sipP='',sipT=0;
function attesa(){if(!NGON||!players.length||sipM===MID)return false;const t=performance.now();if(sipP!==MID){sipP=MID;sipT=t}
 if(t-sipT>2e4||quota(players[ME].age)>=1&&vie()&&(MAPK!=='vc'||!VG.sup()||VG.vc()||VG.err)){sipM=MID;if(sipE){const e=sipE;sipE=null;e.style.opacity=0;setTimeout(()=>e.remove(),450)}return false}
 if(!sipE){sipE=document.createElement('div');sipE.style.cssText='position:fixed;inset:0;z-index:4;background:#110f0d;color:#cfc3a6;display:grid;place-items:center;font:500 15px Rubik,system-ui,sans-serif;transition:opacity .4s';sipE.textContent='Preparo la partita…';document.body.append(sipE)}return true}
/* SUBITO fine */
