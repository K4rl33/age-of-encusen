"""Inserisce la modalità Resistenza (tools/resistenza.js) in <cartella>/index.html e collega i ganci.
Uso: python tools/patch_forgia.py alpha && python tools/patch_resistenza.py alpha
Se il blocco /* RESISTENZA inizio */ ... /* RESISTENZA fine */ c'è già, lo sostituisce (i ganci restano)."""
import sys, re, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
p = root / sys.argv[1] / 'index.html'
s = p.read_bytes().decode('utf8')
blk = (root / 'tools/resistenza.js').read_text(encoding='utf8').rstrip() + '\n'
s = s.replace('setTimeout(()=>{sp.remove();RZ.promo()},700)};', 'setTimeout(()=>sp.remove(),700)};')  # il trailer non parte più all'avvio (Carlo, 26/12)
if '/* RESISTENZA inizio' in s:
    # agganci messi nel blocco da patch_ponti.py e patch_vg.py: se c'erano, si rimettono
    for x, y in [("!b.dead&&b.type!=='wall')", "!b.dead&&b.type!=='wall'&&b.type!=='bridge')"), ('\nRZ.init();', '\nRZ.init();VG.init();')]:
        if y in s and y not in blk:
            if blk.count(x) != 1: sys.exit('aggancio non trovato: ' + x)
            blk = blk.replace(x, y)
    s = re.sub(r'/\* RESISTENZA inizio.*?/\* RESISTENZA fine \*/\n', lambda m: blk, s, flags=re.S)
    p.write_bytes(s.encode('utf8')); print('blocco aggiornato'); sys.exit()
def r(a, b):
    global s
    if s.count(a) != 1: sys.exit('gancio non trovato (%d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)
r('/* FORGIA fine */\n', '/* FORGIA fine */\n' + blk)
r('function setupMatch(cfg){FG.stop();', 'function setupMatch(cfg){FG.stop();RZ.stop();')
r('function checkWin(){if(FG.on){FG.check();return}', 'function checkWin(){if(FG.on){FG.check();return}if(RZ.on){RZ.check();return}')
r('updB(b,dt)}if(FG.on)FG.tick(dt);', 'updB(b,dt)}if(FG.on)FG.tick(dt);if(RZ.on)RZ.tick(dt);')
r('updB(b,dt);if(FG.on)FG.tick(dt);tAi+=dt;', 'updB(b,dt);if(FG.on)FG.tick(dt);if(RZ.on)RZ.tick(dt);tAi+=dt;')
r('window.__dbg={fg:()=>FG,', 'window.__dbg={fg:()=>FG,rz:()=>RZ,')
r(' if(FG.on)FG.over();', ' if(FG.on||RZ.on)FG.over();')
r('FG.hud(cv.clientWidth,cv.clientHeight);', 'FG.hud(cv.clientWidth,cv.clientHeight);RZ.hud();')
r("if(!FG.on)commitMatch(null);FG.stop();", "if(!FG.on&&!RZ.on)commitMatch(null);FG.stop();RZ.stop();RZ.menu();")
r("const name=(FG.on?", "const name=(RZ.on?RZ.saveName():FG.on?")
r(',FG:FG.snap()}', ',FG:FG.snap(),RZ:RZ.snap()}')
r('FG.resume(s.FG);return true}', 'FG.resume(s.FG);RZ.resume(s.RZ);return true}')
r("if(b.type==='wall'){drawWall(b,x,y);return}const nm=BN[b.type]+'--'+(b.built<1?'costruzione':'completo'),d=D.b1[nm],im=bSpr(",
  "if(b.type==='wall'){drawWall(b,x,y);return}if(b.type==='rocca'){RZ.drawRocca(b,x,y);return}const nm=BN[b.type]+'--'+(b.built<1?'costruzione':'completo'),d=D.b1[nm],im=bSpr(")
r("name:BN[e.type]+'--distrutto'", "name:(BN[e.type]||BN.barracks)+'--distrutto'")
r("if(e.type!=='tc'&&e.type!=='wall'){const c=movCost(e)", "if(e.type!=='tc'&&e.type!=='wall'&&e.type!=='rocca'){const c=movCost(e)")
r("(e.type==='wall'?'<small>'+wallUse(e)+'</small>':'')", "(e.type==='wall'?'<small>'+wallUse(e)+'</small>':e.type==='rocca'?'<small>Se cade, la missione è persa. I villici possono ripararla.</small>':'')")
r('<div id="tabPlay"><h2>La tua civiltà</h2>', '<div id="tabPlay"><h2>Tipo di partita</h2><div id="rzSel"><button data-k="c" class="on">Classica</button><button data-k="r">Resistenza</button></div><div id="rzOpt" hidden><p class="help">Le orde arrivano dall\'Aprica e dal Tonale, ogni volta più forti, con un capo ogni 5 ondate. Difendi il Centro del villaggio il più a lungo possibile. Vale solo per il record: non conta per le vittorie.</p><p id="rzRec"></p></div><h2>La tua civiltà</h2>')
r('<h2>Avversari</h2><p class="help" style="margin:0">Tocca i paesi contro cui', '<div id="clOpt"><h2>Avversari</h2><p class="help" style="margin:0">Tocca i paesi contro cui')
r("quanto presto e quanto spesso ti attaccano.</p></div>", "quanto presto e quanto spesso ti attaccano.</p></div></div>")
r("$('#menu').hidden=true;start(pick,fo,dk,$('#mode').value,ag)};", "if(RZ.go())return;$('#menu').hidden=true;start(pick,fo,dk,$('#mode').value,ag)};")
r("<br><b>Difficoltà:</b> Facile attacca tardi", "<br><b>Resistenza:</b> nella scheda Gioca scegli Resistenza: le orde arrivano dall'Aprica e dal Tonale, sempre più forti, e conta fino a che ondata resisti.<br><b>Difficoltà:</b> Facile attacca tardi")
p.write_bytes(s.encode('utf8')); print('ok')
