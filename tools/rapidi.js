/* RAPIDI inizio — tasti rapidi di villici (cerca cibo, legno, oro, pietra) e truppe (offensivo, difensivo, proteggi) e barra comandi compatta. Blocco gestito da tools/patch_rapidi.py: modifica tools/rapidi.js e rilancia lo script. */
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
   if(D[q]>=0||!psVa(i,j,a,b))continue;D[q]=d+1;Q[n++]=q}}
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
function rpCmd(cmd,us,o){if(cmd.c==='seek')return rpSeek(us,cmd.k)}

/* ---------- barra comandi ---------- */
const rpSvg=d=>`<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="#f4e6c8" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
const RPI={atk:rpSvg('<path d="M4 3.5l10.5 11M20 3.5L9.5 14.5M12.5 17l4.5-4.5M11.5 17L7 12.5M15.5 15.5L20 20.5M8.5 15.5L4 20.5"/>'),
 def:rpSvg('<path d="M12 3l7.5 2.5v5.5c0 4.800-3 8.200-7.5 10-4.5-1.800-7.5-5.200-7.5-10V5.5z"/><path d="M12 7v9M8 11h8"/>'),
 pro:rpSvg('<path d="M3 11L12 3.5 21 11M5.5 9.500V20h5"/><path d="M17 11.500l4.500 1.500v3c0 2.800-1.800 4.600-4.500 5.500-2.700-.900-4.500-2.700-4.500-5.500v-3z" fill="#f4e6c8"/>'),
 seg:rpSvg('<circle cx="16.8" cy="5.600" r="2.600"/><path d="M12.600 20.500v-5.300a4.200 4.200 0 0 1 8.400 0v5.300"/><circle cx="6.200" cy="11" r="2"/><path d="M3 20.500v-2.300a3.200 3.200 0 0 1 6.400 0v2.300"/>'),
 rad:rpSvg('<path d="M6 21V3.5M6 4.5c4-2 7 2 12.5 0v8c-5.5 2-8.5-2-12.5 0"/>'),
 expl:rpSvg('<circle cx="12" cy="12" r="8.5"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>'),
 stop:rpSvg('<path transform="translate(.8 .1) scale(.93)" d="M4.300 15.200V9.300a1.550 1.550 0 0 1 3.100 0v3.200M7.400 12V6a1.600 1.600 0 0 1 3.200 0v5.500M10.600 11.500V4.400a1.600 1.600 0 0 1 3.200 0v7.100M13.800 12V6.200a1.600 1.600 0 0 1 3.200 0v8.300M17 14.500l1.700-2.400a1.550 1.550 0 0 1 2.600 1.700l-3.900 5.800c-1.400 2-3.200 2.900-6 2.900-4.300 0-7.100-2.900-7.100-7.300"/>')/* mano aperta: alt (Carlo, 27/12) */};
/* costo con le icone delle risorse al posto delle parole */
const cIc=c=>Object.keys(c).filter(k=>c[k]>0).map(k=>`<span class="ci"><i style="${icSt(RN[k],11)}"></i>${c[k]}</span>`).join('');
const rpAll=()=>units.filter(u=>u.ow===ME&&!u.dead&&UT[u.type].mil);
/* aggiunge i tasti rapidi alle unità selezionate e decide la riga di ogni tasto: r=1 è la seconda riga */
function rpBtns(btns,s){const e=s[0];if(!e||e.ow!==ME)return btns;
 if(e.kind==='u'){const us=s.filter(u=>u.kind==='u'&&u.ow===ME),v=us.filter(u=>u.type==='villager'),m=us.filter(u=>UT[u.type].mil),q=[],get=a=>btns.find(b=>b.a===a);
  const ab=get('abil');if(ab&&!v.length)q.push(ab);
  if(v.length)for(const k of['food','wood','gold','stone'])q.push({a:'g:'+k,l:RN[k][0].toUpperCase()+RN[k].slice(1),t:'Cerca '+RN[k],hi:v.every(u=>rpDoing(u,k)),st:icSt(RN[k],24)});
  if(m.length&&!v.length)q.push({a:'at:o',l:'Offensivo',t:'Atteggiamento offensivo',sv:RPI.atk,hi:m.every(u=>u.at!=='d')},{a:'at:d',l:'Difensivo',t:'Atteggiamento difensivo',sv:RPI.def,hi:m.every(u=>u.at==='d')},{a:'pro',l:'Proteggi',t:'Proteggi un edificio',sv:RPI.pro,hi:m.every(u=>u.gd)});
  if(!v.length&&us.some(sgPuo))q.push({a:'sgu',l:'Segui',t:'Segui un compagno',sv:RPI.seg,hi:us.filter(sgPuo).every(u=>u.sg)});
  const ex=get('expl'),st=get('stop');if(ex&&v.length&&m.length)btns.splice(btns.indexOf(ex),1);else if(ex){ex.sv=RPI.expl;ex.c='';q.push(ex)}if(st){st.sv=RPI.stop;st.c='';q.push(st)}
  const rest=btns.filter(b=>!q.includes(b));for(const b of rest)b.r=v.length?1:0;
  if(innerHeight>=innerWidth)for(const b of rest)if(b.a.startsWith('b:')){b.t=b.l;b.l=b.l.split(' ')[0]} // in verticale nomi corti: tasti tutti larghi uguali
  return q.concat(rest)}
 if(btns.length>3)for(const b of btns)if(/^(rep|gate|mvb|dem\w?:|unq)/.test(b.a))b.r=1;return btns}
/* riassunto di più unità: corto, perché sta in una colonna stretta */
function rpInfo(s,c){const v=s.filter(u=>u.type==='villager').length,m=s.filter(u=>UT[u.type].mil).length,L=()=>Object.entries(c).map(([k,n])=>n+' '+(n>1?k.toLowerCase().replace(/^(\S*)[oe](?=\s|$)/,'$1i'):k.toLowerCase())).join(', ');if(v+m<s.length)return '<b>'+s.length+' unità</b><small>'+L()+'</small>';return m?'<b>'+(v?s.length+' unità':m+' soldati')+'</b><small>'+(v?v+(v>1?' villici, ':' villico, ')+m+(m>1?' soldati':' soldato'):L())+'</small>':'<b>'+v+' villici</b>'}
function barHTML(btns){const pa=players[ME].age,one=b=>{tsNome(b);const z=b.c?21:24,k=b.a.split(':')[1],ic=b.a==='age'?'eta-successiva':k==='hero'||b.a==='abil'?'guerriero':ICB[k];
  const est=b.st?b.st:b.ep?epIc(b.ep,0,z):EIC[k]&&k!=='hero'?epIc(pa,k==='villager'?'uomo':EIC[k],z):ic?icSt(ic,z):'';
  return `<button class="ab${b.no?' no':''}${b.hi?' hi':''}${tsTema(b)}" data-a="${b.a}"${b.t?` aria-label="${b.t}" title="${b.t}"`:''}>${b.sv||tsIc(b,pa)||(est?`<i class="ic" style="${est}">${b.ch||''}</i>`:'')}<span>${b.l}</span>${b.c?`<small>${b.c}</small>`:''}</button>`};
 const A=btns.filter(b=>!b.r),B=btns.filter(b=>b.r);return `<div class="rw">${A.map(one).join('')}</div>`+(B.length?`<div class="rw r2">${B.map(one).join('')}</div>`:'')}
function rpTap(a){const us=sel.filter(u=>u.kind==='u'&&u.ow===ME);
 if(a.startsWith('g:')){const k=a.slice(2),v=us.filter(u=>u.type==='villager');if(v.length&&issue({c:'seek',k,u:ids(v)})){S('click');toast((v.length>1?'Cercano ':'Cerca ')+RN[k])}}
}
/* misure vere delle barre: --tb fine delle risorse, --pl e --pb altezza della barra in basso (0 in orizzontale senza selezione), --hb riquadro della missione.
   rpMid = centro della parte di mappa che si vede davvero: lì centerOn porta il punto richiesto */
let rpH='',rpT=0,rpB=0;const rpMid=()=>(rpT+innerHeight-rpB)/2;
function rpFit(){const q=x=>$(x).getBoundingClientRect(),H=x=>$(x)?$(x).offsetHeight:0,port=innerHeight>=innerWidth,t=Math.round(q('#top').bottom),off=$('#panel').classList.contains('off')&&!port,
  pl=off?0:Math.round(innerHeight-q('#panel').top),hu=port?Math.max(H('#fgHud'),H('#rzHud')):0,hb=hu?hu+12:0,k=[t,pl,hb,innerWidth].join();
 if(k===rpH)return;rpH=k;rpT=t;rpB=pl;const d=document.documentElement.style;d.setProperty('--tb',t+'px');d.setProperty('--pl',pl+'px');d.setProperty('--pb',pl+'px');d.setProperty('--hb',hb+'px')}
/* RAPIDI fine */
