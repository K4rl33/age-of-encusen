#!/usr/bin/env python3
"""Tasti della barra colorati secondo a cosa servono: guerra rossa, risorse verde, fede viola, altre costruzioni color legno chiaro; comandi e abitanti restano di legno scuro.
Uso: python tools/patch_colori.py <cartella canale>   (dopo patch_basso.py; si può rilanciare; poi patch_icone.py, che mette le classi sui tasti)
Lo stile sta in tools/colori.css, chi prende quale colore in tsTema (tools/icone.js). I disegni sono il legno di assets/nu/ui2_puls*.webp riverniciato:
per cambiare tinta si cambia TINTE e si rilancia. Serve Pillow e numpy."""
import re, sys, pathlib
import numpy as np
from PIL import Image
H = pathlib.Path(__file__).resolve().parent; A = pathlib.Path(sys.argv[1])
# gruppo -> disegno di partenza -> colore medio del legno. Cambia anche la luce, non solo la tinta: così si distinguono pure per chi vede male rosso e verde
TINTE = {'costr': {'': (112, 88, 62), '-on': (76, 60, 42), '-no': (74, 62, 49)},
         'guerra': {'': (116, 46, 39), '-on': (70, 27, 24), '-no': (68, 41, 38)},
         'cerca': {'': (40, 71, 65), '-on': (23, 41, 37), '-no': (38, 54, 50)},
         'fede': {'': (76, 63, 96), '-on': (48, 40, 61), '-no': (55, 49, 63)}}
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
