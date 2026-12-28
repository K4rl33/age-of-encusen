"""GRAFICA NUOVA (foto di un modellino), chiesta da Carlo il 27/12/2026: accesa da subito, solo in alpha.
Uso: python tools/patch_grafica.py alpha [build cache "nota di version.json"]
Va lanciato PER ULTIMO, dopo ogni altro patch_*.py: si può rilanciare quando si vuole, aggiunge solo gli agganci che mancano
(per esempio dopo che un altro script ha riscritto il suo blocco). Codice in tools/grafica/: base.js (interruttore, colori dei pezzi vecchi,
interfaccia), omini.js (personaggi), ng.json (dove sta ogni figura negli atlanti). Immagini: assets/ng/ (edifici, personaggi, ponti),
assets/vg/ng-* (terreno, alberi, montagne), assets/nu/ (interfaccia). I disegni sono di Astra; gli script che preparano gli atlanti
stanno in out/grafica-nuova sul PC di Carlo. Accesa in alpha e, dal 27/12/2026, in beta (NGC), senza tasto per tornare a quella di prima; nella stabile resta spenta finché Carlo non lo chiede."""
import sys,re,json,pathlib
R=pathlib.Path(__file__).resolve().parent;A=R.parent/sys.argv[1];G=R/'grafica'
leggi=lambda f:(G/f).read_text(encoding='utf-8')
J=json.loads(leggi('ng.json'))
for a,b in((10,8),(11,6),(12,5)):x,y,w,h=J['atlas']['ngs%d'%b];J['atlas']['ngs%d'%a]=[x+w,y,-w,h]   # gli stessi massi, girati dall'altra parte
s=(A/'index.html').read_bytes().decode('utf8');nuovi=0
def r(a,b,n=1):
    """mette b al posto di a; se b c'è già non fa niente"""
    global s,nuovi
    if b in s:return
    if a not in s:sys.exit('punto non trovato: '+a[:110])
    s=s.replace(a,b,n);nuovi+=1
def blocco(a,z,b):
    """rimette un blocco nostro già presente (dal segno a al segno z compreso) con il testo di adesso"""
    global s
    if a in s:i=s.index(a);j=s.index(z,i)+len(z);s=s[:i]+b+s[j:]
base=leggi('base.js').replace('__J__',json.dumps(J,separators=(',',':')))
blocco('/* GRAFICA NUOVA inizio','(il resto sono agganci nei punti dove si disegna) */\n',base)
omini=leggi('omini.js')
blocco('/* ===== PERSONAGGI NUOVI','return{ha,via,scheda,pos,spazio,disegna,caduto,foto,J:()=>J,S}})();\n',omini)

# edifici: disegni a risoluzione doppia, stesse tele e stessi appoggi
if"function bSpr(e,name,ow,b){" in s:s=re.sub(r"function bSpr\(e,name,ow,b\)\{.*?const k=",lambda m:leggi("bspr.js").rstrip("\n"),s,count=1)
else:r("function bSpr(e,name,ow){const k=",base+leggi("bspr.js").rstrip("\n"))
r("d=D.b1[nm],im=bSpr(drawEp(players[b.ow].age),nm,b.ow);\n const kb=","d=D.b1[nm],im=bSpr(drawEp(players[b.ow].age),nm,b.ow,b);\n const kb=")
r("if(im)ctx.drawImage(im,x-d[4]*kb,y-d[5]*kb,d[2]*kb,d[3]*kb);\n if(sel.includes(b))","if(im)ngD(im,x,y,d,kb);\n if(sel.includes(b))")
r("const kb=MAPK==='vg'&&b.type!=='farm'?.75:1;if(im)","const kb=ngK(b.type,im);if(im)")
r("function drawPalo(b,x,y){","function drawPalo(b,x,y){if(NGON)return;")
r("const d=D.b1[g.name],ri=bSpr(g.ep||1,g.name,g.ow),kb=MAPK==='vg'&&!g.name.startsWith('fattoria')?.75:1;","const d=D.b1[g.name],ri=bSpr(g.ep||1,g.name,g.ow),kb=ngK(g.name.startsWith('fattoria')?'farm':'',ri);")
r("if(ri)ctx.drawImage(ri,x-d[4]*kb,y-d[5]*kb,d[2]*kb,d[3]*kb);","if(ri)ngD(ri,x,y,d,kb);")
# sagoma mentre si piazza e tocco sul disegno
r("const kb=MAPK==='vg'&&type!=='farm'?.75:1,q=mk?[192,240,96,184]:d.slice(2,6);ctx.drawImage(im,c[0]-q[2]*kb,c[1]-q[3]*kb,q[0]*kb,q[1]*kb)}","ngD(im,c[0],c[1],mk?NGM:d,ngK(type,im))}")
r("d&&bSpr(drawEp(players[ME].age),nm,ME),c=P(x+s/2,y+s/2);","d&&bSpr(drawEp(players[ME].age),nm,ME,{x,y}),c=P(x+s/2,y+s/2);")
r("im=d&&bSpr(drawEp(players[b.ow].age),nm,b.ow),a=im&&tcAlpha(im);\n if(a){const k=MAPK==='vg'&&b.type!=='farm'?.75:1,[x,y]=iso(b.x+b.w/2,b.y+b.h/2),px=Math.floor(((wx-x)/k+d[4])*im.width/d[2]),py=Math.floor(((wy-y)/k+d[5])*im.height/d[3]);","im=d&&bSpr(drawEp(players[b.ow].age),nm,b.ow,b),a=im&&tcAlpha(im);\n if(a){const k=ngK(b.type,im),g=im.ng||[d[4],d[5],d[2],d[3]],[x,y]=iso(b.x+b.w/2,b.y+b.h/2),px=Math.floor(((wx-x)/k+g[0])*im.width/g[2]),py=Math.floor(((wy-y)/k+g[1])*im.height/g[3]);")
# mercato: stesso disegno nuovo in ogni stato
# mura e porte: stessi pezzi di sempre, piu' le varianti; dove l'epoca non le ha ancora restano quelle di prima
r("function mTint(n,ow){for(","function mTint(n,ow){const nw=ngM(n,ow);if(nw)return nw;for(")
r("function drawWall(b,x,y){const nm=wallSpr(b),","function drawWall(b,x,y){const nm=ngWn(b,wallSpr(b)),")
r("if(im)ctx.drawImage(im,x-(big?140:96),y-(big?220:184));else{ctx.fillStyle='#7a5530'","if(im){ngD(im,x,y,big?NGG:NGM,1);ngCapo(b,nm,x,y)}else{ctx.fillStyle='#7a5530'")
r("const im=mTint(di?'dritto-b':'dritto-a',b.ow);if(!im)continue;","const na=ngM('braccio-'+(di?'b':'a')+(f?1:0),b.ow);if(na){ngD(na,x,y,NGM,1);continue}const im=mTint(di?'dritto-b':'dritto-a',b.ow);if(!im)continue;")
r("if(im)ctx.drawImage(im,x-(big?140:96),y-(big?220:184));ctx.globalAlpha=1}","if(im)ngD(im,x,y,big?NGG:NGM,1);ctx.globalAlpha=1}")
r("return 'background:url('+MUB[k].u+') 50% 70%/'+z+' auto no-repeat'}","return 'background:url('+MUB[k].u+') 50% 70%/'+(c.ng?parseFloat(z)*c.ng[2]/192+z.replace(/[\\d.]+/,''):z)+' auto no-repeat'}")
# erba alta, cespuglietti e sassi sparsi: solo bellezza, non bloccano e non si raccolgono
r(" O.sort((a,b)=>a.t-b.t);O.forEach(",""" if(NGC){if(!M0.keys.includes('ngs1'))for(let i=1;i<13;i++){M0.keys.push('ngs'+i);M0.meta.push([0,0,1,1,176,204,88,150]);M0.rocce.push(1)}
 if(!M0.keys.includes('ngc1'))for(let i=1;i<9;i++){M0.keys.push('nge'+i);M0.meta.push([0,0,1,1,88,50.67,44,47]);M0.rocce.push(0)}
 if(!M0.keys.includes('ngc1'))for(let i=1;i<12;i++){M0.keys.push('ngc'+i);M0.meta.push([0,0,1,1,176,204,88,149]);M0.rocce.push(0)}
 let acq;{/* sassi lungo le rive: file di pietre orientate come la riva (distanza dall'acqua dal foglio A), e qualche masso in mezzo alla corrente */
  const c=document.createElement('canvas'),w=c.width=I.a.width,hh=c.height=I.a.height,g=c.getContext('2d',{willReadFrequently:true});g.drawImage(I.a,0,0);const a=g.getImageData(0,0,w,hh).data,f=(u,v)=>a[4*((Math.min(hh-1,v*hh/H|0))*w+Math.min(w-1,u*w/W|0))+1]/100-1,h=(a,b)=>{const q=Math.sin(a*91.7+b*233.1)*24634.6345;return q-Math.floor(q)},PG=new Map();acq=f;const pg=(u,v)=>(v|0)*W+(u|0),vic=(u,v,p)=>{for(let b=-2;b<=2;b++)for(let a=-2;a<=2;a++){const l=PG.get(pg(u,v)+b*W+a);if(l)for(const q of l)if(p(q))return true}return false},met2=(u,v,s)=>{const k=pg(u,v),l=PG.get(k);if(l)l.push([u,v,s]);else PG.set(k,[[u,v,s]])},
  metti=(u,v,n,s,co)=>{const k=M0.keys.indexOf('ngs'+n),m=M0.meta[k],i=u|0,j=v|0,x=48*(u-v)+6144,y=24*(u+v)+M0.oy-F.z(u,v)*M0.passo;O.push({kind:'o',ng:1,ns:1,co,i:O.length,k,ro:1,q:2,c:j*W+i,x:u,y:v,t:u+v-.2,px:x-m[6]*s,py:y-m[7]*s,w:m[4]*s,h:m[5]*s,ax:m[6]*s,ay:m[7]*s,f:1,tree:false})};
  for(let v=1;v<H-1;v+=.2)for(let u=1;u<W-1;u+=.2){const d=f(u,v),r=h(u*10|0,v*10|0);if(d>-.16&&d<.20+.35*Math.max(0,h(u>>1,v>>1)-.55)){const s=.30+.36*h(v*10|0,u*10|0)**1.6,sp=s*.86;if(vic(u,v,q=>Math.hypot(q[0]-u,q[1]-v)<sp+q[2]*.30))continue;const gx=f(u+.7,v)-f(u-.7,v),gy=f(u,v+.7)-f(u,v-.7),tx=-gy,ty=gx,X=48*(tx-ty),Y=48*(tx+ty),z=Math.abs(X)<1e-6&&Math.abs(Y)<1e-6?0:X*Y/(X*X+Y*Y);met2(u,v,sp);const fila=h(v*7|0,u*7|0)<.35;metti(u,v,fila&&z>.22?(r<.5?1:2):fila&&z<-.22?(r<.5?3:4):r<.55?6:5,s*(fila&&Math.abs(z)>.22?.9:.35+.75*h(u*9|0,v*4|0)**1.5))}
   /* massi in mezzo alla corrente: a gruppetti, poi lunghi tratti liberi */else if(d<-.32&&r<.055&&h(u*.21+3|0,v*.21+9|0)>.60&&!vic(u,v,q=>Math.hypot(q[0]-u,q[1]-v)<.42+q[2]*.5)){const a=h(v*13|0,u*17|0);met2(u,v,.5);metti(u,v,[8,10,8,10,6,11,12,5][a*8|0],a<.5?.24+.30*h(v,u):.22+.22*h(v,u),1)}}}
 {/* cespugli come in un pascolo vero: uno grande con due o tre più piccoli accanto, ciuffi d'erba al piede e sulle rive, qualche sasso mezzo sepolto */
  const h=(a,b)=>{const q=Math.sin(a*127.1+b*311.7)*43758.5453;return q-Math.floor(q)},K=n=>M0.keys.indexOf(n),SA=['masso-01','masso-02','masso-04','ngs5','ngs6'].map(K),
  met=(ki,uu,vv,s,ro,nb,bg)=>{const u=uu|0,v=vv|0,c=v*W+u,z=COD[c];if(u<1||v<1||u>W-2||v>H-2||z===2||z===5||z===3||z===4||acq(uu,vv)<.16+s*.55)return;const m=M0.meta[ki],L0=u+v*(W+1),lv=LV[L0];if(LV[L0+1]!==lv||LV[L0+W+1]!==lv||LV[L0+W+2]!==lv)return;const x=48*(uu-vv)+6144,y=24*(uu+vv)+M0.oy-lv*M0.passo;
   O.push({kind:'o',ng:1,nb,bg,i:O.length,k:ki,ro:ro?1:0,q:2,c,x:uu,y:vv,t:uu+vv,px:x-m[6]*s,py:y-m[7]*s,w:m[4]*s,h:m[5]*s,ax:m[6]*s,ay:m[7]*s,f:1,tree:false})};
  for(let v=1;v<H-1;v++)for(let u=1;u<W-1;u++){const z=COD[v*W+u];let riva=z===7,orlo=false;for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const y=COD[(v+b)*W+u+a];if(y===2)riva=true;if(y===1&&z!==1)orlo=true}
   const R=i=>h(u*3+i*17,v*7+i*5),zona=h(u>>3,v>>3)*.6+.6;
   if(R(1)<(riva?.10:orlo?.10:.062)*zona){const n=1+(R(2)*3.6|0),s0=.34+.44*R(3)**1.3,k0=1+(R(4)*10|0),uu=u+R(5),vv=v+R(6);for(let i=0;i<n;i++){const a=R(7+i)*6.28,d=i?.5+s0*.75*(.7+R(12+i)*.5):0;met(K('ngc'+(R(20+i)<.7?k0:1+(R(30+i)*10|0))),uu+Math.cos(a)*d,vv+Math.sin(a)*d,i?s0*(.35+.4*R(40+i)):s0,0,s0>.5)}
    for(let i=0;i<4;i++){const a=R(50+i)*6.28,d=s0*(1.0+.5*R(55+i));met(K('nge'+(1+(R(66+i)*8|0))),uu+Math.cos(a)*d,vv+Math.sin(a)*d,.34+.2*R(60+i),0,0,1)}}
   /* erba alta: a chiazze larghe, fitta in mezzo e rada ai bordi; al ginocchio degli omini, che le stanno sempre davanti */
   const V=(a,b,c)=>{const x=a/c,y=b/c,i=x|0,j=y|0,f=x-i,g=y-j,F=f*f*(3-2*f),G=g*g*(3-2*g);return(h(i,j+c)*(1-F)+h(i+1,j+c)*F)*(1-G)+(h(i,j+1+c)*(1-F)+h(i+1,j+1+c)*F)*G};
   for(let i=0;i<6;i++){const a=u+h(u*13+i,v*3+7),b=v+h(v*11+i*3,u*5+1),d=V(a,b,5)*.6+V(a,b,2.3)*.4+(riva?.10:0)+(orlo?.06:0);if(h(u+i*31,v*17+i)<Math.max(.05,Math.min(.95,(d-.50)*6)))met(K('nge'+(1+(h(u*7+i,v*9)*(d>.62?4:8)|0))),a,b,.36+.36*Math.min(1,Math.max(0,(d-.42)*4))*(.6+.6*h(i,u*v+3)),0,0,1)}
   if(R(90)<(riva?.4:.10))met(SA[R(91)*5|0],u+R(92),v+R(93),.17+.22*R(94)**2,1)}}}
 O.sort((a,b)=>a.t-b.t);O.forEach(""")
