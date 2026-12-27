"""Statistiche che dicono dove si lascia una partita (27/12/2026): blocco STATISTICHE da tools/statistiche.js e i suoi agganci.
Uso: python tools/patch_statistiche.py <cartella>   (alpha, beta, o . per la stabile). Si può rilanciare: il blocco viene aggiornato, gli agganci già fatti restano.
Sul server serve server/schema6.sql. Gli agganci di Forgia e Resistenza sono anche in tools/forgia.js e tools/resistenza.js."""
import io, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); p = sys.argv[1] + '/index.html'
s = io.open(p, encoding='utf-8', newline='').read()
BL = io.open(os.path.join(H, 'statistiche.js'), encoding='utf-8').read().strip() + '\n'

def rx(a, b, facolt=False):
    """aggancio: a è una regex che non trova più niente quando l'aggancio c'è già"""
    global s
    if b in s: return
    s, n = re.subn(a, lambda m: b, s, flags=re.S)
    if n != 1 and not (facolt and n == 0): sys.exit('punto trovato %d volte: %s' % (n, a[:90]))

# blocco: al posto del vecchio STAT (tools/patch_stat.py) o di quello già messo
rg = r'/\* STATISTICHE inizio.*?/\* STATISTICHE fine \*/\n' if '/* STATISTICHE inizio' in s else r"/\* statistiche anonime: codice casuale.*?\nSTAT\('avvio'[^\n]*\n"
s, n = re.subn(rg, lambda m: BL, s, flags=re.S)
if n != 1: sys.exit('blocco STAT trovato %d volte: prima serve tools/patch_stat.py' % n)

# partita salvata: non è un abbandono
rx(r"toast\('Non riesco a salvare la partita'\);return\}(?!STAT)", "toast('Non riesco a salvare la partita');return}STAT('esci','salvata');")
# partita ripresa da un salvataggio o da un traguardo della Forgia
if "STAT('ripresa')" not in s:
    s, n = re.subn(r"(FG\.resume\(s\.FG\);(?:RZ\.resume\(s\.RZ\);)?)return true\}", r"\1STAT('ripresa');return true}", s)
    if n != 1: sys.exit('ripresa trovata %d volte' % n)
# rientro o ingresso a partita iniziata con il codice (solo dove c'è tools/patch_unisciti.py)
rx(r"if\(!re&&!m\.re\)\{profBonus\(true\);STAT\('inizio','amici'\)\}(?!else)", "if(!re&&!m.re){profBonus(true);STAT('inizio','amici')}else if(!re)STAT('rientro','amici');", 'if(!re){profBonus' in s)
# fine di una leggenda o di una Resistenza: prima non si contava
rx(r"function lose\(\)\{over=true;running=false;S\('lose'\);hud\(false\);dropSave\(\);(?!STAT)", "function lose(){over=true;running=false;S('lose');hud(false);dropSave();STAT('fine','sconfitta');")
rx(r"over=true;running=false;S\('lose'\);hud\(\);dropSave\(\);(?!STAT)", "over=true;running=false;S('lose');hud();dropSave();STAT('fine','sconfitta');", 'const RZ=' not in s)
v = "first=!(old&&old.done);over=true;running=false;hud(false);dropSave();"
if v + "STAT('fine','vittoria');" not in s:
    if s.count(v) != 1: sys.exit('vittoria della Forgia trovata %d volte' % s.count(v))
    s = s.replace(v, v + "STAT('fine','vittoria');")
io.open(p, 'w', encoding='utf-8', newline='').write(s); print('statistiche ok:', p)
