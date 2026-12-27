#!/usr/bin/env python3
"""Un nome a ogni villico e a ogni prete, che si legge quando lo si seleziona (Carlo, 27/12/2026).
Uso: python tools/patch_nomi.py <cartella>   (alpha; la beta si genera con alpha_a_beta.py)
Le liste e il codice stanno in tools/nomi.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci.
Dopo patch_conquista.py e patch_rete.py; non tocca il disegno, quindi può passare prima o dopo patch_grafica.py e patch_leggero.py."""
import sys, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
p = root / sys.argv[1] / 'index.html'
s = p.read_bytes().decode('utf8')
js = (root / 'tools' / 'nomi.js').read_text(encoding='utf8').strip()

def r(a, b):
    global s
    if s.count(a) != 1: sys.exit('punto non trovato o non unico (%d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)

# il padre: si sceglie alla nascita e viaggia nel multiplayer dopo il numero del nome
PADRE = [("const u=addU(type,b.ow,t[0]+.5,t[1]+.5);if(type==='hero')", "const u=addU(type,b.ow,t[0]+.5,t[1]+.5);nmPadre(u);if(type==='hero')"),
         ("a.push(ex||0,nmDai(u));return a}", "a.push(ex||0,nmDai(u),u.pd||0);return a}"),
         ("if(a[14]>1000)u.nm=a[14]|0;for(", "if(a[14]>1000)u.nm=a[14]|0;if(a[15])u.pd=a[15]|0;for(")]

if '/* NOMI inizio' in s:
    s = re.sub(r'/\* NOMI inizio.*?/\* NOMI fine \*/', lambda m: js, s, flags=re.S)
    # dall'alpha 98: i numeri sotto 1000 (nomi per epoca) non si leggono più
    s = s.replace("if(a[14])u.nm=a[14]|0;", "if(a[14]>1000)u.nm=a[14]|0;")
    # dall'alpha 98: il nome ce l'hanno anche i preti (haNome), nella selezione e negli avvisi
    s = s.replace("e.type==='villager'?nomeV(e)", "haNome(e)?nomeV(e)")
    # e chi nasce in partita ha il nome del padre
    for a, b in PADRE:
        if b not in s: r(a, b)
    f = root / 'tools' / 'conquista.js'; f.write_bytes(f.read_bytes().decode('utf8').replace("e.type==='villager'?nomeV(e)", "haNome(e)?nomeV(e)").encode('utf8'))
    p.write_bytes(s.encode('utf8')); sys.exit('blocco aggiornato')

r("/* CONQUISTA inizio", js + "\n/* CONQUISTA inizio")
# il nome si dà alla nascita
r("units.push(u);return u}", "units.push(u);nmDai(u);return u}")
# scritta della selezione: il nome in grande, il mestiere accanto alla vita
r("(e.type==='hero'?e.hd.n:(e.fgP?'Prescelto · ':'')+uName(e.type,players[e.ow],uSet(e)))+'</b>'+whoTag(e)+'<small>Vita ",
  "(e.type==='hero'?e.hd.n:haNome(e)?nomeV(e):uName(e.type,players[e.ow],uSet(e)))+'</b>'+nmMest(e)+whoTag(e)+'<small>Vita ")
r("$('#acts').innerHTML=barHTML(btns);rpFit()}", "$('#acts').innerHTML=barHTML(btns);rpFit();nmFit()}")
r('<style id="whoCss">', '<style id="nomiCss">#panel #info .rl{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}@media (orientation:portrait){#panel #info .rl{flex:0 1 auto;min-width:0}#info .rl+small:not(.who)::before{content:"·";margin:0 4px 0 -3px}}</style>\n<style id="whoCss">')
# avvisi (anche in tools/conquista.js)
a = "(e.type==='hero'?e.hd.n:uName(e.type,players[e.ow],uSet(e))):e.type==='wall'"
b = "(e.type==='hero'?e.hd.n:(haNome(e)?nomeV(e)+', ':'')+uName(e.type,players[e.ow],uSet(e))):e.type==='wall'"
r(a, b)
f = root / 'tools' / 'conquista.js'; t = f.read_bytes().decode('utf8')
if t.count(a) == 1: f.write_bytes(t.replace(a, b).encode('utf8'))
elif b not in t: sys.exit('punto non trovato in conquista.js')
# multiplayer: il numero del nome viaggia in fondo alla riga dell'unità, una volta sola perché non cambia mai.
# NV resta uguale: chi ha la versione di prima ignora il campo, chi lo aspetta e non lo riceve sceglie un nome da sé
r("if(ex)a.push(ex);return a}", "a.push(ex||0,nmDai(u));return a}")
r("for(const k of TMR)u[k]=0;u.cp=0;", "if(a[14]>1000)u.nm=a[14]|0;for(const k of TMR)u[k]=0;u.cp=0;")
for a, b in PADRE: r(a, b)
p.write_bytes(s.encode('utf8'))
print('fatto')
