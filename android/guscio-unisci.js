/* Guscio: rimette sul sito i dati della vecchia app (indirizzo file://) senza cancellare niente.
   Chiavi che mancano: copiate. Profili (enc-prof, encb-prof, enca-prof) gia' presenti: uniti.
   Unione: si parte dal profilo con piu' vittorie; dall'altro si aggiungono carte, eroi e livello se piu' alto.
   Restituisce {n: chiavi copiate, w: vittorie in piu', c: carte in piu', h: eroi in piu'}. */
(function(d){
 var R={n:0,w:0,c:0,h:0,k:Object.keys(d).length,o:-1};
 function P(s){try{var v=JSON.parse(s);return v&&typeof v==='object'&&typeof v.wins==='number'?v:null}catch(e){return null}}
 function unisci(o,c){
  var a=(o.wins||0)>(c.wins||0)?o:c, b=a===o?c:o, r=JSON.parse(JSON.stringify(a)), i, k;
  for(k in b)if(!(k in r))r[k]=b[k];
  if((b.lvl||1)>(r.lvl||1)||((b.lvl||1)===(r.lvl||1)&&(b.xp||0)>(r.xp||0))){r.lvl=b.lvl;r.xp=b.xp}
  r.cards=r.cards&&typeof r.cards==='object'?r.cards:{};
  for(k in (b.cards||{}))if(typeof b.cards[k]==='number'&&b.cards[k]>(r.cards[k]||0))r.cards[k]=b.cards[k];
  r.heroes=Array.isArray(r.heroes)?r.heroes:[];var via=r.gone||[];
  for(i=0;i<(b.heroes||[]).length;i++){var h=b.heroes[i];if(h&&h.id&&via.indexOf(h.id)<0&&!r.heroes.some(function(x){return x&&x.id===h.id}))r.heroes.push(h)}
  r.active=r.active&&typeof r.active==='object'?r.active:{};
  for(k in (b.active||{}))if(!(k in r.active))r.active[k]=b.active[k];
  if(b.fg&&typeof b.fg==='object'){r.fg=r.fg&&typeof r.fg==='object'?r.fg:{};for(k in b.fg)if(!(k in r.fg))r.fg[k]=b.fg[k]}
  return r}
 try{var op=P(d["enc-prof"]||"");if(op)R.o=op.wins||0}catch(e){}
 try{for(var k in d){var cur=localStorage.getItem(k);
  if(cur===null){localStorage.setItem(k,d[k]);R.n++;var p=/-prof$/.test(k)&&P(d[k]);if(p){R.w+=p.wins||0;R.c+=Object.keys(p.cards||{}).length;R.h+=(p.heroes||[]).length}continue}
  if(!/-prof$/.test(k)||cur===d[k])continue;
  var o=P(d[k]),c=P(cur);if(!o||!c)continue;
  var r=unisci(o,c),s=JSON.stringify(r);if(s===cur)continue;
  localStorage.setItem(k,s);
  R.w+=Math.max(0,(r.wins||0)-(c.wins||0));R.c+=Math.max(0,Object.keys(r.cards).length-Object.keys(c.cards||{}).length);R.h+=Math.max(0,r.heroes.length-(c.heroes||[]).length)}
 }catch(e){R.e=String(e)}
 return JSON.stringify(R)})
