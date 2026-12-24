#!/usr/bin/env python3
"""Mercato, carretto e scambi tra alleati, modalità «Con un alleato» in singolo.
Uso: python tools/patch_mercato.py <cartella canale> (dopo patch_rapidi.py)
Il codice sta in tools/mercato.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
AIUTO0="<li><b>Scambia.</b> Se hai un alleato, dall'Età del Ferro costruisci un Mercato e compra un carretto: porta 100 risorse all'alleato e torna con quelle che chiedi, una volta o in automatico. I nemici possono assalirlo e prendere metà del carico: scortalo.</li>"
AIUTO1="<li><b>Scambia.</b> Dall'Età del Ferro, se hai un alleato o hai conquistato un Centro, costruisci un Mercato e compra un carretto. Con un alleato scambi 100 per 100 o fai un regalo; con un Centro conquistato (100 contro 80) cambi una risorsa in un'altra, oppure lasci che il carretto le tenga bilanciate da solo. Una volta o in automatico. I nemici possono assalirlo e prendere metà del carico: scortalo.</li>"
JS=io.open(os.path.join(H,'mercato.js'),encoding='utf-8').read().strip()
if '/* MERCATO inizio' in s:
    s=re.sub(r'/\* MERCATO inizio.*?/\* MERCATO fine \*/',lambda m:JS,s,flags=re.S)
    s=s.replace(AIUTO0,AIUTO1)
    # un mezzo e un mercato per ogni epoca (alpha 65)
    for a,b in (("'Massimo '+TRMAX+' carretti'","'Massimo '+TRMAX+' '+cP(o)"),("mk:e.type==='market'?1:0","mk:e.type==='market'?mkA(e.ow):0"),("mkTint('mercato-rovina',g.ow)","mkEp(g.mk,'mercato-rovina',g.ow)"),("im=mk?mkTint('mercato',ME)","im=mk?mkEp(mkA(ME),'mercato',ME)"),("epOf(p).r:UT[t].name;","epOf(p).r:t==='cart'?cM(p.id):UT[t].name;")):
        if s.count(a)+s.count(b)<1:sys.exit('gancio per epoca non trovato: '+a)
        s=s.replace(a,b)
    if 'conquistato (100' not in s:sys.exit('aiuto non aggiornato')
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte invece di %d: %s'%(c,n,a[:90]))
    s=s.replace(a,b)
# --- dati
r(" hero:{name:'Eroe',hp:450,"," cart:{name:'Carretto',hp:70,atk:0,range:.9,cd:9,speed:1.15,sight:3,cost:{wood:60,gold:40},time:18,mil:false},\n hero:{name:'Eroe',hp:450,")
r(" wall:{name:'Mura',size:1,"," market:{name:'Mercato',size:2,hp:600,cost:{wood:150},time:25,sight:4,H:60,age:2},\n wall:{name:'Mura',size:1,")
r("barracks:'caserma',tower:'torre'},UN=","barracks:'caserma',tower:'torre',market:'mercato'},UN=")
# --- blocco: prima dell'avvio dei pulsanti del menu, dopo tutte le definizioni
r("window.__dbg={",JS+"\nwindow.__dbg={")
# --- logica
r("function setAttack(u,e){","function setAttack(u,e){if(u.type==='cart')return;")
r("else kill(e);return}","else{cartLoot(e,src);kill(e)}return}")
r("if(e.kind==='u')decals.push({k:'corpse'","if(e.kind==='u'&&e.type==='cart')fxs.push({k:'dust',x:e.x,y:e.y,t:0,dur:1,r:.8});else if(e.kind==='u')decals.push({k:'corpse'")
r(" switch(u.st){\n case 'idle':"," if(u.type==='cart')updCart(u,dt);\n switch(u.st){\n case 'trade':updTrade(u,dt);break;\n case 'idle':")
r("||units.some(u=>u.ow===p.id);if(!alive&&p.alive){p.alive=false;","||units.some(u=>u.ow===p.id&&u.type!=='cart');if(!alive&&p.alive){p.alive=false;cartsDie(p);")
r(" const threat=units.find(u=>foe(u.ow,o)&&"," aiMarket(p,mb,vill.length,cx,cy);\n const threat=units.find(u=>foe(u.ow,o)&&")
r("' spostata':' completata')","(b.type==='market'?' spostato':' spostata'):b.type==='market'?' completato':' completata')")
# --- comandi
r(" const b=cmd.b!=null?byId(cmd.b):null,ob="," for(const u of us)if(u.type==='cart'){u.hold=cmd.c==='stop'?1:0;u.iw=0}\n const b=cmd.b!=null?byId(cmd.b):null,ob=")
r(" case 'unq':{const e=ob;"," case 'deal':return newDeal(p,cmd);\n case 'dealr':return ansDeal(o,cmd.id,cmd.y);\n case 'dstop':return stopDeal(o,cmd.id);\n case 'cgo':for(const u of us)if(u.type==='cart'&&(u.dl||u.carry>0))trGo(u);return;\n case 'unq':{const e=ob;")
r("if(!BT[t]||t==='tc')return;const c=costOf(t,p);","if(!BT[t]||t==='tc')return;if(BT[t].age>p.age)return 'Serve: '+EP[BT[t].age-1].n;const c=costOf(t,p);")
r("t==='warrior'||t==='archer':false;if(!okT)return;","t==='warrior'||t==='archer':e.type==='market'?t==='cart':false;if(!okT)return;if(t==='cart'&&cartsOf(o).length+cartQ(o)>=TRMAX)return 'Massimo '+TRMAX+' '+cP(o);")
# --- pannello
r("epOf(p).r:UT[t].name;","epOf(p).r:t==='cart'?cM(p.id):UT[t].name;")
r("{const ex=s.some(x=>x.ow===ME&&x.exp);btns.push(","if(s.some(x=>x.type==='villager'))mkBuildBtn(btns,p);cartBtns(btns,s);if(s.some(x=>x.type!=='cart')){const ex=s.some(x=>x.ow===ME&&x.exp);btns.push(")
r("  if(e.type==='barracks')for(const t of","  if(e.type==='market')mkBtns(btns,p);\n  if(e.type==='barracks')for(const t of")
r("(e&&e.kind==='f'?FG.sig(e):'');\n","(e&&e.kind==='f'?FG.sig(e):'')+cartSig(e);\n")
r("'</span>/'+e.maxhp+'<br>attacco '+atkOf(e)+'</small>'}","'</span>/'+e.maxhp+(e.type==='cart'?cartInfo(e):'<br>attacco '+atkOf(e))+'</small>'}")
r(" else if(a==='stop'){"," else if(a==='mktr'){mkOpen()}\n else if(a==='cgo'){issue({c:'cgo',u:ids(sel.filter(u=>u.kind==='u'))})}\n else if(a==='stop'){")
r("const t=a.slice(2),c=costOf(t,p);if(!afford(p,c)){","const t=a.slice(2),c=costOf(t,p);if(BT[t].age>p.age){toast('Serve: '+EP[BT[t].age-1].n);S('error')}else if(!afford(p,c)){")
r("tUi=0;updTop();renderPanel()}","tUi=0;updTop();renderPanel();mkTick()}")
# --- disegno
r("if(b.type==='rocca'){RZ.drawRocca(b,x,y);return}","if(b.type==='rocca'){RZ.drawRocca(b,x,y);return}if(b.type==='market'){drawMarket(b,x,y);return}")
r("k:'ruin',ep:drawEp(","k:'ruin',mk:e.type==='market'?mkA(e.ow):0,ep:drawEp(")
r(" else if(g.k==='ruin'){const d="," else if(g.k==='ruin'&&g.mk){const im=mkEp(g.mk,'mercato-rovina',g.ow);ctx.globalAlpha=Math.max(0,Math.min(1,(40-g.t)/5));if(im)ctx.drawImage(im,x-96,y-184);ctx.globalAlpha=1}\n else if(g.k==='ruin'){const d=")
r("function drawU(u,x,y){","function drawU(u,x,y){if(u.type==='cart'){drawCart(u,x,y);return}")
r("if(e.dead)continue;rx=e.type==='hero'?13:11;","if(e.dead)continue;if(e.type==='cart'){cartShd(e,x,y);continue}rx=e.type==='hero'?13:11;")
r("im=d&&bSpr(drawEp(players[ME].age),nm,ME),c=P(x+s/2,y+s/2);\n if(im){ctx.globalAlpha=ok||home?.78:.5;ctx.drawImage(im,c[0]-d[4],c[1]-d[5])}","mk=type==='market',im=mk?mkEp(mkA(ME),'mercato',ME):d&&bSpr(drawEp(players[ME].age),nm,ME),c=P(x+s/2,y+s/2);\n if(im){ctx.globalAlpha=ok||home?.78:.5;ctx.drawImage(im,c[0]-(mk?96:d[4]),c[1]-(mk?184:d[5]))}")
# --- istantanee multiplayer
r("if(u.cp)ex.cp=r2(u.cp)}if(ex)a.push(ex)","if(u.cp)ex.cp=r2(u.cp)}if(u.type==='cart'&&(u.dl||u.hold)){ex=ex||{};ex.dl=u.dl?{...u.dl}:null;ex.hold=u.hold||0}if(ex)a.push(ex)")
r("for(const k of TMR)u[k]=0;u.cp=0;const ex=a[13];","for(const k of TMR)u[k]=0;u.cp=0;u.dl=null;u.hold=0;const ex=a[13];")
# --- modalità con un alleato
r('<option value="coal">Tutti contro di te</option>','<option value="coal">Tutti contro di te</option><option value="ally">Con un alleato</option>')
r('<div class="foes" id="foes"></div>\n','<div class="foes" id="foes"></div>\n <div id="alBox" hidden><h2>Il tuo alleato</h2><div class="foes" id="allyL"></div></div>\n')
r("mode==='coal'?1:n+1)","mode==='coal'?1:mode==='ally'?n:n+1)")
r("players.forEach(a=>{if(a.id)a.gm*=.9})","players.forEach(a=>{if(foe(a.id,ME))a.gm*=.9})")
r("curFoes=cfg.ai.filter(Boolean).length||1;","curFoes=cfg.ai.filter((a,n)=>a&&(NET.role!=='local'||cfg.teams[n]!==cfg.teams[cfg.me])).length||1;")
r("foes:players.filter(q=>q.ai).length}","foes:players.filter(q=>q.ai&&foe(q.id,ME)).length}")
r("function fillFoe(){","function fillFoe(){fillFoe0();allyFill()}\nfunction fillFoe0(){")
r("const fo=[...foes].sort((a,b)=>a-b);","const fo=[...foes].sort((a,b)=>a-b);if($('#mode').value==='ally')fo.unshift(ally);")
# --- pagina
r('<div class="ov ovc" id="mpLost" hidden>','<div class="ov ovc" id="trBox" hidden><div class="buybox" id="trIn"></div></div><div id="trReq" hidden></div>\n<div class="ov ovc" id="mpLost" hidden>')
r("</head>","""<style id="mkCss">/* MERCATO: finestra degli scambi e proposta dell'alleato */
#trBox{background:#120c0799}#trIn{width:min(400px,calc(100vw - 20px));max-height:calc(100dvh - 24px);overflow:auto;box-sizing:border-box}
#trIn h2{margin:0 0 2px;font-size:18px}.mkl{font-size:13px;margin:8px 0 3px;color:#ffe9b0}#trIn .mkc{display:grid;grid-template-columns:repeat(4,1fr);gap:5px}#trIn .mkc.c2{grid-template-columns:1fr 1fr}
#trIn .mkr{display:flex;align-items:center;justify-content:center;gap:4px;width:auto;min-width:0;min-height:40px;margin:0;padding:2px 4px;font-size:13px;line-height:1.1;background:#2b1d12;color:#f4e6c8;border:2px solid #6b4a2a;border-radius:8px}#trIn .mkr.on{border-color:#ffd76a;background:#5a3b1c}
.mkr .ic{width:22px;height:22px;margin:0}.mkr .dot{width:11px;height:11px;border-radius:50%;border:1px solid #0008}
#trIn .go small{display:block;font-size:12px;font-weight:500}#trIn .go,#trIn .sec[data-cl]{display:block;width:100%;margin:8px 0 0;font-size:15px;min-height:44px}#trIn li .sec{width:auto;margin:0;min-height:40px;font-size:13px;padding:4px 10px}#trIn button:disabled{opacity:.55}
#trIn ul{list-style:none;margin:8px 0 0;padding:0}#trIn li{display:flex;align-items:center;justify-content:space-between;gap:8px;border-top:1px solid #6b4a2a;padding:6px 0;font-size:14px}#trIn li small{display:block;opacity:.85}
#trReq{position:fixed;left:8px;right:8px;bottom:calc(var(--pb,90px) + 6px);z-index:8;max-width:440px;margin:auto;display:flex;align-items:center;gap:6px;padding:7px 10px;background:#2b1d12f2;color:#f4e6c8;border:2px solid #6b4a2a;border-radius:10px;font-size:14px}#trReq span{flex:1}#trReq button{min-height:40px;padding:4px 10px;margin:0}
@media (max-width:460px) and (orientation:portrait){.r2:has(.ab:nth-child(7)) .ab{font-size:9.5px;padding:0;border-width:3px 1px;min-width:0}.r2:has(.ab:nth-child(7)) .ab small{font-size:9.5px;gap:1px}.r2:has(.ab:nth-child(7)) .ci{gap:0}}
.fo.al.alon{box-shadow:inset 0 0 0 2px #7fc8ff;color:#cfeaff}</style>
</head>""")
r(" <li><b>Attacca.</b>"," <li><b>Scambia.</b> Dall'Età del Ferro, se hai un alleato o hai conquistato un Centro, costruisci un Mercato e compra un carretto. Con un alleato scambi 100 per 100 o fai un regalo; con un Centro conquistato (100 contro 80) cambi una risorsa in un'altra, oppure lasci che il carretto le tenga bilanciate da solo. Una volta o in automatico. I nemici possono assalirlo e prendere metà del carico: scortalo.</li>\n <li><b>Attacca.</b>")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('ganci e blocco inseriti')
