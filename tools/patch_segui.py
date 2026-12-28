"""Tasto «Segui» per truppe e prete, prete che benedice e guarisce da solo, attesa in comune di Ispira (Carlo, 28/12/2026).
Uso: python tools/patch_segui.py alpha   (la beta si genera con alpha_a_beta.py). Rilanciabile: aggiorna il blocco SEGUI e mette solo i ganci che mancano.
Dopo patch_fede.py, patch_truppe.py, patch_passa.py e patch_icone.py, prima di patch_leggero.py. Il codice sta in tools/segui.js; i ganci dentro ad altri blocchi si mettono anche nei loro file di tools/."""
import sys, re, pathlib
R = pathlib.Path(__file__).resolve().parent; A = R.parent / sys.argv[1] / 'index.html'
s = A.read_bytes().decode('utf8')
leggi = lambda f: (R / f).read_bytes().decode('utf8').strip()

def r(a, b, f=None):
    """mette b al posto di a; se b c'è già non fa niente. f = file di tools/ da cui viene quel pezzo: si aggiorna anche lui"""
    global s
    if f:
        t = (R / f).read_bytes().decode('utf8')
        if b not in t:
            if t.count(a) != 1: sys.exit('%s: gancio trovato %d volte: %s' % (f, t.count(a), a[:110]))
            (R / f).write_bytes(t.replace(a, b).encode('utf8'))
    if b in s: return
    if s.count(a) != 1: sys.exit('gancio trovato %d volte: %s' % (s.count(a), a[:110]))
    s = s.replace(a, b)

