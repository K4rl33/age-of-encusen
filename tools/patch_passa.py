"""Si passa tra le case (Carlo, 28/12/2026: «vorrei che si potesse passare tra le case perché se costruisco 4 case attorno resto chiuso dentro»).
Uso: python tools/patch_passa.py alpha   (la beta si genera con alpha_a_beta.py). Rilanciabile: aggiorna il blocco PASSA e mette solo i ganci che mancano.
Dopo patch_truppe.py (il blocco PERCORSI viene riscritto da tools/percorsi.js, che usa già queste regole) e prima di patch_leggero.py. Il codice sta in tools/passa.js."""
import sys, re, pathlib
R = pathlib.Path(__file__).resolve().parent; A = R.parent / sys.argv[1] / 'index.html'
s = A.read_bytes().decode('utf8')
leggi = lambda f: (R / f).read_bytes().decode('utf8').strip()

def r(a, b):
    """mette b al posto di a; se b c'è già non fa niente"""
    global s
    if b in s: return
    if s.count(a) != 1: sys.exit('gancio trovato %d volte: %s' % (s.count(a), a[:110]))
    s = s.replace(a, b)

if '/* PERCORSI inizio' not in s: sys.exit('prima serve patch_truppe.py (blocco PERCORSI)')
js = leggi('passa.js')
if '/* PASSA inizio' in s: s = re.sub(r'/\* PASSA inizio.*?/\* PASSA fine \*/', lambda m: js, s, flags=re.S)
else: r('/* PERCORSI inizio', js + '\n/* PERCORSI inizio')
s = re.sub(r'/\* PERCORSI inizio.*?/\* PERCORSI fine \*/', lambda m: leggi('percorsi.js'), s, flags=re.S)
# un passo alla volta: il prossimo punto può essere un bordo
r("if(u.path.length&&!pas(u.path[0][0]|0,u.path[0][1]|0)&&!(u.wq", "if(u.path.length&&!psOk(u.path[0])&&!(u.wq")
# chi attacca e si ferma sul bordo di una casa non deve credere di avere davanti delle mura
r("if(goal(e[0]|0,e[1]|0)||Math.hypot(e[0]-hx,e[1]-hy)<1.6)return;", "if(goal(e[0]-.5,e[1]-.5)||Math.hypot(e[0]-hx,e[1]-hy)<1.6)return;")
# ricerche a piedi: prossima risorsa, risorsa più comoda, esplorazione
r("if(a&&b||n>=20||visti.has(k)||!pas(x,y))continue;", "if(a&&b||n>=20||visti.has(k)||!psVa(i,j,x,y))continue;")
r("if(D[q]>=0||!pas(a,b)||(a!==i&&b!==j&&(!pas(a,j)||!pas(i,b))))continue;", "if(D[q]>=0||!psVa(i,j,a,b))continue;")
r("const a=i+di,b=j+dj;if(!pas(a,b))continue;if(di&&dj&&(!pas(i+di,j)||!pas(i,j+dj)))continue;const kk=b*MW+a;", "const a=i+di,b=j+dj;if(!psVa(i,j,a,b))continue;const kk=b*MW+a;")
r("if(!g[kk]&&!(u.exS&&u.exS[kk]))C.push(kk)", "if(!g[kk]&&!(u.exS&&u.exS[kk])&&pas(a,b))C.push(kk)")
# schieramenti e raduno in un cortile: i posti in più si prendono anche di là dalle case
r("const[i,j,d]=Q[h];free.push([i+.5,j+.5]);if(d<18)", "const[i,j,d]=Q[h];if(pas(i,j))free.push([i+.5,j+.5]);if(d<18)")
r("if(inb(a,b)&&!con.has(c)&&pas(a,b)){con.add(c);", "if(inb(a,b)&&!con.has(c)&&psVa(i,j,a,b)){con.add(c);")
r("con.has((q[1]|0)*MW+(q[0]|0)))took.push(q)", "con.has((q[1]|0)*MW+(q[0]|0))&&pas(q[0]|0,q[1]|0))took.push(q)")
r("x=i+.5,y=j+.5;if(!L.some(o=>", "x=i+.5,y=j+.5;if(pas(i,j)&&!L.some(o=>")
r("if(!S.has(k)&&inb(q[0],q[1])&&pas(q[0],q[1])){S.add(k);", "if(!S.has(k)&&inb(q[0],q[1])&&psVa(i,j,q[0],q[1])){S.add(k);")
# regole cambiate: chi gioca insieme deve avere la stessa versione
s = re.sub(r'const NV=(\d+);', lambda m: 'const NV=%d;' % max(6, int(m[1])), s)
A.write_bytes(s.encode('utf8')); print('passa', sys.argv[1], 'ok')
