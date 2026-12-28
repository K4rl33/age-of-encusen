"""ALPHA PIÙ LEGGERA (Carlo, 27/12/2026: «il gioco è più scattoso, va assolutamente alleggerito» e «sono le cose che se mai devono diventare trasparenti, non i villici»).
Uso: python tools/patch_leggero.py alpha
Va lanciato dopo patch_grafica.py (che riparte da una base senza grafica nuova): si può rilanciare quando si vuole. Il codice sta in tools/grafica/leggero.js e finisce
dentro il blocco VALLE GRANDE al posto di figure/terra/F.scene/F.copri/F.pezzi; qui ci sono gli agganci: shader del terreno, reti della mappa, ciclo di disegno, immagini vecchie."""
import sys,re,pathlib
R=pathlib.Path(__file__).resolve().parent;A=R.parent/sys.argv[1]
s=(A/'index.html').read_bytes().decode('utf8');nuovi=0
def r(a,b,n=1):
    """mette b al posto di a; se b c'è già non fa niente"""
    global s,nuovi
    if b in s:return
    if a not in s:sys.exit('punto non trovato: '+a[:140])
    s=s.replace(a,b,n);nuovi+=1
def fra(a,z,b,dopo=False):
    """sostituisce da a fino a z (escluso, o compreso con dopo)"""
    global s,nuovi
    if a not in s:return False
    i=s.index(a);j=s.index(z,i)+(len(z) if dopo else 0);s=s[:i]+b+s[j:];nuovi+=1;return True
s=s.replace('for(const P of[G.PG,G.PA]){gl.useProgram(P);','for(const P of[G.PG,G.PA,G.PQ]){gl.useProgram(P);')# alpha 103: c'è anche il programma dell'acqua già pronta
js=(R/'grafica'/'leggero.js').read_text(encoding='utf-8')
INI='/* LEGGERO inizio';FIN='/* LEGGERO fine */\n'
if INI in s:
    i=s.index(INI);j=s.index(FIN,i)+len(FIN);v=s[i:j];k=v.index('const ingN=');ing=v[k:v.index('/* gli alberi stanno sotto #g',k)]
    s=s[:i]+js.replace('__ING__\n',ing)+s[j:]
