#!/usr/bin/env python3
"""Chiesa, risorsa fede e prete (Carlo, 27/12/2026).
Uso: python tools/patch_fede.py <cartella canale>, dopo patch_statistiche.py e PRIMA di patch_grafica.py (che va sempre per ultimo, su un index senza grafica nuova).
Il codice sta in tools/fede.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci. I disegni stanno in <canale>/assets/chiesa/ (disegni.json = misura del riquadro)."""
import io,json,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));C=os.path.join(os.path.dirname(H),sys.argv[1]);p=C+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'fede.js'),encoding='utf-8').read().strip().replace('__CHC__',json.dumps(json.load(open(C+'/assets/chiesa/disegni.json'))['riquadro']))
def offline():
    # nella copia offline solo quello che serve per cominciare; le chiese e i fedeli in ginocchio delle altre epoche ci entrano al primo uso
    q=C+'/sw.js';w=io.open(q,encoding='utf-8',newline='').read();m=[f for f in(*['assets/chiesa/%s.webp'%n for n in('icone','fede','e1','e2')],*['assets/ng/%s%sp.webp'%(k,n) for n in('uomo1','donna1','uomo2','donna2') for k in('om-','fa-')]) if '"%s"'%f not in w];k='"assets/mercato/icona-carretto.png"'
    if m:
        assert w.count(k)==1;io.open(q,'w',encoding='utf-8',newline='').write(w.replace(k,k+', '+', '.join('"%s"'%f for f in m)))
offline()
if '/* FEDE inizio' in s:
    s=re.sub(r'/\* FEDE inizio.*?/\* FEDE fine \*/',lambda m:JS,s,flags=re.S);io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte invece di %d: %s'%(c,n,a[:110]))
    s=s.replace(a,b)
