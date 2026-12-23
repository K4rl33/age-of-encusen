/* CONQUISTA inizio — il Centro di un paese non si distrugge: passa a chi lo sconfigge (non nelle missioni). Blocco gestito da tools/patch_conquista.py: modifica tools/conquista.js e rilancia lo script. */
const tcCiv=b=>b.type==='tc'?CIVS.find(c=>c.cx-1===b.x&&c.cy-1===b.y)||null:null;
const canConq=(e,src)=>e.kind==='b'&&e.type==='tc'&&!!src&&foe(src.ow,e.ow)&&!FG.on&&!RZ.on;
function takeB(b,by){b.ow=by;b.queue=[];b.rally=null;b.worker=null;b.popw=false;
 for(const u of units)if(u.tgt===b&&!(u.st==='attack'&&foe(u.ow,by))){u.st='idle';u.tgt=null;u.path=[];u.sc=0}}
function conquer(b,by){const from=b.ow,q=players[from],P=players[by],n=(tcCiv(b)||q.civ).name;takeB(b,by);b.hp=Math.round(b.maxhp*.4);q.cqBy=by;
 fxs.push({k:'ring',x:b.x+b.w/2,y:b.y+b.h/2,t:0,dur:1.2,r:3.5,c:'#ffd76a'});if(from===ME||by===ME){S(by===ME?'ageup':'alarm');panelSig=''}
 for(const p of players)if(isHum(p.id))say(p.id,p.id===by?'Hai conquistato '+n+'! Il Centro ora è tuo':p.id===from?P.civ.name+' ha conquistato '+n+(units.some(u=>u.ow===from)?': riprendilo con i tuoi soldati!':''):P.civ.name+' ha conquistato '+n)}
/* paese sconfitto (niente Centro né abitanti): anche gli altri suoi edifici passano a chi ha preso il Centro */
function takeRest(p){const by=p.cqBy;if(by==null||!players[by]||!players[by].alive||NET.role==='guest')return;for(const b of blds)if(b.ow===p.id)takeB(b,by)}
/* di chi è un'unità o un edificio: paese, alleato o nemico */
const relOf=e=>e.ow===ME?'tuo':foe(e.ow,ME)?'nemico':'alleato',selC=e=>e.ow===ME?'#a6ff8f':foe(e.ow,ME)?'#ff6b5a':'#7fc8ff';
const nameOf=e=>e.kind==='u'?(e.type==='hero'?e.hd.n:uName(e.type,players[e.ow],uSet(e))):e.type==='wall'?wallName(e):bName(e.type,players[e.ow]);
function whoTag(e){if(e.ow===ME){const c=e.kind==='b'&&tcCiv(e);return c&&c!==players[ME].civ?'<small class="who">'+esc(c.name)+' · <b style="color:#a6ff8f">conquistato</b></small>':''}
 const p=players[e.ow],r=relOf(e),c=e.kind==='b'&&tcCiv(e);return '<small class="who"><i style="background:'+p.color+'"></i>'+esc(p.civ.name)+' · <b style="color:'+selC(e)+'">'+r+'</b>'+(c&&c!==p.civ?' · ex '+esc(c.name):'')+'</small>'}
const whoTxt=e=>nameOf(e)+' · '+players[e.ow].civ.name+' ('+relOf(e)+')';
/* tenere premuto 2 secondi con un dito (senza trascinare) toglie la selezione */
const HOLD_MS=2000;
function holdStart(d){clearTimeout(d.ht);d.ht=setTimeout(()=>{if(drag!==d||d.far||ptrs.size!==1||!running||!sel.length||placing||moving)return;d.held=true;sel=[];renderPanel(true);S('select');try{navigator.vibrate&&navigator.vibrate(25)}catch(e){}},HOLD_MS)}
/* CONQUISTA fine */