else:
    # shader del terreno: senza l'acqua che si muove (la disegna FA); nel quarto canale ombra d'erba e neve
    a=s.index("  if(f<.1&&ng>.5){g=rio(g,gr,f,n1,a1,a2,a3);}");z=s.index("g=mix(g,wa,S(.5-f/.03));}}\n",a);s=s[:a]+"}\n"+s[z+len("g=mix(g,wa,S(.5-f/.03));}}\n"):]
    r("uniform vec2 vp;uniform float lod,tm,px;\nvec4 N(","uniform vec2 vp,vo;uniform float lod,tm,px;\nvec4 N(")
    r("float ombra(){vec2 q=gl_FragCoord.xy/vp;","float ombra(){vec2 q=(gl_FragCoord.xy-vo)/vp;")
    r(" g*=mix(vec3(1.),ng>.5?mix(vec3(.30,.34,.44),vec3(.52,.60,.74),nv):vec3(.40,.44,.50),ombra());\n o=vec4(g,1.);}`,VO="," float omb=ombra();g*=mix(vec3(1.),ng>.5?mix(vec3(.30,.34,.44),vec3(.52,.60,.74),nv):vec3(.40,.44,.50),omb);\n o=vec4(g,clamp(.5+.5*nv-.5*omb,0.,1.));}`,VO=")
    # figure: h = numero nella tabella dt e stato (1 c'è, 2 si apre davanti a un personaggio, 3 solo ombra)
    T="int i=int(h.x+.5)*3;ivec2 j=ivec2(i%1536,i/1536);vec4 r=texelFetch(dt,j,0),t=texelFetch(dt,j+ivec2(1,0),0),d=texelFetch(dt,j+ivec2(2,0),0);"
    r("in vec2 q;in vec4 r;in vec4 t;in vec2 e;uniform vec4 cam;uniform vec2 as;uniform float ng;out vec2 uv;\nvoid main(){uv=","in vec2 q,h;uniform highp sampler2D dt;uniform vec4 cam;uniform vec2 as;uniform float ng;out vec2 uv;\nvoid main(){"+T+"vec2 e=d.zw;if(e.x<-9e3){uv=vec2(0.);gl_Position=vec4(2,2,0,1);return;}uv=")
    r("p=ng>.5?vec2(a.x+(p.x-a.x)*.95+h*1.50,a.y+h*.40):vec2(a.x+(p.x-a.x)*.9+h*.62,a.y+h*.30);","p=ng>.5?vec2(a.x+(p.x-a.x)*.95+su*1.50,a.y+su*.40):vec2(a.x+(p.x-a.x)*.9+su*.62,a.y+su*.30);")
    r("float h=a.y-p.y;if(ng>.5&&r.z>40.&&e.y<r.w*.98)h=max(h,0.);","float su=a.y-p.y;if(ng>.5&&r.z>40.&&e.y<r.w*.98)su=max(su,0.);")
    r("in vec2 q;in vec4 r;in vec4 t;in vec2 e;uniform vec4 cam;uniform vec2 as;out vec2 uv;flat out vec2 k;\nvoid main(){uv=(t.xy+q*t.zw)/as;k=e;","in vec2 q,h;uniform highp sampler2D dt;uniform vec4 cam;uniform vec2 as;out vec2 uv;flat out vec3 k;\nvoid main(){"+T+"k=vec3(d.xy,h.y);if(h.y>2.5){uv=vec2(0.);gl_Position=vec4(2,2,0,1);return;}uv=(t.xy+q*t.zw)/as;")
    r("flat in vec2 k;uniform sampler2D at;uniform float ng;out vec4 o;","flat in vec3 k;uniform sampler2D at,bu;uniform highp vec2 vp;uniform float ng,kb;out vec4 o;")
    r("o=vec4(min((c.rgb*(1.-w)+dot(c.rgb,vec3(.33333))*t*w)*k.y,c.a),c.a);}`","o=vec4(min((c.rgb*(1.-w)+dot(c.rgb,vec3(.33333))*t*w)*k.y,c.a),c.a);if(kb>.5&&k.z>1.5)o*=1.-.86*texture(bu,gl_FragCoord.xy/vp).r;}`")
    # scheda grafica: programmi in più, reti per diagonali, oggetti fermi
    r("lost:false};mapGL()}","lost:false};gl1();mapGL()}")
    r("const va=gva();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,gb());gl.bufferData(gl.ARRAY_BUFFER,vb,","const va=gva();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,G.vb=gb());gl.bufferData(gl.ARRAY_BUFFER,vb,")
    # basi vecchie (prima della 98): NV era la nebbia, non il numero dei vertici, e l'ultima fila della mappa restava scoperta
    s=s.replace("XS=new Float32Array(NV);YS=new Float32Array(NV);","XS=new Float32Array((W+1)*(H+1));YS=new Float32Array((W+1)*(H+1));")
    s=s.replace("fv[k*8+i*2]=XS[n];fv[k*8+i*2+1]=YS[n]})","const u=n%(W+1),v=n/(W+1)|0,p=(u===W)-(u===0),q=(v===H)-(v===0);fv[k*8+i*2]=XS[n]+8*(p-q);fv[k*8+i*2+1]=YS[n]+4*(p+q)})").replace("fv[k*8+i*2+1]=YS[n]+4*(p+q)});fi.set","fv[k*8+i*2+1]=YS[n]+4*(p+q)});/* sul margine la nebbia esce di qualche pixel dalla mappa: a mappa coperta non si deve vedere nemmeno il filo del terreno */fi.set")
    fra(" /* due elenchi di figure da mandare alla scheda grafica: ombre e oggetti */\n"," const vn=gva()"," const elenco=P=>({P,cam:U(P,'cam')});\n")
    r("fv[k*8+i*2+1]=YS[n]+4*(p+q)});/* sul margine la nebbia esce di qualche pixel dalla mappa: a mappa coperta non si deve vedere nemmeno il filo del terreno */fi.set([k*4,k*4+1,k*4+2,k*4,k*4+2,k*4+3],k*6)}","fv[k*8+i*2+1]=YS[n]+4*(p+q)})}/* sul margine la nebbia esce di qualche pixel dalla mappa: a mappa coperta non si deve vedere nemmeno il filo del terreno *//* in ordine di diagonale, come il terreno */for(let s=0,q=0;s<W+H-1;s++)for(let i=Math.max(0,s-H+1);i<=Math.min(W-1,s);i++,q+=6){const k=((s-i)*W+i)*4;fi.set([k,k+1,k+2,k,k+2,k+3],q)}")
    r("om:elenco(PO),og:elenco(PT)})}","om:elenco(PO),og:elenco(PT)});mapGL1(gb,gva)}")
    fra("/* risoluzione del solo terreno: scende da sola se il telefono fatica */\n","F.im=","let fl=0;\n")
    r("gl.useProgram(G.PG);gl.uniform1f(gl.getUniformLocation(G.PG,'ng'),v?1:0)};","for(const P of[G.PG,G.PA,G.PQ]){gl.useProgram(P);gl.uniform1f(gl.getUniformLocation(P,'ng'),v?1:0)}G.lo=null};")
    # che cosa cambia nel terreno
    r("gl.UNSIGNED_BYTE,I.cg||IC)}}\n","gl.UNSIGNED_BYTE,I.cg||IC);svuota()}}\n")
    r("gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,W*4,H*4,gl.RGBA,gl.UNSIGNED_BYTE,PIE)}\n","gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,W*4,H*4,gl.RGBA,gl.UNSIGNED_BYTE,PIE);sporca(-1e9,-1e9,1e9,1e9)}\n")
    r("F.gone=r=>{if(r.vg)cut[r.y*MW+r.x]=1};","F.gone=r=>{if(r.vg)cut[r.y*MW+r.x]=1;const l=CL[r.y*W+r.x];if(l)TOC.push(...l)};")
    r("function strade(){const{gl}=G,D=rdBuild();","function strade(){const{gl}=G,D=G.rdd=rdBuild();")
    fra("/* disegna un elenco di figure in un colpo solo */\n","/* strade: carica sulla scheda grafica","")
    a=s.index("const ingN=(e,x,y)=>");ing=s[a:s.index("/* gli alberi stanno sotto #g",a)]
    if not fra("function terra(sh,og){","/* ---------- oggetti sul canvas del gioco ---------- */\n",""):sys.exit('terra')
    if not fra("/* mette in L gli oggetti visibili e disegna il terreno;","/* nebbia: la disegna terra() sotto #g;",js.replace('__ING__\n',ing)):sys.exit('scene')
    fra("F.draw=o=>{const m=M0.meta[o.k];if(o.f<1)","const viva=o=>","")
    # le rocce senza tinta non hanno bisogno di essere ricolorate pixel per pixel
    r("m[0],m[1],m[2],m[3],0,0,m[2],m[3]);\n try{const d=g.getImageData(0,0,m[2],m[3])","m[0],m[1],m[2],m[3],0,0,m[2],m[3]);\n if(s||TLU[q]!==1)try{const d=g.getImageData(0,0,m[2],m[3])")
