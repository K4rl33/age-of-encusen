/* CENTRI inizio — tasto che riporta la vista al Centro del villaggio (Carlo, 28/12/2026: «un tasto che se non ho nulla selezionato mi centra sul centro cittadino la visuale (a scorrimento se ne ho + di uno)»). Blocco gestito da tools/patch_centri.py: modifica tools/centri.js e rilancia lo script.
   Prima il Centro del proprio paese, poi quelli conquistati. Se la vista è già su un Centro si passa al successivo, altrimenti si torna al primo. Non seleziona niente: così il tasto resta lì e si può toccare ancora */
let ctU=0;
function ctVai(){const c=players[ME].civ,L=blds.filter(b=>b.ow===ME&&b.type==='tc').sort((a,b)=>(tcCiv(b)===c)-(tcCiv(a)===c));if(!L.length){toast('Non hai un Centro del villaggio');return}
 const x=cam.x,y=cam.y,qui=L.map(b=>{centerOn(b.x+b.w/2,b.y+b.h/2);return Math.hypot(cam.x-x,cam.y-y)<60});
 /* due Centri vicini al bordo della mappa possono dare la stessa vista: vale l'ultimo visitato */
 let i=L.findIndex((b,k)=>qui[k]&&b.id===ctU);if(i<0)i=qui.indexOf(true);
 i=(i+1)%L.length;const b=L[i];ctU=b.id;centerOn(b.x+b.w/2,b.y+b.h/2);S('click');if(L.length>1)toast((tcCiv(b)||c).name+' · '+(i+1)+' di '+L.length)}
$('#bHome').onclick=ctVai;
/* CENTRI fine */
