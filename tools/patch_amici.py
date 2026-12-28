"""Le leggende della Forgia con gli amici, da 2 a 6 giocatori (Carlo, 28/12/2026).
Uso: python tools/patch_amici.py alpha   (la beta si genera con alpha_a_beta.py). Rilanciabile: aggiorna il blocco AMICI e mette solo i ganci che mancano.
Per ultimo, dopo patch_segui.py e patch_centri.py. Il codice sta in tools/amici.js; i ganci dentro FORGIA, RESISTENZA, RECUPERO e RETE si mettono anche nei loro file di tools/.
Regola: da soli niente deve cambiare. Ogni gancio nelle missioni agisce solo con AM.on (o con co, la partita degli amici)."""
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

js = leggi('amici.js')
if '/* AMICI inizio' in s: s = re.sub(r'/\* AMICI inizio.*?/\* AMICI fine \*/', lambda m: js, s, flags=re.S)
else: r('/* FORGIA inizio', js + '\n/* FORGIA inizio')
FO, RE, RC, RT = 'forgia.js', 'resistenza.js', 'recupero.js', 'rete.js'

# --- partita: la missione degli amici si prepara in coda a setupMatch
r("CFGL=cfg;PO=-1;FG.stop();RZ.stop();", "CFGL=cfg;PO=-1;FG.stop();RZ.stop();AM.stop();")
r("vis=new Uint8Array(N)}\nfunction spawnStart", "vis=new Uint8Array(N);AM.prep(cfg)}\nfunction spawnStart")
r("ctx.fillText(c.name,p[0],p[1])}", "ctx.fillText(c.name,p[0],p[1])}if(AM.on)AM.nomi();")
r("$('#bNew').onclick=()=>{netLeave();", "$('#bNew').onclick=()=>{if(AM.esci($('#bNew')))return;netLeave();")

# --- Forgia (Fabbro)
r("F.start=n=>{", "F.start=(n,co)=>{", FO)
r("if(m.res){startRes(n);return}if(!mappa(()=>F.start(n)))return;netLeave();closeCard();", "if(m.res){if(co)RZ.start(n,true,co);else startRes(n);return}if(!co){if(!mappa(()=>F.start(n)))return;netLeave()}closeCard();", FO)
r("STAT('inizio','forgia');setupMatch({seed:(Math.random()*9999)|0,gv:1,mapk:F.mapk(),dk:'normale',ag:'equilibrata',civs:[n,n?0:1],ai:[false,false],teams:[0,1],me:0});",
  "STAT('inizio','forgia');setupMatch(co||{seed:(Math.random()*9999)|0,gv:1,mapk:F.mapk(),dk:'normale',ag:'equilibrata',civs:[n,n?0:1],ai:[false,false],teams:[0,1],me:0});", FO)
