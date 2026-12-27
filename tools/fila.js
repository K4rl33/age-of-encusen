/* FILA inizio — più edifici piazzati con gli stessi villici si costruiscono in fila, nell'ordine in cui sono stati piazzati (Carlo, 27/12). Blocco gestito da tools/patch_fila.py: modifica tools/fila.js e rilancia lo script.
   u.fl = id dei cantieri che u farà dopo quello di adesso (c'è, anche vuota, solo se il cantiere è un ordine del giocatore). Finché u costruisce, gli altri non vanno da soli su quelli (abFree);
   se muore o riceve un altro ordine la fila si scioglie. Finita la fila torna al lavoro che faceva (u.rj). */
/* ordine di costruire b; coda = mettilo in fila se sta già facendo un altro cantiere per ordine del giocatore. Dà il posto in fila, 0 se comincia subito */
function filVai(u,b,coda){if(coda&&u.st==='build'&&u.fl&&u.tgt&&!u.tgt.dead&&u.tgt.built<1){u.fl.push(b.id);return u.fl.length+1}
 if(/^(gather|farm|ret)$/.test(u.st))u.rj={st:u.st,tgt:u.tgt,gk:u.gk,prev:u.prev};else if(!/^(build|repair|pray)$/.test(u.st))u.rj=null;
 u.fl=[];setBuild(u,b);return 0}
/* edificio appena piazzato: ci vanno i villici scelti */
function filPosa(us,b,o){let n=0;for(const u of us)if(u.type==='villager')n=Math.max(n,filVai(u,b,1));if(n)say(o,'In fila: lo costruisce dopo ('+n+'° della fila)')}
/* il prossimo cantiere della fila ancora da fare */
function filDopo(u){while(u.fl&&u.fl.length){const i=u.fl.shift(),b=blds.find(b=>b.id===i);if(b&&!b.dead&&b.built<1&&b.ow===u.ow)return b}return null}
/* il cantiere di adesso non c'è più: il prossimo della fila, o il lavoro di prima */
function filPerso(u){const b=filDopo(u);if(b){setBuild(u,b);return}const f=u.fl;u.fl=null;if(!f||!backToWork(u)){u.st='idle';u.tgt=null}}
/* cantieri già in fila per qualcuno */
const filDi=o=>{const L=[];for(const u of units)if(u.ow===o&&!u.dead&&u.st==='build'&&u.fl)for(const i of u.fl){const b=blds.find(b=>b.id===i);if(b&&!b.dead&&b.built<1)L.push(b)}return L};
/* FILA fine */