js = leggi('segui.js')
if '/* SEGUI inizio' in s: s = re.sub(r'/\* SEGUI inizio.*?/\* SEGUI fine \*/', lambda m: js, s, flags=re.S)
else: r('/* SCHIERAMENTI fine */', '/* SCHIERAMENTI fine */\n' + js)
SC, RA, FE, VO = 'schieramenti.js', 'rapidi.js', 'fede.js', 'voci.js'
# --- ordini
r("u.gv=0;u.fa=0;u.nx=0;u.fo=0;u.post=null;", "if(!sgTiene(cmd,u))u.sg=0;u.sgr=0;u.gv=0;u.fa=0;u.nx=0;u.fo=0;u.post=null;")
r("case 'move':if(us.length)scMove(us,cmd.x,cmd.y);return;", "case 'move':{const L=us.filter(u=>!u.sg);if(L.length)scMove(L,cmd.x,cmd.y);return}/* chi segue si muove con la sua guida */\n case 'follow':sgCmd(us,cmd.e==null?null:byId(cmd.e));return;")
r("const L=prSep(us,e);", "const L=prSep(us.filter(u=>!(u.sg&&u.type==='priest')),e);")
r("if(u.exp)expTick(u,dt);if(u.at==='d'||u.gd||u.nx)scTick(u,dt);", "if(u.exp)expTick(u,dt);if(u.sg)sgTick(u,dt);else if(u.at==='d'||u.gd||u.nx)scTick(u,dt);")
r("const e=!u.nx&&scEye(u);if(e)setAttack(u,e)", "const e=!u.nx&&!u.sg&&scEye(u);if(e)setAttack(u,e)")
r("if(u.type==='cart'||u.type==='priest')return;voGrida(u);", "if(u.type==='cart'||u.type==='priest'||u.sgr>now)return;voGrida(u);")
# --- schieramenti: scGo può consegnare i posti invece di far partire i soldati; chi segue cambia schieramento attorno alla guida
r("function scGo(us,x,y,k,dir,P0,near=4){", "function scGo(us,x,y,k,dir,P0,near=4,dai){", SC)
r(" const v=Math.min(...us.map(scV))*(k==='testuggine'", " if(dai){dai(all,S);return}\n const v=Math.min(...us.map(scV))*(k==='testuggine'", SC)
r("function scForm(us,k){const m=scMil(us);if(k&&!Object.hasOwn(SCH,k))return;for(const u of m)u.fm=k||0;if(!k||m.length<2)return;", "function scForm(us,k){let m=scMil(us);if(k&&!Object.hasOwn(SCH,k))return;for(const u of m)u.fm=k||0;m=m.filter(u=>!u.sg);if(!k||m.length<2)return;", SC)
r("function scPro(e){const m=scMil(sel.filter(u=>u.kind==='u'&&u.ow===ME));", "function scPro(e){if(e&&e.kind==='u'&&!foe(e.ow,ME)){sgPro(e);return}const m=scMil(sel.filter(u=>u.kind==='u'&&u.ow===ME));", SC)
r(" if(PRO)return[{a:'cancel',l:'Annulla',c:'lascia com\\'è'}];", " if(SGU&&!sgSel().length)SGU=0;if(SGU)return sgBtns();\n if(PRO)return[{a:'cancel',l:'Annulla',c:'lascia com\\'è'}];", SC)
# --- tasto
r("sv:RPI.pro,hi:m.every(u=>u.gd)});\n", "sv:RPI.pro,hi:m.every(u=>u.gd)});\n  if(!v.length&&us.some(sgPuo))q.push({a:'sgu',l:'Segui',t:'Segui un compagno',sv:RPI.seg,hi:us.filter(sgPuo).every(u=>u.sg)});\n", RA)
r(" rad:rpSvg(", " seg:rpSvg('<circle cx=\"16.8\" cy=\"5.600\" r=\"2.600\"/><path d=\"M12.600 20.500v-5.300a4.200 4.200 0 0 1 8.400 0v5.300\"/><circle cx=\"6.200\" cy=\"11\" r=\"2\"/><path d=\"M3 20.500v-2.300a3.200 3.200 0 0 1 6.400 0v2.300\"/>'),\n rad:rpSvg(", RA)
r("if(a==='cancel'){RLY=PRO=0;", "if(a==='cancel'){RLY=PRO=SGU=0;")
r("else if(/^(rl|fm:|at:|pro$)/.test(a))rlTap(a);", "else if(/^(rl|fm:|at:|pro$)/.test(a))rlTap(a);\n else if(/^sg/.test(a))sgTap(a);")
r("placing=null;moving=null;RLY=PRO=0;sel=l;", "placing=null;moving=null;RLY=PRO=SGU=0;sel=l;")
r("if(e.key==='Escape'){RLY=PRO=0;", "if(e.key==='Escape'){RLY=PRO=SGU=0;")
r(" if(PRO){if(right)PRO=0;else scPro(", " if(SGU){if(right)SGU=0;else sgPro(sgCerca(sx,sy,touch));renderPanel(true);return}\n if(PRO){if(right)PRO=0;else scPro(")
r(" else if(PRO)info='<b>Tocca l\\'edificio da proteggere</b>';", " else if(SGU)info='<b>Tocca chi vuoi seguire</b>';\n else if(PRO)info='<b>Tocca l\\'edificio da proteggere</b>';")
r(" rlDraw();ghDraw();", " rlDraw();sgDraw();ghDraw();")
r("|abil$|at:|fm:|pro$)/.test(a)?' tg'", "|abil$|at:|fm:|pro$|sgu$)/.test(a)?' tg'", 'icone.js')
r("/^(at:|pro$|expl$|stop$)/.test(b.a))b.r=1", "/^(at:|pro$|sgu$|expl$|stop$)/.test(b.a))b.r=1", FE)
r("|explore|guard|attack)$/;", "|explore|guard|follow|attack)$/;", VO)
# --- rete: chi segue chi, e l'attesa di Ispira
r("if(u.fm||u.at||u.gd){ex=ex||{};ex.fm=u.fm||0;ex.at=u.at||0;ex.gd=u.gd||0}", "if(u.fm||u.at||u.gd||u.sg){ex=ex||{};ex.fm=u.fm||0;ex.at=u.at||0;ex.gd=u.gd||0;ex.sg=u.sg||0}")
r("u.fm=u.at=u.gd=0;const ex=a[13];", "u.fm=u.at=u.gd=u.sg=0;const ex=a[13];")
r("Math.floor(p.res.faith||0)]),", "Math.floor(p.res.faith||0),r2(p.isp||0)]),")
r("p.res.faith=a[8]||0});", "p.res.faith=a[8]||0;p.isp=a[9]||0});")
# --- Ispira: un'attesa sola per tutti i preti dello stesso giocatore; sul tasto si vede quanto manca
r("PRR=6,BLDUR=30,", "PRR=6,ISPT=90,BLDUR=30,", FE)
r("t:'Il potere dell\\'eroe torna subito pronto; se è caduto, puoi rievocarlo subito'}", "t:'Il potere dell\\'eroe torna subito pronto; se è caduto, puoi rievocarlo subito. Poi tutti i preti aspettano '+ISPT+' secondi'}", FE)
r(" else{const h=units.find(e=>e.ow===o&&e.type==='hero'&&!e.dead);if(h){", " else{if(p.isp>now)return 'Ispira di nuovo tra '+Math.ceil(p.isp-now)+' s: vale per tutti i preti';const h=units.find(e=>e.ow===o&&e.type==='hero'&&!e.dead);if(h){", FE)
r("else return 'Nessun eroe da ispirare';c='#a9b8ee'}", "else return 'Nessun eroe da ispirare';p.isp=now+ISPT;c='#a9b8ee'}", FE)
r("for(const k in PW)if(k!=='i'||h)L.push({a:'pw:'+k,l:PW[k].l,t:PW[k].l+': '+PW[k].t,c:cIc({faith:PW[k].c}),no:(p.res.faith||0)<PW[k].c,sv:FDI[k]});", "const cd=Math.max(0,Math.ceil((p.isp||0)-now)),da=s.some(u=>u.type==='priest'&&prDa(u));\n for(const k in PW)if(k!=='i'||h){const w=k==='i'?cd:0;L.push({a:'pw:'+k,l:PW[k].l,t:PW[k].l+(da&&k!=='i'?' (lo fa anche da solo)':'')+': '+PW[k].t,c:w?'tra '+w+' s':cIc({faith:PW[k].c}),no:w>0||(p.res.faith||0)<PW[k].c,hi:da&&k!=='i',sv:FDI[k]})}", FE)
r("'aiuta chi è entro '+PRR+' caselle':", "prDa(e)?'benedice e guarisce da solo':'aiuta chi è entro '+PRR+' caselle':", FE)
r("e.type==='priest'?'pr':'';", "e.type==='priest'?'pr'+(prDa(e)?1:0):'';", FE)
# il conto alla rovescia sui tasti (eroe, Ispira) scorre
r("sig+='|'+btns.map(b=>b.a+(b.no?0:1)+(b.hi?1:0)).join(',')", "sig+='|'+btns.map(b=>b.a+(b.no?0:1)+(b.hi?1:0)+(/^tra \\d/.test(b.c)?b.c:'')).join(',')")
# --- guida e consigli
r("«Proteggi» difende l'edificio che tocchi. Con almeno", "«Proteggi» difende l'edificio che tocchi, «Segui» va dietro alla persona che tocchi: poi basta muovere chi guida, gli altri lo seguono e combattono con lui. Con almeno")
r("Mandalo con le truppe: spendendo fede le benedice, guarisce i feriti e ricarica il potere dell'eroe. Non combatte: proteggilo.", "Mandalo con le truppe toccando «Segui» e un soldato: spendendo fede le benedice quando inizia lo scontro e guarisce i feriti, da solo. «Ispira» lo tocchi tu e ricarica il potere dell'eroe: dopo, tutti i preti aspettano 90 secondi. Non combatte: proteggilo.")
r("['army',mil.length>=8,", "['segui',mil.length>=5,'Per muovere tutti insieme: tocca lo <b>scudo</b> in basso, poi <b>Segui</b> e chi deve guidare. Da lì muovi solo lui.'],\n ['army',mil.length>=8,")
A.write_bytes(s.encode('utf8')); print('segui', sys.argv[1], 'ok')
