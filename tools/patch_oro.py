#!/usr/bin/env python3
"""Gettone dorato nella Forgia per l'eroe usabile (Carlo 14/12/2026).
Uso: python tools/patch_oro.py <cartella>   (alpha, beta oppure . per la stabile)
La casella dell'eroe diventa dorata quando si puo' evocare in partita:
leggenda vinta + carta posseduta + 10 vittorie (o profilo alpha). Nessuna scritta aggiunta.
Ripetibile: se la modifica c'e' gia' non fa nulla."""
import sys, pathlib
ROW_OLD = """'<button class="fgm'+(d?' ok':'')+(F.unl(n)?'':' lk')+'" data-fg="'+n+'">"""
ROW_NEW = """'<button class="fgm'+(d?' ok':'')+(F.unl(n)?'':' lk')+(d&&PROF.cards[n]&&(PROF.wins>=10||PROF.adm)?' oro':'')+'" data-fg="'+n+'">"""
CSS_OLD = ".fgm.ok{border-image-source:url(assets/ui2_carta-on.webp)}"
CSS_NEW = CSS_OLD + (".fgm.oro{position:relative;isolation:isolate}"
  ".fgm.oro::before{content:'';position:absolute;inset:-6px;z-index:-1;border-radius:5px;pointer-events:none;opacity:.6;"
  "background:linear-gradient(160deg,#c9a24d,#9a7426 50%,#6f5016);box-shadow:inset 0 0 0 1.5px #e2c069}"
  ".fgm.oro i{color:#fff0c4}")
def patch(p):
    s = p.read_text(encoding='utf8')
    if '.fgm.oro' in s: print(p, 'gia\' fatto'); return
    for a, b in ((ROW_OLD, ROW_NEW), (CSS_OLD, CSS_NEW)):
        if s.count(a) != 1: sys.exit('%s: attesa 1 occorrenza, trovate %d: %s' % (p, s.count(a), a[:50]))
        s = s.replace(a, b)
    p.write_text(s, encoding='utf8', newline=''); print(p, 'ok')
root = pathlib.Path(__file__).resolve().parent.parent
patch(root / sys.argv[1] / 'index.html')
patch(root / 'tools' / 'forgia.js')
