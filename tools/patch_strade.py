#!/usr/bin/env python3
"""Strade costruibili e piazze.
Uso: python tools/patch_strade.py <cartella canale>   (dopo patch_schieramenti.py; i materiali con tools/prep_astra.py)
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
r("Un villico fermato con «Fermi» resta dov'è.</p>",'Un villico fermato con «Fermi» resta dov\'è.</p>\n <p class="help"><b>Strade:</b> tocca un villico, poi «Strada», e trascina il dito. Ci passano più veloci solo i tuoi, carretti compresi, e l\'aspetto cambia con l\'epoca. Strade affiancate diventano una piazza. Se la strada passa sul fiume, quel tratto diventa da solo un ponte (costa di più). Un tracciato alla volta: per farne un altro tocca di nuovo «Strada». Per cancellarne un tratto: «Strada», poi «Togli».</p>')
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
r("uniform sampler2D A,B,C,NN,m0,m1,m2,m3,m4,wt,om;","uniform sampler2D A,B,C,NN,m0,m1,m2,m3,m4,wt,om,RM;uniform highp sampler2DArray RA;uniform float ron;uniform int rs[8];",'vg.js')
r("""void main(){
 vec4 a1=N(w,120.,1.)""","""/* strade: il materiale di ogni epoca è un foglio di 24x24 caselle (Astra, tools/prep_astra.py), steso nel mondo: continua uguale dalla strada alla piazza. rs = strato di RA per epoca, -1 se non è ancora caricato */
vec3 prova(vec3 g,float d,float aw,int pr){vec3 l=pr>1?vec3(.95,.30,.20):vec3(1.,.90,.66);g=mix(g,l,S(.5-d/aw)*(pr>1?.45:.15));return mix(g,l,S(1.-abs(d)/max(.05,aw*1.1))*.9);}
vec3 rdM(vec2 u,int e){return textureGrad(RA,vec3(u/24.,float(rs[e])),dFdx(u)/24.,dFdy(u)/24.).rgb;}
void main(){
 vec4 a1=N(w,120.,1.)""",'vg.js')
r(" g=pow(clamp(g,0.,1.),vec3(.9))*1.03;"," /* strade: q.r e q.g = distanza dal bordo di strada e piazza, b = epoca, a = strada in testa a un ponte; f = distanza dall'acqua: la strada si ferma prima del greto (tools/strade.js) */\n if(ron>.5){vec4 q=texture(RM,uv/vec2(192.,128.));int e=int(texelFetch(RM,ivec2(uv*8.),0).b*255.+.5),pr=e/8;e-=pr*8;if(e>0&&rs[e]>=0&&max(q.r,q.g)>.01){\n  float nz=(fine*.30+n1*.35)*(e==1?.42:e==2?.30:.07),d=max(min(.5-q.r,.5-q.g),min((.84-f)*.6,.5-q.a))+nz,aw=max(.045,length(fwidth(uv))*.7);\n  vec3 c=rdM(uv,e);if(e>2)c*=1.-.2*S((d+.07)/.03);\n  c*=(1.+(a.r*255./255.-.498))*(1.+a1.a*.12)*(1.+n1*.10);g=mix(g,vec3(.36,.29,.17)*(1.+fine*.5),S((.13+nz-d)/.17)*.55);g=mix(g,c,S(.5-d/aw));if(pr>0)g=prova(g,max(min(.5-q.r,.5-q.g),min((.84-f)*1.8,(.5-q.a)*3.)),aw,pr);}}\n g=pow(clamp(g,0.,1.),vec3(.9))*1.03;",'vg.js')
r("gl.uniform1i(U(PG,'om'),11);","gl.uniform1i(U(PG,'om'),11);gl.uniform1i(U(PG,'RM'),14);gl.uniform1i(U(PG,'RA'),15);",'vg.js')
r("['cam','lod','tm','vp','px'].map","['cam','lod','tm','vp','px','ron','rs'].map",'vg.js')
r("const TLU=[.94,1.05,1,.97,1.06];","""/* strade: carica sulla scheda grafica la forma (solo i pezzi cambiati) e i materiali delle epoche che hanno strade */
const RDL=new Int32Array(8);
function strade(){const{gl}=G,D=rdBuild();if(!rdM){G.rdm=null;return 0}gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
 /* prima la forma, sempre: i pezzi cambiati arrivano una volta sola, anche quando il materiale non è ancora pronto */
 gl.activeTexture(gl.TEXTURE14);const w=W*RDQ,h=H*RDQ;if(G.rdm!==rdM){if(!G.rdt){G.rdt=gl.createTexture()}gl.bindTexture(gl.TEXTURE_2D,G.rdt);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,rdM);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);G.rdm=rdM}
 else if(D.length){gl.pixelStorei(gl.UNPACK_ROW_LENGTH,w);for(const[x,y,a,b]of D){gl.pixelStorei(gl.UNPACK_SKIP_PIXELS,x*RDQ);gl.pixelStorei(gl.UNPACK_SKIP_ROWS,y*RDQ);gl.texSubImage2D(gl.TEXTURE_2D,0,x*RDQ,y*RDQ,a*RDQ,b*RDQ,gl.RGBA,gl.UNSIGNED_BYTE,rdM)}gl.pixelStorei(gl.UNPACK_ROW_LENGTH,0);gl.pixelStorei(gl.UNPACK_SKIP_PIXELS,0);gl.pixelStorei(gl.UNPACK_SKIP_ROWS,0)}
 /* materiale di ognuno: quello della sua epoca o, finché l'immagine non è arrivata, l'ultimo che si vedeva; intanto si chiede già quello dell'epoca dopo */
 const L=[...new Set(players.filter(p=>rdC[p.id]>0||p.id===ME&&placing==='road').map(p=>{rdIm(p.age);return rdMo(p.age)}).filter(l=>l))].sort(),k=L.join();
 if(L.length&&G.rdk!==k){G.rdk=k;if(G.rda)gl.deleteTexture(G.rda);G.rda=gl.createTexture();gl.activeTexture(gl.TEXTURE15);const A=gl.TEXTURE_2D_ARRAY;gl.bindTexture(A,G.rda);gl.texStorage3D(A,11,gl.RGBA8,1536,1536,L.length);L.forEach((l,n)=>gl.texSubImage3D(A,0,0,0,n,1536,1536,1,gl.RGBA,gl.UNSIGNED_BYTE,rdIm(l)));gl.generateMipmap(A);gl.texParameteri(A,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);const x=gl.getExtension('EXT_texture_filter_anisotropic');if(x)gl.texParameterf(A,x.TEXTURE_MAX_ANISOTROPY_EXT,4)}
 for(let e=1;e<8;e++)RDL[e]=L.indexOf(rdMo(e));
 const e=players[ME]?players[ME].age:0;if(rdC[ME]>0&&e<7&&rdPr(rdArt(e)))rdIm(e+1);
 return L.length?1:0}
