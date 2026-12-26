"""Entrare con il codice a partita iniziata, anche se avviata da soli (26/12/2026): ganci fuori dal blocco RECUPERO.
Uso: python tools/patch_unisciti.py <cartella>   (dopo patch_conquista.py, patch_rientro.py, patch_aspetta.py e patch_pezzi.py)
Si può rilanciare. Se un punto non si trova si ferma senza scrivere."""
import io, sys
p = sys.argv[1] + '/index.html'
s = io.open(p, encoding='utf-8', newline='').read()
if 'id="pzCode"' in s: print('ganci già presenti'); sys.exit()

def r(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('punto non trovato o non unico (%d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)

# pausa: codice e invito
r('chi ha lo stesso numero di squadra è alleato.</p>', 'chi ha lo stesso numero di squadra è alleato.</p><p class="help" style="margin:6px 0 0"><b style="color:#ffd76a">A partita iniziata</b>: il codice è nella pausa, anche se giochi da solo contro il computer. Chi lo scrive in «Entra con un codice» prende un paese guidato dal computer.</p>')
r('<div class="row"><button class="go" id="bResume">Riprendi</button></div>', '<div class="row"><button class="go" id="bResume">Riprendi</button></div><p id="pzCode" hidden></p><div class="row"><button class="sec" id="pzInv" hidden>Invita un amico</button></div>')
r("+(NET.role!=='local'?' · Stanza '+NET.code:'');", ";soloOpen();pzCode();")
r("$('#mpBack').onclick=", "$('#pzInv').onclick=()=>$('#mpShare').click();\n$('#mpBack').onclick=")
r(".ov.ovc{padding:10px;align-items:center}", ".ov.ovc{padding:10px;align-items:center}\n#pause #pzCode{margin:10px auto 0;text-align:center;color:#ffd76a;font-weight:600}#mpRoom button.seat{width:100%;background:none;border-color:#0000;text-align:left;font:inherit;color:inherit;cursor:pointer;min-height:52px}#mpRoom button.seat span{display:block}")
r("function setupMatch(cfg){", "function setupMatch(cfg){CFGL=cfg;")
r("const n=saveGame();if(!n){toast('Non riesco a salvare la partita');return}running=false;", "const n=saveGame();if(!n){toast('Non riesco a salvare la partita');return}netLeave();running=false;")
r("pb:null,wl:[],", "pb:null,wl:[],solo:false,solP:false,solE:false,hold:null,")
# istantanea intera: elenco delle risorse rimaste (in una partita ripresa da un salvataggio non si sa quali sono finite)
r("if(full)s.full=1;return s}", "if(full){s.full=1;s.RK=res.filter(r=>!r.dead).map(r=>r.y*MW+r.x)}return s}")
r(" for(const k of s.RG||[]){const r=resAt[k];", " if(s.RK){const K=new Set(s.RK);s.RG=res.filter(r=>!K.has(r.y*MW+r.x)).map(r=>r.y*MW+r.x)}\n for(const k of s.RG||[]){const r=resAt[k];")
r("r.dead=true;resAt[k]=null;resGone.push(k);", "r.dead=true;if(r.vg)VG.gone(r);resAt[k]=null;resGone.push(k);")
# host: chi entra a partita iniziata
r("if(NET.started&&(NET.wk||performance.now()-(NET.lt||performance.now())>NET_TO*1000)){", "if(NET.started&&(NET.wk||performance.now()-(NET.lt||performance.now())>NET_TO*1000)||NET.solo&&document.hidden){")
r("if(m.ver!==MPV&&!(NET.started&&m.nv===NV)){", "if(m.ver!==MPV&&!(live()&&m.nv===NV)){")
i = s.index("  if(NET.started){const o=over?-1:seatOf(m);"); j = s.index("  NET.lob=(NET.lob||[]).filter(x=>!x.gone&&x!==c);", i)
s = s[:i] + """  if(live()){if(over||NET.solo&&!soloOk()){csend(c,{t:'no',m:'La partita è finita.'});return}
   if(CFGL&&CFGL.mapk==='vg'&&!m.vg){csend(c,{t:'no',m:'Questa partita usa la mappa grande, che il tuo dispositivo non riesce a disegnare.'});return}
   const o=seatOf(m);if(o===-2){csend(c,{t:'no',m:'Non c\\'è posto: tutti i paesi sono già guidati da un giocatore. Se sei appena uscito, riprova tra qualche secondo.'});return}
   if(o<0){c.info=m;csend(c,seatMsg());return}seatIn(c,o,m);return}
""" + s[j:]
r(" if(m.t==='go'){if(c.o!=null", " if(m.t==='take'){if(!c.info||c.o!=null||!live()||over)return;if(!freeSeats().includes(m.o)){csend(c,freeSeats().length?seatMsg():{t:'no',m:'Non c\\'è più posto: tutti i paesi sono già guidati da un giocatore.'});return}const q=c.info;c.info=null;seatIn(c,m.o,q);return}\n if(m.t==='full'){if(c.o!=null&&NET.conns[c.o]===c)seatFull(c);return}\n if(m.t==='go'){if(c.o!=null")
# ospite
r("if(m.t==='no'){mpStatus(m.m);$('#mpGo').disabled=false;", "if(m.t==='no'){mpStatus(m.m);$('#mpGo').disabled=false;$('#mpGo').hidden=false;$('#mpRoom').innerHTML='';")
r(" if(m.t==='start'){NET.wl=[];", " if(m.t==='seats'){seatPick(m);return}\n if(m.t==='start'&&m.cfg&&m.cfg.mapk==='vg'&&!VG.ok){const c=NET.conn;NET.hold=c;mpStatus('Carico la mappa…');VG.go('vg',()=>{if(NET.hold!==c)return;NET.hold=null;if(NET.conn!==c)return;guestMsg(m);csend(c,{t:'full'})},()=>{if(NET.hold!==c)return;netLeave();mpStatus('Non riesco a caricare la mappa: controlla la rete e riprova.');$('#mpGo').disabled=false});return}\n if(NET.hold&&NET.hold===NET.conn&&m.t!=='bye')return;\n if(m.t==='start'){NET.wl=[];")
r("$('#mpRoom').addEventListener('click',e=>{", "$('#mpRoom').addEventListener('click',e=>{const q=e.target.closest('[data-seat]');if(q&&NET.role==='guest'&&NET.conn){csend(NET.conn,{t:'take',o:+q.dataset.seat});mpStatus('Entro in partita…');$('#mpRoom').innerHTML='';return}\n ")
io.open(p, 'w', encoding='utf-8', newline='').write(s); print('ganci di «unisciti» inseriti')