r("ckMem=null;try{localStorage.removeItem(KP+'fg_ck')}catch(e){}ST={id:n", "if(!co){ckMem=null;try{localStorage.removeItem(KP+'fg_ck')}catch(e){}}ST={id:n", FO)
r("  setupFoes();finishStart();$('#tip').hidden=true;running=false;if(F.seen[n])intro();", "  if(co)AM.campi(c);setupFoes();finishStart();$('#tip').hidden=true;if(co){hud(true);AM.parti();return}running=false;if(F.seen[n])intro();", FO)
r("function unres(i,j){if(!inb(i,j))return;const k=j*MW+i,r=resAt[k];if(!r)return;if(r.vg)VG.gone(r);r.dead=true;resAt[k]=null;", "function unres(i,j){if(!inb(i,j))return;const k=j*MW+i,r=resAt[k];if(!r)return;if(r.vg)VG.gone(r);r.dead=true;resAt[k]=null;if(AM.on)resGone.push(k);", FO)
r("F.unres=unres;F.piano=piano;", "F.unres=unres;F.piano=piano;F.chiudi=()=>closeCard();F.st=n=>MIS[n].st;F.FOE=FOE;F.via=(x,y,s)=>{if(F.on)for(let j=y;j<y+s;j++)for(let i=x;i<x+s;i++)if(COR.has(j*MW+i))return true;return false};", FO)
r("for(const[i,nt]of M_().outpost||[])outpost(PR[i],nt)}", "for(const[i,nt]of M_().outpost||[])outpost(PR[i],nt);if(AM.on)AM.guardie(guard,ga,mi)}", FO)
r("w=ST.wv=(ST.wv||0)+1,n=Math.min(10,2+2*w);", "w=ST.wv=(ST.wv||0)+1,n=AM.on?AM.ondata(w,Math.min(10,2+2*w)):Math.min(10,2+2*w);", FO)
r("toast(w===1?'Sono arrivati i rinforzi degli sgherri! Ne arriveranno altri.':'Nuova ondata di sgherri ('+n+')!')", "AM.dico(w===1?'Sono arrivati i rinforzi degli sgherri! Ne arriveranno altri.':AM.on?'Nuova ondata di sgherri, da due parti!':'Nuova ondata di sgherri ('+n+')!')", FO)
r("toast('Hai scelto il tuo prescelto: proteggilo!')", "AM.dico(AM.on?'Il prescelto è scelto: proteggetelo!':'Hai scelto il tuo prescelto: proteggilo!')", FO)
r("ckSave();hudSig=''}", "if(!AM.on)ckSave();hudSig=''}", FO)
r("F.tick=dt=>{if(!F.on||!ST||over)return;const s=step(),u=presc();", "F.tick=dt=>{if(!F.on||!ST||over)return;if(NET.role==='guest'){hud(true);return}const s=step(),u=presc();", FO)
r("hud(true)};\n function done(s)", "if(AM.on)AM.tick(dt,ST,MAPK==='vg'&&M_().rf);hud(true)};\n function done(s)", FO)
r("toast('Il prescelto è stato colpito", "AM.dico('Il prescelto è stato colpito", FO)
r("toast(\"Hai il ferro!", "AM.dico(\"Hai il ferro!", FO)
r("toast('Il martello è pronto", "AM.dico('Il martello è pronto", FO)
r("toast('Le catene sono spezzate", "AM.dico('Le catene sono spezzate", FO)
r("F.check=()=>{if(!F.on||!ST||over||ST.won)return;if(ST.step>0", "F.check=()=>{if(!F.on||!ST||over||ST.won||NET.role==='guest')return;if(ST.step>0", FO)
# riquadro: il prescelto lo sceglie chi guida il paese della leggenda; con gli amici si vede anche la prossima incursione
r("canPick=s&&s.pick&&sel.length===1", "ni=AM.on&&!ST.alarm&&!ST.won?Math.max(0,Math.ceil((ST.nx||AM.nx())-now)):-1,canPick=s&&s.pick&&NET.role!=='guest'&&sel.length===1", FO)
r("const sig=[ST.step,hudOpen,tl,canPick,", "const sig=[ST.step,hudOpen,tl,ni,canPick,", FO)
r("tl>=0?'Rinforzi tra '+fmtT(tl):'Obiettivo')", "tl>=0?'Rinforzi tra '+fmtT(tl):ni>0?'Incursione tra '+fmtT(ni):'Obiettivo')", FO)
r("'<span class=\"fgt\">I rinforzi sono qui!</span>':'')", "'<span class=\"fgt\">I rinforzi sono qui!</span>':ni>0?'<span class=\"fgt\">Incursione ai campi tra '+fmtT(ni)+'</span>':'')", FO)
r("x+='<p>'+s.d+'</p>'", "x+='<p>'+(s.pick&&NET.role==='guest'?'Chi guida '+CIVS[ST.id].name+' sceglie il prescelto. Intanto prepara i tuoi soldati.':s.d)+'</p>'", FO)
r("(s.pick?'<button class=\"go\" data-k=\"pick\"'", "(s.pick&&NET.role!=='guest'?'<button class=\"go\" data-k=\"pick\"'", FO)
r("+'<button class=\"sec\" data-k=\"go\">'+(s.at!=null?'Mostra la meta':'Mostra il prescelto')+'</button></div>'}", "+(s.pick&&NET.role==='guest'?'':'<button class=\"sec\" data-k=\"go\">'+(s.at!=null?'Mostra la meta':'Mostra il prescelto')+'</button>')+'</div>'}", FO)
r("const u=presc();if(!u||u.ow!==ME)return;const[x,y]=iso(u.x,u.y);F.unitU", "const u=presc();if(!u||foe(u.ow,ME))return;const[x,y]=iso(u.x,u.y);F.unitU", FO)
r("function lose(){over=true;running=false;S('lose');hud(false);", "function lose(){if(AM.on){AM.fine(0,'presc');return}over=true;running=false;S('lose');hud(false);", FO)
r("function win(){award(ST.id,", """/* con gli amici: lo stato che va agli ospiti, e come lo leggono */
 F.osp=n=>{ST={id:n,step:0,pr:0,carry:null,alarm:0,rf:0,won:0,t0:0,stars:0};PR=[];F.on=true;hudSig='';for(const k of['interfaccia/anello','interfaccia/prescelto','interfaccia/obiettivo','oggetti/ferro','oggetti/martello','luoghi/gabbia-aperta'])fimg(k)};
 F.rete=()=>{const u=presc();return{s:[ST.step,Math.round(ST.pr*20)/20,ST.carry,ST.alarm,ST.rf,ST.won,ST.freed?1:0,ST.blk?1:0,ST.wv||0,ST.t0,AM.nx()],u:u?u.id:0,p:PR.map(p=>[p.k,p.tx,p.ty,p.s])}};
 F.leggi=o=>{if(!ST||!Array.isArray(o.s))return;const a=o.s,st=ST.step,wv=ST.wv|0,al=ST.alarm;Object.assign(ST,{step:Math.min(M_().steps.length,a[0]|0),pr:+a[1]||0,carry:a[2]==='ferro'||a[2]==='martello'?a[2]:null,alarm:+a[3]||0,rf:a[4]|0,won:+a[5]||0,freed:a[6]|0,blk:a[7]|0,wv:a[8]|0,t0:+a[9]||0,nx:+a[10]||0,pu:o.u|0});
  if(!PR.length&&Array.isArray(o.p)){PR=o.p.map(([k,tx,ty,s])=>({k,tx,ty,s,x:tx+s/2,y:ty+s/2}));for(const p of PR){block(p);fimg('luoghi/'+p.k)}}
  if(ST.step>st)S('ageup');if(ST.wv>wv||ST.alarm&&!al)S('alarm');hudSig=''};
 F.segna=()=>{if(ST&&ST.pu!=null)for(const u of units)u.fgP=u.id===ST.pu?1:0};
 function win(){if(AM.on){AM.fine(1,'',0,presc(),Math.floor(now-(ST.t0||0)));return}award(ST.id,""", FO)
