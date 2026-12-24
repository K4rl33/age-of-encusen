#!/usr/bin/env python3
"""Valle grande: mappa 'vg' da 192x128 caselle sul territorio vero, da scegliere nel menu (partita classica in singolo).
Uso: python tools/patch_vg.py <cartella canale>   (dopo patch_mercato.py e le altre)
Il codice sta in tools/vg.js, i dati in <canale>/assets/vg/. Se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci."""
import io,re,sys,os
D=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
VG=io.open(os.path.join(D,'vg.js'),encoding='utf-8').read().strip()
if '/* VALLE GRANDE inizio' in s:
    s=re.sub(r'/\* VALLE GRANDE inizio.*?/\* VALLE GRANDE fine \*/',lambda m:VG,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte invece di %d: %s'%(c,n,a[:110]))
    s=s.replace(a,b)
# --- pagina e menu
r('<canvas id="g"></canvas>','<canvas id="gw" style="display:none;position:fixed;inset:0;width:100%;height:100%"></canvas><canvas id="g"></canvas>')
r('<div id="clOpt"><h2>Avversari</h2>','<div id="clOpt"><h2>Mappa</h2><div id="mapSel"><button data-k="vc" class="on">Valcamonica</button><button data-k="vg">Valle grande</button></div><p class="help" id="mapTxt" hidden>Quattro volte più grande, sul territorio vero. Nei boschi si cammina, ma a metà velocità. Si costruisce solo in piano; oro e pietra abbondano nelle pianure di montagna.<br><small>Contiene dati Copernicus Sentinel 2026 modificati; quote: Terrain Tiles (AWS).</small></p><h2>Avversari</h2>')
r('#rzSel{display:flex;','#rzSel,#mapSel{display:flex;');r('#rzSel button{flex:1;','#rzSel button,#mapSel button{flex:1;');r('#rzSel button.on{border-image-source','#rzSel button.on,#mapSel button.on{border-image-source')
r('#menu #rzSel{gap:6px;margin:0}#menu #rzSel button{','#menu #rzSel,#menu #mapSel{gap:6px;margin:0}#menu #rzSel button,#menu #mapSel button{')
# --- misure della mappa: cambiano con la partita
r('const MW=96,MH=64,N=MW*MH,TW=96,TH=48,OX=MH*TW/2,OY=150,WW=(MW+MH)*TW/2,WH=(MW+MH)*TH/2+OY+40;','''let MW=96,MH=64,N=MW*MH,OX=MH*48,OY=150,WW=(MW+MH)*48,WH=(MW+MH)*24+OY+40;const TW=96,TH=48;
function setMap(k){const g=k==='vg';MW=g?192:96;MH=g?128:64;N=MW*MH;OX=MH*48;OY=g?480:150;WW=(MW+MH)*48;WH=(MW+MH)*24+OY+40;LIFT=new Float32Array(N);VSH=new Float32Array(N);FDO=new Uint8Array(N);FDK=new Uint8Array(N);G=new Float32Array(N);GS=new Int32Array(N);CL=new Int32Array(N);CF=new Int32Array(N);stamp=0;vis=new Uint8Array(N);VG.show(g)}
const vcR=()=>MAPK==='vc'||MAPK==='vg';/* regole di valle: salite, guadi, imboscate, tiro dall'alto */''')
r('const FDO=new Uint8Array(N),FDK=new Uint8Array(N);','let FDO=new Uint8Array(N),FDK=new Uint8Array(N);')
r('LIFT=new Float32Array(N);const VSH=new Float32Array(N);/* VMT','LIFT=new Float32Array(N);let VSH=new Float32Array(N);/* VMT')
r('const G=new Float32Array(N),GS=new Int32Array(N),CL=new Int32Array(N),CF=new Int32Array(N);let stamp=0;','let G=new Float32Array(N),GS=new Int32Array(N),CL=new Int32Array(N),CF=new Int32Array(N),stamp=0;')
r('SEED=cfg.seed;MAPK=cfg.mapk;','SEED=cfg.seed;MAPK=cfg.mapk;setMap(MAPK);')
# --- proiezione
r('const iso=(x,y)=>[(x-y)*TW/2+OX,(x+y)*TH/2+OY];','const iso=(x,y)=>[(x-y)*TW/2+OX,(x+y)*TH/2+OY-(MAPK==="vg"?VG.up(x,y):0)];')
r('const inv=(sx,sy)=>{','const inv=(sx,sy)=>{if(MAPK==="vg")return VG.inv(sx,sy);')
r('const vH=(x,y)=>parseInt(','const vH=(x,y)=>MAPK==="vg"?VG.z(x,y)*40:parseInt(')
# --- terreno
r('/* guadi della mappa vc: ogni gruppo',VG+'\n\n/* guadi della mappa vc: ogni gruppo')
r(" LIFT.fill(0);if(MAPK==='vc'){for"," LIFT.fill(0);if(MAPK==='vg'){VG.gen();return}if(MAPK==='vc'){for")
r("function computeTiles(){","function computeTiles(){if(MAPK==='vg'){TT=[];TCL=[];VG.miniB();buildMini();return}")
# --- passo: boschi attraversabili ma lenti, da evitare se c'è una strada comoda
r("if(t===WA||t===RO||t===SN||resAt[k])return false;const b=bAt[k];return !b||!!BT[b.type].walk||","if(t===WA||t===RO||t===SN||(resAt[k]&&!resAt[k].vg))return false;const b=bAt[k];return !b||!!BT[b.type].walk||")
r("function astar(fx,fy,goal,hx,hy,maxIt=7000){","function astar(fx,fy,goal,hx,hy,maxIt=MAPK==='vg'?16000:7000){const vg=MAPK==='vg';")
r("const ng=G[k]+(di&&dj?1.414:1);","const ng=G[k]+(di&&dj?1.414:1)*(vg&&VG.wood(ni,nj)?1.8:1);")
r("*(MAPK==='vc'?vSlope(u.x,u.y,px,py)*(T[(u.y|0)*MW+(u.x|0)]===FD?.5:1):1);","*(vcR()?vSlope(u.x,u.y,px,py)*(T[(u.y|0)*MW+(u.x|0)]===FD?.5:1)*(MAPK==='vg'&&VG.wood(u.x,u.y)?.5:1):1);if(MAPK==='vg')u.phw=(u.phw||0)+dt*(VG.wood(u.x,u.y)?.55:1);")
r("n=Math.floor(now*8+u.id)%fs.length}","n=Math.floor((u.phw!=null?u.phw:now)*8+u.id)%fs.length}")
r("if(e.dead)return;if(MAPK==='vc'){","if(e.dead)return;if(vcR()){")
r(" if(MAPK==='vc'&&d.mil&&u.st==='idle'"," if(vcR()&&d.mil&&u.st==='idle'")
r("(MAPK==='vc'&&(u.rng||d.range)>2&&","(vcR()&&(u.rng||d.range)>2&&")
r("rng+(MAPK==='vc'?1:0),false);if(e&&MAPK==='vc'&&","rng+(vcR()?1:0),false);if(e&&vcR()&&")
r("r.dead=true;resAt[r.y*MW+r.x]=null;resGone","r.dead=true;if(r.vg)VG.gone(r);resAt[r.y*MW+r.x]=null;resGone")
# --- costruire solo in piano (mura e torri anche in pendenza) e non sulla riva
r("function valid(x,y,s,ow,m=0){","function valid(x,y,s,ow,m=0){if(MAPK==='vg'&&s>1&&inb(x,y)&&inb(x+s-1,y+s-1)&&!VG.flat(x,y,s))return false;")
r("if((T[k]!==GR&&T[k]!==FO)||resAt[k]||bAt[k])return false;if(ow===ME","if((T[k]!==GR&&T[k]!==FO)||resAt[k]||bAt[k]||(MAPK==='vg'&&VG.noB(i,j,s)))return false;if(ow===ME")
r(" if(e&&e.kind==='r'){issue({c:'gather'"," if(e&&e.kind==='r'&&!(e.vg&&!us.some(q=>q.type==='villager'))){issue({c:'gather'")
# --- disegno
r("ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle='#0d1c18';ctx.fillRect(0,0,W,H);if(!TT||!players.length)return;","const VGM=MAPK==='vg';ctx.setTransform(1,0,0,1,0,0);if(VGM)ctx.clearRect(0,0,W,H);else{ctx.fillStyle='#0d1c18';ctx.fillRect(0,0,W,H)}if(!TT||!players.length)return;")
r("ib=VCM?Math.min(MW-1,i1+5):i1;for(let j=j0;","ib=VCM?Math.min(MW-1,i1+5):i1;if(!VGM)for(let j=j0;")
r(" for(const r of res){const[x,y]=iso(r.x+.5,r.y+.5);if(x<vx0"," if(VGM)VG.scene(L,vx0,vy0,vx1,vy1);\n for(const r of res){if(r.vg)continue;const[x,y]=iso(r.x+.5,r.y+.5);if(x<vx0")
r("const hl=fl&&fl.e===e,","const hl=fl&&(fl.e===e||(e.kind==='o'&&e.tree&&resAt[e.c]===fl.e)),")
r("rr=e.kind==='b'?e.w*26:e.kind==='r'?26:20;","rr=e.kind==='b'?e.w*26:e.kind==='r'||e.kind==='o'?26:20;")
r("  if(e.kind==='m'){const d=e.d;ctx.drawImage(IMG.vmont","  if(e.kind==='o'){if(e.tree&&sel.length&&sel.includes(resAt[e.c])){ctx.strokeStyle='#f2c14e';ctx.lineWidth=2;ctx.beginPath();ctx.ellipse(x,y+2,22,11,0,0,7);ctx.stroke()}VG.draw(e)}else if(e.kind==='m'){const d=e.d;ctx.drawImage(IMG.vmont")
r(" for(const u of units){if(u.type!=='hero'||!(u.cp>0))continue;"," if(VGM)for(const[,e,x,y]of L)if(e.kind==='u'&&e.cop){ctx.save();ctx.globalAlpha=.62;drawU(e,x,y);ctx.restore()}\n for(const u of units){if(u.type!=='hero'||!(u.cp>0))continue;")
r(" // nebbia\n\n for(const lv of[0,1]){ctx.beginPath();for(let j=j0;"," // nebbia\n if(VGM)VG.nebbia(vx0,vy0,vx1,vy1);else for(const lv of[0,1]){ctx.beginPath();for(let j=j0;")
# edifici un po' più piccoli (75%): i campi restano sulle loro caselle
r(" if(im)ctx.drawImage(im,x-d[4],y-d[5]);\n if(sel.includes(b))"," const kb=MAPK==='vg'&&b.type!=='farm'?.75:1;if(im)ctx.drawImage(im,x-d[4]*kb,y-d[5]*kb,d[2]*kb,d[3]*kb);\n if(sel.includes(b))")
r(" const ty=Math.max(y-d[5]+18,y-BT[b.type].H-10);"," const ty=Math.max(y-d[5]*kb+18,y-BT[b.type].H*kb-10);")
r("else if(g.k==='ruin'){const d=D.b1[g.name],ri=bSpr(g.ep||1,g.name,g.ow);","else if(g.k==='ruin'){const d=D.b1[g.name],ri=bSpr(g.ep||1,g.name,g.ow),kb=MAPK==='vg'&&!g.name.startsWith('fattoria')?.75:1;")
r("if(ri)ctx.drawImage(ri,x-d[4],y-d[5]);","if(ri)ctx.drawImage(ri,x-d[4]*kb,y-d[5]*kb,d[2]*kb,d[3]*kb);")
r("ctx.drawImage(im,c[0]-(mk?96:d[4]),c[1]-(mk?184:d[5]))}","const kb=MAPK==='vg'&&type!=='farm'?.75:1,q=mk?[192,240,96,184]:d.slice(2,6);ctx.drawImage(im,c[0]-q[2]*kb,c[1]-q[3]*kb,q[0]*kb,q[1]*kb)}")
r("if(im)ctx.drawImage(im,x-96,y-184);ctx.globalAlpha=1}","if(im){const z=mkZ();ctx.drawImage(im,x-96*z,y-184*z,192*z,240*z)}ctx.globalAlpha=1}")
# --- minimappa
r("miniBase.height=h;if(!TCL)return;","miniBase.height=h;if(!TCL||MAPK==='vg')return;")
r("function drawMini(){if(!miniBase)return;const w=mini.width,h=mini.height,","function drawMini(){if(!miniBase)return;if(MAPK==='vg'){VG.mini(mc,mini.width,mini.height);return}const w=mini.width,h=mini.height,")
r("wy=(e.clientY-r.top)/r.height*WH;cam.x=wx","wy=(e.clientY-r.top)/r.height*WH;if(MAPK==='vg'){VG.miniPt(wx,wy);return}cam.x=wx")
# --- salvataggi: gli alberi sono migliaia, si scrivono solo quelli toccati
r("R:res.filter(r=>!r.dead).map(r=>enc(r,true)),","R:MAPK==='vg'?[]:res.filter(r=>!r.dead).map(r=>enc(r,true)),RV:MAPK==='vg'?VG.saveR():0,")
r(" for(const r of res)resAt[r.y*MW+r.x]=null;\n res=s.R;units"," if(s.RV)VG.loadR(s.RV);else{for(const r of res)resAt[r.y*MW+r.x]=null;res=s.R}\n units")
r("function openSave(id){if(loaded<LIST.length){toast('Sto caricando la grafica…');return}","function openSave(id){if(loaded<LIST.length){toast('Sto caricando la grafica…');return}{const q=readSave(id);if(q&&q.cfg&&q.cfg.mapk==='vg'&&!VG.ok){VG.go('vg',()=>openSave(id));return}}")
# --- avvio
r("const seed=(Math.random()*9999)|0,mapk='vc';","const seed=(Math.random()*9999)|0,mapk=VG.ok?VG.pick():'vc';")
r("$('#menu').hidden=true;start(pick,fo,dk,$('#mode').value,ag)};","VG.go(VG.pick(),()=>{if($('#menu').hidden)return;$('#menu').hidden=true;start(pick,fo,dk,$('#mode').value,ag)})};")
r("\nRZ.init();","\nRZ.init();VG.init();")
r("window.__dbg={fg:()=>FG,","window.__dbg={vg:()=>VG,fg:()=>FG,")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('ganci e blocco inseriti')