const TLU=[.94,1.05,1,.97,1.06];""",'vg.js')
r("gl.useProgram(G.PG);gl.uniform2f(u.vp,w,h);","const rdy=strade();gl.useProgram(G.PG);gl.uniform1f(u.ron,rdy);gl.uniform1iv(u.rs,RDL);gl.uniform2f(u.vp,w,h);",'vg.js')
r("else if(r&&!r.vg)return false;return!bAt[o.c]};","else if(r&&!r.vg)return false;return!bAt[o.c]&&!rdVe(o.c)};",'vg.js')
# --- guida e stile
r(" <li><b>Attacca.</b>"," <li><b>Costruisci strade.</b> Con un villico selezionato tocca «Strada» e dipingila col dito; quando ti piace, un tocco sulla strada la costruisce. Le tue persone e i tuoi carretti ci vanno più svelti. Cambia aspetto a ogni epoca e più strade affiancate diventano una piazza: con «Largo» il pennello è di tre caselle.</li>\n <li><b>Attacca.</b>")
CSS="#panel .r2:has([data-a=\"b:road\"]){display:grid;grid-column:1/-1;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:3px}#panel .r2:has([data-a=\"b:road\"])>*{grid-column:auto!important}\n"
r("#fgHud,#rzHud{bottom:calc(var(--pl,0px) + 32px)}\n",CSS+"#fgHud,#rzHud{bottom:calc(var(--pl,0px) + 32px)}\n",'basso.css')
r("window.__dbg={vg:()=>VG,","window.__dbg={vg:()=>VG,rd:()=>({O:rdO,P:rdP,U:rdU,C:rdC,line:(a,b)=>rdLine(a,b),ok:(i,j)=>rdOk(i,j,ME),pack:rdPack,save:()=>snapState(),load:q=>loadState(q),build:rdBuild}),")
wr(p,s)
for f,t in F.items():wr(f,t)
print('ganci e blocco inseriti')
