#!/usr/bin/env python3
"""Strade costruibili e piazze.
Uso: python tools/patch_strade.py <cartella canale>   (dopo patch_schieramenti.py; i materiali con tools/prep_strade.py)
Il codice sta in tools/strade.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci.
Tocca anche tools/vg.js, tools/mura.js, tools/piazza.js, tools/tocchi.js e tools/recupero.js (tools/ponti.js sa già dei ponti nati dalle strade), così rilanciando i loro script i ganci restano."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
rd=lambda f:io.open(f,encoding='utf-8',newline='').read()
def wr(f,t):io.open(f,'w',encoding='utf-8',newline='').write(t)
s=rd(p);JS=rd(os.path.join(H,'strade.js')).strip()
if '/* STRADE inizio' in s:
    s=re.sub(r'/\* STRADE inizio.*?/\* STRADE fine \*/',lambda m:JS,s,flags=re.S);wr(p,s);print('blocco aggiornato');sys.exit()
F={}
def r(a,b,src=None,n=1):
    """sostituisce nel gioco e, se il pezzo viene da un file di tools, anche lì"""
    global s
    if s.count(a)!=n:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:100]))
    s=s.replace(a,b)
    if src:
        f=os.path.join(H,src);t=F.get(f) or rd(f)
        if b not in t:
            if t.count(a)!=n:sys.exit('%s: gancio trovato %d volte: %s'%(src,t.count(a),a[:80]))
            t=t.replace(a,b)
        F[f]=t
r('/* RAPIDI inizio',JS+'\n/* RAPIDI inizio')
r(" wall:{name:'Mura',size:1,"," road:{name:'Strada',size:1,hp:1,cost:{stone:2},time:1,walk:true,sight:0,H:2},\n wall:{name:'Mura',size:1,")
# --- logica
r("function genMap(){\n T=new Uint8Array(N);","function genMap(){\n rdReset();T=new Uint8Array(N);")
r("return Math.max(dx,dy)+.414*Math.min(dx,dy)};\n const hf=[]","return HF*(Math.max(dx,dy)+.414*Math.min(dx,dy))};\n const hf=[]")
r("{const vg=MAPK==='vg';const sx=Math.max(0","{const vg=MAPK==='vg',HF=rdHf();const sx=Math.max(0")
r("(di&&dj?1.414:1)*(vg&&VG.wood(ni,nj)?1.8:1)","(di&&dj?1.414:1)*rdCost(nk,ni,nj,vg)")
r("*dt*(u.gv&&u.st==='move'?u.gv:1)","*dt*rdSpd(u)*(u.gv&&u.st==='move'?u.gv:1)")
r(" case 'trade':updTrade(u,dt);break;"," case 'trade':updTrade(u,dt);break;\n case 'road':rdWork(u,dt,p);break;")
r("act=u.st==='build'||u.st==='repair'?'costruisce'","act=u.st==='build'||u.st==='repair'||u.st==='road'?'costruisce'")
r("blds.push(b);\n for(let j=y;j<y+s;j++)for(let i=x;i<x+s;i++)bAt[j*MW+i]=b;","blds.push(b);\n for(let j=y;j<y+s;j++)for(let i=x;i<x+s;i++)bAt[j*MW+i]=b;rdUnder(b);")
r("b.x=x;b.y=y;for(let j=y;j<y+b.h;j++)for(let i=x;i<x+b.w;i++)bAt[j*MW+i]=b;","b.x=x;b.y=y;for(let j=y;j<y+b.h;j++)for(let i=x;i<x+b.w;i++)bAt[j*MW+i]=b;rdUnder(b);")
r("NET.role==='guest')return;for(const b of blds)if(b.ow===p.id)takeB(b,by)}","NET.role==='guest')return;rdTake(p.id,by);for(const b of blds)if(b.ow===p.id)takeB(b,by)}",'conquista.js')
r("else if(isHum(p.id))abTick(p)}","else if(isHum(p.id)){abTick(p);rdTick(p)}}")
r(" case 'ability':{const h=us.find("," case 'road':return rdCmd(cmd,us,p,o);\n case 'ability':{const h=us.find(")
# --- ponti nati dalle strade: poi si torna alla strada; sul ponte sopra un guado si va svelti
r("function afterBuild(u,b){if(u.st!=='build'","function afterBuild(u,b){if(b.rd&&u.st==='build'&&rdNext(u)>=0){u.ab=0;rdGo(u);return}if(u.st!=='build'",'tocchi.js')
r('*(T[(u.y|0)*MW+(u.x|0)]===FD?.5:1)','*(T[(u.y|0)*MW+(u.x|0)]===FD&&!brOn((u.y|0)*MW+(u.x|0))?.5:1)')
r("if(e.kind==='u'&&T[(e.y|0)*MW+(e.x|0)]===FD)a*=1.25","if(e.kind==='u'&&T[(e.y|0)*MW+(e.x|0)]===FD&&!brOn((e.y|0)*MW+(e.x|0)))a*=1.25")
r("Un villico fermato con «Fermi» resta dov'è.</p>",'Un villico fermato con «Fermi» resta dov\'è.</p>\n <p class="help"><b>Strade:</b> tocca un villico, poi «Strada», e trascina il dito. Ci passano più veloci solo i tuoi, carretti compresi, e l\'aspetto cambia con l\'epoca. Strade affiancate diventano una piazza. Se la strada passa sul fiume, quel tratto diventa da solo un ponte (costa di più). «Togli» le cancella, «Fatto» chiude.</p>')
# --- salvataggio e rete
r("FG:FG.snap(),RZ:RZ.snap()};","FG:FG.snap(),RZ:RZ.snap(),RD:rdPack()};")
r(" decals=s.DC||[];M=s.M||{};"," rdUnpack(s.RD||[]);decals=s.DC||[];M=s.M||{};")
r(" const rgi=full||!c?0:(c.rgi||0);"," if(full||!c||c.rdv!==rdV){s.RD=rdPack();if(c)c.rdv=rdV}\n const rgi=full||!c?0:(c.rgi||0);")
r(" if(s.RK){const K=new Set(s.RK);"," if(s.RD)rdUnpack(s.RD);\n if(s.RK){const K=new Set(s.RK);")
r("\nconst NV=2;","\nconst NV=3;",'recupero.js')
# --- tracciare
r("function wallGhost(){if(placing!=='wall'){","function wallGhost(){if(placing==='road'){rdGhost();return}if(placing!=='wall'){",'mura.js')
r("function wallFinish(){","function wallFinish(){if(placing==='road'){rdFinish();return}",'mura.js')
r("toast('Ora tocca dove finiscono le mura')","toast(placing==='road'?'Ora tocca dove finisce':'Ora tocca dove finiscono le mura')",'mura.js')
r("\n if(placing==='wall')wallGhost();","\n if(placing==='wall'||placing==='road')wallGhost();")
r("(!!placing&&placing!=='wall')","(!!placing&&placing!=='wall'&&placing!=='road')",'piazza.js')
r("function ghBtns(p){","function ghBtns(p){if(placing==='road')return rdBtns();",'piazza.js')
r("wall:placing==='wall'&&e.button!==1}","wall:(placing==='wall'||placing==='road')&&e.button!==1}")
r("if(WD&&WD.fix&&placing==='wall')","if(WD&&WD.fix&&(placing==='wall'||placing==='road'))")
r("placing=t;WD=null;if(t==='wall'){","placing=t;WD=null;if(t==='road')rdStart();else if(t==='wall'){")
r(" else if(a==='gate'){issue({c:'gate',b:e.id})}"," else if(a==='rdx'){rdE=!rdE;WD=null}\n else if(a==='gate'){issue({c:'gate',b:e.id})}")
r("{brBtn(btns,p);mkBuildBtn(btns,p)}","{brBtn(btns,p);mkBuildBtn(btns,p);rdBtn(btns,p)}")
# --- disegno sulla mappa vecchia; picchetti su tutte e due
r(" brDraw(vx0,vy0,vx1,vy1);\n const VX=[];"," if(!VGM)rdDraw(vx0,vy0,vx1,vy1);brDraw(vx0,vy0,vx1,vy1);\n const VX=[];rdMarks(vx0,vy0,vx1,vy1,VGM?VX:null);")
# --- disegno nel terreno della mappa grande (shader): 14 = forma, 15 = materiali
r("uniform sampler2D A,B,C,NN,m0,m1,m2,m3,m4,wt,om;","uniform sampler2D A,B,C,NN,m0,m1,m2,m3,m4,wt,om,RM;uniform highp sampler2DArray RA;uniform float ron;",'vg.js')
r(" g=pow(clamp(g,0.,1.),vec3(.9))*1.03;"," /* strade: q.r e q.g = distanza dal bordo di strada e piazza, b = epoca, a = strada in testa a un ponte; f = distanza dall'acqua: la strada si ferma prima del greto (tools/strade.js) */\n if(ron>.5){vec4 q=texture(RM,uv/vec2(192.,128.));vec2 tu=uv/4.,tx=dFdx(tu),ty=dFdy(tu);int e=int(texelFetch(RM,ivec2(uv*8.),0).b*255.+.5);if(e>0&&max(q.r,q.g)>.01){\n  float s=.5-q.r,pz=.5-q.g,nz=(fine*.30+n1*.35)*(e==1?.42:e==2?.30:.07),d=max(min(s,pz),min((.84-f)*.6,.5-q.a))+nz,aw=max(.045,length(fwidth(uv))*.7),L=e==1?0.:e==2?1.:e==3?2.:e<6?3.:4.,LP=e==1?0.:e==2?1.:e<6?5.:6.,hw=e==5?.36:e>6?.39:.36;\n  vec3 c=textureGrad(RA,vec3(tu,pz<.01?LP:L),tx,ty).rgb;if(e>4&&pz>.01)c=mix(c,c*.3+vec3(.675,.643,.588)*.62,S((.065-abs(s+hw-.18))/.02));if(e>2)c*=1.-.2*S((d+.07)/.03);\n  c*=(1.+(a.r*255./255.-.498))*(1.+a1.a*.12);g=mix(g,vec3(.36,.29,.17)*(1.+fine*.5),S((.13+nz-d)/.17)*.55);g=mix(g,c,S(.5-d/aw));}}\n g=pow(clamp(g,0.,1.),vec3(.9))*1.03;",'vg.js')
r("gl.uniform1i(U(PG,'om'),11);","gl.uniform1i(U(PG,'om'),11);gl.uniform1i(U(PG,'RM'),14);gl.uniform1i(U(PG,'RA'),15);",'vg.js')
r("['cam','lod','tm','vp','px'].map","['cam','lod','tm','vp','px','ron'].map",'vg.js')
r("const TLU=[.94,1.05,1,.97,1.06];","""/* strade: carica sulla scheda grafica la forma (solo i pezzi cambiati) e, la prima volta, i materiali */
function strade(){const{gl}=G,D=rdBuild();if(!rdM){G.rdm=null;return 0}if(!rdPix())return 0;gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
 if(!G.rda){G.rda=gl.createTexture();gl.activeTexture(gl.TEXTURE15);gl.bindTexture(gl.TEXTURE_2D_ARRAY,G.rda);gl.texImage3D(gl.TEXTURE_2D_ARRAY,0,gl.RGBA8,512,512,7,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(rdPix().buffer));gl.generateMipmap(gl.TEXTURE_2D_ARRAY);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);const x=gl.getExtension('EXT_texture_filter_anisotropic');if(x)gl.texParameterf(gl.TEXTURE_2D_ARRAY,x.TEXTURE_MAX_ANISOTROPY_EXT,4)}
 gl.activeTexture(gl.TEXTURE14);const w=W*RDQ,h=H*RDQ;if(G.rdm!==rdM){if(!G.rdt){G.rdt=gl.createTexture()}gl.bindTexture(gl.TEXTURE_2D,G.rdt);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,rdM);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);G.rdm=rdM}
 else if(D.length){gl.pixelStorei(gl.UNPACK_ROW_LENGTH,w);for(const[x,y,a,b]of D){gl.pixelStorei(gl.UNPACK_SKIP_PIXELS,x*RDQ);gl.pixelStorei(gl.UNPACK_SKIP_ROWS,y*RDQ);gl.texSubImage2D(gl.TEXTURE_2D,0,x*RDQ,y*RDQ,a*RDQ,b*RDQ,gl.RGBA,gl.UNSIGNED_BYTE,rdM)}gl.pixelStorei(gl.UNPACK_ROW_LENGTH,0);gl.pixelStorei(gl.UNPACK_SKIP_PIXELS,0);gl.pixelStorei(gl.UNPACK_SKIP_ROWS,0)}
 return 1}
