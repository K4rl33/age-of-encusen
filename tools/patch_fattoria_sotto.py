#!/usr/bin/env python3
"""Fattorie disegnate come terreno: carretti e persone non finiscono più sotto il campo.
Uso: python tools/patch_fattoria_sotto.py alpha   (la beta si genera poi con tools/alpha_a_beta.py)
La fattoria è piatta e ci si cammina sopra: si disegna prima di tutto il resto. Solo il palo con la bandiera, che è alto,
resta nell'ordine normale (kind 'p') all'angolo posteriore, così chi passa dietro resta dietro al palo."""
import io,sys
p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
if 'function drawPalo(' in s:print('già fatto');sys.exit()
def r(a,b):
    global s
    if s.count(a)!=1:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:90]))
    s=s.replace(a,b)
r("function depthCmp(a,b){const ra=a[4],rb=b[4];","""const campo=e=>e.kind==='b'&&e.type==='farm';/* la fattoria è terreno: sotto a tutto */
function drawPalo(b,x,y){ctx.save();ctx.beginPath();ctx.rect(x-6,y-100,26,48);ctx.clip();const d=D.b1['fattoria--completo'],im=bSpr(drawEp(players[b.ow].age),'fattoria--'+(b.built<1?'costruzione':'completo'),b.ow);if(im)ctx.drawImage(im,x-d[4],y-d[5],d[2],d[3]);ctx.restore()}
function depthCmp(a,b){const ca=campo(a[1]),cb=campo(b[1]);if(ca!==cb)return ca?-1:1;const ra=a[4],rb=b[4];""")
r("L.push([b.x+b.y+(b.w+b.h)/2,b,x,y,[b.x,b.y,b.x+b.w,b.y+b.h]])}","L.push([b.x+b.y+(b.w+b.h)/2,b,x,y,[b.x,b.y,b.x+b.w,b.y+b.h]]);if(campo(b))L.push([b.x+b.y+.1,{kind:'p',b},x,y,[b.x,b.y,b.x+.1,b.y+.1]])}")
r("else if(e.kind==='f')FG.drawP(e,x,y);","else if(e.kind==='f')FG.drawP(e,x,y);else if(e.kind==='p')drawPalo(e.b,x,y);")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('ok')