r("over=true;running=false;hud(false);dropSave();STAT('fine','vittoria');", "over=true;running=false;hud(false);if(!AM.on)dropSave();STAT('fine','vittoria');", FO)
r("$('#fgB').onclick=()=>{ovlX();F.stop();RZ.stop();", "$('#fgB').onclick=()=>{ovlX();AM.finito();F.stop();RZ.stop();", FO)
r("</button>':'<button class=\"sec\" disabled>In preparazione</button>')+'</div>'", "</button><button class=\"sec fgco\" data-fgc=\"'+n+'\">Con gli amici</button>':'<button class=\"sec\" disabled>In preparazione</button>')+'</div>'", FO)
r("if(pb)pb.onclick=()=>F.start(n);", "if(pb)pb.onclick=()=>F.start(n);const cb=b.querySelector('[data-fgc]');if(cb)cb.onclick=()=>AM.apri(n);", FO)

# la strada di fondovalle serve anche sulla mappa piccola: lì i dislivelli non ci sono, e senza WebGL2 VG.z non ha dati
r("z=k=>VG.z(k%MW+.5,((k/MW)|0)+.5);D[s]=0;", "z=k=>MAPK!=='vg'?0:VG.z(k%MW+.5,((k/MW)|0)+.5);D[s]=0;", FO)