r("const viva=o=>{const r=resAt[o.c];if(o.tree){if(!r||!r.vg)return false}else if(r&&!r.vg)return false;return!bAt[o.c]&&!rdVe(o.c)};","const viva=o=>o.ng?NGON&&vivo(o):viva0(o),viva0=o=>{const r=resAt[o.c];if(o.tree){if(!r||!r.vg)return false}else if(r&&!r.vg)return false;return!bAt[o.c]&&!rdVe(o.c)&&!(T[o.c]===RO&&COD[o.c]!==3)},\n/* cespugli e sassi: si ricontrolla se c'è posto due o tre volte al secondo, non a ogni quadro */vivo=o=>{if(!(FR-o.vt<24)){o.vt=FR-(o.i&7);o.vv=vivo0(o)}return o.vv},\nvivo0=o=>{{if(o.ns){for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const k=o.c+b*W+a;if(bAt[k]||rdO[k]||rdG.has(k)||T[k]===RO&&COD[k]!==3)return false}return true}if(o.bg){for(const q of[[.42,-.42],[-.42,.42],[-.34,-.34],[.16,.16]]){const c=(o.y+q[1]|0)*W+(o.x+q[0]|0);if(bAt[c]||rdVe(c))return false}}if(o.nb)for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++)if(bAt[o.c+b*W+a]||rdVe(o.c+b*W+a))return false;if(o.ro)for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){const q=bAt[o.c+b*W+a];if(q&&q.type==='bridge')return false}/* niente massi sulle testate dei ponti */if(T[o.c]===WA)return false}return viva0(o)};")
r("GRI=new Map();for(const o of O)for(let b=","GRI=new Map();for(const o of O)if(!o.bg)for(let b=")
r("if(o.fr!==FR)continue;/* ogni quadretto","if(o.fr!==FR||o.bg)continue;/* ogni quadretto")
r("if(!o.ro)sh.push(o);","if(!o.ro||o.ng&&!o.ns||NGON&&o.nu)sh.push(o);")
# bacche, oro e pietra
r("const d=D.res[e.sp+(e.amt<e.max*.35?'--quasi-esaurita':'--piena')];ctx.drawImage(d[6]","const nn=e.sp+(e.amt<e.max*.35?'--quasi-esaurita':'--piena'),d=D.res[nn],nq=ngR(e.sp,e.x,e.y);if(nq)ctx.drawImage(NGI.natura,...nq,x-d[4]/2,y-d[5]/2,d[2]/2,d[3]/2);else ctx.drawImage(d[6]")
r("else{const d=D.res[g.name];ctx.drawImage(d[6]","else{const d=D.res[g.name],nq=ngR(g.name.replace('--piena','')),kq=g.name[0]==='m'?.85:1;/* la miniera finita resta uno scavo vuoto */if(nq)ctx.drawImage(NGI.natura,...nq,x-d[4]/2*kq,y-d[5]/2*kq,d[2]/2*kq,d[3]/2*kq);else ctx.drawImage(d[6]")
# il tocco segue il disegno nuovo della risorsa
r("if(!im||!im.ok)return false;\n let c=TCS[n];if(!c){c=TCS[n]=","if(!im||!im.ok)return false;const nq=ngR(r.sp,r.x,r.y);if(nq){const k='ng'+nq[0];let c=TCS[k];if(!c){c=TCS[k]=document.createElement('canvas');c.width=nq[2];c.height=nq[3];c.getContext('2d').drawImage(NGI.natura,...nq,0,0,nq[2],nq[3])}const kq=ngRq(r),a=tcAlpha(c),[x,y]=iso(r.x+.5,r.y+.5),px=Math.floor((wx-x)*2/kq+d[4]),py=Math.floor((wy-y)*2/kq+d[5]);return!!a&&px>=0&&py>=0&&px<nq[2]&&py<nq[3]&&a[py*nq[2]+px]>210}\n let c=TCS[n];if(!c){c=TCS[n]=")
# personaggi nuovi: omini.js (direzioni vere, passi legati alla strada, partenze e arresti morbidi)
r("ctx.globalAlpha=a;ctx.drawImage(SHD,x+ox-rx","ctx.globalAlpha=a*(NGON&&e.kind==='u'?.55:1);ctx.drawImage(SHD,x+ox-rx")
r("function drawU(u,x,y){",omini+"function drawU(u,x,y){")
r("if(Math.abs(sx)+Math.abs(sy)<.02)return;u.north=","if(Math.abs(sx)+Math.abs(sy)<.02)return;u.vd=Math.atan2(sy,sx);u.north=")
r("for(const u of units){const[x,y]=brXY(u);if(x<vx0||x>vx1||y<vy0||y>vy1)continue;if(u.ow!==ME&&!visTo(u,ME))continue;L.push([u.x+u.y,u,x,y])}","if(NGON)OM.spazio(units);for(const u of units){const q=NGON&&u.type!=='cart'?OM.pos(u):u,[x,y]=brXY(q);if(x<vx0||x>vx1||y<vy0||y>vy1)continue;if(u.ow!==ME&&!visTo(u,ME))continue;L.push([q.x+q.y,u,x,y])}")
r("}const isSel=sel.includes(u);","}const isSel=sel.includes(u),om=OM.ha(set,ep);")
r("if(H){const g=ctx.createRadialGradient(","if(H&&om){ctx.strokeStyle=u.hd.col;ctx.globalAlpha*=.7;ctx.lineWidth=1.4;ctx.beginPath();ctx.ellipse(0,0,15,7.5,0,0,7);ctx.stroke();ctx.globalAlpha/=.7}else if(H){const g=ctx.createRadialGradient(")
r("if(u.flip)ctx.scale(-1,1);if(im){if(set","if(om)OM.disegna(ctx,u,om);else{if(u.flip)ctx.scale(-1,1);if(im){if(set")
r("ctx.drawImage(im,f[0],f[1],112,96,-28*sc,-40*sc,56*sc,48*sc)}ctx.restore();","ctx.drawImage(im,f[0],f[1],112,96,-28*sc,-40*sc,56*sc,48*sc)}}ctx.restore();")
r("if(u.carry>0&&!u.mv){","if(u.carry>0&&!u.mv&&!om){")
r("function drawDecal(g,x,y){if(g.k==='corpse'){","function drawDecal(g,x,y){const oc=g.k==='corpse'&&OM.ha(g.set,g.ep||1);if(oc){ctx.save();ctx.globalAlpha=Math.max(0,Math.min(1,(12-g.t)/3));ctx.translate(x,y);OM.caduto(ctx,g,oc);ctx.restore()}else if(g.k==='corpse'){")
r("decals.push({k:'corpse',","decals.push({k:'corpse',vd:e.vd,")
r("if(im)ctx.drawImage(im,x-96*z,y-184*z,192*z,240*z);else poly(q,'#7a5530'","if(im)ngD(im,x,y,NGM,z);else poly(q,'#7a5530'")
r("if(im){const z=mkZ();ctx.drawImage(im,x-96*z,y-184*z,192*z,240*z)}","if(im)ngD(im,x,y,NGM,mkZ());")
r("function mkEp(a,n,ow){return","function mkEp(a,n,ow){if(NGON&&n.startsWith('mercato')){const i=ngP(a,n.replace('-cantiere','--costruzione').replace('-rovina','--distrutto'),ow);if(i)return i}return")
r("g.drawImage(im,...c,-96,-184,192,240);g.restore()}","const np=ngPo(E);if(np)g.drawImage(np,n==='testa1'?0:n==='campata'?384:768,x==='a'?0:480,384,480,-96,-184,192,240);else g.drawImage(im,...c,-96,-184,192,240);g.restore()}")
# mezzi dei mercanti
r("function cartShd(u,x,y){","function cartShd(u,x,y){if(ngCa(u,x,y,1))return;")
r(" const im=mkEp(mkA(u.ow),'carretto-'"," const nc=ngCa(u,x,y),im=nc?null:mkEp(mkA(u.ow),'carretto-'")
r("if(im){const n=Math.max(1,Math.round(im.width/W));ctx","if(nc);else if(im){const n=Math.max(1,Math.round(im.width/W));ctx")
# le rocce nuove hanno già i loro colori: niente tinte
r("D[b]=o.ro?(o.q-2)/2*.75:0;D[b+1]=o.ro?TLU[o.q]:1","const nr=NGON&&NGJ.atlas[M0.keys[o.k]];D[b]=o.ro&&!nr?(o.q-2)/2*.75:0;D[b+1]=o.ro&&!nr?TLU[o.q]:1")
r("function roccia(k,q){","function roccia(k,q){if(NGON&&NGJ.atlas[M0.keys[k]])q=2;")
# strada di terra battuta e ponte di legno
r("function rdIm(l){l=rdArt(l);","function rdIm(l){l=rdArt(l);if(NGON){let i=rdNg[l];if(!i){i=rdNg[l]=new Image();i.onload=()=>{i.ok=true;rdH=new Map();if(players.length)renderPanel(true)};i.onerror=()=>setTimeout(()=>delete rdNg[l],4000);i.src='assets/ng/s'+l+'.webp'}return i.ok?i:null}")
r("rdIms={},rdArt=","rdIms={},rdNg={},rdArt=")
r("const i=rdIms[l];return i&&i.ok}","const i=(NGON?rdNg:rdIms)[l];return i&&i.ok}")
r("k=L.join();","k=L.join()+NGON;")
r("/* dal foglio di Astra: schiena d'asino, sale e scende in una casella */const H=BRQ[E];","const H=ngPo(E)?NPH[E]:BRQ[E];")
# finché il foglio dei ponti di un'epoca non è arrivato si vede quello di prima
r("const e=rdLv(b.ow==null?ME:b.ow);return mImg('',e)?e:0}","const e=rdLv(b.ow==null?ME:b.ow);if(NGON)return ngPo(e)?e:epPro(e,i=>NGI['p'+i]&&NGI['p'+i].ok);return mImg('',e)?e:0}")
# terreno: le due serie di materiali si scambiano al volo
r("'m-greto','acqua','atlas'].map(im)","'m-greto','acqua','atlas',...(NGC?['ng-prato','ng-alpeggio','ng-greto','ng-acqua','ng-sottobosco','ng-strada','ng-atlas','ng-letto','ng-roccia']:[])].map(im)")
r("F.q=()=>RS;","""F.q=()=>RS;F.im=n=>I[n];
"""+leggi("fiume.js").replace("__FIU__",leggi("fiumi.json"))+"""/* montagne e rocce: ogni oggetto della mappa riceve un pezzo nuovo (o.nu) accanto a quello di oggi (o.ve); le cimette da pochi passi diventano rocce affioranti */
const caso=(a,b)=>{const q=Math.sin(a*12.9898+b*78.233)*43758.5453;return q-Math.floor(q)};
function vesti(){for(const k in NGJ.box)if(!M0.keys.includes(k)){M0.keys.push(k);M0.meta.push([0,0,1,1,...NGJ.box[k]]);M0.rocce.push(1)}
 /* montagne tutte diverse (Carlo, 27/12/2026): per ogni cima si prende, tra i disegni adatti, quello il cui gemello più vicino sta più lontano; i nomi che mancano nell'atlante si saltano */
 const usi={},ci=(p,l)=>l.map(i=>p+i).filter(k=>NGJ.box[k]),vario=(P,x,y)=>{let b=P[0],m=-1;for(const p of P){let d=9e6;for(const[u,v]of usi[p]||[])d=Math.min(d,(u-x)**2+4*(v-y)**2);d*=.8+.4*caso(x+p.charCodeAt(p.length-1)*7,y);if(d>m){m=d;b=p}}(usi[b]=usi[b]||[]).push([x,y]);return b},
  VP=ci('nmv',[1,2,5,6,7,8]),VN2=ci('nmv',[3,4,5,6,7,8]),CP=ci('nmc',[1,2,3,7,8,9]),CG=ci('nmc',[4,5,6,10,11,12]),SU=ci('nms',[1,2,3,4,5,6,7,8]),AF=ci('nga',[1,2,3,4,6,7,8,4,7,2,9,10,11,13,14,15,16,9,13]),AC=ci('nga',[2,4,6,7,1,9,10,13,14,16]),GH=ci('nga',[5,8,5,1,12,12]),uno=(l,h)=>l[h*l.length|0];
 for(const o of O){const K=M0.keys[o.k],m=M0.meta[o.k];if(!o.ro||!/^(cima|cresta|masso|affio|ghi)/.test(K))continue;const s=o.w/m[4],x=o.px+o.ax,y=o.py+o.ay,h=caso(x,y),h2=caso(y,x);let n,w,a=.92+h2*.20;
  if(K[1]==='r'){const su=K.startsWith('cresta-sin')!==K.includes('*'),b=K.split('#')[1];n=(su?uno(SU,h):'nmd'+(1+(h*4|0)))+(b?'#'+b:'');w=NGJ.box[n][0]*s;a=1}
  else if(K.startsWith('cima-i')){const g=+K.slice(-1)>2;n=vario(g?VN2:VP,x,y);w=(g?488:310)*s;a=1}
  else if(K.startsWith('cima')){const g=+K.slice(-1);if(g>3){n=vario(CG,x,y);w=(g>5?392:300)*s;a=1}else if(s>=.62){n=vario(CP,x,y);w=206*s*1.12}else{n=uno(AC,h);w=200*s*1.05}}
  else if(K[0]==='g'){n=uno(GH,h);w=h2<.42?0:104*s*(.85+h2*.45)}
  else{n=uno(AF,h);const h3=caso(x+7,y+3);w=176*s*(n==='nga3'?.80:1)*(.62+.85*h3*h3)}
  const b=NGJ.box[n],q=w/b[0];o.ve={k:o.k,px:o.px,py:o.py,w:o.w,h:o.h,ax:o.ax,ay:o.ay};o.nu={k:M0.keys.indexOf(n),px:x-b[2]*q,py:y-b[3]*q*a,w:b[0]*q,h:b[1]*q*a,ax:b[2]*q,ay:b[3]*q*a}}}
/* dove poggiano le rocce il prato si apre in ghiaia e sassi: la mappa dei piedi (4 punti per casella) sta nel canale blu della corrente */
let PIE=null,FIR=-1;const firma=()=>{let f=7;for(const o of O)if(o.nu&&o.nu.w)f=(f*31+(viva(o)?1:2))|0;return f};
function piedi(c){const w=W*4,h=H*4,k=document.createElement('canvas');k.width=w;k.height=h;const g=k.getContext('2d',{willReadFrequently:true});g.globalCompositeOperation='lighten';g.lineCap='round';
 for(const o of O){if(!o.nu||!o.nu.w||!viva(o))continue;const n=M0.keys[o.nu.k],x=o.x*4,y=o.y*4,d=o.nu.w/96*4;
  for(let i=0;i<5;i++){const v=n[2]==='a'?.78:1,l=Math.round(255*v*(i+1)/5);g.fillStyle=g.strokeStyle=`rgb(${l},0,0)`;
   if(n[2]==='s'||n[2]==='d'){const L=d*.36,su=n[2]==='s';g.lineWidth=d*(.62-.10*i);g.beginPath();g.moveTo(x-(su?0:L),y-(su?L:0));g.lineTo(x+(su?0:L),y+(su?L:0));g.stroke()}
   else{g.beginPath();g.arc(x,y,d*(n[2]==='a'?.62:.60)*(1-.11*i)+.6-.1*i,0,7);g.fill()}}}
 const q=g.getImageData(0,0,w,h).data;
 if(!PIE)PIE=c;
 for(let p=0;p<PIE.length;p+=4)PIE[p+2]=q[p];FIR=firma();return PIE}
/* si costruisce sopra o accanto a una roccia: la roccia se ne va e la sua ghiaia pure */
function ripiedi(){if(!PIE||firma()===FIR)return;const gl=G.gl;piedi();gl.activeTexture(gl.TEXTURE0+16);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,W*4,H*4,gl.RGBA,gl.UNSIGNED_BYTE,PIE)}
F.orfani=()=>{const q={};for(const o of O)if(!NGJ.atlas[M0.keys[o.k]]){const k=M0.keys[o.k];q[k]=(q[k]||0)+1}return q};
F.ng=v=>{if(!G||G.lost||!I['ng-atlas'])return;G.ngv=v;const gl=G.gl;if(!G.fl){G.fl=1;const T=(u,f,r)=>{gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);f();const w=r?gl.REPEAT:gl.CLAMP_TO_EDGE;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,r?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);if(r)gl.generateMipmap(gl.TEXTURE_2D)};
  if(!F.vs){F.vs=1;vesti()}const cr=corrente();T(16,()=>gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,W*4,H*4,0,gl.RGBA,gl.UNSIGNED_BYTE,piedi(cr.c)));T(17,()=>gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,I['ng-letto']),1);gl.useProgram(G.PG);gl.uniform1i(gl.getUniformLocation(G.PG,'FL'),16);gl.uniform1i(gl.getUniformLocation(G.PG,'BD'),17)}for(const[u,a,b]of[[4,'m-prato','ng-prato'],[6,'m-alpeggio','ng-alpeggio'],[5,'m-sottobosco','ng-sottobosco'],[8,'m-greto','ng-greto'],[7,'m-roccia','ng-roccia'],[10,'atlas','ng-atlas'],[9,'acqua','ng-acqua']]){gl.activeTexture(gl.TEXTURE0+u);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,u===10);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,I[v?b:a]);gl.generateMipmap(gl.TEXTURE_2D)}G.rdk='';M0.m0=M0.m0||M0.meta;M0.meta=v?M0.keys.map((k,i)=>NGJ.atlas[k]?[...NGJ.atlas[k],...M0.m0[i].slice(4)]:M0.m0[i]):M0.m0;for(const o of O)if(o.nu)Object.assign(o,v?o.nu:o.ve);GRI=null;TA=0;HOT.clear();I.at0=I.at0||I.atlas;TINTE.clear();for(const E of[G.om,G.og]){gl.useProgram(E.P);gl.uniform2f(gl.getUniformLocation(E.P,'as'),...(v?NGJ.as:M0.atlas));gl.uniform1f(gl.getUniformLocation(E.P,'ng'),v?1:0)}gl.useProgram(G.PG);gl.uniform1f(gl.getUniformLocation(G.PG,'ng'),v?1:0);gl.useProgram(G.og.P);gl.uniform1f(gl.getUniformLocation(G.og.P,'ng'),v?1:0)};""")
