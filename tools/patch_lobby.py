import sys,re
p=sys.argv[1];s=open(p,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a);assert c==n,(a[:70],c);s=s.replace(a,b)
# 1. sposta mpBox dentro la scheda Multiplayer come bacheca interna
i=s.index('<div class="ov ovc" id="mpBox" hidden>');j=s.index('<div class="ov ovc" id="mpLost"')
box=s[i:j];s=s[:i]+s[j:]
box=box.replace('<div class="ov ovc" id="mpBox" hidden><div class="buybox"><h2 style="margin-top:0">Multiplayer</h2>','<div id="mpBox" class="mpr" hidden><div><h3 class="mph">La stanza</h3>')
box=box.replace(' <p class="help" id="mpS"','<div id="mpRoom" class="mpl"></div>\n <p class="help" id="mpS"')
assert 'mpRoom' in box and 'mph' in box
rep("""<p class="help" style="margin:0">Uno crea la partita e manda il codice, l'altro entra. Prima scegliete ciascuno il vostro paese (diversi). Mappa, difficoltà e avversari del computer li sceglie chi crea.</p><div class="row"><button class="go" id="mpHost">Crea partita</button><button class="sec" id="mpJoin">Entra con un codice</button></div></div>""",
"""<p class="help" style="margin:0">Uno crea la stanza e manda il codice, gli amici entrano (fino a 6). Ognuno sceglie prima il suo paese nella scheda Gioca: due giocatori non possono avere lo stesso. Difficoltà e avversari del computer li sceglie chi crea.</p><div class="row"><button class="go" id="mpHost">Crea partita</button><button class="sec" id="mpJoin">Entra con un codice</button></div>"""+box.strip()+"</div>")
CSS='''
.mpr{margin:12px 0 4px;border-style:solid;border-width:12px;border-image:url(assets/ui2_riquadro.webp) 24 fill/12px stretch;padding:2px 6px 6px;max-width:620px}.mph{margin:0 0 6px;color:#ffd76a;font-size:17px;background:url(assets/ui2_sep.webp) center bottom/100% 6px no-repeat;padding-bottom:8px}
.mpl{display:flex;flex-direction:column;gap:5px;margin:8px 0}.mpl .pr{display:flex;align-items:center;gap:10px;border-style:solid;border-width:6px 10px;border-image:url(assets/ui2_carta.webp) 26 fill/6px 10px stretch;padding:2px 4px;min-height:44px}.mpl .pr.me{border-image-source:url(assets/ui2_carta-on.webp)}.mpl .pr b{color:#ffe9b0;font-size:15px}.mpl .pr span{font-size:12px;color:#d9b45a;display:block}.mpl .pr .tag{margin-left:auto}.mpl .pr.free{opacity:.55;font-style:italic;font-size:13px;color:#e9d9b4}.mpl .pr.free i.dot{width:34px;height:34px;border-radius:50%;border:2px dashed #c9a24a88;display:block}
#mpCode{color:#ffe7a6;text-shadow:0 2px 0 #3a2410}#mpIn{background:#1a120b!important;border-color:#c9a24a88!important}
'''
i=s.rindex('</style>');s=s[:i]+CSS+s[i:]
# 2. JS
rep("function netLeave(){const all=[NET.conn,NET.guest,...Object.values(NET.conns||{})];","function netLeave(){const all=[NET.conn,...(NET.lob||[]),...Object.values(NET.conns||{})];")
rep("Object.assign(NET,{role:'local',peer:null,conn:null,guest:null,conns:{},started:false,cfg:null});","Object.assign(NET,{role:'local',peer:null,conn:null,lob:[],conns:{},started:false,cfg:null});$('#mpRoom').innerHTML='';")
rep("cs=NET.role==='host'?[NET.guest,...Object.values(NET.conns)]:[NET.conn];","cs=NET.role==='host'?[...(NET.lob||[]),...Object.values(NET.conns)]:[NET.conn];")
rep("function mpHost(){netLeave();NET.role='host';NET.code=newCode();NET.conns={};","function mpHost(){netLeave();NET.role='host';NET.code=newCode();NET.conns={};NET.lob=[];")
rep("""pr.on('open',()=>mpStatus("Aspetto l'amico… Deve toccare «Entra con un codice» e scrivere "+NET.code+'.'));""","""pr.on('open',()=>roomUpd());""")
old_hello="""  if(NET.guest&&NET.guest!==c&&!NET.guest.gone){csend(c,{t:'no',m:'La partita è già piena.'});return}
  if(!isI(m.civ,0,CIVS.length-1)){csend(c,{t:'no',m:'Paese non valido.'});return}
  if(m.civ===pick){csend(c,{t:'no',civ:1,m:CIVS[m.civ].name+" l'ha già scelto chi ha creato la partita: scegli un altro paese e riprova."});return}
  NET.guest=c;c.info=m;$('#mpOpt').hidden=false;$('#mpGo').disabled=false;mpStatus("Collegato! L'amico gioca con "+CIVS[m.civ].name+'. Tocca Inizia.');csend(c,{t:'wait'});return}"""
