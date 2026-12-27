/* NOMI inizio — ogni villico nasce con un nome suo, che si legge quando lo si seleziona (Carlo, 27/12/2026). Blocco gestito da tools/patch_nomi.py: modifica tools/nomi.js e rilancia lo script.
   Regola di Carlo (27/12): nomi italiani di una volta e diminutivi di valle, tipo Bortolo, Maffeo, Costante, Gino, Tone, Pasquina, Rina, Magartì, gli stessi in tutte le epoche. Niente nomi che suonano del sud,
   inventati, latini o di popoli antichi, e mai quelli degli eroi: un eroe bloccato non si deve vedere. Vengono da lui, da leggende, racconti e carte della valle e delle valli vicine e dai diminutivi bresciani.
   u.nm = 1001 + posto nella lista: resta lo stesso per tutta la vita, finisce nei salvataggi e arriva agli ospiti in multiplayer. Sotto 1000 sono i numeri dell'alpha 98 (nomi per epoca): valgono come «senza nome» e se ne dà uno nuovo.
   Uomo o donna lo decide uSet, come la figura disegnata. Le liste si allungano solo in fondo e un nome da togliere si sostituisce al suo posto, altrimenti nelle partite salvate i nomi cambiano. */
const NOMI=['Bortolo Maffeo Costante Gino Tone Fermo Glisente Silvestro Martino Piero Battista Pasino Checo Faustino Giacomo Domenico Gregorio Matteo Martì Gioanì Giuàn Angilì Batta Gepe Lisander Mafì Menech Pierì Tita Rico Carlì Bigì Togno Giovita Vigilio Defendente Ambrogio Stefano Felice Vittorio',
 'Pasquina Rina Magartì Cristina Martina Piera Rita Maria Marietina Agnese Onesta Antonia Catarina Catina Angilina Barbarina Cichina Ghina Ginia Nene Marieta Giulietta Palmira Paolina Serafina Teresina Bortola Maffea Domenica Margherita Lucia Orsola Marta Giacomina Pierina Faustina Maddalena Angela Rosina Vittoria'].map(l=>l.split(' '));
const nmLista=u=>NOMI[uSet(u)==='donna'?1:0];
/* dà il nome a chi non ce l'ha: a caso tra quelli che nessun compaesano vivo porta già; se sono finiti si ripetono. Chi arriva da un salvataggio di prima lo riceve la prima volta che serve */
function nmDai(u){if(u.type!=='villager')return 0;if(u.nm>1000)return u.nm;
 const l=nmLista(u),d=uSet(u),usati=new Set();for(const v of units)if(v!==u&&v.nm>1000&&v.ow===u.ow&&!v.dead&&uSet(v)===d)usati.add(v.nm-1001);
 let c=l.map((_,i)=>i).filter(i=>!usati.has(i));if(!c.length)c=l.map((_,i)=>i);
 return u.nm=1001+c[Math.floor(hash(u.id*7+3,u.ow*13+5)*c.length)]}
const nomeV=u=>{const l=nmLista(u);return l[(nmDai(u)-1001)%l.length]};
/* mestiere nella scritta della selezione. In verticale la scritta sta su una riga e non deve finire sotto la X: se non c'è posto si accorcia il mestiere,
   se ne resta troppo poco si toglie, e per ultimo si toglie l'attacco. Nome e vita restano sempre */
const nmMest=u=>u.type==='villager'?'<small class="rl">'+(u.fgP?'Prescelto':uName(u.type,players[u.ow],uSet(u)))+'</small>':'';
function nmFit(){const r=$('#info .rl');if(!r||innerWidth>innerHeight)return;if(r.scrollWidth>r.clientWidth+1&&r.clientWidth<48)r.style.display='none';
 const v=$('#info').querySelector('small:last-of-type');if(v.getBoundingClientRect().right>$('#info .dx').getBoundingClientRect().left)v.innerHTML=v.innerHTML.split('<br>')[0]}
/* NOMI fine */
