#!/usr/bin/env python3
"""Mura e strade disegnate a mano libera col dito, da correggere prima di costruire; cancellare ciò che non è iniziato non costa niente.
Uso: python tools/patch_linea.py <cartella canale>   (dopo patch_fila.py; poi patch_basso.py per la larghezza dei tasti)
Il tracciato sta in tools/linea.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci.
Aggiorna allo stesso modo tools/mura.js, strade.js, piazza.js e fila.js, così rilanciando i loro script i ganci restano."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'linea.js'),encoding='utf-8').read().strip()
if '/* LINEA inizio' in s:
    s=re.sub(r'/\* LINEA inizio.*?/\* LINEA fine \*/',lambda m:JS,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
AN={}
def tool(f):
    f=os.path.join(H,f)
    if f not in AN:AN[f]=io.open(f,encoding='utf-8',newline='').read()
    return f
def r(a,b,anche=None,testo=None):
    """a -> b una volta sola nell'index (e nel sorgente del blocco)"""
    global s
    c=s.count(a)
    if c!=1:sys.exit('gancio trovato %d volte: %s'%(c,a[:110]))
    s=s.replace(a,b)
    if anche:
        f=tool(anche)
        if AN[f].count(a)==1:AN[f]=AN[f].replace(a,b)
        else:sys.exit('gancio non trovato in '+anche+': '+a[:90])
def rr(da,a,b,anche):
    """sostituisce tutto da 'da' (compreso) ad 'a' (escluso), nell'index e nel sorgente"""
    global s
    def f(t,dove):
        i=t.find(da);j=t.find(a,i)
        if t.count(da)!=1 or j<0:sys.exit('pezzo non trovato in '+dove+': '+da[:90])
        return t[:i]+b+t[j:]
    s=f(s,'index');k=tool(anche);AN[k]=f(AN[k],anche)