r("uniform float ron;","uniform sampler2D FL,BD,ST;uniform float ron,ng;")
r(" g=pow(clamp(g,0.,1.),vec3(.9))*1.03;"," g=pow(clamp(g,0.,1.),vec3(.9))*1.03;if(ng>.5){float L=dot(g,vec3(.3,.59,.11));g=mix(vec3(L),g,.98)*vec3(1.,.98,.975);}")
r("texture(om,gl_FragCoord.xy/vp).r);","ombra());")
# con cespugli e sassi gli oggetti sono il triplo: si guardano solo quelli alla quota dello schermo (O è in ordine di t = u+v)
r("let HOT=new Set(),FR=0,","let TA=0,TB=0;function margini(){TA=TB=0;for(const o of O){const y=24*o.t+M0.oy;TA=Math.max(TA,y-o.py);TB=Math.max(TB,o.py+o.h-y)}}\nconst primo=t=>{let a=0,b=O.length;while(a<b){const m=a+b>>1;if(O[m].t<t)a=m+1;else b=m}return a};\nlet HOT=new Set(),FR=0,")
r("for(let i=0;i<n;i++){const o=O[i];if(o.px>x1||","if(!TA)margini();for(let i=primo((y0-TB-M0.oy)/24),i1=primo((y1+TA-M0.oy)/24+.01);i<i1;i++){const o=O[i];if(o.px>x1||")
# la grafica nuova si accende al primo quadro (partita nuova, tasto, scheda grafica persa e ritrovata)
r("ritmo();FR++;","ritmo();FR++;if(G&&!G.lost&&!!G.ngv!==NGON)F.ng(NGON);else if(NGON&&FR%45===0)ripiedi();")
r("g*=mix(vec3(1.),vec3(.40,.44,.50),","if(ng>.5){vec2 v=vec2(dot(w,vec2(.966,.259)),dot(w,vec2(-.259,.966)));float t=texture(NN,vec2(v.x/420.,v.y/88.)/64.+.37).r-.5+(texture(NN,vec2(v.x/150.,v.y/40.)/64.+.11).r-.5)*.35;g*=mix(vec3(1.),vec3(.66,.70,.80),S((t-.02)*7.)*.62);}\n g*=mix(vec3(1.),ng>.5?mix(vec3(.30,.34,.44),vec3(.52,.60,.74),nv):vec3(.40,.44,.50),")
r("uniform vec4 cam;uniform vec2 as;out vec2 uv;\nvoid main(){uv=(t.xy+q*t.zw)/as;vec2 p=r.xy+q*r.zw,a=r.xy+e;float h=a.y-p.y;p=vec2(a.x+(p.x-a.x)*.9+h*.62,a.y+h*.30);","uniform vec4 cam;uniform vec2 as;uniform float ng;out vec2 uv;\nvoid main(){uv=(t.xy+q*t.zw)/as;vec2 p=r.xy+q*r.zw,a=r.xy+e;float h=a.y-p.y;if(ng>.5&&r.z>40.&&e.y<r.w*.98)h=max(h,0.);p=ng>.5?vec2(a.x+(p.x-a.x)*.95+h*1.50,a.y+h*.40):vec2(a.x+(p.x-a.x)*.9+h*.62,a.y+h*.30);")
r("x0=vx0+60,y0=vy0+20;","x0=vx0+(NGON?-330:60),y0=vy0+(NGON?-40:20);")
r("vec2 q=w/520.;return mix(textureLod(t,q,lod).rgb,textureLod(t,q+vec2(.61,.43),lod).rgb,mk);","""if(ng>.5){float tz=float(textureSize(t,0).x),sc=tz>600.?600.:185.,ld=max(0.,log2(tz/sc/px)-.45);vec2 q=w/sc;return mix(textureLod(t,q,ld).rgb,textureLod(t,q*.93+vec2(.61,.43),ld).rgb,mk);}
 vec2 q=w/520.;return mix(textureLod(t,q,lod).rgb,textureLod(t,q+vec2(.61,.43),lod).rgb,mk);""")