# ---- ciclo di disegno ----
r("VX.push([c[0]-f,c[1]-f/2-110,c[0]+f,c[1]+f/2+60])}","const q=[c[0]-f,c[1]-f/2-110,c[0]+f,c[1]+f/2+60];q.e=b;VX.push(q)}")
r("if(VGM)VX.push(g.k==='ruin'?[x-150,y-230,x+150,y+60]:[x-45,y-75,x+45,y+30]);","if(VGM){const q=g.k==='ruin'?[x-150,y-230,x+150,y+60]:[x-45,y-75,x+45,y+30];q.e=g;VX.push(q)}")
# la vista si ferma sui pixel veri: il terreno pronto si ricopia uno a uno, senza sfocare
r("function render(){const W=cv.width,","function render(){const s=dpr*Z,x=cam.x,y=cam.y;cam.x=Math.round(x*s)/s;cam.y=Math.round(y*s)/s;try{render0()}finally{cam.x=x;cam.y=y}}\nfunction render0(){const W=cv.width,")
r("if(VGM)VG.copri(L,VX);L.sort(depthCmp);drawShadows(L);","if(VGM)VG.copri(L,VX);L.sort(depthCmp);if(VGM)VG.apri(L);drawShadows(L);")
r("const MR=[];let li=0;for(const[,e,x,y]of L){li++;if(e.kind==='m'){const d=e.d;MR.push([li,x-d[4],y-d[5],x-d[4]+d[2],y-d[5]+d[3]])}}li=0;\n for(const[,e,x,y]of L){li++;e._li=li;const hl=",
  "/* senza WebGL: la montagna davanti a un personaggio si schiarisce, il personaggio resta pieno */const MR=[];let li=0;for(const[,e,x,y]of L){li++;e._li=li;if(e.kind==='m'){const d=e.d;MR.push([li,x-d[4],y-d[5],x-d[4]+d[2],y-d[5]+d[3],e])}}if(MR.length)for(const[,e,x,y]of L)if(e.kind==='u')for(const r of MR)if(r[0]>e._li&&x>r[1]+8&&x<r[3]-8&&y-20>r[2]&&y-20<r[4])r[5].su=1;\n for(const[,e,x,y,,pz]of L){const hl=")