# ---------- tracciato ----------
r("/* PIAZZA inizio",JS+"\n/* PIAZZA inizio")
rr("/* disegno della linea mentre la si traccia */","const tileOf=","",'mura.js')
rr("function wallFinish(){","/* MURA fine */","",'mura.js')
r("RDMAX=60,","RDMAX=120,",'strade.js')
r("for(const q of (cmd.pts||[]).slice(0,48))" if "for(const q of (cmd.pts||[]).slice(0,48))" in s else "for(const q of(cmd.pts||[]).slice(0,48))","for(const q of(cmd.pts||[]).slice(0,LIMAX))")
rr("/* linea dritta se è tutta libera","function rdStart(){","",'strade.js')
r("toast('Trascina da un punto all\\'altro, oppure tocca l\\'inizio e la fine. Sul fiume nasce da solo un ponte, strade affiancate diventano una piazza')}","trHint()}",'strade.js')
r("l:rdE?'Costruisci':'Togli',c:rdE?'nuove strade':'strade fatte'","l:rdE?'Nuova strada':'Togli',c:rdE?'':'strade fatte'",'strade.js')
r("if(placing==='road')return rdBtns();if(placing==='wall')return[{a:'cancel',l:'Annulla',c:'niente mura',hi:1}];","if(trOn())return trBtns(p);",'piazza.js')
r("line:(a,b)=>rdLine(a,b)","line:(a,b)=>rdPlan(a,b)")
r("if(placing==='wall'||placing==='road')wallGhost();","if(trOn())trDraw();")
r("ghLabel();tcDraw();","ghLabel();trLabel();tcDraw();")
r("!drag.gh&&!drag.wall&&!isPan(drag)","!drag.gh&&!drag.tr&&!isPan(drag)")
r("ghTick(dtR);","ghTick(dtR);trTick(dtR);")
r("if(placing||moving)btns.push(...ghBtns(p));","if(placing||moving){btns.push(...ghBtns(p));sig+=trSig()}")
r("if(a==='cancel'){RLY=PRO=0;placing=null;moving=null;WD=null}","if(a==='cancel'){RLY=PRO=0;trOff();moving=null}\n else if(a==='trok')trBuild();\n else if(a==='trb')TR=TR&&TR.prev;")
r("else if(a==='rdx'){rdE=!rdE;WD=null}","else if(a==='rdx'){rdE=!rdE;TR=null;trHint()}")
r("placing=t;WD=null;if(t==='road')rdStart();else if(t==='wall'){muraLoad();toast('Trascina sulla mappa da un punto all\\'altro, oppure tocca l\\'inizio e la fine')}","placing=t;TR=null;hover=null;if(t==='road')rdStart();else if(t==='wall'){muraLoad();trHint()}")
r("placing=null;moving=null;WD=null;renderPanel(true)}});addEventListener('keyup'","trOff();moving=null;renderPanel(true)}});addEventListener('keyup'")
r(" if(placing){if(right)placing=null;"," if(trOn()){if(right)trOff();else trTap(sx,sy);renderPanel(true);return}\n if(placing){if(right)placing=null;")
# dito e topo
r("const isPan=d=>!d.wall&&!d.gh&&!d.held&&(","const isPan=d=>!d.tr&&!d.gh&&!d.held&&(trOn()||")
r("drag={pinch:true,d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y)||1,z:Z};return}","if(drag&&drag.tr&&drag.tr.on)trFin(drag,!drag.far||performance.now()-drag.tr.t0<400);drag={pinch:true,d:Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y)||1,z:Z,mx:(a[0].x+a[1].x)/2,my:(a[0].y+a[1].y)/2};return}")
r("wall:(placing==='wall'||placing==='road')&&e.button!==1};","tr:trOn()&&e.button===0?trGrab(e.clientX,e.clientY):null};")
r("if(drag.wall&&e.button!==2&&!(WD&&WD.fix))WD={a:tileOf(e.clientX,e.clientY),b:tileOf(e.clientX,e.clientY)}});","});")
r("hover=[e.clientX,e.clientY];if(e.pointerType==='mouse'&&ghOn()","hover=[e.clientX,e.clientY];hover.m=e.pointerType==='mouse';if(e.pointerType==='mouse'&&ghOn()")
r("if(WD&&WD.fix&&(placing==='wall'||placing==='road'))WD.b=tileOf(e.clientX,e.clientY);","")
r("zoomAt((a[0].x+a[1].x)/2,(a[0].y+a[1].y)/2,drag.z*d/drag.d)}return}","const mx=(a[0].x+a[1].x)/2,my=(a[0].y+a[1].y)/2;cam.x-=(mx-drag.mx)/Z;cam.y-=(my-drag.my)/Z;drag.mx=mx;drag.my=my;zoomAt(mx,my,drag.z*d/drag.d)}return}")
r("if(drag.wall&&WD&&drag.moved)WD.b=tileOf(e.clientX,e.clientY);","if(drag.tr){if(drag.moved)trMove(drag,e.getCoalescedEvents&&e.getCoalescedEvents().length?e.getCoalescedEvents():[e]);return}")
r("drag=null;if(cancel||!running)return;if(d.wall){wallUp(e,d);return}","drag=null;if(d.tr&&d.tr.on){trFin(d,cancel);return}if(cancel||!running)return;")
r("if(d.moved&&!d.far&&!d.held&&d.btn===0&&d.type!=='mouse'&&isPan(d)","if(d.moved&&!d.far&&!d.held&&d.btn===0&&d.type!=='mouse'&&!trOn()&&isPan(d)")
r("function idleAll(){","function idleAll(){TR=null;")
# ---------- cancellare ----------
rr("/* cancellare: un cantiere rende tutto","/* tenere premuto un terzo",r"""/* CANCELLARE (Carlo, 27/12: ciò che nessuno ha ancora toccato non deve costare niente). Che cosa si annulla:
   sito = cantiere: rende tutto; porta = porta in costruzione: torna il muro e rende la porta; trasloco = spostamento che nessuno ha iniziato: l'edificio torna dov'era e rende lo spostamento;
   '' = edificio finito, o trasloco già iniziato: rende metà del costo, meno se è danneggiato */
const canDem=(b,o)=>!!b&&b.kind==='b'&&!b.dead&&b.ow===o&&b.type!=='tc'&&b.type!=='rocca';
const demKind=b=>b.built>=1?'':b.gate?'porta':b.mvg?b.mv0&&b.built<=.5?'trasloco':'':'sito';
function demBack(b){const p=players[b.ow],t=demKind(b);if(t==='porta')return b.gate===2?{wood:60,stone:30}:{wood:20};if(t==='trasloco')return movCost(b);
 const c=costOf(b.type,p),f=t?Math.min(1,b.hp/(b.maxhp*b.built+1)):.5*Math.min(1,b.hp/(b.maxhp*(b.built<1?b.built:1)||1)),o={};for(const k in c)o[k]=Math.floor(c[k]*f+.02);return o}
const demSum=L=>{const o={};for(const c of L)for(const k in c)o[k]=(o[k]||0)+c[k];return o};
/* mura ancora da finire attaccate a b: si cancellano anche tutte insieme */
function demGrp(b){if(b.type!=='wall'||demKind(b)!=='sito')return[b];const S0=new Set([b]),q=[b];while(q.length){const a=q.pop();for(const[i,j]of RD8){const x=a.x+i,y=a.y+j,n=inb(x,y)&&bAt[y*MW+x];if(n&&!S0.has(n)&&n.type==='wall'&&n.ow===b.ow&&!n.dead&&demKind(n)==='sito'){S0.add(n);q.push(n)}}}return[...S0]}
/* edificio da cancellare: quello selezionato, oppure il cantiere a cui lavorano i villici selezionati */
function demT(){const e=sel[0];if(!e||e.ow!==ME)return null;if(e.kind==='b')return canDem(e,ME)?e:null;const u=sel.find(x=>x.kind==='u'&&x.ow===ME&&x.st==='build'&&x.tgt&&x.tgt.built<1&&canDem(x.tgt,ME));return u?u.tgt:null}
/* tasti: ciò che rende tutto si cancella con un tocco, un edificio fatto chiede conferma */
const demNota='<small>Se cancelli riprendi tutto</small>';
function demBtns(){const X={st:'background:none;font:700 22px/26px Rubik,system-ui,sans-serif;color:#ff9c8a',ch:'✕'},piu=c=>{const t=cIc(c);return t?'+'+t:'non rende nulla'},L=[],g=rdDa();
 if(g)L.push({a:'demR',l:sel[0].kind==='u'?'Cancella':'Cancella strada',c:piu(rdRende(g)),...X});const b=demT();if(!b)return L;const t=demKind(b),G=demGrp(b),c=piu(demBack(b));
 if(!t){const two=DEM&&DEM.id===b.id&&performance.now()-DEM.t<4000;if(DEM&&!two)DEM=null;L.push(two?{a:'dem2:'+b.id,l:'Sicuro?',c:'tocca ancora'}:{a:'dem:'+b.id,l:'Cancella',c,...X});return L}
 if(sel[0].kind==='u'){/* con i villici scelti lo spazio serve agli edifici: un tasto solo */L.push({a:(G.length>1?'demA:':'dem1:')+b.id,l:t==='sito'?'Cancella':t==='porta'?'Togli porta':'Rimetti',t:G.length>1?'Cancella tutte le mura di questo tratto':'',c:piu(demSum(G.map(demBack))),...X});return L}
 if(G.length>1)L.push({a:'demA:'+b.id,l:'Cancella tutte',t:'Cancella tutte le mura di questo tratto',c:piu(demSum(G.map(demBack))),...X});
 L.push({a:'dem1:'+b.id,l:t==='sito'?G.length>1?'Solo questa':'Cancella':t==='porta'?'Togli porta':'Annulla spostamento',c,...X});return L}
/* k: '' primo tocco, 2 conferma (vale solo dopo un attimo, così un doppio tocco non demolisce), 1 subito, A tutto il tratto di mura */
function demTap(id,k){const b=byId(id);if(!canDem(b,ME)){DEM=null;return}const t=performance.now(),q=demKind(b);
 if(!q){if(k!=='2'||!DEM||DEM.id!==id){DEM={id,t};S('click');return}if(t-DEM.t<450)return}DEM=null;
 const G=k==='A'?demGrp(b):[b],c=costStr(demSum(G.map(demBack))),n=G.length>1?G.length+' tratti di mura cancellati':q==='porta'?'Porta tolta, resta il muro':q==='trasloco'?'Spostamento annullato':(b.type==='wall'?wallName(b):bName(b.type,players[ME]))+': cancellato';
 if(issue(G.length>1?{c:'demol',b:id,bs:ids(G)}:{c:'demol',b:id})){if(q!=='porta'&&q!=='trasloco')sel=sel.filter(s=>!G.includes(s));toast(n+(c?' · riprendi '+c:''))}}
function demol(b,p){const c=demBack(b),t=demKind(b),via=()=>{for(const u of units)if(u.tgt===b){u.path=[];u.sc=0;if(u.st==='build')filPerso(u);else{u.tgt=null;u.st='idle'}}};
 if(t==='trasloco'){const[x,y]=b.mv0;if(!validMove(b,x,y,b.ow))return 'Non può tornare indietro: al vecchio posto ora c\'è altro';pay(p,c,-1);moveB(b,x,y);b.built=1;b.mvg=0;b.mv0=0;via();return}
 pay(p,c,-1);
 if(t==='porta'){/* la vita del muro di prima: la porta ne aveva tre decimi */const f=Math.max(.05,Math.min(1,(b.hp-b.maxhp*(b.built-.3))/(b.maxhp*.3))),A=[];if(b.gate===2){const i=b.w>1;A.push([b.x,b.y],[b.x+(i?2:0),b.y+(i?0:2)]);if(i)b.x++;else b.y++;b.w=b.h=1}
  b.gate=0;b.built=1;b.maxhp=BT.wall.hp;b.hp=b.maxhp*f;for(const[x,y]of A){const w=addB('wall',b.ow,x,y,true);w.hp=w.maxhp*f}via();return}
 for(const q of b.queue)pay(p,q.type==='age'?q.c:UT[q.type].cost,-1);
 kill(b,t);via();if(b.built<1&&decals.length&&decals[decals.length-1].k==='ruin')decals.pop()}

""",'piazza.js')
r("{const q=demBtn();if(q)e.kind==='u'?btns.unshift(q):btns.push(q)}","{const q=demBtns();if(q.length){e.kind==='u'?btns.unshift(...q):btns.push(...q);sig+='|'+q.map(b=>b.c).join()}}")
r("else if(a.startsWith('dem:')||a.startsWith('dem2:'))demTap(+a.split(':')[1],a.startsWith('dem2:'));","else if(/^dem[12A]?:/.test(a))demTap(+a.split(':')[1],a.slice(3).split(':')[0]);\n else if(a==='demR')rdVia();")
r("case 'demol':{if(!canDem(ob,o))return 'Questo edificio non si può cancellare';demol(ob,p);return}","case 'demol':{if(cmd.bs){for(const i of cmd.bs.slice(0,400)){const q=byId(i);if(canDem(q,o)&&demKind(q)==='sito')demol(q,p)}return}if(!canDem(ob,o))return 'Questo edificio non si può cancellare';return demol(ob,p)}")
r("function kill(e){","function kill(e,zitto){")
r("if(v)S(e.kind==='u'?'death':'crumble',v)}","if(v&&!zitto)S(e.kind==='u'?'death':'crumble',v)}")
r("function moveB(b,x,y){const dx=x-b.x,dy=y-b.y;","function moveB(b,x,y){b.mv0=[b.x,b.y];const dx=x-b.x,dy=y-b.y;")
r("(e.type==='wall'&&e.ow===ME?'<small>'+wallUse(e)+'</small>':","(e.ow===ME&&demKind(e)?demNota:e.type==='wall'&&e.ow===ME?'<small>'+wallUse(e)+'</small>':")
r("(e.mvg?'In trasloco':'In costruzione')","(e.mvg?'In trasloco':e.gate?'Porta in costruzione':'In costruzione')")
# ospiti: sapere che un edificio è in trasloco o è il ponte di una strada; una porta tolta torna di una casella
r("b.gate||b.w!==b.h?[b.gate|0,b.w,b.h]:0]","b.gate||b.w!==b.h?[b.gate|0,b.w,b.h]:0,b.built<1?(b.mvg?1:0)|(b.mv0?2:0)|(b.rd?4:0):0]")
r("const gt=a[10]||null;b.gate=gt?gt[0]:0;if(b.x!==a[3]||b.y!==a[4]||(gt&&(b.w!==gt[1]||b.h!==gt[2]))){","const gt=a[10]||(b.type==='wall'&&(b.w>1||b.h>1)?[0,1,1]:null);b.gate=gt?gt[0]:0;b.mvg=a[11]&1;b.mv0=a[11]&2;b.rd=a[11]&4?1:0;if(b.x!==a[3]||b.y!==a[4]||(gt&&(b.w!==gt[1]||b.h!==gt[2]))){")
# strade non finite: si toccano, si cancellano tutte insieme; un villico scelto ci va
r("/* un edificio (non mura né ponti) cancella la strada che ha sotto */",r"""/* pezzo di strada non finito attorno alla casella k0: K = caselle, B = ponti nati con lei */
function rdGrp(k0,o){const K=[],B=new Set(),S0=new Set([k0]),q=[k0],pon=k=>{const b=bAt[k];return b&&b.type==='bridge'&&b.rd&&b.built<1&&b.ow===o?b:null},da=k=>rdO[k]===o+1&&rdP[k]<1;
 while(q.length){const k=q.pop(),b=pon(k);if(b)B.add(b);else if(da(k))K.push(k);for(const[u,v]of RD8){const i=k%MW+u,j=((k/MW)|0)+v,n=j*MW+i;if(inb(i,j)&&!S0.has(n)&&(da(n)||pon(n))){S0.add(n);q.push(n)}}}return{K,B:[...B]}}
/* strada ancora da fare toccata col dito: si seleziona come un cantiere */
function rdEnt(k){const L=rdGrp(k,ME).K;return{kind:'rd',id:'rd'+k,type:'road',ow:ME,w:1,h:1,queue:[],get k(){const a=q=>rdO[q]===ME+1&&rdP[q]<1;if(!a(k))k=L.find(a)??-1;return k},get x(){return this.k%MW},get y(){return(this.k/MW)|0},get dead(){return this.k<0}}}
/* il pezzo di strada scelto: quello selezionato, o quello a cui lavorano i villici selezionati */
function rdDa(){const e=sel[0];if(!e||e.ow!==ME||(e.kind!=='rd'&&e.kind!=='u'))return null;let k=-1;if(e.kind==='rd')k=e.k;else{const u=sel.find(u=>u.kind==='u'&&u.ow===ME&&(u.st==='road'||u.st==='build'&&u.tgt&&u.tgt.rd));if(u)k=u.st==='build'?u.tgt.y*MW+u.tgt.x:u.rdk>=0&&rdP[u.rdk]<1?u.rdk:rdNext(u)}if(k<0)return null;const g=rdGrp(k,ME);return g.K.length||g.B.length?g:null}
const rdRende=g=>demSum(g.K.map(()=>costOf('road',players[ME])).concat(g.B.map(demBack)));
function rdVia(){const g=rdDa();if(!g)return;const c=costStr(rdRende(g));if(issue({c:'road',x:1,pts:g.K.map(k=>[k%MW,(k/MW)|0]),bs:ids(g.B)})){sel=sel.filter(e=>e.kind!=='rd');toast('Strada cancellata · riprendi '+c)}}
const rdInfo=e=>{const g=rdGrp(e.k,ME),n=g.K.length;return '<b>Strada da fare</b><small>'+n+(n===1?' casella':' caselle')+(g.B.length?' e un ponte':'')+'</small>'+demNota};
/* tocco su una strada da fare: i villici scelti ci vanno, senza nessuno scelto si seleziona. true = tocco usato */
function rdToc(fx,fy,e,myU){const i=Math.floor(fx),j=Math.floor(fy),k=j*MW+i;if((e&&e.kind!=='r')||!inb(i,j)||rdO[k]!==ME+1||rdP[k]>=1)return false;const v=sel.filter(u=>u.kind==='u'&&u.ow===ME&&u.type==='villager');
 if(v.length){issue({c:'road',go:k,u:ids(v)});marker(i+.5,j+.5,'#a6ff8f');S('ack');return true}if(myU)return false;sel=[rdEnt(k)];S('select');renderPanel(true);return true}
/* un edificio (non mura né ponti) cancella la strada che ha sotto; se non era ancora fatta si riprende quello che è costata */""",'strade.js')
r("if(rdO[j*MW+i])rdSet(j*MW+i,-1,0)}","if(rdO[j*MW+i]){const q=players[rdO[j*MW+i]-1];if(q&&rdP[j*MW+i]<1)pay(q,costOf('road',q),-1);rdSet(j*MW+i,-1,0)}}",'strade.js')
r("L=(Array.isArray(cmd.pts)?cmd.pts:[]).slice(0,RDMAX);","L=(Array.isArray(cmd.pts)?cmd.pts:[]).slice(0,cmd.x?600:RDMAX);\n if(cmd.go!=null){const k=cmd.go|0;if(rdO[k]===o+1&&rdP[k]<1)for(const u of us)if(u.type==='villager'){rdGo(u);u.rdk=k;u.rdt=now}return}",'strade.js')
r("if(cmd.x){let n=0;for(const q of L)","if(cmd.x){let n=0;for(const i of cmd.bs||[]){const b=byId(i);if(canDem(b,o)&&b.rd&&demKind(b)==='sito'){demol(b,p);n++}}for(const q of L)",'strade.js')
r("ctx.lineWidth=1.4;ctx.strokeStyle='#e6d3a2cc';","const sl=sel.length===1&&sel[0].kind==='rd';ctx.lineWidth=sl?2.4:1.4;ctx.strokeStyle=sl?'#a6ff8f':'#e6d3a2cc';",'strade.js')
r(" if(right){command(fx,fy,e);S('ack');if(myU"," if(!right&&rdToc(fx,fy,e,myU))return null;\n if(right){command(fx,fy,e);S('ack');if(myU")
r(" else if(e.kind==='f')info=FG.info(e);"," else if(e.kind==='f')info=FG.info(e);\n else if(e.kind==='rd')info=rdInfo(e);")
r("/^(rep|gate|mvb|dem2?:|unq)/","/^(rep|gate|mvb|dem\\w?:|unq)/",'rapidi.js')
io.open(p,'w',encoding='utf-8',newline='').write(s)
for f,t in AN.items():io.open(f,'w',encoding='utf-8',newline='').write(t)
print('fatto')
