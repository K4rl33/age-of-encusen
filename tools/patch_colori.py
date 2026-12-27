#!/usr/bin/env python3
"""Tasti della barra con lo sfondo del loro gruppo: costruzione color mattone, ricerca delle risorse verde bosco.
Uso: python tools/patch_colori.py <cartella canale>   (dopo patch_basso.py; si può rilanciare)
Lo stile sta in tools/colori.css. I disegni sono il legno di assets/nu/ui2_puls*.webp riverniciato: per cambiare tinta
si cambia TINTE e si rilancia. Serve Pillow e numpy."""
import re, sys, pathlib
import numpy as np
from PIL import Image
H = pathlib.Path(__file__).resolve().parent; A = pathlib.Path(sys.argv[1])
# gruppo -> disegno di partenza -> colore medio del legno. Il mattone è anche più chiaro del verde, così si distinguono pure senza i colori
TINTE = {'costr': {'': (116, 68, 48), '-on': (78, 44, 31), '-no': (74, 50, 41)},
         'cerca': {'': (40, 71, 65), '-on': (23, 41, 37)}}
nuovi = []
for g, T in TINTE.items():
    for v, c in T.items():
        a = np.asarray(Image.open(A / f'assets/nu/ui2_puls{v}.webp').convert('RGBA')).astype(np.float32)
        L = a[..., :3] @ np.array([.3, .59, .11], np.float32); m = L[30:90, 40:360].mean()
        f = (L / m)[..., None]; k = .65 * np.clip((f - 1.1) / .4, 0, 1)  # gli spigoli in luce restano di legno: niente bagliori
        o = np.clip(f ** 1.15 * np.array(c, np.float32) * (1 - k) + a[..., :3] * 1.15 * k, 0, 255)
        n = f'assets/nu/ui2_{g}{v}.webp'; nuovi.append(n)
        Image.fromarray(np.dstack([o, a[..., 3]]).round().astype(np.uint8), 'RGBA').save(A / n, quality=88, method=6)

p = A / 'index.html'; s = p.read_bytes().decode('utf8')
css = '<style id="coloriCss">' + (H / 'colori.css').read_text(encoding='utf8').strip() + '</style>'
if '<style id="coloriCss">' in s: s = re.sub(r'<style id="coloriCss">.*?</style>', lambda m: css, s, flags=re.S)
else:
    if s.count('</body>') != 1 or 'id="bassoCss"' not in s: sys.exit('prima lancia patch_basso.py')
    s = s.replace('</body>', css + '\n</body>')
# un tasto spento non deve scrivere sopra i vicini: «serve Età del Ferro» diventa «2ª epoca», come sul mercato
s = s.replace("c:lock?'serve '+EP[1].n:", "c:lock?'2ª epoca':")
p.write_bytes(s.encode('utf8'))

# copia offline
w = (A / 'sw.js').read_bytes().decode('utf8'); q = '"assets/nu/ui2_puls.webp"'
if w.count(q) != 1: sys.exit('copia offline: manca ' + q)
m = [n for n in nuovi if '"%s"' % n not in w]
if m: w = w.replace(q, q + ''.join(', "%s"' % n for n in m))
(A / 'sw.js').write_bytes(w.encode('utf8')); print('ok,', len(nuovi), 'disegni,', len(m), 'nuovi nella copia offline')
