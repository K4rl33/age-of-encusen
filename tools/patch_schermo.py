"""La pagina non si ingrandisce più da sola: numeri in alto e tasti restano sempre sullo schermo (Carlo, 27/12/2026).
Uso: python tools/patch_schermo.py <cartella>   (alpha; la beta si genera con alpha_a_beta.py)
Il blocco viene da tools/schermo.js; i ganci (stile di html, pointerdown, loop) si mettono una volta sola. Rilanciarlo aggiorna solo il blocco."""
import sys, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
p = root / sys.argv[1] / 'index.html'
s = p.read_bytes().decode('utf8')
js = (root / 'tools' / 'schermo.js').read_text(encoding='utf8').strip()

# ogni elemento: Safari non guarda il touch-action di html dentro un riquadro che scorre (menu, pausa, mercato)
TUTTI = '*{touch-action:pan-x pan-y}'
def tutti(s):
    if TUTTI in s: return s
    a = '-webkit-touch-callout:none;touch-action:pan-x pan-y}'
    if s.count(a) != 1: sys.exit('stile di html non trovato o non unico (%d)' % s.count(a))
    return s.replace(a, a + TUTTI)

if '/* SCHERMO inizio' in s:
    s = re.sub(r'/\* SCHERMO inizio.*?/\* SCHERMO fine \*/', lambda m: js, tutti(s), flags=re.S)
    p.write_bytes(s.encode('utf8')); sys.exit('blocco aggiornato')

def r(a, b):
    global s
    if s.count(a) != 1: sys.exit('punto non trovato o non unico (%d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)

# si scorre, ma non si ingrandisce: #acts e .rw in verticale sono display:contents, quindi il loro touch-action non conta
r("user-select:none;-webkit-touch-callout:none}", "user-select:none;-webkit-touch-callout:none;touch-action:pan-x pan-y}")
# il primo dito che tocca vuol dire che non ce ne sono altri: se il telefono non ha avvisato che uno si era alzato, si dimentica
r("cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);", "cv.addEventListener('pointerdown',e=>{if(e.isPrimary)ptrs.clear();cv.setPointerCapture(e.pointerId);")
# un errore nel disegno (per esempio memoria del telefono finita) non ferma più numeri in alto e tasti
att = 'if(!att)' if 'if(!att)render()' in s else ''  # lo mette patch_leggero.py, che può passare anche dopo
r(att + "render();tUi+=dtR;", "try{" + att + "render()}finally{tUi+=dtR;")
r("if(tMini>.3){tMini=0;drawMini()}}", "if(tMini>.3){tMini=0;drawMini()}}}")
r("const ptrs=new Map();let drag=null,hover=null;", js + "\nconst ptrs=new Map();let drag=null,hover=null;")
p.write_bytes(tutti(s).encode('utf8'))
print('fatto')
