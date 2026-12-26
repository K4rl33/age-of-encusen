#!/usr/bin/env python3
"""In partita tutto ciò che si tocca sta in basso, in alto solo le risorse.
Uso: python tools/patch_basso.py <cartella canale>   (dopo patch_rapidi.py, che porta la rpFit nuova)
Lo stile sta in tools/basso.css: se c'è già viene solo aggiornato, altrimenti si sposta anche l'HTML."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
rd=lambda f:io.open(f,encoding='utf-8',newline='').read()
s=rd(p);CSS='<style id="bassoCss">'+rd(os.path.join(H,'basso.css')).strip()+'</style>'
def out(m):
    io.open(p,'w',encoding='utf-8',newline='').write(s);print(m)
if 'rpMid' not in s:sys.exit('prima lancia patch_rapidi.py')
def r(a,b):
    global s
    if s.count(a)!=1:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:90]))
    s=s.replace(a,b)
def simboli():
    '''Carlo, 26/12/2026: via «Riquadro» (si fa tenendo fermo il dito e trascinando, o col mouse); simboli per Inattivi ed Esercito
    sopra la minimappa; velocità e pausa in alto, accanto alle risorse, perché si toccano di rado'''
    if 'id="bBox"' not in s:return
    r('<button class="ib" id="bIdle">Inattivi</button><button class="ib" id="bArmy">Esercito</button><button class="ib" id="bBox">Riquadro</button><button class="ib" id="bSpd">x1</button><button class="ib" id="bPause" aria-label="Pausa">II</button>',
      '<button class="ib" id="bIdle" aria-label="Villici inattivi" title="Villici inattivi"><i data-ic="villico"></i><b id="idn">0</b></button><button class="ib" id="bArmy" aria-label="Esercito" title="Esercito"><i data-ic="guerriero"></i></button>')
    r(' <span id="age">',' <span id="tsys"><button class="ib" id="bSpd" aria-label="Velocità" title="Velocità">x1</button><button class="ib" id="bPause" aria-label="Pausa" title="Pausa">II</button></span>\n <span id="age">')
    r("$('#bIdle').textContent='Inattivi '+idle}","if($('#idn').textContent!==''+idle){$('#idn').textContent=idle;$('#bIdle').classList.toggle('zero',!idle)}}")
    r("$('#info').innerHTML=info+","$('#info').innerHTML=info.replace(/<br>/g,'<br><i class=\"sp\"></i>')+")
    r("e.style.cssText=icSt(e.dataset.ic,22);","e.style.cssText=icSt(e.dataset.ic,e.closest('#tbtn')?28:22);")
    r("$('#bBox').onclick=()=>{boxMode=!boxMode;$('#bBox').classList.toggle('on',boxMode);toast(boxMode?'Trascina per selezionare un gruppo':'Trascina per spostarti')};\n","")
    r("tocca <b>Inattivi</b> in alto per trovarli","tocca il <b>villico con il numero</b> per trovarli")
    r("Tocca <b>Esercito</b> e poi <b>Difendi</b>","Tocca lo <b>scudo</b> in basso e poi <b>Difendi</b>")
    r("tocca <b>Esercito</b> e poi <b>Attacca</b>","tocca lo <b>scudo</b> in basso e poi <b>Attacca</b>")
    r("Tocca «Esercito» per selezionare","Tocca lo scudo in basso per selezionare")
if '<style id="bassoCss">' in s:
    s=re.sub(r'<style id="bassoCss">.*?</style>',lambda m:CSS,s,flags=re.S);simboli();out('stile aggiornato');sys.exit()
m=re.findall(r'\n <div id="tbtn">.*?</div>',s)
if len(m)!=1:sys.exit('manca #tbtn')
r(m[0],'')
r('<canvas id="mini"></canvas>\n','')
r('<div id="toast"></div>','<div id="dock">'+m[0].strip()+'<canvas id="mini"></canvas></div>\n<div id="toast"></div>')
r("cam.y=p[1]-cv.clientHeight/Z/2;clampCam()}\nfunction zoomAt","cam.y=p[1]-rpMid()/Z;clampCam()}\nfunction zoomAt")
r('</body>',CSS+'\n</body>')
simboli()
out('fatto')
