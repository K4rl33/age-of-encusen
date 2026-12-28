"""Una sola schermata di caricamento per volta, avviso di versione nuova e copia senza rete che scarica solo i file cambiati.
Uso: python tools/patch_carica.py <alpha|beta>   (si può rilanciare)
Mette in index.html i blocchi tools/carica.js (al posto della schermata iniziale e della registrazione di sw.js) e tools/avviso.js, e in sw.js il codice di tools/sw_codice.js."""
import sys, re, pathlib
R = pathlib.Path(__file__).resolve().parent.parent; T = R / 'tools'; D = R / sys.argv[1]
sys.dont_write_bytecode = True; sys.path.insert(0, str(T)); import copia
q = D / 'index.html'; s = q.read_bytes().decode('utf8')
leggi = lambda n: (T / n).read_bytes().decode('utf8').replace('\r\n', '\n').rstrip('\n')
def cambia(rx, nuovo, fl=re.S):
    global s
    s, n = re.subn(rx, lambda m: nuovo, s, flags=fl)
    if n != 1: sys.exit('punto non trovato o non unico (%d): %s' % (n, rx[:80]))
# 1. schermata iniziale: dopo una ricarica o tornando dall'accesso non si rivede; se la ricarica è avvenuta mentre c'era, la barra riparte da dov'era
INIZIO = '''<script>{const v=innerHeight>innerWidth,p=document.querySelector("#splash"),f=p.querySelector(".f"),C=window.CARICA={da:0,salta:false};if(v)f.classList.add("v");f.querySelector("img").src=v?"assets/splash-v.jpg":"splash.jpg";
/* barra: lasciata da CARICA (tools/carica.js) quando la pagina si ricarica mentre c'è ancora la schermata iniziale */
try{const k=(/\\/alpha\\//.test(location.pathname)?"enca-":/\\/beta\\//.test(location.pathname)?"encb-":"enc-")+"barra";C.da=+sessionStorage.getItem(k)||0;sessionStorage.removeItem(k)}catch(e){}
if(C.da){p.querySelector("#lbi").style.width=C.da*100+"%";p.querySelector("small").textContent="Aggiorno il gioco…"}
else{const n=performance.getEntriesByType&&performance.getEntriesByType("navigation")[0];C.salta=!!n&&n.type==="reload"||/[?&#](code|access_token|error)=/.test(location.search+location.hash);if(C.salta)p.style.display="none"}}</script>'''
cambia(r'<script>\{const v=innerHeight>innerWidth,(?:f=document|p=document).*?</script>', INIZIO)
# 2. avviso
if '/* AVVISO inizio' in s: cambia(r'/\* AVVISO inizio.*?/\* AVVISO fine \*/', leggi('avviso.js'))
else: cambia(r"let updInfo=null;\nfunction checkUpdate\(\).*?\n\$\('#updGo'\)\.onclick=[^\n]*\n\$\('#updNo'\)\.onclick=[^\n]*", leggi('avviso.js'))
if '#upd{top:auto;bottom:calc(var(--pb,8px) + 30px)}' in s: s = s.replace('#upd{top:auto;bottom:calc(var(--pb,8px) + 30px)}', '#upd{top:auto;bottom:calc(var(--pb,8px) + 30px);box-sizing:border-box;width:min(94vw,420px)}')
# 3. caricamento e service worker
if '/* CARICA inizio' in s: cambia(r'/\* CARICA inizio.*?/\* CARICA fine \*/', leggi('carica.js'))
else:
    cambia(r"\{const sp=\$\('#splash'\),bi=\$\('#lbi'\),t0=performance\.now\(\).*?sp\.addEventListener\('click',fin\)\}", leggi('carica.js'))
    cambia(r'\n<script>if\("serviceWorker" in navigator&&location\.protocol==="https:"\)\{const had=[^\n]*</script>', '')
# 3b. dopo una ricarica il menu c'è già mentre la grafica arriva: chi tocca «Gioca» o «Riprendi» in quel momento non deve toccare due volte (attendi: tools/carica.js)
for prima, poi in (("function openSave(id){", "openSave(id)"), ("$('#mpHost').onclick=()=>{", "$('#mpHost').onclick()"), ("$('#mpBack').onclick=()=>{", "$('#mpBack').onclick()"), ("$('#mpJoin').onclick=()=>{", "$('#mpJoin').onclick()"),
                   ("F.start=n=>{", "F.start(n)"), ("F.start=(ci,mission)=>{", "F.start(ci,mission)"), ("fo.unshift(ally);", "$('#bStart').onclick()")):
    v = prima + "if(!pronti()){toast('Sto caricando la grafica…');return}"; n = prima + "if(!pronti()){attendi(()=>%s);return}" % poi
    if n not in s:
        if s.count(v) != 1: sys.exit('punto non trovato: ' + prima)
        s = s.replace(v, n)
q.write_bytes(s.encode('utf8'))
# 4. sw.js: restano nome, elenco dei file e impronte, il resto è tools/sw_codice.js
q = D / 'sw.js'; w = q.read_bytes().decode('utf8'); testa = w[:w.index('];', w.index('F=[')) + 2]
q.write_bytes((testa + "\nconst H={};\n" + leggi('sw_codice.js') + '\n').encode('utf8')); copia.scrivi(D)
print('ok:', sys.argv[1])