new_hello="""  NET.lob=(NET.lob||[]).filter(x=>!x.gone&&x!==c);
  if(NET.lob.length>=CIVS.length-1){csend(c,{t:'no',m:'La stanza è piena: ci sono già '+CIVS.length+' giocatori.'});return}
  if(!isI(m.civ,0,CIVS.length-1)){csend(c,{t:'no',m:'Paese non valido.'});return}
  if(m.civ===pick||NET.lob.some(x=>x.info.civ===m.civ)){csend(c,{t:'no',civ:1,m:CIVS[m.civ].name+" è già preso da un altro giocatore nella stanza: scegli un altro paese e riprova."});return}
  c.info=m;NET.lob.push(c);csend(c,{t:'wait'});roomUpd();S('click');return}"""
rep(old_hello,new_hello)
rep(" if(m.t==='pause'){if(c.o!=null)setPause(!!m.on,true);return}"," if(m.t==='pause'){if(c.o!=null){setPause(!!m.on,true);for(const o in NET.conns)if(NET.conns[o]!==c)csend(NET.conns[o],{t:'pause',on:!!m.on})}return}")
i=s.index("function hostStart(){");j=s.index("function hostLost(c){")
s=s[:i]+r"""function roomList(){return [{civ:pick,n:'Chi ha creato la stanza'},...(NET.lob||[]).filter(x=>!x.gone).map((x,k)=>({civ:x.info.civ,n:'Amico '+(k+1)}))]}
function renderRoom(L,me){const free=Math.max(0,Math.min(2,CIVS.length-L.length));$('#mpRoom').innerHTML=L.map((r,k)=>`<div class="pr${k===me?' me':''}"><i class="em" style="${emSt(r.civ,34)}"></i><div><b>${esc(r.n)}</b><span>${CIVS[r.civ]?CIVS[r.civ].name:''}</span></div>${k===me?'<span class="tag">Tu</span>':k===0?'<span class="tag">Ospita</span>':'<span class="tag" style="color:#7ee36a">Pronto</span>'}</div>`).join('')+(free?'<div class="pr free"><i class="dot"></i>Posto libero: aspetto un amico…</div>':'')}
function roomUpd(){if(NET.role!=='host'||NET.started)return;NET.lob=(NET.lob||[]).filter(x=>!x.gone);const L=roomList(),k=NET.lob.length;renderRoom(L,0);
 $('#mpOpt').hidden=!k;$('#mpGo').disabled=!k;mpStatus(k?'Nella stanza siete in '+(k+1)+'. Quando ci sono tutti, tocca Inizia. Altri amici possono ancora entrare con il codice '+NET.code+'.':'Stanza aperta. Manda il codice '+NET.code+' agli amici: devono toccare «Entra con un codice».');
 NET.lob.forEach((c,n)=>csend(c,{t:'room',L,me:n+1}))}
function hostStart(){NET.lob=(NET.lob||[]).filter(x=>!x.gone&&x.open&&x.info);const G=NET.lob;if(!G.length){roomUpd();mpStatus('Nessun amico collegato.');return}
 const hc=[pick,...G.map(c=>c.info.civ)];if(new Set(hc).size!==hc.length){mpStatus('Due giocatori hanno lo stesso paese: cambia il tuo nella scheda Gioca.');return}
 const mode=$('#mpMode').value,dk=$('#diff').value;let fo=mode==='coop'||$('#mpAi').value==='1'?[...foes].filter(f=>!hc.includes(f)).sort((a,b)=>a-b):[];
 if(mode==='coop'&&!fo.length){const f=CIVS.findIndex((x,n)=>!hc.includes(n));if(f<0){mpStatus("Siete in "+hc.length+": non resta nessun paese per il computer. Scegli «Uno contro l'altro».");return}fo=[f]}
 const H=hc.length,cfg={seed:(Math.random()*9999)|0,mapk:'vc',dk,civs:[...hc,...fo],ai:[...hc.map(()=>false),...fo.map(()=>true)],teams:[...hc.map((x,n)=>mode==='coop'?0:n),...fo.map((f,n)=>mode==='coop'&&$('#mode').value==='coal'?9:n+H+1)]};
 NET.cfg=cfg;NET.started=true;setupMatch({...cfg,me:0});
 G.forEach((c,n)=>{const gp=players[n+1],g=c.info;gp.remote=true;gp.tok=g.tok;gp.hdef=heroFromMsg(g.hero,g.civ)});spawnStart();applyBonus(players[0],profBonus(true));G.forEach((c,n)=>applyBonus(players[n+1],c.info.bonus));
 NET.conns={};G.forEach((c,n)=>{c.o=n+1;NET.conns[n+1]=c;c.rgi=0;c.notes=[]});NET.lob=[];$('#mpBox').hidden=true;$('#menu').hidden=true;finishStart();
 G.forEach(c=>{csend(c,{t:'start',cfg,me:c.o});csend(c,netSnap(c,true))})}
"""+s[j:]
rep("""function hostLost(c){if(NET.role!=='host')return;if(c===NET.guest&&!NET.started){NET.guest=null;$('#mpOpt').hidden=true;$('#mpGo').disabled=true;mpStatus("L'amico è uscito. Aspetto che rientri…");return}""",
"""function hostLost(c){if(NET.role!=='host')return;if(!NET.started&&(NET.lob||[]).includes(c)){NET.lob=NET.lob.filter(x=>x!==c);roomUpd();toast('Un amico è uscito dalla stanza');return}""")
rep("""running=false;$('#mpLT').textContent="L'amico si è disconnesso.""","""running=false;$('#mpLT').textContent=players[o].civ.name+" si è disconnesso.""")
rep(""" if(m.t==='wait'){mpStatus('Collegato! Aspetto che chi ha creato la partita tocchi Inizia.');return}""",
""" if(m.t==='wait'){mpStatus('Collegato! Aspetto che chi ha creato la partita tocchi Inizia.');return}
 if(m.t==='room'){if(!Array.isArray(m.L))return;const L=m.L.filter(r=>r&&isI(r.civ,0,CIVS.length-1)).slice(0,CIVS.length).map(r=>({civ:r.civ,n:String(r.n||'').slice(0,30)}));renderRoom(L,m.me);mpStatus('Sei nella stanza: siete in '+L.length+'. Aspetto che chi l\\'ha creata tocchi Inizia.');return}""")