r("g=mix(g,ro,S((b.b-.47+fine*.45)*4.+.5));g=mix(g,vec3(.91,.933,.965)*(1.+fine*.05),S((c.r-.47+fine*.4+n1*.35)*5.+.5));","""if(ng>.5){/* i sassi più chiari del foglio escono dall'erba uno a uno, poi la ghiaia si chiude; la neve vecchia si strappa e lascia fuori i sassi */
  float rp=texture(FL,uv/vec2(192.,128.)).b,lr=dot(ro,vec3(.333))-.40,ma=max(b.b,rp*.60),mr=(ma-.41+fine*.16+a2.r*.40+n1*.26+lr*1.25)*15.-9.*S(1.-ma*5.);
  g=mix(g,g*vec3(.86,.84,.82),S((ma-.22+n1*.3)*3.)*.7);g*=1.-.34*S(1.-abs(mr+1.1)/1.3)*cmpx();g=mix(g,mix(vec3(dot(ro,vec3(.333))),ro,.72)*vec3(.97,.965,.95)*(.98+.10*S(mr*.25)),S(mr+.5));
  /* orlo della neve (Carlo, 27/12/2026): si assottiglia, diventa un velo sporco a chiazze e lascia qualche macchia isolata; il gradino prende luce da in alto a sinistra */
  float sn=nev(),nx=c.r-.50+fine*.16+n1*.38+a2.g*.34-lr*.45+(sn-.5)*.45+a3.g*.15,ve=S(nx*2.6+.80)*S((a3.b*.7+fine*.35+(sn-.5)*1.2-lr*1.5+nx*3.)*1.5+.66)*.80,mp=S(nx*7.+.10),ms=max(mp,ve);nv=ms;
  vec2 dn=vec2(dFdx(nx),dFdy(nx));float gr=dot(dn,vec2(-.55,.83))/max(length(dn),1e-5)*S(1.-abs(mp-.45)/.45)*cmpx();
  g*=1.-.24*S(1.-abs(nx+.16)/.20);g=mix(g,mix(vec3(.70,.70,.69),vec3(.80,.825,.86),mp)*(.74+.52*sn)*(1.-.13*gr),ms);
 }else{g=mix(g,ro,S((b.b-.47+fine*.45)*4.+.5));g=mix(g,vec3(.91,.933,.965)*(1.+fine*.05),S((c.r-.47+fine*.4+n1*.35)*5.+.5));}""")
