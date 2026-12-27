/* NOMI inizio — ogni villico e ogni prete nasce con un nome suo, che si legge quando lo si seleziona (Carlo, 27/12/2026). Blocco gestito da tools/patch_nomi.py: modifica tools/nomi.js e rilancia lo script.
   Regole di Carlo (27/12): tutti nomi in dialetto, nessuno in italiano, gli stessi in tutte le epoche; niente nomi del sud, inventati o di popoli antichi, e mai quelli degli eroi: un eroe bloccato non si deve vedere.
   I nomi che ha scritto lui restano come li ha scritti (Bortol, Mafeo, Costante, Gino, Tone, Gioanì, Fausto, Tino, Ciano, Stefen, Lino; Pasquina, Rina, Magartì, Dorotea, Ancila, Maria, Bortolina, Lina, Pierina).
   Gli altri sono forme del bresciano e dei dialetti vicini (cremasco, bergamasco) scritte come le scrive lui; dal fondo, Checo in poi e Marietina in poi, le meno sicure. Una forma che non si conosce non si inventa. La lista la decide Carlo.
   Il prete ha un nome della lista degli uomini, con «Don» davanti dal Medioevo in poi (Carlo: «i preti mettici davanti Don al nome in dialetto che è bellissimo»); prima è sciamano, sacerdote o flamine e ha solo il nome.
   Chi nasce in partita porta anche il nome del padre, «Maria del Gioanì», «Magartì del Stefen» (Carlo): sempre «del», «dell'» davanti a vocale. Mai più di due nomi: il figlio di Tone del Gioanì è Tino del Tone.
   u.nm = 1001 + posto nella lista: resta lo stesso per tutta la vita, finisce nei salvataggi e arriva agli ospiti in multiplayer. Sotto 1000 sono i numeri dell'alpha 98 (nomi per epoca): valgono come «senza nome» e se ne dà uno nuovo.
   u.pd è il nome del padre, nella stessa numerazione (lista degli uomini); manca a chi c'era dall'inizio. Uomo o donna lo decide uSet, come la figura disegnata. Le liste si allungano solo in fondo e un nome da togliere si sostituisce al suo posto, altrimenti nelle partite salvate i nomi cambiano. */
const NOMI=['Bortol Mafeo Costante Gino Tone Gioanì Fausto Tino Ciano Stefen Lino Martì Faustì Menech Giacom Giacomì Gioàn Pierì Carlì Rico Lisander Togn Tonì Maté Ambròs Agostì Bastià Simù Bortolì Cechì Berto Lüis Checo Gepe Bigì Angilì Mafì Pasì Tita Batta',
 'Pasquina Rina Magartì Dorotea Ancila Maria Bortolina Lina Pierina Catarina Catina Catarinì Cechina Ceca Gnesa Marieta Madalena Gioana Gioanina Menega Meneghina Togna Tognina Roseta Pepina Ciara Ciarina Giölia Anì Marietina Angilina Barbarina Ghina Ginia Nene Lüsia Gigia Nina'].map(l=>l.split(' '));
/* nomi di Carlo uguali all'italiano: vanno ai villici, mai dopo «del» né dopo «Don» */
const NMI=new Set(['Costante','Fausto','Gino','Lino']);NOMI[2]=NOMI[0].filter(n=>!NMI.has(n));
const haNome=u=>u.type==='villager'||u.type==='priest',nmChi=u=>u.type==='priest'?2:uSet(u)==='donna'?1:0,nmLista=u=>NOMI[nmChi(u)];
/* dà il nome a chi non ce l'ha: a caso tra quelli che nessun compaesano vivo porta già; se sono finiti si ripetono. Chi arriva da un salvataggio di prima lo riceve la prima volta che serve */
const nmSolo=u=>{const l=nmLista(u);return l[(nmDai(u)-1001)%l.length]},
 nmPadri=u=>units.filter(v=>v!==u&&v.type==='villager'&&v.nm>1000&&v.ow===u.ow&&!v.dead&&nmChi(v)===0&&!NMI.has(nmSolo(v)));
function nmDai(u){if(!haNome(u))return 0;if(u.nm>1000)return u.nm;
 const l=nmLista(u),d=nmChi(u),usati=new Set();for(const v of units)if(v!==u&&v.nm>1000&&v.ow===u.ow&&!v.dead&&nmChi(v)===d)usati.add(v.nm-1001);
 let c=l.map((_,i)=>i).filter(i=>!usati.has(i));if(!c.length)c=l.map((_,i)=>i);
 /* nel paese ci vuole almeno un uomo che possa fare da padre */
 if(d===0&&!nmPadri(u).length)c=c.filter(i=>!NMI.has(l[i]));
 return u.nm=1001+c[Math.floor(hash(u.id*7+3,u.ow*13+5)*c.length)]}
/* padre di chi nasce (da spawnFrom): un villico uomo vivo del paese, mai uno col suo stesso nome. Il nome del padre rimane anche quando lui muore */
function nmPadre(u){if(u.type!=='villager')return;const c=nmPadri(u).filter(v=>nmSolo(v)!==nmSolo(u));if(c.length)u.pd=c[Math.floor(hash(u.id*11+5,u.ow*17+9)*c.length)].nm}
const nmDel=u=>{if(!(u.pd>1000))return'';const n=NOMI[0][(u.pd-1001)%NOMI[0].length];return(/^[AEIOU]/.test(n)?" dell'":' del ')+n};
const nomeV=u=>(u.type==='priest'&&players[u.ow].age>=4?'Don ':'')+nmSolo(u)+nmDel(u);
/* mestiere nella scritta della selezione. In verticale la scritta sta su una riga e non deve finire sotto la X: se non c'è posto si accorcia il mestiere,
   se ne resta troppo poco si toglie, poi si toglie l'attacco e per ultimo il nome del padre. Nome e vita restano sempre */
const nmMest=u=>haNome(u)?'<small class="rl">'+(u.fgP?'Prescelto':uName(u.type,players[u.ow],uSet(u)))+'</small>':'';
function nmFit(){const r=$('#info .rl');if(!r||innerWidth>innerHeight)return;if(r.scrollWidth>r.clientWidth+1&&r.clientWidth<48)r.style.display='none';
 const v=$('#info').querySelector('small:last-of-type'),b=$('#info b'),fuori=()=>v.getBoundingClientRect().right>$('#info .dx').getBoundingClientRect().left;
 if(fuori())v.innerHTML=v.innerHTML.split('<br>')[0];if(fuori())b.textContent=b.textContent.split(' del')[0]}
/* NOMI fine */
