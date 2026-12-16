#!/usr/bin/env python3
"""Scrigno apribile anche dalla schermata di fine partita (bug segnalato a Carlo il 16/12/2026).
Prima: a fine partita il riquadro del profilo mostrava "Apri lo scrigno" ma il tasto non era
collegato a nulla, e la finestra dello scrigno sarebbe rimasta sotto la schermata di vittoria.
Uso: python tools/patch_scrigno.py <cartella>   (alpha, beta oppure . per la stabile)
Ripetibile: se la modifica c'e' gia' non fa nulla."""
import sys, pathlib
SUBS = [
 ("$('#endL').innerHTML=profHTML()}", "endProf()}"),
 ("function renderProf(){updSaveBtn();$('#prof').innerHTML=profHTML();const c=$('#chestGo');if(c)c.onclick=openChest}",
  "function renderProf(){updSaveBtn();$('#prof').innerHTML=profHTML();const c=$('#chestGo');if(c)c.onclick=openChest}\n"
  "function endProf(){const e=$('#endL');e.innerHTML=profHTML();const c=e.querySelector('#chestGo');if(c){c.id='chestEnd';c.onclick=openChest}}"),
 ("Tutte le missioni di oggi completate: lo scrigno ti aspetta nel menu!", "Tutte le missioni di oggi completate: apri lo scrigno qui sotto (oppure dopo, dal Profilo)!"),
 ("$('#chestBox').hidden=false;renderProf();renderCards()}", "$('#chestBox').hidden=false;renderProf();renderCards();if(!$('#end').hidden)endProf()}"),
]
CSS = "#chestBox{z-index:30}#chestGo,#chestEnd{display:block;margin:8px auto 0!important}"
def patch(p):
    s = p.read_text(encoding='utf8')
    if 'function endProf(' in s: print(p, "gia' fatto"); return
    for a, b in SUBS:
        if s.count(a) != 1: sys.exit('%s: attesa 1 occorrenza, trovate %d: %s' % (p, s.count(a), a[:60]))
        s = s.replace(a, b)
    i = s.rfind('</style>'); s = s[:i] + CSS + s[i:]
    p.write_text(s, encoding='utf8', newline=''); print(p, 'ok')
patch(pathlib.Path(sys.argv[1]) / 'index.html')
