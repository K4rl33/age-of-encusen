"""Mura appena ordinate = paletti e fili tesi, non un muro a metà (Carlo, 27/12/2026).
Uso: python tools/patch_fili.py <cartella>   (alpha; la beta si genera con alpha_a_beta.py)
Il blocco viene da tools/fili.js; i ganci (drawWall, twArm, kill, demol) si mettono una volta sola, anche in tools/mura.js e piazza.js. Rilanciarlo aggiorna solo il blocco."""
import sys, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
p = root / sys.argv[1] / 'index.html'
s = p.read_bytes().decode('utf8')
js = (root / 'tools' / 'fili.js').read_text(encoding='utf8').strip()

if '/* FILI inizio' in s:
    s = re.sub(r'/\* FILI inizio.*?/\* FILI fine \*/', lambda m: js, s, flags=re.S)
    p.write_bytes(s.encode('utf8')); sys.exit('blocco aggiornato')

def r(t, a, b):
    if t.count(a) != 1: sys.exit('punto non trovato o non unico (%d): %s' % (t.count(a), a[:90]))
    return t.replace(a, b)

def ganci(t):
    t = r(t, "function drawWall(b,x,y){", "function drawWall(b,x,y){if(filiOn(b)){drawFili(b,x,y);return}")
    # la torre non allunga il muro verso un tratto che ha ancora solo i fili
    return r(t, "if(!big||big.ow!==b.ow||", "if(!big||filiOn(big)||big.ow!==b.ow||")

s = ganci(s)
# un tratto ancora di soli fili non lascia macerie
s = r(s, "else if(e.type==='wall')decals.push({k:'ruin',", "else if(filiOn(e));else if(e.type==='wall')decals.push({k:'ruin',")
def via(t): return r(t, "kill(b,t);via();if(b.built<1&&decals.length", "kill(b,t);via();if(b.built<1&&!filiOn(b)&&decals.length")
s = via(s)
s = r(s, "/* MURA inizio", js + "\n/* MURA inizio")
m = root / 'tools' / 'mura.js'
m.write_bytes(ganci(m.read_bytes().decode('utf8')).encode('utf8'))
z = root / 'tools' / 'piazza.js'
z.write_bytes(via(z.read_bytes().decode('utf8')).encode('utf8'))
p.write_bytes(s.encode('utf8'))
print('fatto')
