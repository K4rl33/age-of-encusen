"""Porta l'alpha in beta, tutta: dal 26/12/2026 anche Bettinzone e la Resistenza (deciso da Carlo).
Uso: python tools/alpha_a_beta.py <build beta> <cache beta> "<nota di version.json>"
Riscrive beta/index.html, beta/sw.js, beta/online.js e beta/version.json partendo da alpha/ e copia gli assets nuovi.
Rifà anche le impronte dei file in alpha/sw.js e beta/sw.js (tools/copia.py).
Copia anche splash.jpg (dal 27/12/2026 la beta ha le schermate nuove); non tocca manifest e icone della beta. Le differenze tra i canali (salvataggi, account) le decide CH nel codice."""
import sys, re, json, shutil, pathlib
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import copia
root = pathlib.Path(__file__).resolve().parent.parent
A, B = root / 'alpha', root / 'beta'
build, cache, nota = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
s = (A / 'index.html').read_bytes().decode('utf8')

def rx(p, b):
    global s
    s, n = re.subn(p, lambda m: b, s, flags=re.S)
    if n != 1: sys.exit('punto non trovato o non unico (%d): %s' % (n, p[:90]))

# numeri
rx(r'BETA_N=\d+', 'BETA_N=%d' % build)
w = (A / 'sw.js').read_text(encoding='utf8')
w, n = re.subn(r"C=P\+'\d+'", "C=P+'%d'" % cache, w); assert n == 1
v = json.loads((B / 'version.json').read_text(encoding='utf8')); v['build'] = build; v['note'] = nota
(B / 'index.html').write_bytes(s.encode('utf8'))
(B / 'sw.js').write_bytes(w.encode('utf8'))
(B / 'version.json').write_bytes(json.dumps(v, ensure_ascii=False).encode('utf8'))
shutil.copyfile(A / 'online.js', B / 'online.js')
shutil.copyfile(A / 'splash.jpg', B / 'splash.jpg')
for f in (A / 'assets').rglob('*'):
    q = f.relative_to(A)
    if f.is_dir(): continue
    d = B / q
    if not d.exists() or d.read_bytes() != f.read_bytes():
        d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, d); print('+', q)
# disegni che l'alpha non ha più: via anche dalla beta
for f in (B / 'assets').rglob('*'):
    if f.is_file() and not (A / f.relative_to(B)).exists(): f.unlink(); print('-', f.relative_to(B))
copia.scrivi(A); copia.scrivi(B) # impronte dei file per sw.js: senza, il telefono riscarica tutto
print('ok: beta build', build, 'cache', cache)