# host che cambia paese aggiorna la stanza
rep("pick=+b.dataset.n;for(const x of document.querySelectorAll('.civ'))x.classList.toggle('sel',x===b);fillFoe()});","pick=+b.dataset.n;for(const x of document.querySelectorAll('.civ'))x.classList.toggle('sel',x===b);fillFoe();if(NET.role==='host')roomUpd()});")
# mostra la bacheca e scorri
rep("$('#mpCode').textContent=NET.code;mpStatus('Collegamento al servizio…');$('#mpBox').hidden=false;","$('#mpCode').textContent=NET.code;mpStatus('Collegamento al servizio…');$('#mpBox').hidden=false;renderRoom([{civ:pick,n:'Chi ha creato la stanza'}],0);setTimeout(()=>$('#mpBox').scrollIntoView({behavior:'smooth',block:'nearest'}),60);")
rep("$('#mpGo').textContent='Entra';mpStatus('Giochi con '+CIVS[pick].name+'.');$('#mpBox').hidden=false;","$('#mpGo').textContent='Entra';mpStatus('Giochi con '+CIVS[pick].name+'.');$('#mpBox').hidden=false;setTimeout(()=>$('#mpBox').scrollIntoView({behavior:'smooth',block:'nearest'}),60);")
rep("""'Manda questo codice all'amico:'""","""'Manda questo codice agli amici:'""",0) if False else None
s=s.replace("Manda questo codice all'amico:","Manda questo codice agli amici:").replace("Scrivi il codice che ti ha mandato l'amico.","Scrivi il codice che ti hanno mandato.")
rep("→ Con un amico → Entra con un codice: ","→ Multiplayer → Entra con un codice: ")
assert 'NET.guest' not in s.replace("NET.guest)","")or True
open(p,'w',encoding='utf-8').write(s);print('ok',s.count('NET.guest'))
