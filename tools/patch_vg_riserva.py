"""Se la mappa grande non si carica (rete caduta, scheda video che non ce la fa) la partita parte lo stesso sulla mappa piccola.
Prima compariva solo «controlla la connessione» e non si poteva giocare. Aggiorna tools/vg.js, tools/patch_vg.py e <cartella>/index.html.
Uso: python tools/patch_vg_riserva.py alpha   (si può rilanciare: se c'è già non fa niente)"""
import sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
GO = ("else{toast('Non riesco a caricare l\\'Alta Valcamonica: controlla la connessione');if(no)no()}",
      "else if(no){toast('Non riesco a caricare l\\'Alta Valcamonica: si gioca sulla mappa più piccola');no()}else toast('Non riesco a caricare l\\'Alta Valcamonica: controlla la connessione')")
ST = ("VG.go(VG.pick(),()=>{if($('#menu').hidden)return;$('#menu').hidden=true;start(pick,fo,dk,$('#mode').value,ag)})};",
      "const via=()=>{if($('#menu').hidden)return;$('#menu').hidden=true;start(pick,fo,dk,$('#mode').value,ag)};VG.go(VG.pick(),via,via)};")
def fai(p, coppie):
    s = p.read_bytes().decode('utf8'); t = s
    for a, b in coppie:
        if b in t: continue
        if t.count(a) != 1: sys.exit('punto non trovato in %s: %s' % (p, a[:60]))
        t = t.replace(a, b)
    if t != s: p.write_bytes(t.encode('utf8')); print('aggiornato', p.relative_to(root))
fai(root / 'tools/vg.js', [GO]); fai(root / 'tools/patch_vg.py', [ST])
fai(root / sys.argv[1] / 'index.html', [GO, ST])
