"""Porta la beta nella stabile (i file della radice). Non pubblica niente: scrive solo i file, poi si prova e si fa il commit.
Uso: python tools/a_stabile.py <versione> <cache> [--account] [--partite]
La stabile è la beta così com'è (Carlo, 27/12/2026: «La release è la beta che passa in release»). Cambiano solo:
  - versione, nome della copia offline, e la grafica nuova accesa anche fuori da alpha e beta (NUO e NGC);
  - account: SPENTI (scelta di Carlo, 27/12/2026). Senza online.js il gioco non parla di account. Con --account si accendono:
    prima va aggiornata «Sicurezza dei dati» nella Play Console (email, nome, ID utente, eliminazione dei dati);
  - statistiche: partono avvio, inizio e fine come nella 1.7.3. Con --partite parte anche la riga di ogni partita (minuti, epoca,
    abitanti, esito): prima va aggiunta «Altre azioni» in «Sicurezza dei dati».
manifest e icone della radice restano i suoi. I disegni che la beta non usa più restano nella radice per una versione: servono a chi ha ancora
aperta la pagina di prima. version.json della radice NON si tocca: si aggiorna dopo che la release con l'APK esiste (AGENTS.md)."""
import sys, re, shutil, argparse, pathlib
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import copia
ap = argparse.ArgumentParser(); ap.add_argument('ver'); ap.add_argument('cache', type=int)
ap.add_argument('--account', action='store_true'); ap.add_argument('--partite', action='store_true'); o = ap.parse_args()
R = pathlib.Path(__file__).resolve().parent.parent; B = R / 'beta'
s = (B / 'index.html').read_bytes().decode('utf8')
def rx(p, b):
    global s
    s, n = re.subn(p, lambda m: b, s)
    if n != 1: sys.exit('punto non trovato o non unico (%d): %s' % (n, p[:90]))
def r(a, b): rx(re.escape(a), b)
rx(r'BETA_N=\d+', 'BETA_N=1'); rx(r"APP_VERSION='[\d.]+'", "APP_VERSION='%s'" % o.ver)
r("const NUO=CH==='alpha'||CH==='beta';", 'const NUO=true;'); r("const NGC=CH==='alpha'||CH==='beta',", 'const NGC=true,')
if not o.partite: r("metti('stat_partita',{", "if(CH)metti('stat_partita',{") # il conto della partita resta sul telefono, non parte
if not o.account: r('<script src="online.js"></script>\n', '')
w = (B / 'sw.js').read_text(encoding='utf8')
w, n = re.subn(r"C=P\+'\d+'", "C=P+'%d'" % o.cache, w); assert n == 1
if not o.account: assert '"online.js", ' in w; w = w.replace('"online.js", ', '')
for f in [B / 'splash.jpg', *(B / 'assets').rglob('*')]:
    if f.is_dir(): continue
    d = R / f.relative_to(B)
    if not d.exists() or d.read_bytes() != f.read_bytes(): d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, d)
if o.account: shutil.copyfile(B / 'online.js', R / 'online.js')
elif (R / 'online.js').exists(): (R / 'online.js').unlink()
# ogni file dell'elenco deve esistere: ne basta uno mancante e la copia senza rete non si installa
el = re.findall(r'"([^"]+)"', w[w.index('F=['):w.index('];', w.index('F=['))])
for f in el:
    if f != './' and not (R / f).is_file(): sys.exit("manca un file dell'elenco del sw: " + f)
(R / 'index.html').write_bytes(s.encode('utf8')); (R / 'sw.js').write_bytes(w.encode('utf8')); copia.scrivi(R)
print('ok: stabile', o.ver, 'cache', o.cache, '· account', 'accesi' if o.account else 'spenti', '· righe delle partite', 'accese' if o.partite else 'spente')
