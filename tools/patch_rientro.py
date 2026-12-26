"""Rientro nella partita multiplayer (25/12/2026): ganci fuori dal blocco RECUPERO, e vista condivisa tra alleati.
Uso: python tools/patch_rientro.py <cartella>   (dopo patch_conquista.py, che aggiorna il blocco da tools/recupero.js)
Si può rilanciare: se i ganci ci sono già non fa niente. Se un punto non si trova si ferma senza scrivere."""
import io, sys
p = sys.argv[1] + '/index.html'
s = io.open(p, encoding='utf-8', newline='').read()
if 'id="mpBack"' in s: print('ganci già presenti'); sys.exit()

def r(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('punto non trovato o non unico (%d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)

# menu: tasto per rientrare
r('<div class="row"><button class="go" id="mpHost">', '<div class="row"><button class="go" id="mpBack" hidden></button></div><div class="row"><button class="go" id="mpHost">')
r("$('#mpJoin').onclick=", "$('#mpBack').onclick=()=>{if(loaded<LIST.length){toast('Sto caricando la grafica…');return}const q=mpLast();if(!q){backBtn();return}mpJoinUI();$('#mpIn').value=q.c;mpJoin(q.c)};backBtn();\n$('#mpJoin').onclick=")
r("NET.lob=[];$('#mpBox').hidden=true;$('#menu').hidden=true;finishStart();", "NET.lob=[];mpLast(NET.code);$('#mpBox').hidden=true;$('#menu').hidden=true;finishStart();")
r("NET.cfg=m.cfg;NET.gen=m.g||0;", "NET.cfg=m.cfg;NET.gen=m.g||0;mpLast(NET.code);")
r("function showEnd(){if(NET.role==='local')dropSave();", "function showEnd(){if(NET.role==='local')dropSave();else mpLast('');")
# pausa: codice della stanza e chi l'ha messa
r("$('#pzInfo').textContent=p.civ.name+' · '+EP[p.age-1].n;", "$('#pzInfo').textContent=p.civ.name+' · '+EP[p.age-1].n+(NET.role!=='local'?' · Stanza '+NET.code:'');")
r("else if(NET.role==='host')for(const o in NET.conns)csend(NET.conns[o],{t:'pause',on});", "else if(NET.role==='host'){NET.pb=on?ME:null;tBk=99;for(const o in NET.conns)csend(NET.conns[o],{t:'pause',on})}")
r("if(c.o!=null){setPause(!!m.on,true);", "if(c.o!=null&&NET.conns[c.o]===c){NET.pb=m.on?c.o:null;tBk=99;setPause(!!m.on,true);")
r(" toAI(o);tBk=99;if(players[o].alive)", " toAI(o);tBk=99;unpause(o);keepRoom(true);if(!c.bye){NET.sk=performance.now()+300000;NET.skN=performance.now()+20000}if(players[o].alive)")
# l'host resta rintracciabile e, se è rimasto solo, cerca gli altri
r("if(NET.role==='host'&&NET.started&&!over){tBk+=dt;", "if(NET.role==='host'&&NET.started&&!over){tKR+=dt;tKF+=dt;if(tKF>30)keepRoom(players.some(p=>p.id!==ME&&p.tok&&!NET.conns[p.id]));else if(tKR>5)keepRoom();if(NET.sk&&t<NET.sk&&t>NET.skN&&!NET.sp&&!NET.wk&&alone())probe();tBk+=dt;")
r("if(e.type==='unavailable-id'){pr.destroy();mpHost()}", "if(NET.started)return;if(e.type==='unavailable-id'){pr.destroy();mpHost()}")
r("gen:0,bk:null,lt:0,wk:false,", "gen:0,bk:null,lt:0,wk:false,sp:false,sk:0,skN:0,pb:null,")
# rientro: vale il numero dei messaggi, non la build; chi ha cambiato telefono riprende il suo posto
r(" if(m.t==='hello'){if(m.ver!==MPV){", " if(m.t==='hello'){if(NET.started&&(NET.wk||performance.now()-(NET.lt||performance.now())>NET_TO*1000)){csend(c,{t:'no',wk:1,m:'Chi ospita ha il gioco in secondo piano: riprova tra poco.'});return}\n  if(NET.started&&m.pr!=null&&(NET.gen||0)>m.pr&&alone()){csend(c,{t:'no',wk:1,m:''});return}\n  if(m.ver!==MPV&&!(NET.started&&m.nv===NV)){")
r("const o=players.findIndex(p=>p.id!==ME&&p.tok&&p.tok===m.tok);if(o<0||over){csend(c,{t:'no',m:'La partita è già iniziata.'});return}", "const o=over?-1:seatOf(m);if(o<0){csend(c,{t:'no',m:over?'La partita è finita.':'La partita è già iniziata e non ci sono posti liberi. Se sei appena uscito, riprova tra qualche secondo.'});return}if(NET.sp)NET.rc++;NET.sk=0;")
# entrare con il codice
r("},15000);\n  pr.on('error'", "},20000);\n  pr.on('error'")
r("csend(c,{t:'hello',ver:MPV,civ:pick,hero:profHero(pick),bonus:profBonus(false),tok:myTok()})})}})}).catch(", "csend(c,helloMsg())})}})}).catch(")
# vista condivisa: si vede anche quello che vedono gli alleati (amici o computer)
r("for(const u of units)if(u.ow===ME)mark(u.x,u.y,sightOf(u));for(const b of blds)if(b.ow===ME)mark(", "for(const u of units)if(!foe(u.ow,ME))mark(u.x,u.y,sightOf(u));for(const b of blds)if(!foe(b.ow,ME))mark(")
io.open(p, 'w', encoding='utf-8', newline='').write(s); print('ganci del rientro inseriti')
