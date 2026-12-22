"""Inserisce La Forgia delle Leggende (tools/forgia.js) in <cartella>/index.html e collega i ganci.
Uso: python tools/patch_forgia.py alpha
Se il blocco /* FORGIA inizio */ ... /* FORGIA fine */ c'è già, lo sostituisce con la versione di tools/forgia.js (i ganci restano)."""
import sys,re,os
d=sys.argv[1];p=os.path.join(d,'index.html');s=open(p,encoding='utf8').read()
blk=open(os.path.join(os.path.dirname(__file__),'forgia.js'),encoding='utf8').read().rstrip()+'\n'
if '/* FORGIA inizio' in s:
    s=re.sub(r'/\* FORGIA inizio.*?/\* FORGIA fine \*/\n',lambda m:blk,s,flags=re.S)
    # ganci aggiunti dopo (luoghi selezionabili): si applicano una volta sola
    if 'FG.hit(' not in s.replace(blk,''):
        for a,b in [("if(best)return best;\n for(const off of[0,30,60,90])","if(best)return best;\n if(FG.on){const f=FG.hit(wx,wy);if(f)return f}\n for(const off of[0,30,60,90])"),
                    ("if(right){command(fx,fy,e);S('ack');return}","if(right){command(fx,fy,e&&e.kind==='f'?null:e);S('ack');return}"),
                    ("if(touch&&myU){command(fx,fy,e);S('ack');return}","if(touch&&myU){command(fx,fy,e&&e.kind==='f'?null:e);S('ack');return}\n if(e&&e.kind==='f'){sel=[e];S('select');renderPanel(true);return}"),
                    ("+'|'+p.age;","+'|'+p.age+(e&&e.kind==='f'?FG.sig(e):'');"),
                    ("if(!e)info='<b>Nessuna selezione</b><small>Tocca un tuo villico o edificio</small>';","if(!e)info='<b>Nessuna selezione</b><small>Tocca un tuo villico o edificio</small>';\n else if(e.kind==='f')info=FG.info(e);")]:
            assert s.count(a)==1,('gancio',a[:60],s.count(a));s=s.replace(a,b)
        print('ganci luoghi aggiunti')
    open(p,'w',encoding='utf8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b):
    global s
    n=s.count(a)
    if n!=1:raise SystemExit('gancio non trovato (%d): %s'%(n,a[:80]))
    s=s.replace(a,b)
r("let tradeId=null;\n",blk+"let tradeId=null;\n")
r("function setupMatch(cfg){MID=","function setupMatch(cfg){FG.stop();MID=")
r("function checkWin(){for(const p of players)","function checkWin(){if(FG.on){FG.check();return}for(const p of players)")
r("for(const b of blds.slice())if(!b.dead)updB(b,dt)}\n","for(const b of blds.slice())if(!b.dead)updB(b,dt)}if(FG.on)FG.tick(dt);\n")
r("checkWin();tipTick()}","checkWin();if(!FG.on)tipTick()}")
r("if(!b.dead)updB(b,dt);tAi+=dt;","if(!b.dead)updB(b,dt);if(FG.on)FG.tick(dt);tAi+=dt;")
r("window.__dbg={pl:","window.__dbg={fg:()=>FG,pl:")
r("L.sort(depthCmp);drawShadows(L);","if(FG.on)FG.props(L,vx0,vx1,vy0,vy1);L.sort(depthCmp);drawShadows(L);")
r("else if(e.kind==='b')drawB(e,x,y);else drawU(e,x,y);if(hl)ctx.restore()}","else if(e.kind==='f')FG.drawP(e,x,y);else if(e.kind==='b')drawB(e,x,y);else drawU(e,x,y);if(hl)ctx.restore()}")
r("if(e.kind==='m')continue;if(e.kind==='b')continue;","if(e.kind==='m'||e.kind==='f')continue;if(e.kind==='b')continue;")
r(" ctx.setTransform(dpr,0,0,dpr,0,0);\n if(drag&&"," ctx.setTransform(dpr,0,0,dpr,0,0);FG.hud(cv.clientWidth,cv.clientHeight);\n if(drag&&")
r("const H=u.type==='hero',sc=H?1.35:1;ctx.save();","const H=u.type==='hero',sc=H?1.35:1;if(u.fgP)FG.unitU(u,x,y,1);ctx.save();")
r("if(isSel||u.hp<u.maxhp||u.type==='hero')bar(x,y-(u.type==='hero'?62:46),u.hp/u.maxhp)}","if(isSel||u.hp<u.maxhp||u.type==='hero'||u.fgP)bar(x,y-(u.type==='hero'?62:46),u.hp/u.maxhp);if(u.fgP)FG.unitU(u,x,y,0)}")
r("function saveGame(){if(NET.role!=='local'||!players.length||over||meDone)return false;","function snapState(){if(NET.role!=='local'||!players.length||over||meDone)return false;")
r("const name=p.civ.name+' · '+(EP[p.age-1]||EP[0]).n+' · '+","const name=(FG.on?'Leggenda: '+HERO[p.ci].n:p.civ.name+' · '+(EP[p.age-1]||EP[0]).n)+' · '+")
r("civs:players.map(q=>q.ci)","civs:players.map(q=>Math.max(0,q.ci))")
r("vis:Array.from(vis).join('')};\n const L=saveList()","vis:Array.from(vis).join(''),FG:FG.snap()};\n return s}\nfunction saveGame(){const s=snapState();if(!s)return false;const name=s.name,info=s.info;\n const L=saveList()")
r("function loadGame(id){const s=readSave(id);if(!s)return false;\n","function loadGame(id){const s=readSave(id);if(!s)return false;return loadState(s)}\nfunction loadState(s){\n")
r("updTop();resize();renderPanel(true);return true}\nfunction updSaveBtn","updTop();resize();renderPanel(true);FG.resume(s.FG);return true}\nfunction updSaveBtn")
r("$('#bNew').onclick=()=>{netLeave();commitMatch(null);","$('#bNew').onclick=()=>{netLeave();if(!FG.on)commitMatch(null);FG.stop();")
r("function renderCards0(){","function renderCards0(){$('#fgRow').innerHTML=FG.row();")
r("Si sblocca dopo 10 vittorie (ora '+PROF.wins+')'}</span>`)}</div></div>`}).join('');","Si sblocca dopo 10 vittorie (ora '+PROF.wins+')'}</span>`)}<button class=\"sb\" data-fg=\"${n}\">Vivi la leggenda</button></div></div>`}).join('');")
r("function hzAnim(){const c=document.querySelector('#hzC>.hc');if(!c)return;const n=hzSprOf(c);if(!n)return;","function hzAnim(){const c=document.querySelector('#hzC>.hc');if(!c)return;const n=hzSprOf(c);if(!n)return;{const li=HSPR.indexOf(n);if(li>=0&&li<7&&hzK&&hzK[0]==='cards'&&!FG.unl(li)){FG.seal(c,li);return}}")
r(" // nebbia\n"," if(FG.on)FG.over();\n // nebbia\n")
r("info='<b>'+esc(e.type==='hero'?e.hd.n:uName(e.type,players[e.ow],uSet(e)))+'</b>","info='<b>'+esc(e.type==='hero'?e.hd.n:(e.fgP?'Prescelto · ':'')+uName(e.type,players[e.ow],uSet(e)))+'</b>")
open(p,'w',encoding='utf8',newline='').write(s);print('ok')