r("if(e.kind==='q')VG.pezzi(e);else if(e.kind==='o'){","if(e.kind==='o'){")
r("else if(e.kind==='m'){const d=e.d;ctx.drawImage(gI('vmont'),d[0],d[1],d[2],d[3],x-d[4],y-d[5],d[2],d[3])}else if(e.kind==='r')","else if(e.kind==='m'){const d=e.d;if(e.su)ctx.globalAlpha=.5;ctx.drawImage(gI('vmont'),d[0],d[1],d[2],d[3],x-d[4],y-d[5],d[2],d[3]);ctx.globalAlpha=1}else if(e.kind==='r')")
r("else if(e.kind==='f')FG.drawP(e,x,y);else if(e.kind==='p')","else if(e.kind==='f'){VG.cur(e);FG.drawP(e,x,y);VG.cur(null)}else if(e.kind==='p')")
if 'illumina(e,lp[0]' not in s:r("else if(e.kind==='b'){twArm(e,x,y,0);drawB(e,x,y);twArm(e,x,y,1)}else drawU(e,x,y);if(hl||lt)ctx.restore()}\n","else if(e.kind==='b'){VG.cur(e);twArm(e,x,y,0);drawB(e,x,y);twArm(e,x,y,1);VG.cur(null)}else drawU(e,x,y);if(hl||lt)ctx.restore();if(pz)VG.pezzi(pz)}\n")# dalla 103 il bersaglio illuminato è di patch_truppe.py
fra(" if(MR.length)for(const[,e,x,y]of L){if(e.kind!=='u')continue;if(MR.some("," for(const u of units){if(u.type!=='hero'||!(u.cp>0))continue;","")
r("ctx.drawImage(im,x-q[0]*k,y-q[1]*k,q[2]*k,q[3]*k)},NGM=","VG.stampa(im,0,0,im.width,im.height,x-q[0]*k,y-q[1]*k,q[2]*k,q[3]*k)},NGM=")
r("const ngLd=(l,x,y,k=1)=>ctx.drawImage(l[0],l[1],l[2],l[3],l[4],","const ngLd=(l,x,y,k=1)=>VG.stampa(l[0],l[1],l[2],l[3],l[4],")
# chi è nascosto ai nemici (vicino agli alberi, o con un potere) resta pieno: lo dice un anello tratteggiato ai piedi
r("if(u.hid>now)ctx.globalAlpha=.4;if(u.tfA!=null)","if(u.hid>now){ctx.save();ctx.strokeStyle='rgba(226,232,214,.75)';ctx.lineWidth=1.3;ctx.setLineDash([3.2,3.4]);ctx.beginPath();ctx.ellipse(0,0,12.5,6.2,0,0,7);ctx.stroke();ctx.restore()}if(u.tfA!=null)")
# ---- disegni di prima: non si caricano più dove c'è la grafica nuova ----
sub=(R/'grafica'/'subito.js').read_text(encoding='utf-8');z='/* SUBITO fine */\n'
if '/* SUBITO inizio' in s:i=s.index('/* SUBITO inizio');j=s.index(z,i)+len(z);s=s[:i]+sub+s[j:]
else:r("const IMG={},LIST=[",sub+"const IMG={},LIST=[")
r("LIST=['terrain','res','vterr','vres','vmont','e1_b','e1_u_uomo','e1_u_donna','e1_u_guerriero','e1_u_arciere'];","LIST=['terrain','res','vterr','vres','vmont',...NUO?[]:['e1_b','e1_u_uomo','e1_u_donna','e1_u_guerriero','e1_u_arciere']].filter(()=>!NUO||!VG.sup());")
r("const loadEp=e=>{for(","const loadEp=e=>{if(!NGON)for(")
r("loaded++;if(loaded===LIST.length){for(const h of HSPR)","loaded++;if(!NGON&&loaded===LIST.length){for(const h of HSPR)")
s=s.replace("if(loaded<LIST.length){toast(","if(!pronti()){toast(")
if '/* CARICA inizio' not in s: r("(performance.now()-t0)/1800,loaded/LIST.length,1)","(performance.now()-t0)/1800,pronti()?1:quota(),1)") # con CARICA la schermata iniziale sta in tools/carica.js
# mentre il giocatore guarda il menu si prepara la mappa: così la partita parte subito
r("const fin=()=>{if(done)return;done=true;bi.style.width='100%';","const fin=()=>{if(done)return;done=true;if(NGON&&VG.sup())setTimeout(()=>VG.need(()=>{}),500);bi.style.width='100%';")
r("const drawEp=a=>{for(","const drawEp=a=>{if(NGON)return a;for(")
r("return s&&IMG['h_'+s]&&IMG['h_'+s].ok?'h_'+s:u.hd.base}","return s&&(NGON||IMG['h_'+s]&&IMG['h_'+s].ok)?'h_'+s:u.hd.base}")
# finché il foglio di un eroe non è arrivato si vede un soldato della sua arma
r("isSel=sel.includes(u),om=OM.ha(set,ep);","isSel=sel.includes(u),om=OM.ha(set,ep)||(NGON&&u.type==='hero'?OM.ha(u.hd.base,ep):null);")
r("const gI=n=>gV(n,IMG[n]);","const gI=n=>{if(!IMG[n])loadImg(n);return gV(n,IMG[n])};")
r("ti=VCM||MAPK!=='vg'?gI('terrain'):IMG.terrain,","ti=VGM?null:gI('terrain'),")
r("if(VCM&&IMG.vmont&&IMG.vmont.ok)for(","if(VCM&&gI('vmont')&&IMG.vmont.ok)for(")
r("im=IMG.terrain,ln=(a,c,w,s)=>","im=IMG.terrain||(loadImg('terrain'),IMG.terrain),ln=(a,c,w,s)=>")
r("if(BRI[E]||!IMG.terrain||!IMG.terrain.ok)return BRI[E];","if(!E&&!IMG.terrain)loadImg('terrain');if(BRI[E]||!E&&!IMG.terrain.ok)return BRI[E];")
r("if(!im||!im.ok)return false;const nq=ngR(r.sp,r.x,r.y);if(nq){","const nq=ngR(r.sp,r.x,r.y);if(!nq&&(!im||!im.ok))return false;if(nq){")
r("function hzImg(n){const o=HZI[n];","function hzImg(n){if(NGON)return null;const o=HZI[n];")
# mura di un'epoca non ancora arrivata: si vedono quelle nuove di un'altra epoca, mai quelle di prima
r("const im=ngE(e,'m');if(!im)return null;\n const c=TINT[k]=","const im=ngE(e,'m');if(!im){for(const q of[e-1,e+1,1,2,3,4,5,6,7]){const v=NGI['m'+q],p=v&&v.ok&&NGJ.mu[q]&&NGJ.mu[q][n],z='nm'+q+n+ow;if(!p)continue;if(TINT[z])return TINT[z];const c=TINT[z]=tintCanvas(v,p[0],p[1],p[2],p[3],players[ow].color,1);c.ng=[p[4]/2,p[5]/2,p[2]/2,p[3]/2];return c}return null}\n const c=TINT[k]=")
# la mappa chiede solo i materiali che usa
r("...['a','b','c','m-prato','m-sottobosco','m-alpeggio','m-roccia','m-greto','acqua','atlas',...(NGC?['ng-prato','ng-alpeggio','ng-greto','ng-acqua','ng-sottobosco','ng-strada','ng-atlas','ng-letto','ng-roccia','p-a','p-b','p-c']:[])].map(im)","...['a','b','c',...(NGC?['ng-prato','ng-alpeggio','ng-greto','ng-acqua','ng-sottobosco','ng-atlas','ng-letto','ng-roccia','p-a','p-b','p-c']:['m-prato','m-sottobosco','m-alpeggio','m-roccia','m-greto','acqua','atlas'])].map(im)")
r("tex(3,ns,1);tex(4,I['m-prato'],1,1);tex(5,I['m-sottobosco'],1,1);tex(6,I['m-alpeggio'],1,1);tex(7,I['m-roccia'],1,1);tex(8,I['m-greto'],1,1);tex(9,I.acqua,1,1);tex(10,I.atlas,0,1,1);","tex(3,ns,1);for(const[u,a,b]of[[4,'m-prato','ng-prato'],[5,'m-sottobosco','ng-sottobosco'],[6,'m-alpeggio','ng-alpeggio'],[7,'m-roccia','ng-roccia'],[8,'m-greto','ng-greto'],[9,'acqua','ng-acqua']])tex(u,I[NGON?b:a],1,1);tex(10,I[NGON?'ng-atlas':'atlas'],0,1,1);")
r("lost:false};gl1();mapGL()}","lost:false,tv:NGON};gl1();mapGL()}")
# fiume: le formule stanno in tools/grafica/fiume.glsl, qui si aggiornano se sono cambiate
fg=(R/'grafica'/'fiume.glsl').read_text(encoding='utf-8').strip();FZ='return mix(g,wa,S(.5-ff/.05));}';i=s.index('/* fiume: st =');j=s.index(FZ,i)+len(FZ);s=s[:i]+fg+s[j:]
# ciclo: finché non è tutto pronto il sipario copre la mappa
r("last=t;\n if(running&&!over){const dt=dtR*speed;","last=t;const att=attesa();\n if(running&&!over&&!(att&&NET.role==='local')){const dt=dtR*speed;")
if 'if(!att)render()' not in s: # in mezzo ci possono essere trTick (patch_linea.py) e il try di patch_schermo.py
    s,k=re.subn(r'(?<=[;{])render\(\)(?=;tUi\+=dtR;|\}finally\{tUi)','if(!att)render()',s);nuovi+=k
    if k!=1:sys.exit('punto non trovato: render() nel ciclo')
