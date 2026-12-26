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
if '<style id="bassoCss">' in s:
    s=re.sub(r'<style id="bassoCss">.*?</style>',lambda m:CSS,s,flags=re.S);out('stile aggiornato');sys.exit()
def r(a,b):
    global s
    if s.count(a)!=1:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:90]))
    s=s.replace(a,b)
m=re.findall(r'\n <div id="tbtn">.*?</div>',s)
if len(m)!=1:sys.exit('manca #tbtn')
r(m[0],'')
r('<canvas id="mini"></canvas>\n','')
r('<div id="toast"></div>','<div id="dock">'+m[0].strip()+'<canvas id="mini"></canvas></div>\n<div id="toast"></div>')
r("cam.y=p[1]-cv.clientHeight/Z/2;clampCam()}\nfunction zoomAt","cam.y=p[1]-rpMid()/Z;clampCam()}\nfunction zoomAt")
r('</body>',CSS+'\n</body>')
out('fatto')
