"""Multiplayer leggero e senza ritardo su rete da telefono (27/12/2026): blocco RETE da tools/rete.js e i suoi agganci.
Uso: python tools/patch_rete.py <cartella>   (alpha, beta, o . per la stabile; serve patch_pezzi.py). Si può rilanciare: se il blocco c'è già viene solo aggiornato.
In alpha e beta rilancia prima patch_conquista.py, che aggiorna il blocco RECUPERO (rientro veloce)."""
import io, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); p = sys.argv[1] + '/index.html'
s = io.open(p, encoding='utf-8', newline='').read()
RT = io.open(os.path.join(H, 'rete.js'), encoding='utf-8').read().strip()
if '/* RETE inizio' in s:
    s = re.sub(r'/\* RETE inizio.*?/\* RETE fine \*/', lambda m: RT, s, flags=re.S)
    io.open(p, 'w', encoding='utf-8', newline='').write(s); print('blocco aggiornato'); sys.exit()
if 'PEZZO=' not in s: sys.exit('manca patch_pezzi.py')

def r(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('punto trovato %d volte invece di %d: %s' % (s.count(a), n, a[:90]))
    s = s.replace(a, b)
def rx(a, b):
    global s
    s, n = re.subn(a, lambda m: b, s, flags=re.S)
    if n != 1: sys.exit('punto (regex) trovato %d volte: %s' % (n, a[:90]))

# host: istantanee a differenze, una in viaggio per volta se la rete è lenta
rx(r"/\* istantanea per il collegamento c \(full.*?\*/\nfunction netSnap\(c,full\)\{.*?\nfunction netSnapAll\(full\)\{[^\n]*", RT)
r("f,r2(u.carry),u.ck||0", "f,intero(u.carry),u.ck||0")
r("b.queue.map(q=>[q.type,r2(q.t),q.tm||0])", "b.queue.map(q=>[q.type,Math.round(q.t*4)/4,q.tm||0])")
r("r[k]=o[k]&&typeof o[k]==='object'&&k==='u'?o[k].id:o[k];return r}", "r[k]=o[k]&&typeof o[k]==='object'&&k==='u'?o[k].id:typeof o[k]==='number'?r2(o[k]):o[k];return r}")
r("csend(c,netSnap(c,true))", "snapSend(c,true)", s.count("csend(c,netSnap(c,true))") or 1)
r("function hostMsg(c,m){\n", "function hostMsg(c,m){if(m.t==='k'){conferma(c,m.q);return}\n")
# ospite: ricompone, conferma e muove le unità senza scatti
r("function applySnap(s){now=s.n;", "function applySnap(s){if(!srotola(s))return;now=s.full||Math.abs(s.n-now)>.6?s.n:now+(s.n-now)*.2;")
r("dead:false,sx:nx,sy:ny,tx:nx,ty:ny,it:1};units.push(u)}", "dead:false};units.push(u)}")
rx(r"\n  else\{const far=Math\.abs\(nx-u\.x\)[^\n]*?u\.it=far\?1:0\}\n", "\n  passo(u,nx,ny,a[8]);\n")
r("u.st=a[7];const f=a[8];u.mv=!!(f&1);u.work=!!(f&2);u.north=!!(f&4);u.flip=!!(f&8);", "u.st=a[7];")
r("proj=s.PJ.map(", "proj=(s.full?[]:proj).concat((s.PJ||[]).map(")
r("t:a[4],z0:a[5]||undefined}));", "t:a[4],z0:a[5]||undefined})));")
rx(r"\nfunction guestTick\(dt\)\{[^\n]*", "")
r("guestTick(dtR)", "guestTick()")
r("function guestMsg(m){\n", "function guestMsg(m){if(m.t==='s'&&NET.conn){NET.conn.sp=0;OSP.t1=performance.now();csend(NET.conn,{t:'k',q:m.q})}\n")
r("if(NET.role==='host'&&NET.started&&running&&!over){tNet+=dt;", "spinte(t);if(NET.role==='host'&&NET.started&&running&&!over){tNet+=dt;")
if '/* RECUPERO inizio' in s:
    # rientro veloce quando la rete cambia o sparisce, e promemoria a differenze
    r(" for(const c of new Set(cs))if(c&&!c.gone&&c.open&&t-c.last>NET_TO*1000)c.cl();", " silenzio(t,gap);for(const c of new Set(cs))if(c&&!c.gone&&c.open&&t-c.last>NET_TO*1000)c.cl();")
    r("||NET.solo&&document.hidden){csend(c,{t:'no',wk:1,", "||(NET.solo||m.kv)&&document.hidden){csend(c,{t:'no',wk:1,")
    r(" if(m.t==='start'){NET.wl=[];", " if(m.t==='start'&&stessa(m)){NET.wl=[];NET.wantFull=NET.mb=true;for(const q of['#mpWait','#mpLost','#pause'])$(q).hidden=true;return}\n if(m.t==='start'){NET.mb=false;NET.wl=[];")
    r("if(m.full&&NET.wantFull){NET.wantFull=false;", "if(m.full&&NET.wantFull){NET.wantFull=false;if(NET.mb){NET.mb=false;running=!over;updVis();renderPanel(true);toast('Di nuovo in partita');return}")
    r(" if(m.t==='bk'){if(Array.isArray(m.O)&&Array.isArray(m.Q))NET.bk=m;return}", " if(m.t==='bk'){bkGet(m);return}")
io.open(p, 'w', encoding='utf-8', newline='').write(s); print('rete leggera inserita')