# ritmo dei quadri e risoluzione che si adatta
rit=(R/'grafica'/'ritmo.js').read_text(encoding='utf-8');z='/* RITMO fine */\n'
if '/* RITMO inizio' in s:i=s.index('/* RITMO inizio');j=s.index(z,i)+len(z);s=s[:i]+rit+s[j:]
else:r("function loop(t){requestAnimationFrame(loop);sndTick();",rit+"function loop(t){requestAnimationFrame(loop);if(!RIT.vai(t))return;sndTick();")
r("cam={x:0,y:0},Z=1,dpr=1,","cam={x:0,y:0},Z=1,dpr=1,QR=1,")
r("function resize(){dpr=Math.min(2,window.devicePixelRatio||1);","function resize(){dpr=Math.min(2,window.devicePixelRatio||1)*QR;")
# copia per giocare senza rete: solo i disegni che servono (terrain resta: ci si dipinge il ponte dell'età del Bronzo)
w=(A/'sw.js').read_text(encoding='utf8');w2=re.sub(r'"assets/(?:e\d_[^"]+|h_[^"]+|res|vmont|vres|vterr|vg/m-[a-z]+|vg/atlas|vg/acqua|vg/ng-strada)(?:\.webp)?", ','',w)
if w2!=w:(A/'sw.js').write_bytes(w2.encode('utf8'))
(A/'index.html').write_bytes(s.encode('utf8'));print('leggero:',nuovi,'agganci nuovi')