r("*S(a2.a*5.-.1)*.75);","*S(a2.a*5.-.1)*.75);if(ng>.5){rk=ro*(1.+.55*col*cmp)*(.86+.30*S(sr*1.3))*vec3(.94,.96,1.);rk=mix(rk,al*.72,S((n1+a2.g*.8-.10)*6.)*.55);}")
r("g=mix(g,vec3(.87,.83,.70)*(1.+fine*.4),ed*up*.62);","g=mix(g,vec3(.87,.83,.70)*(1.+fine*.4),ed*up*(ng>.5?.10:.62));")
r("fk=S((b.r-.5+fine*.35)*3.2+.5)*.9;","fk=ng>.5?S((b.r-.72+fine*.35)*3.6+.5)*.24:S((b.r-.5+fine*.35)*3.2+.5)*.9;")
r("vec3 g=mix(pr,al,S((b.g-c.b-b.r*.5+fine*.5)*2.2+.5));g=mix(g,al*vec3(1.04,1.05,.92),S(big.r*2.2-.35)*.55);","vec3 g=mix(pr,al,S((b.g-c.b-b.r*.5+fine*.5)*2.2+.5)*(ng>.5?S(n1*2.4+.1)*.6:1.));g=mix(g,al*vec3(1.04,1.05,.92),S(big.r*2.2-.35)*(ng>.5?.30:.55));")
r("  if(f<.1){float dp=S(-f/.55);vec3 wa=","  if(f<.1&&ng>.5){g=rio(g,gr,f,n1,a1,a2,a3);}else if(f<.1){float dp=S(-f/.55);vec3 wa=")
r("void main(){\n vec4 a1=N(w,120.,1.)","""float ombra(){vec2 q=gl_FragCoord.xy/vp;if(ng<.5)return texture(om,q).r;vec2 d=2.2*px/vp;return(texture(om,q).r*2.+texture(om,q+d).r+texture(om,q-d).r+texture(om,q+vec2(d.x,-d.y)).r+texture(om,q+vec2(-d.x,d.y)).r)/6.;}
float nv=0.;float cmpx(){return 1.-S((px-1.1)/1.4);}\nfloat nev(){float ld=max(0.,log2(512./260./px)-.45);return(mix(textureLod(m3,w/260.,ld).a,textureLod(m3,w/241.+vec2(.61,.43),ld).a,mk)-.392)/.608;}
"""+leggi("fiume.glsl")+"""void main(){
 vec4 a1=N(w,120.,1.)""")
r("g*=1.+(a.r*255./255.-.498);","g*=1.+(a.r*255./255.-.498)*(ng>.5?1.-.65*S(texture(FL,uv/vec2(192.,128.)).b*2.):1.);")
r("float br=.30+a1.b*.75+fine*.12;","float br=.30+a1.b*(ng>.5?1.15:.75)+fine*.12+(ng>.5?a2.g*.5+.06+(texture(FL,uv/MD).g-.502)*1.9:0.);")
# riva: sempre una striscia di ghiaia, larga dalla parte interna delle anse, scura e bagnata sull'orlo dell'acqua
r("g=mix(g,gr*.98,S((br-f)/.07));","if(ng>.5){float ba=S((.21+a2.b*.22+fine*.10-f)/.13);g=mix(g,gr*mix(vec3(.63,.62,.59),vec3(.98),S((f-.03+a2.r*.12)/.17)),max(S((br-f)/.16)*S(.62+a2.g*2.6+n1*1.6+a3.r*.8),ba));}else g=mix(g,gr*.98,S((br-f)/.07));")
r("float nz=(fine*.30+n1*.35)*(e==1?.42:e==2?.30:.07),","""float nz=(fine*.30+n1*.35)*(e==1?.42:e==2?.30:.07);
  if(ng>.5&&e==1){/* età del Bronzo, terra battuta: solchi delle ruote paralleli ai bordi, ciuffi d'erba che invadono, polvere ai lati; la piazza (pz) è tutta terra, senza solchi né erba in mezzo */
   float dt=min((.84-f)*.6,.5-q.a),d0=max(min(.5-q.r,.5-q.g),dt),j=n1*.03+a2.b*.035+a4.b*.02,dn=d0+fine*.14+a3.g*.16+n1*.12+.05,aw=max(.02,length(fwidth(uv))*.7);
   vec3 c=textureGrad(RA,vec3(w/540.,float(rs[e])),dFdx(w)/700.,dFdy(w)/700.).rgb;c=mix(vec3(dot(c,vec3(.333)))*vec3(1.08,.99,.86),vec3(.43,.385,.32),.45)*(1.24+a1.a*.14);float x=min(.5-q.r,.5-q.g)+j;
   float rt=.45+1.1*S(N(w,34.,22.).r*2.2+.5),so=S(1.-abs(x+.115)/.062)*rt,s2=S(1.-abs(x+.205)/.035)*rt,st=N(vec2(x*620.,dot(w,vec2(.06,.05))),9.,21.).r;
   float pz=S((q.g-.45)/.07),st1=1.-pz;c*=1.+st*.34*S(-x*9.)*st1;c=mix(c,c*vec3(.60,.56,.55),clamp(so*(.8+a3.g*1.6),0.,1.)*.8*st1);c*=1.-.16*s2*st1;c*=1.+(.20*S(1.-abs(x+.172)/.03)+.10*S(1.-abs(x+.07)/.03))*st1;
   float er=S((a3.r+a2.a*.8+fine*.5-.16)*5.)*S(1.-abs(x+.24)/.05)*.55*st1;c=mix(c,g*.95,er);c=mix(c,g*.93,S((-x-.27+a3.g*.20+n1*.15)/.09)*S(.72+a2.g*2.2+fine*.5)*.6*st1);
   g=mix(g,mix(g,c,.75)*.90,S((.16-dn)/.16)*.62);g=mix(g,c,S(.5-(dn+.02)/max(.07,aw)));if(pr>0)g=prova(g,max(min(.5-q.r,.5-q.g)+.07,min((.84-f)*1.8,(.5-q.a)*3.)),max(aw,.045),pr);
  }else{float nz=(fine*.30+n1*.35)*(e==1?.42:e==2?.30:.07),""")