# --- Resistenza (Bettinzone)
r("F.wave=()=>ST?ST.w:0;", "F.wave=()=>ST?ST.w:0;F.ORDA=ORDA;", RE)
r("const LONT=110,posto=k=>{const p=PASS[k],V=ST&&ST.via&&ST.via[k];", "const LONT=110,posto=(k,fisso)=>{if(ST&&ST.pz&&ST.pz[k])return{x:ST.pz[k][0],y:ST.pz[k][1]};const p=PASS[k],V=ST&&ST.via&&ST.via[k];", RE)
r("while(i>0&&vis[V[i]]===2)i--;", "while(!fisso&&i>0&&vis[V[i]]===2)i--;", RE)
r("const from=w=>w<3?['a']:w<5?['t']:['a','t'];", "const from=w=>AM.on?w<2?['a']:['a','t']:w<3?['a']:w<5?['t']:['a','t'];", RE)
r("bosses=w=>w%5?0:", "bosses=w=>AM.on?AM.capi(w):w%5?0:", RE)
r("F.start=(ci,mission)=>{", "F.start=(ci,mission,co)=>{", RE)
r("if(!FG.mappa(()=>F.start(ci,mission)))return;netLeave();FG.panel(null);", "if(!co){if(!FG.mappa(()=>F.start(ci,mission)))return;netLeave()}FG.panel(null);", RE)
r("setupMatch({seed:(Math.random()*9999)|0,gv:1,mapk:FG.mapk(),dk:'normale',ag:'equilibrata',civs:[ci,ci?0:1],ai:[false,false],teams:[0,1],me:0});", "setupMatch(co||{seed:(Math.random()*9999)|0,gv:1,mapk:FG.mapk(),dk:'normale',ag:'equilibrata',civs:[ci,ci?0:1],ai:[false,false],teams:[0,1],me:0});", RE)
r("if(MAPK==='vg'){ST.via={};", "if(co)AM.campi(c);if(MAPK==='vg'){ST.via={};", RE)
r("finishStart();$('#tip').hidden=true;hud();if(mission)toast('Preparati: difendi la Rocca di Mu')};", "finishStart();$('#tip').hidden=true;hud();if(co)AM.parti();else if(mission)toast('Preparati: difendi la Rocca di Mu')};", RE)
r("resAt[j*MW+i]=null;g.dead=true;const n=res.indexOf(g);", "resAt[j*MW+i]=null;g.dead=true;if(AM.on)resGone.push(j*MW+i);const n=res.indexOf(g);", RE)
r("if(w>10)e.fx={hp:1+.07*(w-10),atk:Math.floor((w-10)/3)};", "if(AM.on)e.fx=AM.fx(w);else if(w>10)e.fx={hp:1+.07*(w-10),atk:Math.floor((w-10)/3)};", RE)
r("const n=Math.max(0,Math.min(count(w),MAXU-horde().length));", "const n=Math.max(0,AM.on?Math.min(AM.quanti(w,count(w)),AM.tetto()-horde().length):Math.min(count(w),MAXU-horde().length));", RE)
r("const G=D.map(k=>gate(posto(k),14));", "const G=D.map(k=>gate(posto(k),AM.on?40:14));", RE)
r("if(w>1){const R=players[0].res,b=20+10*w;R.food+=b*2;R.wood+=b;R.gold+=b;R.stone+=b>>1}", "if(w>1)for(const p of players){if(p.id===1)continue;const R=p.res,b=20+10*w;R.food+=b*2;R.wood+=b;R.gold+=b;R.stone+=b>>1}", RE)
r("S('alarm');toast('Ondata '+w", "S('alarm');AM.dico('Ondata '+w", RE)
r("(bosses(w)?\" C'è un capo.\"", "(bosses(w)>1?' Ci sono '+bosses(w)+' capi.':bosses(w)?\" C'è un capo.\"", RE)
r("function goal(u){const B=", "function goal(u){if(AM.on)return AM.meta(u);const B=", RE)
r("F.tick=dt=>{if(!F.on||!ST||over)return;\n  if(ST.won)", "F.tick=dt=>{if(!F.on||!ST||over)return;if(NET.role==='guest'){hud();return}\n  if(ST.won)", RE)
r("for(const b of blds)if(b.ow===0&&!b.dead){", "for(const b of blds)if((AM.on?b.ow!==1:b.ow===0)&&!b.dead){", RE)
r("toast('La Rocca di Mu ha resistito!')", "AM.dico('La Rocca di Mu ha resistito!')", RE)
r("  hud()};\n F.check=()=>{if(!F.on||!ST||over||ST.won)return;if(!blds", "  if(AM.on)AM.cadute();hud()};\n F.check=()=>{if(!F.on||!ST||over||ST.won||NET.role==='guest')return;if(!blds", RE)
r("function win(){over=true;running=false;hud();dropSave();", "function win(){over=true;running=false;hud();if(!AM.on)dropSave();", RE)
r("  FG.award(0,Math.floor(now),L[0])}", """  if(AM.on)AM.fine(1,'',0,L[0],Math.floor(now));else FG.award(0,Math.floor(now),L[0])}
 /* con gli amici: lo stato che va agli ospiti, e come lo leggono. pz = da dove arrivano le orde (la strada la conosce solo chi ospita) */
 F.osp=ci=>{ST={m:1,ci,w:0,next:150,won:0};F.on=true;sig='';FG.img('luoghi/rocca')};
 F.rete=()=>{if(!ST.p0&&ST.via){ST.p0={};for(const k in PASS){const q=posto(k,1);ST.p0[k]=[q.x,q.y]}}return{s:[ST.w,ST.next,ST.won],pz:ST.p0||0}};
 F.leggi=o=>{if(!ST||!Array.isArray(o.s))return;const w=ST.w;Object.assign(ST,{w:o.s[0]|0,next:+o.s[1]||0,won:+o.s[2]||0});if(o.pz)ST.pz=o.pz;if(ST.w>w)S('alarm');sig=''};""", RE)
