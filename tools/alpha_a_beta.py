"""Porta l'alpha in beta senza la Resistenza e senza Bettinzone (deciso da Carlo il 25/12/2026).
Uso: python tools/alpha_a_beta.py <build beta> <cache beta> "<nota di version.json>"
Riscrive beta/index.html, beta/sw.js, beta/online.js e beta/version.json partendo da alpha/ e copia gli assets nuovi.
Non tocca manifest, icone e splash della beta. Se un punto di aggancio non si trova si ferma, senza scrivere niente.
I dati di Bettinzone e della Resistenza nel profilo (PROF.fg[0], PROF.rz) non si cancellano: chi usa lo stesso account
in alpha li ritrova lì. Quando Carlo li vorrà in beta basta copiare l'alpha così com'è."""
import sys, re, json, shutil, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
A, B = root / 'alpha', root / 'beta'
build, cache, nota = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
s = (A / 'index.html').read_bytes().decode('utf8')

def r(a, b):
    global s
    if s.count(a) != 1: sys.exit('punto non trovato o non unico (%d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)

def rx(p, b):
    global s
    s, n = re.subn(p, lambda m: b, s, flags=re.S)
    if n != 1: sys.exit('punto non trovato o non unico (%d): %s' % (n, p[:90]))

# 1. Resistenza: al posto del codice un oggetto vuoto, così gli agganci nel resto del file restano uguali all'alpha
rx(r'/\* RESISTENZA inizio.*?/\* RESISTENZA fine \*/\n',
   "/* RESISTENZA: solo in alpha (tools/alpha_a_beta.py). Oggetto vuoto per gli agganci. */\n"
   "const RZ={on:false,stop(){},menu(){},hud(){},tick(){},check(){},promo(){},go:()=>false,start(){},snap(){},resume(){},saveName:()=>'',drawRocca(){}};\nVG.init();\n")
rx(r'<h2>Tipo di partita</h2><div id="rzSel">.*?<p id="rzRec"></p></div>', '')
rx(r'<p class="help"><b>Resistenza:</b>.*?</p>\n? ?', '') if '<p class="help"><b>Resistenza:</b>' in s else rx(r'<br><b>Resistenza:</b>.*?(?=<br>)', '')
# 2. Bettinzone: fuori dalla Forgia e dalle carte; Edolo in partita ha un capitano senza nome, stessi numeri e stesso potere
rx(r"\{n:'Bettinzone',.*?rng:\.9\}",
   "{n:'Capitano di Edolo',t:'Difensore del paese',base:'guerriero',arma:'Spada e scudo',pw:'Ultima difesa',pd:'Per 8 s lui e le truppe vicine subiscono il 60% di danni in meno.',lore:'',rng:.9}")
rx(r"\{st:'bettinzone',play:1,res:1,.*?\]\},", "{st:'bettinzone',seq:''},/* leggenda solo in alpha */")
rx(r" /\* missione a ondate \(Bettinzone\).*?(?= function quit\(\))", '')
r('if(m.res){startRes(n);return}', '')
r('F.unl=n=>!!(', 'F.unl=n=>n>0&&!!(')
r("F.row=()=>{const P=fgP();return MIS.map((m,n)=>{", "F.row=()=>{const P=fgP();return MIS.map((m,n)=>{if(!n)return '';")
r("HERO.map((h,n)=>{const own=", "HERO.map((h,n)=>{if(!n)return '<div class=\"hc\" style=\"display:none\"></div>';const own=")
# 3. numeri
rx(r'BETA_N=\d+', 'BETA_N=%d' % build)
w = (A / 'sw.js').read_text(encoding='utf8')
w, n = re.subn(r"C=P\+'\d+'", "C=P+'%d'" % cache, w); assert n == 1
w = w.replace('"assets/hr_bettinzone.webp", ', '')
v = json.loads((B / 'version.json').read_text(encoding='utf8')); v['build'] = build; v['note'] = nota
# controllo: niente testi visibili rimasti (nei commenti e nei nomi dei file va bene)
t = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
for p in ('Bettinzone', 'Rocca di Mu', "dall'Aprica", 'rzSel"', 'promo/resistenza'):
    if p in t: sys.exit('resta un testo: ' + p)

(B / 'index.html').write_bytes(s.encode('utf8'))
(B / 'sw.js').write_bytes(w.encode('utf8'))
(B / 'version.json').write_bytes(json.dumps(v, ensure_ascii=False).encode('utf8'))
shutil.copyfile(A / 'online.js', B / 'online.js')
for f in (A / 'assets').rglob('*'):
    q = f.relative_to(A)
    if f.is_dir() or q.parts[1] == 'promo' or ('fumetti' in q.parts and q.name.startswith('bettinzone')): continue
    d = B / q
    if not d.exists() or d.read_bytes() != f.read_bytes():
        d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, d); print('+', q)
print('ok: beta build', build, 'cache', cache)