r("g=mix(g,c,S(.5-d/aw));if(pr>0)g=prova(g,max(min(.5-q.r,.5-q.g),min((.84-f)*1.8,(.5-q.a)*3.)),aw,pr);}}","g=mix(g,c,S(.5-d/aw));if(pr>0)g=prova(g,max(min(.5-q.r,.5-q.g),min((.84-f)*1.8,(.5-q.a)*3.)),aw,pr);}}}")
r("uniform sampler2D at;out vec4 o;\nvoid main(){vec4 c=texture(at,uv,-.6);","uniform sampler2D at;uniform float ng;out vec4 o;\nvoid main(){vec4 c=texture(at,uv,ng>.5?-.25:-.6);")
r('I.atlas,m[0]',"(NGON?I['ng-atlas']:I.atlas),m[0]",9)
r(':I.atlas,ox=',":(NGON?I['ng-atlas']:I.atlas),ox=")
r("selC=e=>e.ow===ME?'#a6ff8f':foe(e.ow,ME)?'#ff6b5a':'#7fc8ff';","selC=e=>NGON?(e.ow===ME?'#dfe3bd':foe(e.ow,ME)?'#c9695a':'#9db8c6'):e.ow===ME?'#a6ff8f':foe(e.ow,ME)?'#ff6b5a':'#7fc8ff';")
r("g.fillStyle='#0d1c18';g.fillRect(0,0,w,h);const a=md.data","g.fillStyle=NGON?'#191712':'#0d1c18';g.fillRect(0,0,w,h);const a=md.data")
r("return `background:url(assets/icone-ep.webp)","return `background:url(assets/${NGON?'nu/':''}icone-ep.webp)")
# colori disegnati sulla mappa: barre della vita, nomi, mappa piccola
r("ctx.fillStyle=c||(f>.5?'#6ee36a':f>.25?'#f2c14e':'#e5533d')","ctx.fillStyle=NGON?(c==='#f2c14e'?'#c2a66a':c==='#7fc8ff'?'#8fa9b8':c||(f>.5?'#8fa86c':f>.25?'#c2a25c':'#a8584a')):c||(f>.5?'#6ee36a':f>.25?'#f2c14e':'#e5533d')")
r("ctx.fillRect(x-18,y,36,5);","if(NGON){ctx.fillStyle='#1a1712cc';ctx.fillRect(x-15,y+1,30,3.6);ctx.fillStyle=c==='#f2c14e'?'#c2a66a':c==='#7fc8ff'?'#8fa9b8':f>.5?'#8fa86c':f>.25?'#c2a25c':'#a8584a';ctx.fillRect(x-14.4,y+1.6,28.8*Math.max(0,Math.min(1,f)),2.4);return}ctx.fillRect(x-18,y,36,5);")
r("F.mini=(g,w,h)=>{","F.mini=(g,w,h)=>{if(mb&&mb.ngv!==NGON){const o=MC.map(c=>c&&c.slice());if(NGON)for(const c of MC)if(c){const l=c[0]*.3+c[1]*.59+c[2]*.11;for(let i=0;i<3;i++)c[i]=(l+(c[i]-l)*.45)*[1.0,.96,.86][i]}F.miniB();mb.ngv=NGON;o.forEach((c,i)=>{if(c)MC[i]=c})}")

# --- pezzi ancora di oggi: colori avvicinati a quelli nuovi
r("function tintCanvas(im,sx,sy,w,h,col){","function tintCanvas(im,sx,sy,w,h,col,nuovo){")
r("a[i+n]=v+(255-v)*hl*.7}}}g.putImageData(d,0,0)","a[i+n]=v+(255-v)*hl*.7}}else if(NGON&&!nuovo&&a[i+3])vecchio(a,i)}g.putImageData(d,0,0)")
r("ctx.drawImage(d[6]?IMG.vres:IMG.res,","ctx.drawImage(d[6]?gI('vres'):gI('res'),",9)
r("const ti=IMG.terrain,VCM=MAPK==='vc',","const VCM=MAPK==='vc',ti=VCM||MAPK!=='vg'?gI('terrain'):IMG.terrain,")
r("ctx.drawImage(r[2]?IMG.vterr:ti,","ctx.drawImage(r[2]?gI('vterr'):ti,")
r("if(t[3])ctx.drawImage(IMG.vmont,","if(t[3])ctx.drawImage(gI('vmont'),")
r("const d=e.d;ctx.drawImage(IMG.vmont,","const d=e.d;ctx.drawImage(gI('vmont'),")
r("L=F.L,x=F.I?'b':'a',im=mImg('',E),","L=F.L,x=F.I?'b':'a',im=ngPo(E)?null:gV('m'+E,mImg('',E)),")
# le rocce rimpicciolite molto perdono i puntini solo con il filtro buono
r("for(const[x0,y0,x1,y1]of e.R)ctx.drawImage(im,","if(NGON&&o.ro)ctx.imageSmoothingQuality='medium';for(const[x0,y0,x1,y1]of e.R)ctx.drawImage(im,")
r("(y1-y0)*ky,x0,y0,x1-x0,y1-y0)};","(y1-y0)*ky,x0,y0,x1-x0,y1-y0);if(NGON&&o.ro)ctx.imageSmoothingQuality='low'};")
# --- eroe animato nelle schede del menu
r(" const im=P[1]==='i'?hzImg('h_'+HZA.n+'_i'):hzImg('h_'+HZA.n);if(!im)return;"," if(OM.scheda(g,HZA.n,k,t,row,cx,fy+2,3.4))return;const im=P[1]==='i'?hzImg('h_'+HZA.n+'_i'):hzImg('h_'+HZA.n);if(!im)return;")
r("const ph=Math.floor(t/4)%2,im=hzImg(ph?'h_'+sp:'h_'+sp+'_i');if(!im)return;","const ph=Math.floor(t/4)%2;if(OM.scheda(g,sp,ph,t%4,0,96,212,4.6))return;const im=hzImg(ph?'h_'+sp:'h_'+sp+'_i');if(!im)return;")
# --- tasto: Profilo e Pausa
r('</head>','<style data-ui="nuova" media="not all">#age,.ib.on,.ab.hi{color:#c9b48c!important}.pb i{background:#a8956c!important}.ab.hi svg.ic{stroke:#c9b48c!important}</style></head>')
r("window.__dbg={vg:","window.__dbg={ngon:()=>NGON,vg:")