const TLU=[.94,1.05,1,.97,1.06];""",'vg.js')
r("gl.useProgram(G.PG);gl.uniform2f(u.vp,w,h);","const rdy=strade();gl.useProgram(G.PG);gl.uniform1f(u.ron,rdy);gl.uniform2f(u.vp,w,h);",'vg.js')
r("else if(r&&!r.vg)return false;return!bAt[o.c]};","else if(r&&!r.vg)return false;return!bAt[o.c]&&!rdOn(o.c)};",'vg.js')
# --- guida e stile
r(" <li><b>Attacca.</b>"," <li><b>Costruisci strade.</b> Con un villico selezionato tocca «Strada» e trascina: le tue persone e i tuoi carretti ci vanno più svelti. Cambia aspetto a ogni epoca e più strade affiancate diventano una piazza.</li>\n <li><b>Attacca.</b>")
CSS="#panel .r2:has([data-a=\"b:road\"]){display:grid;grid-column:1/-1;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:3px}#panel .r2:has([data-a=\"b:road\"])>*{grid-column:auto!important}\n"
r("#fgHud,#rzHud{bottom:calc(var(--pl,0px) + 32px)}\n",CSS+"#fgHud,#rzHud{bottom:calc(var(--pl,0px) + 32px)}\n",'basso.css')
r("window.__dbg={vg:()=>VG,","window.__dbg={vg:()=>VG,rd:()=>({O:rdO,P:rdP,U:rdU,C:rdC,line:(a,b)=>rdLine(a,b),ok:(i,j)=>rdOk(i,j,ME),pack:rdPack,save:()=>snapState(),load:q=>loadState(q),build:rdBuild}),")
wr(p,s)
for f,t in F.items():wr(f,t)
print('ganci e blocco inseriti')
