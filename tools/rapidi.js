/* RAPIDI inizio — tasti rapidi di villici (cerca cibo, legno, oro, pietra) e truppe (attacca, difendi, raduna) e barra comandi compatta. Blocco gestito da tools/patch_rapidi.py: modifica tools/rapidi.js e rilancia lo script. */
/* terreno conosciuto: per ME è vis; per gli altri giocatori umani è exGrid, che l'host tiene aggiornata qui una volta al secondo */
function rpKnow(){for(const p of players)if(p.remote&&p.alive){const g=exGrid(p.id);for(const u of units)if(u.ow===p.id)exMark(g,u.x,u.y,sightOf(u));for(const b of blds)if(b.ow===p.id)exMark(g,b.x+b.w/2,b.y+b.h/2,sightOf(b))}}
const rpBusy=t=>units.reduce((n,u)=>n+(u.tgt===t&&!u.dead&&(u.st==='gather'||u.st==='ret')?1:0),0);
const rpFree=(f,u)=>f.type==='farm'&&f.ow===u.ow&&f.built>=1&&!f.dead&&(!f.worker||f.worker===u||f.worker.dead||f.worker.tgt!==f);
/* risorsa più comoda per il villico: visita a cerchi il terreno percorribile, quindi trova solo posti conosciuti e davvero raggiungibili.
   Conta la strada, quanto è lontano il deposito e quanti ci lavorano già (così un gruppo si distribuisce). Per il cibo valgono anche le proprie fattorie libere. */
function rpFind(u,rk){PO=u.ow;const g=exGrid(u.ow),s=Math.max(0,Math.min(MH-1,u.y|0))*MW+Math.max(0,Math.min(MW-1,u.x|0)),D=new Int16Array(N).fill(-1),Q=new Int32Array(N),seen=new Set();let h=0,n=0,best=null,bs=1e9;D[s]=0;Q[n++]=s;
 const drops=blds.filter(b=>b.ow===u.ow&&b.built>=1&&BT[b.type].drop),far=(x,y)=>drops.reduce((m,b)=>Math.min(m,distRect(x,y,b.x,b.y,b.w,b.h)),40);
 const add=(t,d,x,y)=>{if(seen.has(t))return;seen.add(t);const c=d+far(x,y)*.6+(t.kind==='r'?rpBusy(t)*2:0);if(c<bs){bs=c;best=t}};
 while(h<n){const k=Q[h++],i=k%MW,j=(k/MW)|0,d=D[k];if(d>=bs)break;
  if(rk==='food'){const f=bAt[k];if(f&&rpFree(f,u))add(f,d,f.x+f.w/2,f.y+f.h/2)}
  for(let b=j-1;b<=j+1;b++)for(let a=i-1;a<=i+1;a++){if(!inb(a,b))continue;const q=b*MW+a,r=resAt[q];if(r&&r.rk===rk&&!r.dead&&g[q])add(r,d+1,a+.5,b+.5);
   if(D[q]>=0||!pas(a,b)||(a!==i&&b!==j&&(!pas(a,j)||!pas(i,b))))continue;D[q]=d+1;Q[n++]=q}}
 return best}
const rpDoing=(u,rk)=>u.type==='villager'&&((u.gk===rk&&(u.st==='gather'||(u.st==='ret'&&u.prev==='gather')))||(rk==='food'&&(u.st==='farm'||(u.st==='ret'&&u.prev==='farm'))));
function rpSeek(us,rk){const v=us.filter(u=>u.type==='villager');if(!v.length||!RN[rk])return;let ok=0;
 for(const u of v){if(rpDoing(u,rk)){ok++;continue}const t=rpFind(u,rk);if(!t)continue;ok++;
  if(t.kind==='b'){setFarm(u,t);continue}
  /* se porta già altro e il deposito è vicino, prima lo consegna: così non va perso */
  const b=u.carry>0&&u.ck!==rk?nearestDrop(u):null;setGather(u,t);if(b&&distRect(u.x,u.y,b.x,b.y,b.w,b.h)<14){u.st='ret';u.prev='gather'}}
 if(!ok)return rk==='food'?'Niente cibo raggiungibile: costruisci una fattoria':'Niente '+RN[rk]+' raggiungibile: prova con Esplora'}
/* nemici che il giocatore o vede adesso (unità) o ha già scoperto (edifici) */
function rpSees(e,o){if(!visTo(e,o))return false;if(o===ME)return true;if(e.kind==='b')return exGrid(o)[(e.y+(e.h>>1))*MW+e.x+(e.w>>1)]>0;
 return units.some(u=>u.ow===o&&Math.hypot(u.x-e.x,u.y-e.y)<=sightOf(u))||blds.some(b=>b.ow===o&&Math.hypot(b.x+b.w/2-e.x,b.y+b.h/2-e.y)<=sightOf(b))}
