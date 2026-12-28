"""Impronte dei file per la copia senza rete (sw.js): a ogni versione il telefono scarica solo i file cambiati, gli altri li riprende dalla copia di prima.
Uso: python tools/copia.py [cartelle]          riscrive le impronte (di solito alpha beta . ; senza cartelle: alpha)
     python tools/copia.py --controlla         dice se le impronte di alpha, beta e radice corrispondono ai file
Lo lanciano da soli alpha_a_beta.py (alpha e beta) e a_stabile.py (radice). Si rilancia ogni volta che cambia un disegno o il numero della copia.
Le impronte valgono solo per il numero di copia scritto in H.n: se si aumenta la copia e ci si dimentica di questo script, sw.js scarica tutto come prima e nessuno resta con disegni vecchi.
index.html e online.js non ci sono di proposito: si prendono sempre dalla rete."""
import sys, re, hashlib, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
SEMPRE = {'./', 'index.html', 'online.js'}
def elenco(w): return re.findall(r'"([^"]+)"', w[w.index('F=['):w.index('];', w.index('F=['))])
def impronta(p):
    b = p.read_bytes()
    if p.suffix in ('.json', '.js'): b = b.replace(b'\r\n', b'\n') # sul sito i testi hanno sempre \n
    return hashlib.sha256(b).hexdigest()[:12]
def riga(d, w):
    n = re.search(r"C=P\+'(\d+)'", w).group(1)
    return "const H={n:'%s',%s};" % (n, ','.join('"%s":"%s"' % (f, impronta(d / f)) for f in elenco(w) if f not in SEMPRE))
def scrivi(d):
    q = d / 'sw.js'; w = q.read_bytes().decode('utf8'); v, k = re.subn(r"^const H=\{.*\};$", lambda m: riga(d, w), w, flags=re.M)
    if k != 1: sys.exit('riga delle impronte non trovata in %s' % q)
    if v != w: q.write_bytes(v.encode('utf8'))
if __name__ == '__main__':
    a = sys.argv[1:]
    if '--controlla' in a:
        male = [c for c in ('alpha', 'beta', '.') if 'const H={' in (w := (R / c / 'sw.js').read_bytes().decode('utf8')) and riga(R / c, w) not in w]
        sys.exit('impronte da rifare: ' + ', '.join(male) if male else 0)
    for c in a or ['alpha']: scrivi(R / c); print('impronte rifatte:', c)
