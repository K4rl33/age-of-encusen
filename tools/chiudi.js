/* CHIUDI inizio — X per chiudere i fumetti delle missioni (Carlo, 27/12/2026: «nelle missioni togli quei fumetti o meglio metti la x per toglierli»). Blocco gestito da tools/patch_chiudi.py: modifica tools/chiudi.js e rilancia lo script.
   Un tasto solo per tutti (.xch, 46 px da toccare): suggerimenti (#tip), riquadro dell'obiettivo (#fgHud), riquadro delle ondate (#rzHud), tavole a fumetti.
   I due riquadri chiusi diventano una targhetta di una riga, che li riapre con un tocco: restano chiusi per tutte le partite finché non si ricarica il gioco. */
const XCH='<button class="xch" aria-label="Chiudi">✕</button>';
const chiuso={fgHud:false,rzHud:false},tipX={};let tipK='';
/* suggerimento chiuso a mano: non torna più, e il prossimo aspetta almeno 45 s */
function tipOff(){$('#tip').hidden=true;clearTimeout(tipT);if(tipK)tipX[tipK]=1;tipLast=now+31}
/* riquadro con la sua X, che non si ridisegna insieme al testo: così il tocco non va perso quando il conto alla rovescia cambia. rifai() lo ridisegna.
   Quando cambia altezza rifà le misure (--hb): suggerimenti e avvisi stanno sempre sopra, mai addosso */
function riq(id,rifai,tocco){document.body.insertAdjacentHTML('beforeend','<div id="'+id+'">'+XCH+'<div class="rqt"></div></div>');const h=$('#'+id),m=v=>{chiuso[id]=v;h.classList.toggle('chiuso',v);S('click');rifai()};h.classList.toggle('chiuso',chiuso[id]);
 h.onclick=e=>{const b=e.target.closest('button');if(b&&b.className==='xch')m(true);else if(chiuso[id]&&!b)m(false);else tocco(b)};new ResizeObserver(rpFit).observe(h);return h}
{const e=document.createElement('style');e.textContent=`
.xch{position:absolute;top:0;right:0;z-index:4;width:46px;height:46px;min-height:0;margin:0;padding:0;border:0!important;background:none!important;box-shadow:none!important;display:grid;place-items:center;font:800 16px/1 Rubik,system-ui,sans-serif;color:#ffe7a6;text-shadow:none;cursor:pointer;touch-action:manipulation}
.xch::before{content:'';position:absolute;z-index:-1;inset:7px;border-radius:50%;border:2px solid #c9a24d;background:#1c130b}
#tip{padding-right:42px}#tip .xch{top:-7px;right:-7px}
#fgHud .xch,#rzHud .xch{top:-5px;right:-5px}#fgHud,#rzHud{overflow:visible!important}.rqt{max-height:inherit;overflow:auto}.rqt::before{content:'';float:right;width:36px;height:37px}
#fgHud.chiuso,#rzHud.chiuso{width:auto;min-width:46px}.chiuso>.xch,.chiuso>.rqt::before{display:none}#fgHud.chiuso .rqt,#rzHud.chiuso .rqt{min-height:30px;display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center}#fgHud.chiuso .rqt>*,#rzHud.chiuso .rqt>*{padding:0;margin:0}
#fgHud.chiuso .fgb{flex:1 0 100%}#fgHud.chiuso .fgh{white-space:nowrap}#rzHud.chiuso b{font-size:13px}
#fgFilm .xch{top:calc(4px + env(safe-area-inset-top));right:4px;width:56px;height:56px;font-size:20px}#fgFilm.fgfu .fgskip{top:auto;bottom:calc(12px + env(safe-area-inset-bottom))}
@media (orientation:portrait){html.ng body:has(#rzHud:not([hidden])) #tip#tip{bottom:calc(var(--pl,0px) + var(--hb,116px) + 32px)}}
@media (orientation:landscape){body:has(#rzHud:not([hidden])) #tip{left:calc(50% + 60px);max-width:min(400px,50vw)}}`;document.head.append(e)}
/* CHIUDI fine */