# guado: il fondo sale a chiazze, tra l'acqua bassa affiorano ghiaia e ciottoli, così si vede dove si passa
r("float f=texture(A,(uv+nn.rg*.16)/vec2(192.,128.)).g*2.55-1.;","float f=texture(A,(uv+nn.rg*.16)/vec2(192.,128.)).g*2.55-1.;if(ng>.5){float gu=S((texture(C,uv/vec2(192.,128.)).g+n1*.25-.30)*2.4);f=mix(f,max(f,min(.07,-.09+a2.r*1.0+a3.g*.55)),gu);}")
# oro e pietra: stessa figura, ma ognuna girata, storta e grande a modo suo
r("if(nq)ctx.drawImage(NGI.natura,...nq,x-d[4]/2,y-d[5]/2,d[2]/2,d[3]/2);else ctx.drawImage(d[6]?gI('vres'):gI('res'),d[0],d[1],d[2],d[3],x-d[4]/2,y-d[5]/2,d[2]/2,d[3]/2)}else if(e.kind==='f')","if(nq){const h=(e.x*7+e.y*13)%16;ctx.save();ctx.translate(x,y);const q=ngRq(e);ctx.scale(e.rt==='berry'&&h&1?-q:q,q);ctx.drawImage(NGI.natura,...nq,-d[4]/2,-d[5]/2,d[2]/2,d[3]/2);ctx.restore()}else ctx.drawImage(d[6]?gI('vres'):gI('res'),d[0],d[1],d[2],d[3],x-d[4]/2,y-d[5]/2,d[2]/2,d[3]/2)}else if(e.kind==='f')")
# --- ingombro vero dei disegni nuovi (hanno l'ombra lunga): senza, l'ombra di un edificio passava sopra gli alberi che ha davanti, con un taglio dritto
r("const ing=(e,x,y)=>{","const ingN=(e,x,y)=>{let q,k=1;if(e.kind==='f'||e.type==='rocca'){const l=ngL(e.kind==='f'?e.p.k:'rocca');q=l&&[l[5]/2,l[6]/2,l[3]/2,l[4]/2];k=mkZ()}else if(e.type!=='wall'&&e.type!=='market'){const m=bSpr(drawEp(players[e.ow].age),BN[e.type]+'--'+(e.built<1?'costruzione':'completo'),e.ow,e);q=m&&m.ng;k=ngK(e.type,m)}return q&&[x-q[0]*k,y-q[1]*k,x+(q[2]-q[0])*k,y+(q[3]-q[1])*k]};\nconst ing=(e,x,y)=>{if(NGON&&(e.kind==='b'||e.kind==='f')){const q=ingN(e,x,y);if(q)return q}")
r("if(x<vx0-60||x>vx1+60||y<vy0||y>vy1+60)continue;if(b.ow!==ME&&!visTo(b,ME))continue;L.push([b.x+b.y+(b.w+b.h)/2","if(x<vx0-(NGON?260:60)||x>vx1+60||y<vy0-(NGON?60:0)||y>vy1+60)continue;if(b.ow!==ME&&!visTo(b,ME))continue;L.push([b.x+b.y+(b.w+b.h)/2")
# --- luoghi e oggetti delle leggende (Forgia, Resistenza): ngL = disegno nuovo col suo appoggio, o niente finché non è arrivato
r("const fimg=p=>{let im=FI[p];","const fimg=p=>{if(p[0]==='l')ngL('');let im=FI[p];")
r("big=im&&im.width>200,ax=big?140:96,ay=big?220:184;","nl=ngL(op?'gabbia-aperta':p.k),big=im&&im.width>200,ax=big?140:96,ay=big?220:184;")
r("  if(im)ctx.drawImage(im,x-ax,y-ay);\n","  if(nl)ngLd(nl,x,y);else if(im)ctx.drawImage(im,x-ax,y-ay);\n")
r("top=im?y-ay+topOf(im)+6:y-120;","top=nl?y-nl[6]/2:im?y-ay+topOf(im)+6:y-120;")
r("{const c=fimg('oggetti/'+ST.carry);if(c)","{const no=ngL('',ST.carry),c=fimg('oggetti/'+ST.carry);if(no)ctx.drawImage(no[0],no[1],no[2],no[3],no[4],x+7,y-63,28,28);else if(c)")
r("const im=FG.img('luoghi/rocca');if(im)ctx.drawImage(im,x-140,y-220);","const im=FG.img('luoghi/rocca'),nl=ngL('rocca');if(nl)ngLd(nl,x,y);else if(im)ctx.drawImage(im,x-140,y-220);")
# --- la mappa piccola (multiplayer, salvataggi vecchi) con lo stesso disegno dell'Alta Valcamonica: vgpic.js, fogli p-a/p-b/p-c di tools/valle-piccola.py
if 'F.mappa=' not in s:
    i=s.index('const VG=(()=>{');j=s.index('/* VALLE GRANDE fine */',i);v=s[i:j]
    def q(a,b,n=1):
        global v
        if a not in v:sys.exit('mappa piccola, punto non trovato: '+a[:110])
        v=v.replace(a,b) if n==0 else v.replace(a,b,n)
    q("W=192,H=128,F12=12;let M0=null,","F12=12;let W=192,H=128,X0=6144,KM='vg',M0=null,")
    q("vec2(192.,128.)","MD",0);q("6144.","ox",0);q("uniform float passo,oy;","uniform float passo,oy,ox;");q("uniform sampler2D FL,BD,ST;uniform float ron,ng;","uniform sampler2D FL,BD,ST;uniform vec2 MD;uniform float ron,ng;")
    q("uniform int lv;uniform highp","uniform int lv,mw;uniform highp");q("ivec2(k%192,k/192)","ivec2(k%mw,k/mw)")
    # dati(): semina (sassi, cespugli, erba) e ordine valgono per tutte e due le mappe
    a=v.index(" if(NGC){if(!M0.keys.includes('ngs1'))");b=v.index(" O.sort((a,b)=>a.t-b.t);O.forEach(",a);c=v.index("LV[k]*M0.passo}}",b)+len("LV[k]*M0.passo}}")
    v=v[:a]+" semina();ordina()}\nfunction semina(){"+v[a:b].lstrip().replace('6144','X0').replace('I.a','AA')+"}\nfunction ordina(){"+v[b:c].lstrip().replace('6144','X0')+v[c:]
    q("function semina(){","function semina(){const AA=KM==='vc'?I['p-a']:I.a;")
    q("'ng-letto','ng-roccia']","'ng-letto','ng-roccia','p-a','p-b','p-c']")
    # scheda grafica: i pezzi della mappa si rifanno quando si cambia mappa
    a=v.index("function gl0(){");b=v.index("/* risoluzione del solo terreno",a);g=v[a:b]
    def gq(x,y):
        global g
        if x not in g:sys.exit('gl0, punto non trovato: '+x[:110])
        g=g.replace(x,y,1)
    gq("tex(0,I.a);tex(1,I.b);tex(2,I.cg||I.c);tex(3,ns,1);","tex(3,ns,1);")
    x=g.index(" const nv=(W+1)*(H+1)");y=g.index(" /* due elenchi",x);mesh=g[x:y];g=g[:x]+g[y:]
    x=g.index(" /* due elenchi");y=g.index(" /* nebbia: 4 vertici",x);el=g[x:y];g=g[:x]+g[y:]
    x=g.index(",vn=gl.createVertexArray(),fv=");y=g.index(" gl.activeTexture(gl.TEXTURE13)",x);neb=g[x+1:y];g=g[:x]+";\n"+g[y:]
    gq("gl.uniform1f(U(PG,'passo'),M0.passo);gl.uniform1f(U(PG,'oy'),M0.oy);","")
    x=g.index(" gl.bindVertexArray(null);G={");g=g[:x]+" G={gl,PN,PG,PO,PT,tex,un:{cam:U(PN,'cam'),lv:U(PN,'lv'),col:U(PN,'col')},ft:gl.createTexture(),fb:gl.createFramebuffer(),fw:0,fh:0,tt:gl.createTexture(),tb:gl.createFramebuffer(),tw:0,th:0,u:Object.fromEntries(['cam','lod','tm','vp','px','ron','rs'].map(n=>[n,U(PG,n)])),lost:false};mapGL()}\n"
    mg="""/* i pezzi che cambiano con la mappa: rilievo e tinte (0, 1, 2), rete del terreno, elenchi di figure, nebbia, corrente e piedi delle rocce (16, in F.ng) */
function mapGL(){const{gl,PG,PO,PT,PN,tex}=G,U=(p,n)=>gl.getUniformLocation(p,n),vc=KM==='vc';for(const t of G.mt||[])gl.deleteTexture(t);for(const b of G.mb||[])gl.deleteBuffer(b);for(const a of G.ma||[])gl.deleteVertexArray(a);G.mt=[];G.mb=[];G.ma=[];G.fl=0;G.rdm=null;
 const gb=()=>{const b=gl.createBuffer();G.mb.push(b);return b},gva=()=>{const a=gl.createVertexArray();G.ma.push(a);return a},tx=(u,i)=>{tex(u,i);G.mt.push(gl.getParameter(gl.TEXTURE_BINDING_2D))};
 tx(0,vc?I['p-a']:I.a);tx(1,vc?I['p-b']:I.b);tx(2,I.cg||(vc?I['p-c']:I.c));gl.useProgram(PG);gl.uniform1f(U(PG,'passo'),M0.passo);gl.uniform1f(U(PG,'oy'),M0.oy);gl.uniform1f(U(PG,'ox'),X0);gl.uniform2f(U(PG,'MD'),W,H);gl.useProgram(PN);gl.uniform1i(U(PN,'mw'),W);
"""+(mesh+el+' const '+neb).replace('gl.createBuffer()','gb()').replace('gl.createVertexArray()','gva()')+" gl.bindVertexArray(null);Object.assign(G,{vn,nn:fi.length,va,n:ib.length,om:elenco(PO),og:elenco(PT)})}\n"
    v=v[:a]+g+mg+v[b:]
    # corrente e piedi rifatti per mappa; i materiali si scambiano solo se cambia la grafica
    a=v.index("F.ng=v=>{");b=v.index("F.show=v=>",a)
    v=v[:a]+"""F.ng=v=>{if(!G||G.lost||!I['ng-atlas'])return;G.ngv=v;const gl=G.gl,T=(u,f,r,punti)=>{gl.activeTexture(gl.TEXTURE0+u);const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);f();const w=r?gl.REPEAT:gl.CLAMP_TO_EDGE;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,punti?gl.NEAREST:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,r?gl.LINEAR_MIPMAP_LINEAR:punti?gl.NEAREST:gl.LINEAR);if(r)gl.generateMipmap(gl.TEXTURE_2D);return t};
 if(!G.bd){G.bd=T(17,()=>gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,I['ng-letto']),1);gl.useProgram(G.PG);gl.uniform1i(gl.getUniformLocation(G.PG,'FL'),16);gl.uniform1i(gl.getUniformLocation(G.PG,'BD'),17);gl.uniform1i(gl.getUniformLocation(G.PG,'ST'),18)}
 if(!G.fl){G.fl=1;if(!vs){vs=1;vesti()}const cr=corrente();G.mt.push(T(18,()=>gl.texImage2D(gl.TEXTURE_2D,0,gl.RG32F,W*4,H*4,0,gl.RG,gl.FLOAT,cr.st),0,1));G.mt.push(T(16,()=>gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,W*4,H*4,0,gl.RGBA,gl.UNSIGNED_BYTE,piedi(cr.c))))}
 if(!!G.tv!==v){G.tv=v;G.rdk='';for(const[u,a,b]of[[4,'m-prato','ng-prato'],[6,'m-alpeggio','ng-alpeggio'],[5,'m-sottobosco','ng-sottobosco'],[8,'m-greto','ng-greto'],[7,'m-roccia','ng-roccia'],[10,'atlas','ng-atlas'],[9,'acqua','ng-acqua']]){gl.activeTexture(gl.TEXTURE0+u);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,u===10);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,I[v?b:a]);gl.generateMipmap(gl.TEXTURE_2D)}}
 M0.m0=M0.m0||M0.meta;M0.meta=v?M0.keys.map((k,i)=>NGJ.atlas[k]?[...NGJ.atlas[k],...M0.m0[i].slice(4)]:M0.m0[i]):M0.m0;for(const o of O)if(o.nu)Object.assign(o,v?o.nu:o.ve);GRI=null;TA=0;HOT.clear();TINTE.clear();for(const E of[G.om,G.og]){gl.useProgram(E.P);gl.uniform2f(gl.getUniformLocation(E.P,'as'),...(v?NGJ.as:M0.atlas));gl.uniform1f(gl.getUniformLocation(E.P,'ng'),v?1:0)}gl.useProgram(G.PG);gl.uniform1f(gl.getUniformLocation(G.PG,'ng'),v?1:0)};
"""+v[b:]
    q("if(G&&!G.lost&&!!G.ngv!==NGON)F.ng(NGON);","if(G&&!G.lost&&G.ngv!==NGON)F.ng(NGON);")
    q("F.show=v=>{","F.show=v=>{if(v&&MAPK==='vg'&&F.ok)F.mappa('vg');")
    q("F.gen=()=>{","F.gen=()=>{F.mappa('vg');")
    # guadi: ghiaia anche sulla mappa piccola
    q("function ghiaia(){if(GV){const w=I.c.width,h=I.c.height,","function ghiaia(){const IC=KM==='vc'?I['p-c']:I.c,GU=guadi();if(GU){const w=IC.width,h=IC.height,");q("g.drawImage(I.c,0,0);","g.drawImage(IC,0,0);")
    q("let m=9;for(const f of GVF)m=Math.min(m,Math.hypot((x+.5)*W/w-f[0],(y+.5)*H/h-f[1]));","let m=9;for(const f of GU)m=Math.min(m,Math.hypot((x+.5)*W/w-f[0],(y+.5)*H/h-f[1])+2.4-f[2]);");q("I.cg||I.c)}}","I.cg||IC)}}")
    # gli alberi della mappa piccola sono la legna di sempre
    q("if(o.tree){if(!r||!r.vg)return false}","if(o.tree){if(!r||!r.vg&&(KM==='vg'||r.rt!=='tree'))return false}")
    q("for(const e of sel)if(e.vg)sr.add(e);if(FL&&FL.e&&FL.e.vg)sr.add(FL.e)","const al=e=>e&&(e.vg||KM==='vc'&&e.rt==='tree');for(const e of sel)if(al(e))sr.add(e);if(FL&&al(FL.e))sr.add(FL.e)")
    q("let HOT=new Set(),",leggi('vgpic.js')+"let HOT=new Set(),")
    s=s[:i]+v+s[j:]
