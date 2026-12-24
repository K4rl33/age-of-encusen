#!/usr/bin/env python3
"""Sagoma dell'edificio da trascinare col dito, tasto Cancella per gli edifici, tieni premuto 1/3 di s (deseleziona) e trascina (riquadro).
Uso: python tools/patch_piazza.py <cartella canale>   (dopo patch_conquista.py)
Il codice sta in tools/piazza.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
PZ=io.open(os.path.join(H,'piazza.js'),encoding='utf-8').read().strip()
if '/* PIAZZA inizio' in s:
    if 'mkTint' in s[s.index('/* PIAZZA inizio'):s.index('/* PIAZZA fine */')]:sys.exit('il blocco contiene modifiche di patch_mercato.py: rilanciare toglierebbe la sagoma del mercato. Modifica a mano sia tools/piazza.js sia index.html')
    s=re.sub(r'/\* PIAZZA inizio.*?/\* PIAZZA fine \*/',lambda m:PZ,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte invece di %d: %s'%(c,n,a[:90]))
    s=s.replace(a,b)
def rx(a,b):
    global s
    s,c=re.subn(a,lambda m:b,s,flags=re.S)
    if c!=1:sys.exit('gancio (regex) trovato %d volte: %s'%(c,a[:90]))

# la pressione lunga passa dal blocco CONQUISTA a questo
s=re.sub(r"/\* tenere premuto 2 secondi con un dito[^\n]*\nconst HOLD_MS=2000;\nfunction holdStart[^\n]*\n","",s)
r("let lastTap={id:0,t:0};",PZ+"\n\nlet lastTap={id:0,t:0};")

# --- disegno
rx(r" if\(moving&&hover\)\{const b=moving,.*?ctx\.globalAlpha=1\}\n"," ghDraw();\n")
rx(r" if\(placing==='wall'\)wallGhost\(\);else if\(placing&&hover\)\{.*?ctx\.globalAlpha=1\}\n"," if(placing==='wall')wallGhost();\n")
r("RZ.hud();\n if(drag&&drag.moved&&!drag.pinch&&!isPan(drag)){","RZ.hud();holdDraw();\n if(drag&&drag.moved&&!drag.pinch&&!drag.gh&&!drag.wall&&!isPan(drag)){")
r(" render();tUi+=dtR;"," ghTick(dtR);render();tUi+=dtR;")

# --- pannello
r("btns.push({a:'cancel',l:'Annulla',c:moving?'Tocca il nuovo posto':'Tocca la mappa',hi:1});","btns.push(...ghBtns(p));")
r(" if(s.length)btns.unshift({a:'desel'"," if(!placing&&!moving){const q=demBtn();if(q)e.kind==='u'?btns.unshift(q):btns.push(q)}\n if(s.length&&!placing&&!moving)btns.unshift({a:'desel'")
r("${est?`<i class=\"ic\" style=\"${est}\"></i>`:''}","${est?`<i class=\"ic\" style=\"${est}\">${b.ch||''}</i>`:''}")
r(" if(a==='cancel'){placing=null;moving=null}"," if(a==='cancel'){placing=null;moving=null;WD=null}\n else if(a==='ghok')ghConfirm();\n else if(a.startsWith('dem:')||a.startsWith('dem2:'))demTap(+a.split(':')[1],a.startsWith('dem2:'));")
r("{moving=e;placing=null;toast('Tocca il nuovo posto per: '+bName(e.type,p))}","{moving=e;placing=null;GP=null;toast('Trascina l\\'edificio nel nuovo posto, poi premi «Sposta qui»')}")
r("else toast('Tocca la mappa dove costruire: '+bName(t,p))","else{GP=null;toast('Trascina l\\'edificio dove vuoi, poi premi «Costruisci qui»')}")
r("</style>\n</head>","</style>\n<style id=\"piazzaCss\">.ab[data-a^=\"dem2\"]{color:#ff8a75;border-image-source:url(assets/ui2_puls-on.webp)}.ab[data-a=\"ghok\"]{min-width:112px;max-width:140px;font-size:15px;font-weight:700}.ab[data-a=\"ghok\"]:not(.no){color:#b9f58f;filter:brightness(1.25)}</style>\n</head>")

# --- consigli: nascosti mentre si piazza, coprirebbero la mappa
r("if(!FG.on)tipTick()","if(!FG.on&&!placing&&!moving)tipTick()")

# --- comandi
r(" case 'unq':{const e=ob;"," case 'demol':{if(!canDem(ob,o))return 'Questo edificio non si può cancellare';demol(ob,p);return}\n case 'unq':{const e=ob;")

# --- tocco, trascinamento
r("if(moving){if(right)moving=null;else tryMove(fx,fy);renderPanel(true);return}","if(moving){if(right)moving=null;else if(touch)GP={x:fx,y:fy};else tryMove(fx,fy);renderPanel(true);return}")
r("if(placing){if(right)placing=null;else tryPlace(fx,fy);renderPanel(true);return}","if(placing){if(right)placing=null;else if(touch)GP={x:fx,y:fy};else tryPlace(fx,fy);renderPanel(true);return}")
r("const isPan=d=>!d.wall&&(d.btn===1||d.btn===2||(d.type!=='mouse'&&!boxMode));","const isPan=d=>!d.wall&&!d.gh&&!d.held&&(d.btn===1||d.btn===2||(d.type!=='mouse'&&(!boxMode||ghOn())));")
r("if(e.button===0)holdStart(drag);","if(e.button===0){if(ghHit(e.clientX,e.clientY)&&e.pointerType!=='mouse')ghGrab(drag);holdStart(drag)}")
r("cv.addEventListener('pointermove',e=>{hover=[e.clientX,e.clientY];","cv.addEventListener('pointermove',e=>{hover=[e.clientX,e.clientY];if(e.pointerType==='mouse'&&ghOn()&&!(e.buttons&6))ghSet(e.clientX,e.clientY);")
r(" if(drag.moved&&isPan(drag)){cam.x"," if(drag.gh&&drag.moved&&ghOn()){drag.gk=Math.max(drag.gk||0,Math.hypot(drag.x-drag.sx,drag.y-drag.sy)/60);ghDrag(drag);renderPanel();return}\n if(drag.moved&&isPan(drag)){cam.x")
r("clearTimeout(d.ht);if(d.held){drag=null;return}if(d.pinch)","clearTimeout(d.ht);if(d.held&&!d.moved&&d.hs){drag=null;return}if(d.pinch)")
r("if(d.wall){wallUp(e,d);return}\n","if(d.wall){wallUp(e,d);return}if(d.gh&&d.moved){renderPanel(true);return}\n")
r("else if(!isPan(d))boxSelect(d.sx,d.sy,d.x,d.y)}","else if(!isPan(d)){if(ghOn())handleTap(e.clientX,e.clientY,false,false);else boxSelect(d.sx,d.sy,d.x,d.y)}}")

# --- guida
r("Tieni premuto 2 secondi con un dito per togliere la selezione.","Tieni fermo il dito un attimo (un terzo di secondo) per togliere la selezione; se poi trascini senza alzarlo disegni il riquadro per selezionare un gruppo.")
r("<p class=\"help\"><b>Mouse:</b>","<p class=\"help\"><b>Costruire:</b> scegli l'edificio, trascinalo con il dito dove vuoi (verde = va bene, rosso = occupato) e premi «Costruisci qui». Per toglierlo, toccalo e premi «Cancella» due volte: un cantiere rende tutto, un edificio finito metà del costo.</p>\n <p class=\"help\"><b>Mouse:</b>")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('fatto')
