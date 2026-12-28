#!/usr/bin/env python3
"""Tasto che riporta la vista al Centro del villaggio, uno dopo l'altro se sono più d'uno (Carlo, 28/12/2026).
Uso: python tools/patch_centri.py <cartella canale>   (dopo patch_basso.py e patch_icone.py; si può rilanciare)
Codice in tools/centri.js; posto e misure del tasto (#bHome) in tools/basso.css."""
import re, sys, pathlib
H = pathlib.Path(__file__).resolve().parent; p = pathlib.Path(sys.argv[1]) / 'index.html'
s = p.read_bytes().decode('utf8'); js = (H / 'centri.js').read_bytes().decode('utf8').strip()
def r(a, b):
    """mette b al posto di a; se b c'è già non fa niente"""
    global s
    if b in s: return
    if s.count(a) != 1: sys.exit('gancio trovato %d volte: %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)
if '/* CENTRI inizio' in s: s = re.sub(r'/\* CENTRI inizio.*?/\* CENTRI fine \*/', lambda m: js, s, flags=re.S)
else: r("$('#bSpd').onclick=", js + "\n$('#bSpd').onclick=")
r('title="Esercito"><i data-ic="guerriero"></i></button></div>', 'title="Esercito"><i data-ic="guerriero"></i></button><button class="ib" id="bHome" aria-label="Torna al Centro del villaggio" title="Torna al Centro del villaggio"><i></i></button></div>')
# il disegno è il Centro dell'epoca in cui si è
r("if(NGON)$('#bIdle i').style.cssText=tsSt(p.age,'uomo');", "if(NGON)$('#bIdle i').style.cssText=tsSt(p.age,'uomo');$('#bHome i').style.cssText=NGON?tsSt(p.age,'centro'):epIc(p.age,'centro-villaggio',28);")
# «Riquadro» non c'è più dal 26/12: il riquadro si fa col dito fermo, come dice già la stessa voce
r('pizzica per lo zoom, "Riquadro" per selezionare un gruppo.', "pizzica per lo zoom. Il tasto col Centro del villaggio, in basso, riporta lì la vista quando non hai niente di selezionato: se hai più Centri, ogni tocco passa al successivo.")
p.write_bytes(s.encode('utf8')); print('centri', sys.argv[1], 'ok')