r("function lose(){const w=ST.w,", "function lose(){if(AM.on){AM.fine(0,rocca()?'edolo':'rocca');return}const w=ST.w,", RE)

# --- chi esce, chi rientra
r("const NV=6;", "const NV=7;", RC)
r("con il codice '+NET.code+'.'}", "con il codice '+NET.code+'.';AM.testo()}", RC)
r("setWait(L);for(const o in NET.conns)csend(NET.conns[o],{t:'wa',L});tBk=99}", "const s=AM.att(L);setWait(L);for(const o in NET.conns)csend(NET.conns[o],{t:'wa',L,s});tBk=99}", RC)
r("function goOn(){", "function goOn(){if(AM.on)return;", RC)
r("async function netRecover(bye){", "async function netRecover(bye){if(AM.on){AM.cerca(bye);return}", RC)
r("if(waiting())csend(c,{t:'wa',L:NET.wl})}", "if(waiting())csend(c,{t:'wa',L:NET.wl,s:AM.att(NET.wl)})}", RC)
r("p.hdef=heroFromMsg(m.hero,p.ci);p.hmsg", "p.hdef=AM.on?null:heroFromMsg(m.hero,p.ci);p.hmsg", RC)
# a sfida iniziata rientra solo chi c'era: un altro con il codice non prende il posto di un amico caduto
r("if(o>=0)return o;const L=freeSeats();", "if(o>=0)return o;if(AM.on)return -3;const L=freeSeats();", RC)
r("const o=seatOf(m);if(o===-2){", "const o=seatOf(m);if(o===-3){csend(c,{t:'no',m:'La sfida è già iniziata: ci si entra solo dalla stanza, prima dell\\'inizio.'});return}if(o===-2){")
r("c.o=o;NET.conns[o]=c;p.remote=true;", "c.o=o;c.info={...m,civ:p.ci};NET.conns[o]=c;p.remote=true;", RC)
r("$('#mpL2').onclick=()=>{netLeave();if(!meDone)commitMatch(null);", "$('#mpL2').onclick=()=>{netLeave();if(AM.on){AM.via();return}if(!meDone)commitMatch(null);", RC)
r("function pzCode(){", "function pzCode(){$('#bNew').textContent=AM.on?'Esci dalla sfida':'Nuova partita';if(AM.on){AM.pausa();return}", RC)
r("c.notes=[]}return s}", "c.notes=[]}AM.snap(s,c,full);return s}", RT)
r("for(const m of s.M||[])toast(m)}", "for(const m of s.M||[])toast(m);if(AM.on)AM.leggi(s)}")
r("csend(c,{t:'bye'});c.gone=true;", "csend(c,{t:'bye',v:1});c.gone=true;")
r("rc:(NET.rc||0)+1});$('#mpRoom').innerHTML=''", "rc:(NET.rc||0)+1,mis:null});$('#mpRoom').innerHTML=''")
r("if(NET.role==='host'&&NET.started&&!over&&gap>NET_TO*1000){hostWoke();return}", "if(NET.role==='host'&&NET.started&&!over&&gap>NET_TO*1000){if(AM.on)AM.sveglia(gap);else hostWoke();return}")
r("if(tBk>2)netBackAll();", "if(tBk>2&&!AM.on)netBackAll();")
r(" silenzio(t,gap);for", " AM.giro(t);silenzio(t,gap);for")

# rientro veloce: chi ospita chiude il vecchio collegamento appena sente il nuovo. Se la chiusura arriva prima del 'start', l'ospite non deve ricominciare da capo: aspetta l'esito
r("NET.qk=false;NET.qkN=performance.now()+(r==='net'?500:r==='ok'?1500:3000)}", "NET.qk=false;NET.qkN=performance.now()+(r==='net'?500:r==='ok'?1500:3000);if(NET.qp){NET.qp=false;if(r!=='ok'&&NET.role==='guest'&&NET.started&&!NET.conn&&!over){running=false;netRecover(false)}}}", RC)
r("$('#mpGo').disabled=false;return}if(over)return;\n running=false;netRecover(!!c.bye)}", "$('#mpGo').disabled=false;return}if(over)return;if(NET.qk&&!c.bye){NET.qp=true;return}\n running=false;netRecover(!!c.bye)}")

