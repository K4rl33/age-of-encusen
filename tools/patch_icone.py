#!/usr/bin/env python3
"""Iconcine dei tasti dai disegni della grafica nuova, epoca per epoca.
Uso: python tools/patch_icone.py <cartella canale>   (dopo patch_colori.py; si può rilanciare)
Codice in tools/icone.js, stile in tools/icone.css; l'aggancio nella barra è in tools/rapidi.js (barHTML).
I fogli assets/nu/tasti.webp e assets/nu/icons.webp li prepara /mnt/project-files/grafica-nuova/tappa10-icone/icone.py (senza Astra)."""
import re, sys, pathlib
H = pathlib.Path(__file__).resolve().parent; A = pathlib.Path(sys.argv[1]); p = A / 'index.html'
s = p.read_bytes().decode('utf8'); rd = lambda f: (H / f).read_text(encoding='utf8').strip()
def r(a, b, fatto):
    global s
    if fatto in s: return
    if s.count(a) != 1: sys.exit('gancio trovato %d volte: %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)
js, css = rd('icone.js'), '<style id="iconeCss">' + rd('icone.css') + '</style>'
if '/* ICONE inizio' in s: s = re.sub(r'/\* ICONE inizio.*?ICONE fine \*/', lambda m: js, s, flags=re.S)
else: r('/* RAPIDI inizio', js + '\n/* RAPIDI inizio', '/* ICONE inizio')
r("${b.sv||(est?`<i class=\"ic\"", "${b.sv||tsIc(b,pa)||(est?`<i class=\"ic\"", 'tsIc(b,pa)')
r('one=b=>{const z=b.c?21:24', 'one=b=>{tsNome(b);const z=b.c?21:24', 'one=b=>{tsNome(b)')
# barra e riga della selezione: si cambia solo ciò che è diverso, senza perdere lo scorrimento
r("$('#acts').innerHTML=barHTML(btns);", "tsBarra(barHTML(btns));", 'tsBarra(barHTML(btns))')
r("$('#info').innerHTML=info.replace(/<br>/g,'<br><i class=\"sp\"></i>')+(e?'<i class=\"dx\">✕</i>':'');", "tsInfo(info.replace(/<br>/g,'<br><i class=\"sp\"></i>')+(e?'<i class=\"dx\">✕</i>':''));", 'tsInfo(info.replace')
# colore secondo a cosa serve
r("${b.hi?' hi':''}\" data-a=", "${b.hi?' hi':''}${tsTema(b)}\" data-a=", '${tsTema(b)}')
# il prete dell'epoca al posto del segno a tratto
r("sv:FDI.p}", "sv:NGON?'':FDI.p}", "sv:NGON?'':FDI.p")
# porta piccola o porta cittadina
r("{a:'gate',l:", "{a:'gate',big:g.big,l:", "{a:'gate',big:")
# il villico degli inattivi segue l'epoca
r("$('#agi').style.cssText=epIc(p.age,0,20);", "$('#agi').style.cssText=epIc(p.age,0,20);if(NGON)$('#bIdle i').style.cssText=tsSt(p.age,'uomo');", "$('#bIdle i').style.cssText=tsSt")
if '<style id="iconeCss">' in s: s = re.sub(r'<style id="iconeCss">.*?</style>', lambda m: css, s, flags=re.S)
else: r('</body>', css + '\n</body>', '<style id="iconeCss">')
p.write_bytes(s.encode('utf8'))
w = (A / 'sw.js').read_bytes().decode('utf8'); q = '"assets/nu/ui2_puls.webp"'
if '"assets/nu/tasti.webp"' not in w:
    if w.count(q) != 1: sys.exit('copia offline: manca ' + q)
    (A / 'sw.js').write_bytes(w.replace(q, q + ', "assets/nu/tasti.webp"').encode('utf8'))
for f in ('tasti', 'icons'): assert (A / f'assets/nu/{f}.webp').exists(), f
print('ok')