const rpFoes=o=>units.concat(blds).filter(e=>!e.dead&&e.type!=='wall'&&e.type!=='bridge'&&foe(e.ow,o)&&rpSees(e,o));
function rpNear(u,L){let best=null,bd=1e9;for(const e of L){if(u.hx&&u.hx[e.id])continue;const d=dEnt(u,e)+(e.kind==='b'?4:0);if(d<bd){bd=d;best=e}}return best}
/* Attacca: va dal nemico conosciuto più vicino e continua con i successivi finché non riceve un altro ordine */
function rpHunt(u,dt){u.hc=(u.hc||0)-dt;if(u.hc>0)return;u.hc=.4;
 if(u.st==='attack'&&u.tgt){if(u.tgt.kind==='b'){const e=findEnemy(u.x,u.y,u.ow,Math.min(5,sightOf(u)),false);if(e){setAttack(u,e);return}}
  if(u.mv||now-u.atkT<3)u.hs=now;else if(now-(u.hs||now)>4){(u.hx||(u.hx={}))[u.tgt.id]=1;u.st='idle';u.tgt=null;u.path=[]}return}
 if(u.st!=='idle'&&u.st!=='move')return;const e=rpNear(u,rpFoes(u.ow));if(e){u.hs=now;setAttack(u,e);return}
 u.hunt=0;const p=players[u.ow];if(isHum(u.ow)&&now-(p.hw||-99)>5){p.hw=now;say(u.ow,'Nessun altro nemico conosciuto: usa Esplora per trovarli')}}
/* Difendi: contro chi è vicino ai propri edifici, altrimenti si torna davanti al Centro */
function rpDefend(us,o){const mine=blds.filter(b=>b.ow===o&&b.type!=='wall'&&b.type!=='bridge'),L=rpFoes(o).filter(e=>e.kind==='u'&&mine.some(b=>distRect(e.x,e.y,b.x,b.y,b.w,b.h)<8));
 if(L.length){for(const u of us){const e=rpNear(u,L)||L[0];setAttack(u,e)}return}
 const u0=us[0],T0=mine.filter(b=>b.type==='tc'||b.type==='rocca').sort((a,b)=>dEnt(u0,a)-dEnt(u0,b))[0]||mine[0];if(!T0)return 'Non hai edifici da difendere';
 const t=freeNear(T0.x+T0.w,T0.y+T0.h),f=formation(t[0],t[1],us.length);us.forEach((u,n)=>moveU(u,f[n][0],f[n][1]))}
function rpCmd(cmd,us,o){if(cmd.c==='seek')return rpSeek(us,cmd.k);const m=us.filter(u=>UT[u.type].mil);if(!m.length)return;
 if(cmd.c==='defend')return rpDefend(m,o);
 if(!rpFoes(o).length)return 'Nessun nemico conosciuto: usa Esplora per trovarli';for(const u of m){u.hunt=1;u.hc=0;u.hx=null;u.hs=now;u.st='idle';u.tgt=null;u.path=[]}}