r("const VGM=MAPK==='vg';","const VGM=MAPK==='vg'||VG.vc();");r("const VCM=MAPK==='vc',ti=","const VCM=MAPK==='vc'&&!VGM,ti=")
r("for(const r of res){if(r.vg)continue;","for(const r of res){if(r.vg||VGM&&r.rt==='tree')continue;")
r("for(const b of blds)if(b.type==='bridge'){const c=iso(","for(const b of MAPK==='vc'?[...blds,...VG.pas()]:blds)if(b.type==='bridge'){const c=iso(")
r("function brDraw(x0,y0,x1,y1){for(const b of blds)","function brDraw(x0,y0,x1,y1){for(const b of VG.pas()){const c=P(b.x+b.w/2,b.y+b.h/2);if(c[0]>x0-250&&c[0]<x1+250&&c[1]>y0-150&&c[1]<y1+150&&vis[b.y*MW+b.x])brPaint(ctx,b,1,'#7d6b4e')}for(const b of blds)")
r("b=inb(i,j)&&bAt[j*MW+i];if(!b||b.type!=='bridge'","b=inb(i,j)&&(bAt[j*MW+i]||MAPK==='vc'&&VG.pasIn(j*MW+i));if(!b||b.type!=='bridge'")
r("function drawMini(){if(!miniBase)return;if(MAPK==='vg'){","function drawMini(){if(!miniBase)return;if(MAPK==='vg'||VG.vc()){")
r("SEED=RS;buildMini()}","SEED=RS;buildMini();if(VC)VG.piccola()}")

# --- nebbia: nero caldo al posto del verde scuro, e bordo sfumato dentro la prima casella esplorata (lv 2)
r("in vec2 p;uniform vec4 cam;uniform int lv,mw;uniform highp sampler2D V;\nvoid main(){int k=gl_VertexID/4,c=gl_VertexID%4;int v=int(texelFetch(V,ivec2(k%mw,k/mw),0).r*255.+.5);\n if(v!=lv)","in vec2 p;uniform vec4 cam;uniform int lv,mw;uniform highp sampler2D V;flat out vec4 an;out vec2 q;\nfloat Z(ivec2 t){t=clamp(t,ivec2(0),textureSize(V,0)-1);return texelFetch(V,t,0).r<.002?1.:0.;}\nvoid main(){int k=gl_VertexID/4,c=gl_VertexID%4;int v=int(texelFetch(V,ivec2(k%mw,k/mw),0).r*255.+.5);an=vec4(1);q=vec2(c==1||c==2?1:0,c>1?1:0);\n if(lv==2){if(v==0){gl_Position=vec4(2,2,0,1);return;}ivec2 t=ivec2(k%mw,k/mw);float n=Z(t+ivec2(0,-1)),e=Z(t+ivec2(1,0)),s=Z(t+ivec2(0,1)),w=Z(t+ivec2(-1,0));\n  an=vec4(max(max(n,w),Z(t+ivec2(-1,-1))),max(max(n,e),Z(t+ivec2(1,-1))),max(max(s,e),Z(t+ivec2(1,1))),max(max(s,w),Z(t+ivec2(-1,1))));if(an==vec4(0)){gl_Position=vec4(2,2,0,1);return;}gl_Position=vec4((p-cam.xy)*cam.zw,0,1);return;}\n if(v!=lv)")
r("precision mediump float;uniform vec4 col;out vec4 o;void main(){o=col;}","precision mediump float;uniform vec4 col;flat in vec4 an;in vec2 q;out vec4 o;void main(){float a=mix(mix(an.x,an.y,q.x),mix(an.w,an.z,q.x),q.y);o=col*a*a*(3.-2.*a);}")
r("for(const lv of[0,1]){gl.uniform1i(G.un.lv,lv);if(lv)gl.uniform4f(G.un.col,8/255*.42,16/255*.42,13/255*.42,.42);else gl.uniform4f(G.un.col,11/255,21/255,18/255,1);","for(const lv of NGON?[0,2,1]:[0,1]){gl.uniform1i(G.un.lv,lv);gl.stencilOp(gl.KEEP,gl.KEEP,lv===2?gl.KEEP:gl.INCR);if(lv===1)NGON?gl.uniform4f(G.un.col,13/255*.42,12/255*.42,10/255*.42,.42):gl.uniform4f(G.un.col,8/255*.42,16/255*.42,13/255*.42,.42);else NGON?gl.uniform4f(G.un.col,17/255,15/255,13/255,1):gl.uniform4f(G.un.col,11/255,21/255,18/255,1);")
r("gl.clearColor(.051,.11,.094,1)","NGON?gl.clearColor(17/255,15/255,13/255,1):gl.clearColor(.051,.11,.094,1)")
r("ctx.fillStyle=lv?'rgba(8,16,13,.42)':'#0b1512'","ctx.fillStyle=lv?(NGON?'rgba(13,12,10,.42)':'rgba(8,16,13,.42)'):NGON?'#110f0d':'#0b1512'",9)
r("ctx.fillStyle=lv===0?'#0b1512':'rgba(8,16,13,.42)'","ctx.fillStyle=lv===0?(NGON?'#110f0d':'#0b1512'):NGON?'rgba(13,12,10,.42)':'rgba(8,16,13,.42)'")
r("a[k*4]=5;a[k*4+1]=10;a[k*4+2]=8;","a[k*4]=NGON?14:5;a[k*4+1]=NGON?12:10;a[k*4+2]=NGON?10:8;")
r("else{ctx.fillStyle='#0d1c18';ctx.fillRect(0,0,W,H)}","else{ctx.fillStyle=NGON?'#110f0d':'#0d1c18';ctx.fillRect(0,0,W,H)}")
r("const g=miniBase.getContext('2d');g.fillStyle='#0d1c18'","const g=miniBase.getContext('2d');g.fillStyle=NGON?'#191712':'#0d1c18'")
r("mc.fillStyle=lv?'rgba(0,0,0,.4)':'#0b1512'","mc.fillStyle=lv?'rgba(0,0,0,.4)':NGON?'#110f0d':'#0b1512'")
r("ctx.strokeStyle='#0d1c18cc';ctx.strokeText(c.name","ctx.strokeStyle=NGON?'#110f0dcc':'#0d1c18cc';ctx.strokeText(c.name")

# --- un carattere solo: i titoli rimasti in Georgia passano a quello di tutta l'interfaccia
for a in("Georgia,'Times New Roman',serif",'Georgia,serif'):s=s.replace(a,'Rubik,system-ui,sans-serif')
# --- ultimi verdi scuri della vecchia interfaccia (fondi, veli, riquadri): bruno quasi nero
for a,b in(('#0b1714','#14110e'),('#2a5446','#3a2d20'),('height:100%;overflow:hidden;background:#0d1c18','height:100%;overflow:hidden;background:#110f0d')):s=s.replace(a,b)

# --- scene delle leggende: ora sono fotografie .webp anche nella sconfitta di Bettinzone (tools/resistenza.js)
s=s.replace('assets/forgia/storie/bettinzone.png','assets/forgia/storie/bettinzone.webp')
(A/'index.html').write_bytes(s.encode('utf8'))
# --- numeri e copia offline
SW=A/'sw.js';w=SW.read_text(encoding='utf8')
# nella copia offline subito solo quello che serve per cominciare (Bronzo e Ferro); il resto ci entra da solo la prima volta che si usa
L=['assets/ng/'+n for n in('edifici.webp','edifici2.webp','natura.webp','carichi.webp','campi.webp','omini.json',*[k+q+'.webp' for q in('e1','e2','m1','m2','s1','s2','p1','p2','c2') for k in('',)],*[f'omini-e{e}.json' for e in(1,2) if str(e) in J.get('om',{})],*[k+q+'.webp' for q in('uomo','donna','arciere') for k in('om-','fa-') if q not in J.get('om',{}).get('1',[])],*[k+q+(str(e) if e!=3 else '')+'.webp' for e in(1,2) for q in J.get('om',{}).get(str(e),[]) for k in('om-','fa-')])]
L+=['assets/vg/'+f.name for f in sorted([*(A/'assets/vg').glob('ng-*.webp'),*(A/'assets/vg').glob('p-?.webp')])]+['assets/nu/'+f.name for f in sorted((A/'assets/nu').glob('*.webp'))]
tolti=[f for f in re.findall(r'"(assets/ng/[^"]+)"',w) if f not in L]
for f in tolti:w=w.replace('"%s", '%f,'',1)
m=[f for f in L if '"'+f+'"' not in w]
if m:w=w.replace('"assets/mercato/icona-carretto.png"','"assets/mercato/icona-carretto.png", '+', '.join('"%s"'%f for f in m),1);assert all('"'+f+'"' in w for f in m)
for f in L:assert (A/f).exists(),f
if len(sys.argv)>4:
    b,c,n=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    s,k=re.subn(r'BETA_N=\d+','BETA_N=%d'%b,s);assert k==1;(A/'index.html').write_bytes(s.encode('utf8'))
    w,k=re.subn(r"C=P\+'\d+'","C=P+'%d'"%c,w);assert k==1
    v=json.loads((A/'version.json').read_text(encoding='utf8'));v['build']=b;v['note']=n;(A/'version.json').write_bytes(json.dumps(v,ensure_ascii=False).encode('utf8'))
SW.write_bytes(w.encode('utf8'));print('ok: %d agganci nuovi, %d file nuovi nella copia offline'%(nuovi,len(m)))