# --- dati
r(" hero:{name:'Eroe',hp:450,"," priest:{name:'Prete',hp:50,atk:0,range:.9,cd:1.2,speed:1.55,sight:5,cost:{food:60,faith:20},time:18,mil:false},\n hero:{name:'Eroe',hp:450,")
r(" bridge:{name:'Ponte',size:1,"," church:{name:'Chiesa',size:2,hp:700,cost:{wood:120,stone:80},time:30,sight:4,H:96},\n bridge:{name:'Ponte',size:1,")
r("market:'mercato'},UN={warrior:'guerriero',","market:'mercato',church:'chiesa'},UN={priest:'prete',warrior:'guerriero',")
r("RN={food:'cibo',wood:'legno',gold:'oro',stone:'pietra'},RC={food:'#e0574a',","RN={food:'cibo',wood:'legno',gold:'oro',stone:'pietra',faith:'fede'},RC={faith:'#8f9fe0',food:'#e0574a',")
r("res:{food:200,wood:200,gold:100,stone:150},age:1","res:{food:200,wood:200,gold:100,stone:150,faith:0},age:1")
r(":t==='cart'?cM(p.id):UT[t].name;",":t==='cart'?cM(p.id):t==='priest'?prN(p):UT[t].name;")
r("for(const r in ai.res)ai.res[r]+=d.bonus","for(const r in ai.res)if(r!=='faith')ai.res[r]+=d.bonus")
r("for(const k in p.res)p.res[k]+=100;","for(const k in p.res)if(k!=='faith')p.res[k]+=100;")
r("units=s.U;blds=s.B;players=s.P;","units=s.U;blds=s.B;players=s.P;for(const p of players)p.res.faith=p.res.faith||0;/* salvataggi di prima della fede */")
# --- blocco
r("window.__dbg={",JS+"\nwindow.__dbg={")
# --- logica
r("return insp*(u.weak>now?.5:1)*","return insp*(u.bless>now?BLATK:1)*(u.weak>now?.5:1)*")
r("if(e.prot>now)a*=.4;","if(e.prot>now)a*=.4;if(e.bless>now)a*=BLDEF;")
r("function setAttack(u,e){if(u.type==='cart')return;","function setAttack(u,e){if(u.type==='cart'||u.type==='priest')return;")
r("{setFarm(u,b);return}\n","{setFarm(u,b);return}if(b.type==='church'&&setPray(u,b))return;\n")
r(" case 'road':rdWork(u,dt,p);break;"," case 'road':rdWork(u,dt,p);break;\n case 'pray':prayTick(u,dt,p);break;")
r("||units.some(u=>u.ow===p.id&&u.type!=='cart');if(!alive","||units.some(u=>u.ow===p.id&&u.type!=='cart'&&u.type!=='priest');if(!alive")
r("function cartsDie(p){for(const u of units.slice())if(u.ow===p.id&&u.type==='cart'&&!u.dead)","function cartsDie(p){for(const u of units.slice())if(u.ow===p.id&&(u.type==='cart'||u.type==='priest')&&!u.dead)")
r(" if(p.dv.tower&&now>p.dv.tower&&"," aiFede(p,mb,vill,army,cx,cy);\n if(p.dv.tower&&now>p.dv.tower&&")
# --- comandi
r("if(e&&!e.dead&&foe(e.ow,o))scAttack(us,e);return}","if(e&&!e.dead&&foe(e.ow,o)){const L=prSep(us,e);if(L.length)scAttack(L,e)}return}")
r("else err='Fattoria già occupata'}","else err='Fattoria già occupata'}else if(e.type==='church'){if(!setPray(u,e))err='Qui pregano già in '+PRAYMAX}")
r("e.type==='market'?t==='cart':false;if(!okT)return;","e.type==='market'?t==='cart':e.type==='church'?t==='priest':false;if(!okT)return;if(t==='priest'&&prOf(o).length+prQ(o)>=PRMAX)return prMax(p);")
r(" case 'unq':{const e=ob;"," case 'power':case 'pfree':return fedeCmd(cmd,us,o,ob);\n case 'unq':{const e=ob;")
# --- tocco sulla chiesa con abitanti selezionati
r("tcFarmFree(b)?'farm':'';if(!V.length||!w)return false;","tcFarmFree(b)?'farm':chFree(b)?'pray':'';if(!V.length||!w)return false;")
r("if(w==='farm')L=[abNear(L,u=>dEnt(u,b))];","if(w==='farm')L=[abNear(L,u=>dEnt(u,b))];if(w==='pray')L=L.sort((x,y)=>dEnt(x,b)-dEnt(y,b)).slice(0,PRAYMAX-chPray(b).length);")
r(":w==='build'?n?'Costruiscono':'Costruisce':'Coltiva')",":w==='build'?n?'Costruiscono':'Costruisce':w==='pray'?n?'Pregano':'Prega':'Coltiva')")
r("{a:'snd',l:'Coltiva',c:'manda un villico',st:icSt('villico',21)}:null}","{a:'snd',l:'Coltiva',c:'manda un villico',st:icSt('villico',21)}:chFree(e)?{a:'snd',l:'Prega',t:'Manda a pregare',c:chPray(e).length+' su '+PRAYMAX,sv:FDI.h}:null}")
r("const n=b.type==='farm'&&b.built>=1?1:2;","const n=(b.type==='farm'||b.type==='church')&&b.built>=1?1:2;")
r("&&u.st!=='build'&&u.st!=='repair').sort((x,y)=>k(x)-k(y))","&&u.st!=='build'&&u.st!=='repair'&&u.st!=='pray').sort((x,y)=>k(x)-k(y))")
r("if(n===1)L=L.slice(0,1);","if(n===1)L=L.slice(0,b.type==='church'?PRAYMAX:1);")
# --- pannello
r("brBtn(btns,p);mkBuildBtn(btns,p);rdBtn(btns,p)}cartBtns(btns,s);","chBuildBtn(btns,p);brBtn(btns,p);mkBuildBtn(btns,p);rdBtn(btns,p)}cartBtns(btns,s);prBtns(btns,s,p);")
r("  if(e.type==='market')mkBtns(btns,p);\n","  if(e.type==='market')mkBtns(btns,p);\n  if(e.type==='church')chBtns(btns,p,e);\n")
r("+cartSig(e);\n","+cartSig(e)+fedeSig(e);\n")
r("(e.type==='cart'?cartInfo(e):'<br>attacco '+atkOf(e))","(e.type==='cart'?cartInfo(e):e.type==='priest'?prInfo(e):'<br>attacco '+Math.round(atkOf(e)*10)/10+(e.bless>now?' · benedetto':''))")
r(":e.type==='bridge'?'<small>'+brUse+'</small>':",":e.type==='bridge'?'<small>'+brUse+'</small>':e.type==='church'?chInfo(e):")
r(" else if(a==='mktr'){mkOpen()}"," else if(a==='mktr'){mkOpen()}\n else if(a==='lib'){issue({c:'pfree',b:e.id})}\n else if(a.startsWith('pw:')){issue({c:'power',k:a.slice(3),u:ids(sel.filter(u=>u.type==='priest'))})}")
r("const ab=get('abil');if(ab&&!v.length)q.push(ab);","const ab=get('abil');if(ab&&!v.length)q.push(ab);if(!v.length)q.push(...btns.filter(b=>b.a.startsWith('pw:')));")
r("map(k=>`<span class=\"ci\"><i style=\"${icSt(RN[k],11)}\"></i>${c[k]}</span>`)","map(k=>`<span class=\"ci\"><i style=\"${k==='faith'?fdIc(11):icSt(RN[k],11)}\"></i>${c[k]}</span>`)")
r("function updTop(){const p=players[ME];if(!p)return;","function updTop(){const p=players[ME];if(!p)return;fedeTop(p);")
r(' <span class="chip" title="Popolazione">',' <span class="chip" id="cfe" title="Fede"><i class="ic" style="background:url(assets/chiesa/fede.webp) 50%/contain no-repeat"></i><span id="rfe">0</span></span>\n <span class="chip" title="Popolazione">')
r("btns=rlBtns(rpBtns(btns,s),s);","btns=prRighe(rlBtns(rpBtns(btns,s),s));")
# cinque risorse nella barra in alto: ogni casella è larga quanto il suo numero, così ci stanno tutte anche sui telefoni stretti
r("</head>",'<style id="fedeCss">@media (orientation:portrait){#top .chip{flex:1 1 auto!important}#top .chip span{white-space:nowrap}#top .chip .ic{width:22px!important;height:22px!important;zoom:.82}}@media (orientation:portrait) and (max-width:399px){#top .chip .ic{zoom:.77}}@media (orientation:portrait) and (max-width:379px){#top{gap:2px!important;padding:0!important}#top .chip{gap:1px!important;font-size:10px!important;letter-spacing:-.2px}#top .chip .ic{zoom:.68}#tsys{gap:2px}#tsys .ib{width:25px!important}}</style>\n</head>')
# --- disegno (la grafica nuova passa da bSpr quando non ha un disegno suo: gli agganci di patch_grafica.py restano validi)
r("function bSpr(e,name,ow){const k=e+'b'+name+ow;","function bSpr(e,name,ow){const k=e+'b'+name+ow;if(name.startsWith('chiesa'))return chSpr(e,name,ow);")
r("function uImg(e,set,ow){","function uImg(e,set,ow){if(set==='prete')set='uomo';")
r("function iImg(e,set,ow){","function iImg(e,set,ow){if(set==='prete')set='uomo';")
r(":u.st==='farm'?'raccoglie':u.tgt&&",":u.st==='farm'||u.st==='pray'?'raccoglie':u.tgt&&")
r(" if(u.stun>now){ctx.fillStyle='#ffe066';"," if(u.bless>now)blDraw(u,x,y);\n if(u.stun>now){ctx.fillStyle='#ffe066';")
# --- istantanee multiplayer: la fede in fondo alla riga del giocatore, la benedizione tra i tempi delle unità
r("'stun','root','haste'];","'stun','root','haste','bless'];")
r("r2(p.heroCd),p.ai?1:0]),","r2(p.heroCd),p.ai?1:0,Math.floor(p.res.faith||0)]),")
r("p.heroCd=a[6];p.ai=!!a[7]});","p.heroCd=a[6];p.ai=!!a[7];p.res.faith=a[8]||0});")
r("NV=4","NV=5")
r("else if(s==='farm'){if(t)setFarm(u,t)}","else if(s==='farm'){if(t)setFarm(u,t)}else if(s==='pray'){if(t)setPray(u,t)}")
# --- aiuti
r(" ['farm',now>150&&!has('farm'),"," ['church',now>240&&!fedeOff()&&!has('church')&&vil.length>=8&&afford(p,BT.church.cost),'Costruisci una <b>Chiesa</b> e manda qualche abitante a pregare: la <b>fede</b> serve al '+prN(p).toLowerCase()+'.'],\n ['priest',has('church')&&!mu.some(u=>u.type==='priest')&&afford(p,UT.priest.cost),'Tocca la <b>Chiesa</b> e crea un <b>'+prN(p)+'</b>: benedice le truppe, guarisce i feriti e ispira l\\'eroe.'],\n ['farm',now>150&&!has('farm'),")
r(" <li><b>Scambia.</b>"," <li><b>Prega.</b> Costruisci una Chiesa (nella prima epoca sono le Rocce incise) e manda fino a 5 abitanti a pregare: la fede sale piano. Alla Chiesa crei il prete, che cambia con le epoche: Sciamano, Sacerdote, Flamine, Monaco, Curato, Parroco, Cappellano. Mandalo con le truppe: spendendo fede le benedice, guarisce i feriti e ricarica il potere dell'eroe. Non combatte: proteggilo.</li>\n <li><b>Scambia.</b>")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('ganci e blocco inseriti')