/* ---------- barra comandi ---------- */
const rpSvg=d=>`<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="#f4e6c8" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const RPI={atk:rpSvg('<path d="M4 3.5l10.5 11M20 3.5L9.5 14.5M12.5 17l4.5-4.5M11.5 17L7 12.5M15.5 15.5L20 20.5M8.5 15.5L4 20.5"/>'),
 def:rpSvg('<path d="M12 3l7.5 2.5v5.5c0 4.800-3 8.200-7.5 10-4.5-1.800-7.5-5.200-7.5-10V5.5z"/><path d="M12 7v9M8 11h8"/>'),
 rad:rpSvg('<path d="M6 21V3.5M6 4.5c4-2 7 2 12.5 0v8c-5.5 2-8.5-2-12.5 0"/>'),
 expl:rpSvg('<circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>'),
 stop:rpSvg('<path d="M8 3.5h8L20.5 8v8L16 20.5H8L3.5 16V8z"/><path d="M9.5 9.5l5 5M14.5 9.5l-5 5"/>')};
/* costo con le icone delle risorse al posto delle parole */
const cIc=c=>Object.keys(c).filter(k=>c[k]>0).map(k=>`<span class="ci"><i style="${icSt(RN[k],11)}"></i>${c[k]}</span>`).join('');
const rpAll=()=>units.filter(u=>u.ow===ME&&!u.dead&&UT[u.type].mil);
/* aggiunge i tasti rapidi alle unità selezionate e decide la riga di ogni tasto: r=1 è la seconda riga */
function rpBtns(btns,s){const e=s[0];if(!e||e.ow!==ME)return btns;
 if(e.kind==='u'){const us=s.filter(u=>u.kind==='u'&&u.ow===ME),v=us.filter(u=>u.type==='villager'),m=us.filter(u=>UT[u.type].mil),q=[],get=a=>btns.find(b=>b.a===a);
  const ab=get('abil');if(ab&&!v.length)q.push(ab);
  if(v.length)for(const k of['food','wood','gold','stone'])q.push({a:'g:'+k,l:RN[k][0].toUpperCase()+RN[k].slice(1),t:'Cerca '+RN[k],hi:v.every(u=>rpDoing(u,k)),st:icSt(RN[k],24)});
  if(m.length){q.push({a:'hunt',l:'Attacca',sv:RPI.atk,hi:m.every(u=>u.hunt)});if(!v.length)q.push({a:'defend',l:'Difendi',sv:RPI.def},{a:'gath',l:'Raduna',sv:RPI.rad})}
  const ex=get('expl'),st=get('stop');if(ex&&v.length&&m.length)btns.splice(btns.indexOf(ex),1);else if(ex){ex.sv=RPI.expl;ex.c='';q.push(ex)}if(st){st.sv=RPI.stop;st.c='';q.push(st)}
  const rest=btns.filter(b=>!q.includes(b));for(const b of rest)b.r=v.length?1:0;return q.concat(rest)}
 if(btns.length>3)for(const b of btns)if(/^(rep|gate|mvb|dem2?:|unq)/.test(b.a))b.r=1;return btns}
/* riassunto di più unità: corto, perché sta in una colonna stretta */
function rpInfo(s,c){const v=s.filter(u=>u.type==='villager').length,m=s.filter(u=>UT[u.type].mil).length,L=()=>Object.entries(c).map(([k,n])=>n+' '+k.toLowerCase()).join(', ');if(v+m<s.length)return '<b>'+s.length+' unità</b><small>'+L()+'</small>';return m?'<b>'+(v?s.length+' unità':m+' soldati')+'</b><small>'+(v?v+(v>1?' villici, ':' villico, ')+m+(m>1?' soldati':' soldato'):L())+'</small>':'<b>'+v+' villici</b>'}
function barHTML(btns){const pa=players[ME].age,one=b=>{const z=b.c?21:24,k=b.a.split(':')[1],ic=b.a==='age'?'eta-successiva':k==='hero'||b.a==='abil'?'guerriero':ICB[k];
  const est=b.st?b.st:b.ep?epIc(b.ep,0,z):EIC[k]&&k!=='hero'?epIc(pa,k==='villager'?'uomo':EIC[k],z):ic?icSt(ic,z):'';
  return `<button class="ab${b.no?' no':''}${b.hi?' hi':''}" data-a="${b.a}"${b.t?` aria-label="${b.t}" title="${b.t}"`:''}>${b.sv||(est?`<i class="ic" style="${est}">${b.ch||''}</i>`:'')}<span>${b.l}</span>${b.c?`<small>${b.c}</small>`:''}</button>`};
 const A=btns.filter(b=>!b.r),B=btns.filter(b=>b.r);return `<div class="rw">${A.map(one).join('')}</div>`+(B.length?`<div class="rw r2">${B.map(one).join('')}</div>`:'')}
function rpTap(a){const us=sel.filter(u=>u.kind==='u'&&u.ow===ME),m=us.filter(u=>UT[u.type].mil);
 if(a.startsWith('g:')){const k=a.slice(2),v=us.filter(u=>u.type==='villager');if(v.length&&issue({c:'seek',k,u:ids(v)})){S('click');toast((v.length>1?'Cercano ':'Cerca ')+RN[k])}}
 else if(!m.length)return;
 else if(a==='hunt'){if(issue({c:'hunt',u:ids(m)})){S('click');toast(m.length>1?'All\'attacco! Continuano finché non dai un altro ordine':'All\'attacco! Continua finché non dai un altro ordine')}}
 else if(a==='defend'){if(issue({c:'defend',u:ids(m)})){S('click');toast('A difesa del paese')}}
 else if(a==='gath'){const L=rpAll();if(issue({c:'move',u:ids(L),x:m[0].x,y:m[0].y})){sel=L;S('click');marker(m[0].x,m[0].y,'#a6ff8f');toast(L.length>1?L.length+' unità si radunano qui':'Non hai altre truppe da radunare')}}}
/* misure vere delle barre: --tb fine delle risorse, --dk altezza del riquadro fisso in basso (tasti e minimappa), --pb inizio della parte coperta in basso.
   rpMid = centro della parte di mappa che si vede davvero: lì centerOn porta il punto richiesto */
let rpH='',rpT=0,rpB=0;const rpMid=()=>(rpT+innerHeight-rpB)/2;
function rpFit(){const q=x=>Math.round($(x).getBoundingClientRect()[x==='#top'?'bottom':'top']),d=document.documentElement.style,port=innerHeight>=innerWidth,dk=port?innerHeight-q('#dock'):0;d.setProperty('--dk',dk+'px');
 const hu=port?['#fgHud','#rzHud'].reduce((m,x)=>Math.max(m,$(x)?$(x).offsetHeight:0),0):0;d.setProperty('--hb',(hu?hu+4:0)+'px'); // gli avvisi stanno sopra il riquadro della missione

 const t=q('#top'),off=$('#panel').classList.contains('off'),b=off?dk:innerHeight-q('#panel'),k=t+'|'+b+'|'+dk;if(k===rpH)return;rpH=k;rpT=t;rpB=b;d.setProperty('--tb',t+'px');d.setProperty('--pb',b+'px')}
/* RAPIDI fine */
