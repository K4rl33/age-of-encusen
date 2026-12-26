"""Attesa di chi esce dal multiplayer (26/12/2026): ganci fuori dal blocco RECUPERO.
Uso: python tools/patch_aspetta.py <cartella>   (dopo patch_conquista.py e patch_rientro.py)
Si può rilanciare: se i ganci ci sono già non fa niente. Se un punto non si trova si ferma senza scrivere."""
import io, sys
p = sys.argv[1] + '/index.html'
s = io.open(p, encoding='utf-8', newline='').read()
if 'id="mpWait"' in s: print('ganci già presenti'); sys.exit()

def r(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('punto non trovato o non unico (%d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)

# avviso in basso: la mappa resta visibile
r('<div class="ov ovc" id="mpLost" hidden>', '<div id="mpWait" hidden><div class="buybox"><h2 id="mpWT" style="margin-top:0"></h2><p id="mpWP"></p><div class="row"><button class="go" id="mpW1">Continua senza</button><button class="sec" id="mpW2">Manda il codice</button><button class="sec" id="mpW3">Torna al menu</button></div></div></div>\n<div class="ov ovc" id="mpLost" hidden>')
r(".ov.ovc{padding:10px;align-items:center}", ".ov.ovc{padding:10px;align-items:center}\n#mpWait{position:fixed;inset:0;z-index:9;display:flex;align-items:flex-end;justify-content:center;padding:10px 10px calc(10px + env(safe-area-inset-bottom));background:linear-gradient(#0000 35%,#000a)}#mpWait .buybox{width:100%;max-width:460px}#mpWait p{margin:8px 0}#mpWait .row{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}")
r("$('#mpBack').onclick=", "$('#mpW1').onclick=()=>goOn();$('#mpW2').onclick=()=>$('#mpShare').click();$('#mpW3').onclick=()=>$('#bNew').click();\n$('#mpBack').onclick=")
# la partita riparte solo se non si aspetta nessuno
r("function setPause(on,remote){if(!players.length||over)return;running=!on;", "function setPause(on,remote){if(!players.length||over)return;running=!on&&!waiting();")
r(" toAI(o);tBk=99;unpause(o);", " if(!players[o].alive)toAI(o);tBk=99;unpause(o);")
r("if(players[o].alive)sayAll(players[o].civ.name+' è uscito: la partita continua, ora lo gioca il computer')}", "waitUpd()}")
r("for(const p of players)if(p.remote&&p.grace&&!NET.conns[p.id]&&now>p.grace){toAI(p.id);sayAll(p.civ.name+' non è rientrato: ora lo gioca il computer')}", "")
r("if(NET.sk&&t<NET.sk&&t>NET.skN", "if(NET.sk&&(t<NET.sk||waiting())&&t>NET.skN")
r("p.remote=true;p.ai=false;p.gm=1;p.grace=0}", "p.remote=true;p.ai=false;p.gm=1}")
r("tBk=99;sayAll(players[o].civ.name+' è rientrato in partita');return}", "waitUpd();sayAll(players[o].civ.name+' è rientrato in partita');return}")
r(" if(m.t==='bye'){c.bye=true;c.cl()}}\nconst TMC", " if(m.t==='go'){if(c.o!=null&&NET.conns[c.o]===c)goOn();return}\n if(m.t==='bye'){c.bye=true;c.cl()}}\nconst TMC")
r(" if(m.t==='bk'){", " if(m.t==='wa'){if(Array.isArray(m.L)&&players.length)setWait(m.L.filter(o=>isI(o,0,players.length-1)));return}\n if(m.t==='bk'){")
r("if(m.t==='start'){const re=", "if(m.t==='start'){NET.wl=[];$('#mpWait').hidden=true;const re=")
r("skN:0,pb:null,", "skN:0,pb:null,wl:[],")
r("$('#mpLost').hidden=true;$('#bSpd').hidden=false}", "$('#mpLost').hidden=true;$('#mpWait').hidden=true;$('#bSpd').hidden=false}")
# chi entra mentre l'host è in un'altra app aspetta che torni, invece di doverci riprovare a mano
r(" if(m.t==='no'){mpStatus(m.m);$('#mpGo').disabled=false;", " if(m.t==='no'){mpStatus(m.m);$('#mpGo').disabled=false;if(m.wk&&!NET.started){const rc=NET.rc;mpStatus('Chi ospita ha il gioco in secondo piano: ti faccio entrare appena torna.');setTimeout(()=>{if(NET.rc===rc&&NET.role==='guest'&&!NET.started&&!NET.conn)mpJoin(NET.code)},3000)}")
# chi riapre il gioco subito dopo essere uscito trova già aperta la scheda con «Rientra nella partita»
r("addEventListener('pagehide',()=>{", "addEventListener('pagehide',()=>{if(NET.role!=='local'&&NET.started&&!over)mpLast(NET.code);")
r("$('.tabs').addEventListener('click',", "setTimeout(()=>{const q=mpLast();if(q&&Date.now()-q.t<9e5&&NET.role==='local'&&!running&&!players.length)$('[data-t=tabMp]').click()},0);\n$('.tabs').addEventListener('click',")
io.open(p, 'w', encoding='utf-8', newline='').write(s); print('ganci dell\'attesa inseriti')
