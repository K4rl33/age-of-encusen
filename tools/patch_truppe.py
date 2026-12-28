"""Truppe più leggere (Carlo, 28/12/2026: «Secondo me anche le truppe facevano scattare»): percorsi un po' per quadro, persone disegnate da un foglio solo, bersaglio illuminato senza filtri.
Uso: python tools/patch_truppe.py alpha   (si può rilanciare quando si vuole; il codice sta in tools/percorsi.js, tools/schieramenti.js e tools/grafica/omini.js)"""
import sys,re,pathlib
R=pathlib.Path(__file__).resolve().parent;A=R.parent/sys.argv[1]/'index.html'
s=A.read_bytes().decode('utf8');js=(R/'percorsi.js').read_bytes().decode('utf8').strip()+'\n';FIN='/* PERCORSI fine */\n'
def r(a,b,n=1):
    """mette b al posto di a; se b c'è già non fa niente"""
    global s
    if b in s:return
    if s.count(a)!=n:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:110]))
    s=s.replace(a,b)
if '/* PERCORSI inizio' in s:
    i=s.index('/* PERCORSI inizio');j=s.index(FIN,i)+len(FIN)
else:
    i=s.index('let G=new Float32Array(N),GS=');j=s.index('function setDir(u,dx,dy)',i)
s=s[:i]+js+s[j:]
sc=(R/'schieramenti.js').read_bytes().decode('utf8').strip();s=re.sub(r'/\* SCHIERAMENTI inizio.*?/\* SCHIERAMENTI fine \*/',lambda m:sc,s,flags=re.S)
r("else if(!u.path.length||now-u.lp>1.2){const R=Math.max(rng+(rng<2?.3:0),.8);\n   goTo(u,","else{const R=Math.max(rng+(rng<2?.3:0),.8);if(pcServe(u,e,e.kind==='u'?R:Math.max(R,.75))&&now-u.lp>=.5){\n   goTo(u,")
r("e.x,e.y,e.w,e.h)<=Math.max(R,.75),u.x+fdx,u.y+fdy)}break}","e.x,e.y,e.w,e.h)<=Math.max(R,.75),u.x+fdx,u.y+fdy);pcEsito(u,e)}}break}")
r("case 'move':if(!u.path.length){u.st='idle';","case 'move':if(!u.path.length&&!PV.Q.has(u)){u.st='idle';")
r("mil.forEach((u,n)=>moveU(u,f[n][0],f[n][1]))","mil.forEach((u,n)=>moveG(u,f[n][0],f[n][1]))")
r("army.forEach((a,n)=>moveU(a,f[n][0],f[n][1]))","army.forEach((a,n)=>moveG(a,f[n][0],f[n][1]))")
r("{HL=units.filter(u=>u.type==='hero');for(const u of units.slice())if(!u.dead)updU(u,dt);\n","{HL=units.filter(u=>u.type==='hero');pcGiro();for(const u of units.slice())if(!u.dead)updU(u,dt);\n")
r("HL=units.filter(u=>u.type==='hero');for(const u of units.slice())if(!u.dead)updU(u,dt);for(const b of","HL=units.filter(u=>u.type==='hero');pcGiro();for(const u of units.slice())if(!u.dead)updU(u,dt);for(const b of")
r("function snapState(){if(NET.role!=='local'||!players.length||over||meDone)return false;\n","function snapState(){if(NET.role!=='local'||!players.length||over||meDone)return false;pcGiro(true);\n")
# partita nuova: gli appunti delle strade ripartono da zero, se no la seconda partita usa quelli della prima e le persone si fermano contro fiumi, rocce e case
r("CF=new Int32Array(N);stamp=0;vis=new Uint8Array(N);","CF=new Int32Array(N);stamp=0;PV.A=PV.fuori=null;PV.Q.clear();vis=new Uint8Array(N);")
# --- disegno: blocco dei personaggi e ganci
om=(R/'grafica'/'omini.js').read_bytes().decode('utf8').strip()+'\n';i=s.index('/* ===== PERSONAGGI NUOVI');j=s.index('function drawU(u,x,y){',i);s=s[:i]+om+s[j:]
r("function drawU(u,x,y){if(u.type==='cart'){drawCart(u,x,y);return}const set=","function drawU(u,x,y){if(u.type==='cart'){drawCart(u,x,y);return}if(NGON&&OM.presto(u,x,y))return;const set=")
r("if(e.kind==='u'){if(e.dead)continue;if(e.type==='cart'){cartShd(e,x,y);continue}","if(e.kind==='u'){if(e.dead)continue;if(e.type==='cart'){cartShd(e,x,y);continue}if(NGON&&OM.scelta(e))continue;")
# il bersaglio dell'ultimo ordine si illuminava con un filtro (sfumatura rifatta a ogni quadro): ora un alone già pronto, sotto e sopra la figura
r("lt=!hl&&e.kind==='f'&&FG.lit(e);if(lt){ctx.save();ctx.filter='brightness('+(1.16+.08*Math.sin(now*5)).toFixed(3)+')'}if(hl){const k=","lt=!hl&&e.kind==='f'&&FG.lit(e);let la=lt?.32+.16*Math.sin(now*5):0,lc='255,236,190',lp=[x,y];if(hl){const k=")
r("ctx.fill();ctx.stroke();ctx.restore()}ctx.save();ctx.filter='brightness('+(1+.8*a)+') drop-shadow(0 0 8px rgba('+fl.c+','+a+'))'}","ctx.fill();ctx.stroke();ctx.restore()}la=a;lc=fl.c;lp=cx;illumina(e,cx[0],cx[1],lc,la,0)}")
r("else drawU(e,x,y);if(hl||lt)ctx.restore();","else drawU(e,x,y);if(la>0)illumina(e,lp[0],lp[1],lc,la,1);")
A.write_bytes(s.encode('utf8'));print('percorsi',sys.argv[1],'ok')
