/* VOLUME inizio — musica ed effetti si alzano e si abbassano (Carlo, 27/12/2026: «mettere la possibilità di alzare abbassare volume musica ed effetti»).
   Blocco gestito da tools/patch_volume.py: modifica tools/volume.js e rilancia lo script.
   Due righe uguali nella pausa (#volP) e in Profilo > Audio (#volM): altoparlante che spegne e riaccende, cursore, percentuale. Il volume vero sta in
   window.SND (vol, set, get): 70 è il livello di sempre, 100 circa il doppio. Le voci in dialetto seguono «Effetti». */
{const e=document.createElement('style');e.textContent=`
#pause{overflow:auto}#pause .pz{margin:auto}
.vols{display:grid;gap:6px;max-width:460px;margin:8px 0}#pause .vols{margin:10px auto}
.vol{display:grid;grid-template-columns:46px 1fr auto;align-items:center;column-gap:4px;text-align:left}
.vol .vmu,#pause .pz .vol .vmu{grid-row:1/3;width:46px;height:52px;min-width:0;min-height:0;margin:0;padding:9px 6px;background:none;border:0;color:#e9d9b4}
.vol .vmu svg{display:block;width:100%;height:100%;filter:drop-shadow(0 1px 1px #000)}.vol .vx,.vol.off .vo{display:none}.vol.off .vx{display:inline}.vol.off .vmu{opacity:.6}
.vol b{color:#f4e6c8;font-size:15px}.vol i{font-style:normal;font-size:14px;color:#ffd76a;font-variant-numeric:tabular-nums}.vol.off i{color:#e9d9b4;opacity:.75}
.vol span{grid-column:2/4;display:block;touch-action:pan-y;cursor:pointer}
.vol input{pointer-events:none;display:block;width:100%;height:34px;margin:0;padding:0;background:none;border:0;-webkit-appearance:none;appearance:none}
.vol input::-webkit-slider-runnable-track{height:10px;border-radius:5px;border:1px solid #0009;box-shadow:inset 0 2px 3px #000b,0 1px 0 #ffffff1f;background:linear-gradient(90deg,#b98a45 var(--v),#1a120b var(--v))}
.vol input::-moz-range-track{height:8px;border-radius:5px;border:1px solid #0009;background:linear-gradient(90deg,#b98a45 var(--v),#1a120b var(--v))}
.vol input::-webkit-slider-thumb{-webkit-appearance:none;width:28px;height:28px;margin-top:-10px;border-radius:50%;border:2px solid #1c130c;background:radial-gradient(circle at 38% 32%,#a39682,#6f6455 55%,#453c31);box-shadow:0 2px 4px #000a,inset 0 0 0 2px #ffffff14}
.vol input::-moz-range-thumb{width:24px;height:24px;border-radius:50%;border:2px solid #1c130c;background:radial-gradient(circle at 38% 32%,#a39682,#6f6455 55%,#453c31)}
.vol input:focus-visible{outline:2px solid #ffe9b0;outline-offset:2px;border-radius:6px}
@media (max-height:500px){#pause .vols{grid-template-columns:1fr 1fr;gap:4px 18px;margin:4px auto;max-width:none}}`;document.head.append(e);
 const R=[],TH=28; /* TH = larghezza del pomello */
 const mostra=()=>{for(const q of R){const on=SND.get(q.k),n=on?Math.round(SND.vol(q.k)*100):0;q.d.classList.toggle('off',!on);q.r.value=n;q.r.style.setProperty('--v',`calc(${TH/2}px + (100% - ${TH}px)*${n/100})`);
  q.r.setAttribute('aria-valuetext',on?n+' per cento':q.no);q.i.textContent=on?n+'%':q.no;q.b.setAttribute('aria-pressed',on?'true':'false')}};
 const prova=k=>{if(k==='e')S('chop')}; /* un colpo d'ascia per sentire quanto è forte; la musica si sente già */
 if(window.SND)for(const id of['#volP','#volM']){const box=$(id);if(!box)continue;for(const[k,l,no]of[['m','Musica','spenta'],['e','Effetti','spenti']]){
  const d=document.createElement('div');d.className='vol';
  d.innerHTML=`<button type="button" class="vmu" aria-label="${l}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 9.5h4L12 5v14l-5-4.5H3z" fill="currentColor" stroke-linejoin="round"/><g class="vo"><path d="M15.5 9a4.2 4.2 0 0 1 0 6"/><path d="M18.3 6.3a8 8 0 0 1 0 11.4"/></g><path class="vx" d="M16 9.5l5 5m0-5l-5 5"/></svg></button><b>${l}</b><i></i><span><input type="range" min="0" max="100" step="5" aria-label="Volume ${l.toLowerCase()}"></span>`;
  const q={k,no,d,b:d.querySelector('button'),i:d.querySelector('i'),r:d.querySelector('input')};R.push(q);box.append(d);
  q.b.onclick=()=>{SND.set(k,!SND.get(k));mostra();prova(k)};
  /* portato a zero si spegne; riaccendendolo torna al livello che aveva prima di essere trascinato */
  let pr=0;const metti=v=>{if(!pr)pr=SND.vol(k);SND.vol(k,v/100);mostra();prova(k)},lascia=()=>{if(pr&&!SND.get(k)){SND.vol(k,pr);SND.set(k,false);mostra()}pr=0};
  q.r.oninput=()=>metti(+q.r.value);q.r.onchange=lascia; /* tastiera e lettori di schermo */
  /* dito e mouse: li legge la riga, non il cursore del browser, così è uguale ovunque (iPhone muove solo il pomello, Android cambia il volume anche a chi sta scorrendo il menu).
     Col dito si muove solo dopo 6 px di lato, o con un tocco secco; se il dito scorre in su o in giù la pagina si prende il gesto e il volume resta com'era */
  const z=q.r.parentNode,dove=x=>{const c=q.r.getBoundingClientRect();return Math.max(0,Math.min(100,Math.round((x-c.left-TH/2)/(c.width-TH)*20)*5))};let t=null;
  const va=x=>{const v=dove(x);if(v!==(SND.get(k)?Math.round(SND.vol(k)*100):0))metti(v)};
  z.onpointerdown=e=>{if(e.button||t)return;t={id:e.pointerId,x:e.clientX,on:e.pointerType!=='touch'};try{z.setPointerCapture(e.pointerId)}catch(_){}if(t.on)va(e.clientX)};
  z.onpointermove=e=>{if(!t||e.pointerId!==t.id)return;if(Math.abs(e.clientX-t.x)>6)t.on=true;if(t.on)va(e.clientX)};
  z.onpointerup=e=>{if(!t||e.pointerId!==t.id)return;t=null;va(e.clientX);lascia()};
  z.onpointercancel=e=>{if(!t||e.pointerId!==t.id)return;t=null;lascia()};
 }}
 if(window.SND)mostra()}
/* VOLUME fine */