# --- stanza
r("function mpHost(){netLeave();NET.role='host';", "function mpHost(mis){netLeave();NET.role='host';NET.mis=mis==null?null:mis;")
r("pr.destroy();mpHost()}", "pr.destroy();mpHost(NET.mis)}")
r("if(NET.lob.length>=CIVS.length-1){csend(c,{t:'no',m:'La stanza è piena: ci sono già '+CIVS.length+' giocatori.'});return}", "if(AM.pieno()||NET.lob.length>=CIVS.length-1){csend(c,{t:'no',m:'La stanza è piena: ci sono già '+(NET.mis!=null?AM.MAX:CIVS.length)+' giocatori.'});return}")
r("if(m.civ===pick||", "AM.paese(m);if(m.civ===AM.civ()||")
r("NET.pcs||(NET.pcs=[]),used=new Set([pick,", "NET.pcs||(NET.pcs=[]),used=new Set([AM.civ(),")
r("{k:'h',civ:pick,", "{k:'h',civ:AM.civ(),")
r("function renderRoom(L,me,ed){", "function renderRoom(L,me,ed){if(NET.mis!=null){AM.stanza(L,me,NET.mis);return}")
r("$('#mpOpt').hidden=false;$('#mpGo').disabled=!k;mpStatus(k?", "$('#mpOpt').hidden=NET.mis!=null;$('#mpGo').disabled=!k;mpStatus(NET.mis!=null?AM.stato(k):k?")
r("csend(c,{t:'room',L,me:n+1}))}", "csend(c,{t:'room',L,me:n+1,mis:NET.mis}))}")
r("function hostStart(){", "function hostStart(){if(NET.mis!=null){AM.avvia();return}")
r("if(m.t==='bye'){c.bye=true;c.cl()}}", "if(m.t==='bye'){c.bye=true;c.via=m.v?1:0;c.cl()}}")
r("delete NET.conns[o];if(over||!players.length||!players[o]||!players[o].remote)return;", "delete NET.conns[o];if(over||!players.length||!players[o]||!players[o].remote)return;if(AM.on&&c.via){AM.fine(0,'esce',o);return}")
r("if(!c.bye){NET.sk=", "if(!c.bye&&!AM.on){NET.sk=")

# --- ospite
r("renderRoom(L,m.me,0);mpStatus(", "NET.mis=m.mis===0||m.mis===1?m.mis:null;if(NET.mis!=null&&VG.sup()&&!VG.ok)VG.go('vg',()=>{},()=>{});renderRoom(L,m.me,0);mpStatus(")
r("if(!re&&!m.re){profBonus(true);STAT('inizio','amici')}else if(!re)STAT('rientro','amici');", "if(m.cfg.mis!=null){if(!re)STAT(m.re?'rientro':'inizio','forgia')}else if(!re&&!m.re){profBonus(true);STAT('inizio','amici')}else if(!re)STAT('rientro','amici');")
r("running=true;renderPanel(true);toast('Sei di nuovo in partita')}else finishStart()}return}", "running=true;renderPanel(true);toast('Sei di nuovo in partita')}else{finishStart();if(AM.on)AM.ciao()}}return}")
r("if(m.t==='wa'){if(Array.isArray(m.L)&&players.length)setWait(m.L.filter(o=>isI(o,0,players.length-1)));return}", "if(m.t==='mf'){AM.fineOsp(m);return}\n if(m.t==='wa'){if(Array.isArray(m.L)&&players.length){NET.wf=performance.now()+(+m.s||0)*1000;setWait(m.L.filter(o=>isI(o,0,players.length-1)))}return}")
r("$('#mpW3').onclick=()=>$('#bNew').click();", "$('#mpW3').onclick=()=>{if(!AM.esci($('#mpW3')))$('#bNew').click()};")
r("prende un paese guidato dal computer.</p>", "prende un paese guidato dal computer.</p><p class=\"help\" style=\"margin:6px 0 0\"><b style=\"color:#ffd76a\">Leggende con gli amici</b>: nella Forgia apri una leggenda e tocca «Con gli amici». Da 2 a 6 giocatori, tutti alleati. Se uno esce, la sfida è persa.</p>")
A.write_bytes(s.encode('utf8'))
print('fatto', A)
