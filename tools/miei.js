/* MIEI inizio — «I tuoi eroi» mostra solo quelli creati dal giocatore (Carlo, 27/12/2026: «non deve avere eroi perché non ne ho creati»). Blocco gestito da tools/patch_miei.py: modifica tools/miei.js e rilancia lo script.
   PROF.heroes tiene tutto, non si cancella niente. PROF.ric = eroi arrivati da altri (codice o cattura) o rimessi in vista dal giocatore: stanno in «Altri eroi».
   Quelli che non sono né creati né in PROF.ric (gli eroi a caso che si potevano generare fino al 27/12/2026) restano nel profilo, nascosti: non si vedono e non scendono in partita.
   Si rimettono in vista da «Ricevi un eroe». */
const NMC=/ (del Mortirolo|dell'Oglio|del Tonale|della Val Grande|del Gavia|del Blés|della Val d'Avio|di Pontagna|Spaccalegna|Testadura|Cuordiferro|Mangiasassi|Corvonero|Lupo dei boschi|Fulmine|Pietrafina)$/;
/* creato: ha la scheda che «Crea il tuo eroe» salva su questo telefono, oppure ha numeri che solo i suoi cursori possono dare (Comune, un tratto, 15 punti al massimo) */
function hCreato(h){if(hxGet(h.id).mine)return true;if(h.rar||h.tr.length!==1||NMC.test(h.name))return false;
 const a=(h.hp-400)/8,k=h.atk-15,s=(h.spd-1.6)/.03,n=Math.round(s),i=(x,m)=>Number.isInteger(x)&&x>=0&&x<=m;return i(a,10)&&i(k,5)&&i(n,10)&&Math.abs(s-n)<.01&&a+n+Math.max(0,2*k-1)<=15}
let hV=null;
/* prima volta: chi non poteva generare eroi (servivano 20 vittorie e 25 gloria, tranne il profilo speciale) li ha avuti per forza da altri */
function hVis(){if(hV)return hV;const l=PROF.heroes||[];if(!PROF.ricv){PROF.ricv=1;const u=new Set(PROF.ric||[]);if(!PROF.adm&&(PROF.wins<20||(PROF.spent||0)<25))for(const h of l)if(!hCreato(h))u.add(h.id);PROF.ric=[...u];saveProf()}
 const R=new Set(PROF.ric||[]);hV=l.map(h=>({h,m:!R.has(h.id)&&hCreato(h),r:R.has(h.id)})).filter(x=>x.m||x.r);hV.mie=hV.filter(x=>x.m).map(x=>x.h);hV.altri=hV.filter(x=>x.r).map(x=>x.h);return hV}
const hTrova=f=>{const x=hVis().find(x=>f(x.h));return x&&x.h};
const hDaAltri=id=>{if(id&&!(PROF.ric||[]).includes(id))PROF.ric=(PROF.ric||[]).concat(id).slice(-200);hV=null};
/* chi scende in partita per quel paese: 'base' = la leggenda */
const hAtt=ci=>{const a=PROF.active[ci];if(a&&a!=='base'&&hTrova(h=>h.id===a))return a;if(PROF.cards[ci]&&FG.unl(ci))return 'base';const h=hTrova(h=>h.civ===ci);return h?h.id:'base'};
const hNasc=()=>PROF.heroes.length-hVis().length;
/* MIEI fine */
