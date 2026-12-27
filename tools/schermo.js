/* SCHERMO inizio — la pagina non si ingrandisce mai (Carlo, 27/12/2026: «spariscono i numeri in alto e non si possono fare più villici»).
   Blocco gestito da tools/patch_schermo.py: modifica tools/schermo.js e rilancia lo script.
   iPhone, Samsung Internet e Chrome con lo zoom forzato non rispettano user-scalable=no: due dita sulla barra ingrandivano la PAGINA, i numeri e i tasti
   finivano fuori dallo schermo e dalla mappa non si tornava indietro. La regola touch-action su html basta quasi ovunque; questo ferma chi non la rispetta.
   Le due dita sulla mappa ingrandiscono il GIOCO con gli eventi pointer, che restano come prima. */
{const f=e=>{if(e.cancelable&&(!e.touches||e.touches.length>1))e.preventDefault()};for(const k of['touchstart','touchmove','gesturestart','gesturechange'])document.addEventListener(k,f,{passive:false})}
/* SCHERMO fine */
