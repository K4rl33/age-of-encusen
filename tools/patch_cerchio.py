"""Un tocco, un segno solo (Carlo, 27/12/2026: «come mai quando clicco un villico fa un doppio cerchio?», «devi lasciare quello verde»).
Uso: python tools/patch_cerchio.py <cartella>   (alpha; la beta si genera con alpha_a_beta.py). Rilanciabile, dopo patch_leggero.py.
Prima se ne vedevano tre insieme: il cerchietto chiaro del tocco, il lampo verde e il cerchio chiaro della selezione.
- ciò che è tuo e selezionato ha un cerchio solo, verde (selC), che parte largo e si stringe: così si vede anche il tocco su chi era già selezionato (selQ);
- il lampo a terra resta solo su ciò che NON è selezionato (il bersaglio di un ordine), e lì niente segno di arrivo in più;
- il cerchietto chiaro resta solo dove non c'è nessun altro segno (terreno vuoto)."""
import sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
p = root / sys.argv[1] / 'index.html'
s = p.read_bytes().decode('utf8')
if 'selRing(u,0,0' in s: sys.exit('già fatto')

def r(a, b, n=1):
    global s
    if s.count(a) != n: sys.exit('punto trovato %d volte: %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)

r("selC=e=>NGON?(e.ow===ME?'#dfe3bd':", "selC=e=>NGON?(e.ow===ME?'#a6ff8f':")
# lampo: niente cerchio a terra se il cerchio della selezione c'è già
r("ctx.save();ctx.lineWidth=4;ctx.strokeStyle='rgba('+fl.c+','+a+')';", "if(!sel.includes(fl.e)){ctx.save();ctx.lineWidth=4;ctx.strokeStyle='rgba('+fl.c+','+a+')';")
r("rr,rr/2,0,0,7);ctx.fill();ctx.stroke();ctx.restore();ctx.save();ctx.filter='brightness('+(1+.8*a)", "rr,rr/2,0,0,7);ctx.fill();ctx.stroke();ctx.restore()}ctx.save();ctx.filter='brightness('+(1+.8*a)")
# una casella di bosco ha più alberi: un cerchio solo al centro della casella, non uno per albero
r("const MR=[];let li=0;for(const[,e,x,y", "const MR=[];let li=0,cr=0;for(const[,e,x,y")
r("if(!sel.includes(fl.e)){ctx.save();", "if(!sel.includes(fl.e)&&(e.kind!=='o'||!cr++)){ctx.save();")
r("cx=e.kind==='b'?iso(e.x+e.w/2,e.y+e.h/2):[x,y]", "cx=e.kind==='b'?iso(e.x+e.w/2,e.y+e.h/2):e.kind==='o'?iso(fl.e.x+.5,fl.e.y+.5):[x,y]")
r("if(e.tree&&sel.length&&sel.includes(resAt[e.c])){ctx.strokeStyle='#f2c14e';ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(x,y+2,22,11,0,0,7);ctx.stroke()}", "if(e.tree&&sel.length&&sel.includes(resAt[e.c])&&!cr++){const q=iso(resAt[e.c].x+.5,resAt[e.c].y+.5);ctx.strokeStyle='#f2c14e';ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(q[0],q[1]+2,26,13,0,0,7);ctx.stroke()}")
# cerchio della selezione: si stringe attorno a chi è stato toccato, fuori dal lampo che lo farebbe bianco
r("if(isSel){ctx.strokeStyle=selC(u);ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(0,0,14*sc,7*sc,0,0,7);ctx.stroke()}", "if(isSel)selRing(u,0,0,14*sc)")
r("const s=sel.includes(u);if(s){ctx.strokeStyle=selC(u);ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(x,y,30,15,0,0,7);ctx.stroke()}", "const s=sel.includes(u);if(s)selRing(u,x,y,30)")
r("if(H&&om){ctx.strokeStyle=u.hd.col;", "if(H&&om){if(!isSel){ctx.strokeStyle=u.hd.col;")
r("ctx.ellipse(0,0,15,7.5,0,0,7);ctx.stroke();ctx.globalAlpha/=.7}else if(H){", "ctx.ellipse(0,0,15,7.5,0,0,7);ctx.stroke();ctx.globalAlpha/=.7}}else if(H){")
# tocco
r("const e=handleTap0(sx,sy,right,touch);tcFx(sx,sy,e)}", "const n=fxs.length,e=handleTap0(sx,sy,right,touch);tcFx(sx,sy,e,n)}")
if 'function selRing(' not in s:  # il blocco TOCCHI: tools/tocchi.js è già aggiornato
    r("""/* ---------- risposta al tocco: un cerchietto dove si è toccato e un lampo su ciò che si è preso ---------- */
let TCR=null;
function tcFx(sx,sy,e){const t=performance.now();TCR={x:cam.x+sx/Z,y:cam.y+sy/Z,t};if(!e)return;""",
"""/* ---------- risposta al tocco: UN segno solo (Carlo, 27/12). Ciò che si è preso si illumina e, se è selezionato, il suo cerchio si stringe;
   un ordine sul terreno mostra il segno di arrivo; il cerchietto chiaro c'è solo dove non c'è altro. n = effetti che c'erano prima del tocco ---------- */
let TCR=null;
const tcSu=(f,e)=>e.kind==='b'?distRect(f.x,f.y,e.x,e.y,e.w,e.h)<=0:e.kind==='r'?f.x>=e.x&&f.x<=e.x+1&&f.y>=e.y&&f.y<=e.y+1:Math.hypot(f.x-e.x,f.y-e.y)<1;
function tcFx(sx,sy,e,n){const t=performance.now();TCR=null;let m=0;for(let k=fxs.length-1;k>=n;k--)if(fxs[k].k==='mark'){if(e&&tcSu(fxs[k],e))fxs.splice(k,1);else m=1}
 if(!e){if(!m&&!(e===null&&sel[0]&&sel[0].kind==='rd'))TCR={x:cam.x+sx/Z,y:cam.y+sy/Z,t};return}
""")
    r("function tcDraw(){if(!TCR)return;", """/* quanto è fresco il tocco su e: 1 appena toccato, 0 dopo un terzo di secondo */
function selQ(e){return FL&&FL.e===e?Math.max(0,1-(performance.now()-FL.t0)/330)**2:0}
function selRing(u,x,y,r){const q=selQ(u),k=r*(1+Math.min(1,16/r)*q);ctx.save();ctx.filter='none';ctx.strokeStyle=selC(u);ctx.lineWidth=2+2*q;ctx.beginPath();ctx.ellipse(x,y,k,k/2,0,0,7);ctx.stroke();ctx.restore()}
function tcDraw(){if(!TCR)return;""")
p.write_bytes(s.encode('utf8'))
print('fatto')
