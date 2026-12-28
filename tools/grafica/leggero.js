/* LEGGERO inizio — disegno della mappa senza rifare ogni volta tutto (Carlo, 27/12/2026: «il gioco è più scattoso, va assolutamente alleggerito»). Blocco gestito da tools/patch_leggero.py: modifica tools/grafica/leggero.js e rilancia lo script, dopo patch_grafica.py.
   Il terreno è uguale finché non cambia qualcosa: si disegna una volta sola, a piastrelle di TL pixel, e si tiene pronto; a ogni quadro si ricopia. L'erba bassa sta dentro le piastrelle. Si muove solo l'acqua (FA), disegnata sopra e solo dove c'è il fiume.
   Con lo zoom la copia vecchia si allarga o si stringe, poi le piastrelle della misura nuova arrivano poche alla volta (BUD); dove manca tutto si vede per un attimo una copia piccola (G.lar).
   Alberi, cespugli e rocce (LO) stanno già sulla scheda grafica, come l'erba (BO), in una tabella: a ogni quadro si manda solo l'elenco di chi si vede, numero e stato (st: 0 non c'è, 1 c'è, 2 c'è ma si apre davanti a un personaggio, 3 solo l'ombra perché l'albero è scelto e sta su #g).
   Regola di Carlo (27/12): un personaggio non diventa mai trasparente; si apre in modo morbido la cosa che gli sta davanti, solo attorno a lui. */
/* l'acqua da sola: stesse formule di FS, colore già moltiplicato per quanto copre */
const FA=FS.slice(0,FS.indexOf('void main')).replace('return mix(g,wa,S(.5-ff/.05));','wK=S(.5-ff/.05);return wa;').replace('float mk;','float mk,wK;').replace(/float ombra\(\)\{.*\}\n/,'uniform float oz;float ombra(){return texture(om,gl_FragCoord.xy/vp).r*oz;}\n')+`void main(){
 vec4 a1=N(w,120.,1.),a2=N(w,40.,2.),a3=N(w,12.,3.),nn=a1*.7+a2*.45+a3*.2;float n1=nn.r,f=texture(A,(uv+nn.rg*.16)/MD).g*2.55-1.;
 if(ng>.5){float gu=S((texture(C,uv/MD).g+n1*.25-.30)*2.4);f=mix(f,max(f,min(.07,-.09+a2.r*1.0+a3.g*.55)),gu);}
 if(f>=.1){o=vec4(0.);return;}
 mk=S((N(w,170.,6.).r+a2.b*.4)*3.+.5);vec3 gr=T(m4),wa;float k,dk=1.;
 if(ng>.5){wa=rio(vec3(0.),gr,f,n1,a1,a2,a3);k=wK;}else{float dp=S(-f/.55);wa=texture(wt,uv/2.+vec2(tm*.012,0.)).rgb*(1.12-.30*dp)+vec3(.04,.08,.03)*(1.-dp);
  vec3 gb=gr*.62+vec3(0.,.10,.133);wa=mix(wa,gb,(1.-S(-f/.2))*.55);float gu=texture(C,uv/MD).g;wa=mix(wa,gr*.8+vec3(.016,.08,.086),S(gu+n1*.6)*(.62+.3*S(a3.a*5.)));
  vec2 q=vec2(w.x+w.y*.6-tm*26.,w.y*1.3-w.x*.25);float fl=N(q,26.,12.).r+N(q,8.,13.).r*.6;
  float fo=S((fl-.40)/.1)*.5+S(1.-abs(f+.05)/.035)*S((N(w+vec2(tm*4.,0.),22.,14.).r+.12)*5.)*.75;wa=mix(wa,vec3(.84,.91,.91),clamp(fo,0.,1.)*.8);dk=1.-.38*S(1.-abs(f-.015)/.05)*.8;k=S(.5-f/.03);}
 wa=pow(clamp(wa,0.,1.),vec3(.9))*1.03;if(ng>.5){float L=dot(wa,vec3(.3,.59,.11));wa=mix(vec3(L),wa,.98)*vec3(1.,.98,.975);
  vec2 v=vec2(dot(w,vec2(.966,.259)),dot(w,vec2(-.259,.966)));float t=texture(NN,vec2(v.x/420.,v.y/88.)/64.+.37).r-.5+(texture(NN,vec2(v.x/150.,v.y/40.)/64.+.11).r-.5)*.35;wa*=mix(vec3(1.),vec3(.66,.70,.80),S((t-.02)*7.)*.62);}
 wa*=mix(vec3(1.),ng>.5?vec3(.30,.34,.44):vec3(.40,.44,.50),ombra());o=vec4(wa*k,1.-dk*(1.-k));}`;
/* copia pronta del terreno sotto l'ombra di alberi e rocce. Nel quarto canale: sotto la metà = ombra d'erba già data (non si scurisce due volte), sopra = neve, che ha l'ombra più chiara */
const VC=`#version 300 es
in vec2 q;in vec4 r;uniform vec4 cam,mu;out vec2 uv;void main(){vec2 p=r.xy+q*r.zw;uv=(p-mu.xy)*mu.zw;gl_Position=vec4((p-cam.xy)*cam.zw,0,1);}`,FC=`#version 300 es
precision highp float;in vec2 uv;uniform sampler2D ca,om;uniform vec2 vp;uniform float ng;out vec4 o;
void main(){vec4 c=texture(ca,uv);float s=texture(om,gl_FragCoord.xy/vp).r;
 float nv=max(0.,c.a*2.-1.),e=max(0.,1.-c.a*2.);vec3 D=ng>.5?mix(vec3(.30,.34,.44),vec3(.52,.60,.74),nv):vec3(.40,.44,.50);o=vec4(c.rgb*mix(vec3(1.),D,max(s,e))/mix(vec3(1.),D,e),1.);}`,
/* ombre sfumate, una volta sola e a mezza misura */
VS1=`#version 300 es
in vec2 q;out vec2 uv;void main(){uv=q;gl_Position=vec4(q*2.-1.,0,1);}`,FS1=`#version 300 es
precision highp float;in vec2 uv;uniform sampler2D om;uniform vec2 d;out vec4 o;void main(){o=vec4((texture(om,uv).r*2.+texture(om,uv+d).r+texture(om,uv-d).r+texture(om,uv+vec2(d.x,-d.y)).r+texture(om,uv+vec2(-d.x,d.y)).r)/6.);}`,
/* buchi morbidi attorno ai personaggi coperti */
VE=`#version 300 es
in vec2 q;in vec4 r;in float k;uniform vec4 cam;out vec2 p;out float f;void main(){p=q*2.-1.;f=k;gl_Position=vec4((r.xy+p*r.zw-cam.xy)*cam.zw,0,1);}`,FE=`#version 300 es
precision mediump float;in vec2 p;in float f;out vec4 o;void main(){o=vec4(f*(1.-smoothstep(.38,1.,length(p))));}`;
/* l'acqua già pronta: due copie (q0, q1) dello stesso pezzo di fiume in due momenti vicini, mescolate col peso della loro fila (pe; meno di zero = fila non pronta). L'ombra degli alberi si dà qui */
const FQ=`#version 300 es
precision highp float;uniform sampler2D q0,q1,om;uniform vec2 vp,og,qs;uniform float ng,pe[40];out vec4 o;
void main(){vec2 g=vec2(gl_FragCoord.x,vp.y-gl_FragCoord.y)+og;float m=pe[int(mod(floor(g.y/128.),qs.y/128.)+.5)];if(m<0.){o=vec4(0.);return;}
 vec4 c=mix(texture(q0,g/qs),texture(q1,g/qs),m);o=vec4(c.rgb*mix(vec3(1.),ng>.5?vec3(.30,.34,.44):vec3(.40,.44,.50),texture(om,gl_FragCoord.xy/vp).r),c.a);}`;
const TL=128,resto=(a,b)=>((a%b)+b)%b,gruppo=u=>({A:[],st:new Uint8Array(0),l:new Uint16Array(0),d:null,n:0,a:0,b:0,u}),DLA=1536;
let LO=gruppo(25),BO=gruppo(26),CL=[],SV=0,BUD=10,NVv=null,giroS=0,sI0=0,sI1=0,TOC=[],FLAG=new Set(),FUO=new Set(),BU=[];const PIC=new Map();
/* il primo oggetto di un gruppo che sta a t o più avanti */
const primoL=(A,t)=>{let a=0,b=A.length;while(a<b){const m=a+b>>1;if(A[m].t<t)a=m+1;else b=m}return a},
/* quali oggetti del gruppo possono toccare l'altezza da y0 a y1 */
fascia=(g,y0,y1)=>[primoL(g.A,(y0-g.b-M0.oy)/24),primoL(g.A,(y1+g.a-M0.oy)/24+.01)];
/* divide gli oggetti: l'erba lontana dall'acqua va nelle piastrelle, il resto è vivo. Si fa a ogni mappa nuova */
function prepara(){const{gl}=G;LO=gruppo(25);BO=gruppo(26);CL=new Array(W*H);for(const o of O){o.on=0;o.fuori=0;const g=o.bg&&NGON&&!G.fa(o.x-.45,o.y-.45)&&!G.fa(o.x+.2,o.y+.2)?BO:LO;o.j=g.A.length;g.A.push(o);if(g===LO)(CL[o.c]||(CL[o.c]=[])).push(o)}
 for(const g of[LO,BO]){const n=g.A.length,al=Math.max(1,Math.ceil(n*3/DLA)),d=new Float32Array(DLA*al*4);for(let i=0,k=0;i<n;i++,k+=12){const o=g.A[i],a=M0.meta[o.k],nr=NGON&&NGJ.atlas[M0.keys[o.k]],om=!o.ro||o.ng&&!o.ns||NGON&&o.nu,y=24*o.t+M0.oy;g.a=Math.max(g.a,y-o.py);g.b=Math.max(g.b,o.py+o.h-y);
   d[k]=o.px;d[k+1]=o.py;d[k+2]=o.w;d[k+3]=o.h;d[k+4]=a[0];d[k+5]=a[1];d[k+6]=a[2];d[k+7]=a[3];d[k+8]=o.ro&&!nr?(o.q-2)/2*.75:0;d[k+9]=o.ro&&!nr?TLU[o.q]:1;d[k+10]=om?o.ax:-9999;d[k+11]=o.ay}
  g.d=d;g.st=new Uint8Array(n);g.l=new Uint16Array(n*2);if(!G['g'+g.u])G['g'+g.u]=gl.createTexture();gl.activeTexture(gl.TEXTURE0+g.u);gl.bindTexture(gl.TEXTURE_2D,G['g'+g.u]);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,DLA,al,0,gl.RGBA,gl.FLOAT,d);for(const q of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,q,gl.NEAREST)}
 G.lo=O;G.lov=NGON;sI0=sI1=0;SV++;TOC=[];FLAG.clear();FUO.clear();PIC.clear();if(NGON)for(const k of new Set(LO.A.map(o=>o.k)))if(M0.meta[k][2]>1&&!M0.rocce[k])ritaglio(k);svuota()}
/* figure da disegnare su #g: ognuna nella sua tela, perché leggerle dal foglio intero costa troppo */
function ritaglio(k){let c=PIC.get(k);if(c)return c;const m=M0.meta[k];c=document.createElement('canvas');c.width=m[2];c.height=m[3];c.getContext('2d').drawImage(NGON?I['ng-atlas']:I.atlas,m[0],m[1],m[2],m[3],0,0,m[2],m[3]);PIC.set(k,c);return c}
/* elenco di chi si vede nel riquadro di mondo x0,y0-x1,y1, fra gli oggetti da i0 a i1 (v = stato di ognuno) */
const elenca=(g,i0,i1,x0,y0,x1,y1,v)=>{const d=g.d;let n=0;for(let i=i0,k=i0*12;i<i1;i++,k+=12){if(d[k]>x1||d[k+1]>y1||d[k]+d[k+2]+d[k+3]*1.6<x0||d[k+1]+d[k+3]*1.45<y0)continue;const z=v(i);if(z){g.l[n++]=i;g.l[n++]=z}}g.n=n>>1};
/* chi c'è: si ricontrolla a giro (tutti in sei quadri), subito chi entra nella vista o ha qualcosa di nuovo accanto */
function stati(i0,i1){const{A,st}=LO;const ve=i=>{const o=A[i],c=vis[o.c]&&viva(o)?1:0,v=!c?0:o.fuori?3:FLAG.has(o)?2:1,n=c&&!o.fuori?1:0;if(o.on!==n){o.on=n;SV++}st[i]=v};
 for(let i=i0;i<i1;i++)if(i<sI0||i>=sI1)ve(i);for(let i=i0+giroS;i<i1;i+=6)ve(i);giroS=(giroS+1)%6;for(const o of FLAG)ve(o.j);for(const o of TOC)if(o.j<A.length&&A[o.j]===o){o.vt=-99;ve(o.j)}TOC=[];sI0=i0;sI1=i1}
/* manda l'elenco e lo disegna (E = G.om ombre, G.og figure) */
function vivi(E,g,c4,gia){const{gl}=G;if(!g.n)return;gl.useProgram(E.P);gl.uniform4f(E.cam,...c4);gl.uniform1i(E.dt,g.u);gl.bindVertexArray(E.va);if(!gia){gl.bindBuffer(gl.ARRAY_BUFFER,G.lb);gl.bufferData(gl.ARRAY_BUFFER,g.l,gl.STREAM_DRAW,0,g.n*2)}gl.enable(gl.BLEND);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,g.n);gl.disable(gl.BLEND)}
/* ---------- piastrelle ---------- */
/* una copia pronta: nx x ny piastrelle in una texture che gira su se stessa; k = quale pezzo di mondo c'è in ognuna, v = 0 vuota, 1 buona, 2 da rifare (intanto si vede) */
function vasca(i,nx,ny){const{gl}=G;let c=G.ca[i];if(c&&c.nx===nx&&c.ny===ny)return c;if(c){gl.deleteTexture(c.tx);gl.deleteFramebuffer(c.fb)}c=G.ca[i]={i,nx,ny,s:0,k:new Float64Array(nx*ny).fill(-1),v:new Uint8Array(nx*ny),tx:gl.createTexture(),fb:gl.createFramebuffer()};
 gl.activeTexture(gl.TEXTURE19+i);gl.bindTexture(gl.TEXTURE_2D,c.tx);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,nx*TL,ny*TL);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.REPEAT],[gl.TEXTURE_WRAP_T,gl.REPEAT]])gl.texParameteri(gl.TEXTURE_2D,k,v);gl.bindFramebuffer(gl.FRAMEBUFFER,c.fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,c.tx,0);return c}
const kT=(a,b)=>(b+512)*65536+a+512,kA=k=>k%65536-512,kB=k=>Math.floor(k/65536)-512;
/* mappa nuova o materiali nuovi: si riparte da zero */
function svuota(){if(!G||!G.ca)return;for(const c of G.ca)if(c){c.v.fill(0);c.s=0}G.lar.ok=false;if(QA)QA.r=[]}
/* un pezzo di mondo è cambiato (px di gioco): le sue piastrelle si rifanno */
function sporca(x0,y0,x1,y1){if(!G||!G.ca)return;for(const c of G.ca)if(c&&c.s)for(let n=0,q=TL/c.s;n<c.v.length;n++){if(c.v[n]!==1)continue;const a=kA(c.k[n]),b=kB(c.k[n]);if(a*q<x1&&(a+1)*q>x0&&b*q<y1&&(b+1)*q>y0)c.v[n]=2}const l=G.lar;if(l.ok&&l.x<x1&&l.x+l.w>x0&&l.y<y1&&l.y+l.h>y0)l.ok=false}
function sporcaC(i0,j0,i1,j1){let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const i of[i0,i1])for(const j of[j0,j1]){const k=Math.max(0,Math.min(H,j))*(W+1)+Math.max(0,Math.min(W,i));x0=Math.min(x0,XS[k]);x1=Math.max(x1,XS[k]);y0=Math.min(y0,YS[k]);y1=Math.max(y1,YS[k])}sporca(x0-56,y0-56,x1+56,y1+56)}
/* solo le file di caselle, per diagonali (D = dove comincia ognuna), che possono toccare l'altezza da y a y+h */
function fetta(D,y,h,tipo,by){const{gl}=G,lim=v=>Math.max(0,Math.min(D.length-1,v)),s0=lim(Math.floor((y-M0.oy)/24)-2),s1=lim(Math.ceil((y+h+LMAX*M0.passo-M0.oy)/24)+1),n=D[s1]-D[s0];if(n>0)gl.drawElements(gl.TRIANGLES,n,tipo,D[s0]*by)}
/* disegna il terreno, con l'erba e la sua ombra, dal punto x,y del mondo nel riquadro vx,vy,vw,vh del bersaglio; s = px veri per px di gioco */
function stendi(fb,vx,vy,vw,vh,x,y,s,rdy){const{gl,u}=G,w=vw/s,h=vh/s,m=8,[i0,i1]=s>.12?fascia(BO,y-20,y+h+4):[0,0];elenca(BO,i0,i1,x-4,y-4,x+w+4,y+h+4,i=>vivo0(BO.A[i])?1:0);
 /* ombra dell'erba: a mezza misura, con un bordo attorno per la sfumatura */const mw=(vw+2*m)>>1,mh=(vh+2*m)>>1;gl.bindFramebuffer(gl.FRAMEBUFFER,G.of);gl.viewport(0,0,mw,mh);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,0,mw,mh);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
 gl.blendEquation(gl.MAX);gl.blendFunc(gl.ONE,gl.ONE);vivi(G.om,BO,[x+w/2,y+h/2,2/(w+2*m/s),2/(h+2*m/s)]);gl.blendEquation(gl.FUNC_ADD);
 const c4=[x+w/2,y+h/2,2/w,2/h];gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(vx,vy,vw,vh);gl.scissor(vx,vy,vw,vh);NGON?gl.clearColor(17/255,15/255,13/255,.5):gl.clearColor(.051,.11,.094,.5);gl.clear(gl.COLOR_BUFFER_BIT);
 gl.useProgram(G.PG);gl.uniform1f(u.ron,rdy);gl.uniform1iv(u.rs,RDL);gl.uniform2f(u.vp,G.ow*2,G.oh*2);gl.uniform2f(u.vo,vx-m,vy-m);gl.uniform1f(u.px,s);gl.uniform4f(u.cam,...c4);gl.uniform1f(u.lod,Math.max(0,Math.log2(512/520/s)));gl.bindVertexArray(G.va);fetta(G.va0,y,h,gl.UNSIGNED_SHORT,2);
 gl.useProgram(G.PT);gl.uniform1f(G.og.kb,0);gl.blendFuncSeparate(gl.ONE,gl.ONE_MINUS_SRC_ALPHA,gl.ZERO,gl.ONE_MINUS_SRC_ALPHA);vivi(G.og,BO,c4,1);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);gl.disable(gl.SCISSOR_TEST)}
/* prepara le piastrelle che mancano e torna che cosa copiare sullo schermo: [texture, larghezza, altezza, scala, rettangoli di mondo, origine x, y] */
let zS=0,zT=0;
function piastrelle(s,rdy){const X=Math.round(cam.x*s),Y=Math.round(cam.y*s),VW=cv.width,VH=cv.height,nx=Math.min(G.mt0,Math.ceil(VW/TL)+3),ny=Math.min(G.mt0,Math.ceil(VH/TL)+3),t=performance.now();let A=vasca(G.cu,nx,ny),N=null,manca=0;
 if(s!==zS){zS=s;zT=t}const nuova=!A.s;if(nuova||A.s===s){A.s=s;N=A}else if(t-zT>130){N=vasca(1-G.cu,nx,ny);if(N.s!==s){N.s=s;N.v.fill(0)}}
 const a0=Math.floor(X/TL),a1=Math.floor((X+VW-1)/TL),b0=Math.floor(Y/TL),b1=Math.floor((Y+VH-1)/TL);
 if(N){const L=[],pn=placing==='road',dt=pn&&drag&&drag.tr&&drag.tr.on?drag:null,mx=dt?(X+dt.x*VW/innerWidth)/TL-.5:(a0+a1)/2,my=dt?(Y+dt.y*VH/innerHeight)/TL-.5:(b0+b1)/2;for(let b=b0-1;b<=b1+1;b++)for(let a=a0-1;a<=a1+1;a++){const n=resto(b,ny)*nx+resto(a,nx),v=N.k[n]===kT(a,b)?N.v[n]:0;if(v===1)continue;const q=b>=b0&&b<=b1&&a>=a0&&a<=a1;if(!v&&q)manca++;L.push([a,b,n,(v?1e3:0)+(q?0:2e3)+Math.hypot(a-mx,b-my),!v&&q])}
  if(L.length){/* prima quello che si vede e manca (se è poco, o all'inizio, tutto subito), poi ciò che è cambiato, poi un giro di piastrelle attorno, pronte per quando si sposta la vista */
   const n=manca?nuova||manca<=Math.max(8,BUD)?manca:BUD:pn?Math.max(4,BUD):Math.min(4,BUD),F0=L.sort((p,q)=>p[3]-q[3]).slice(0,n).sort((p,q)=>p[1]-q[1]||p[0]-q[0]);
   for(let i=0;i<F0.length;){const[a,b]=F0[i];let k=1;while(k<G.fila&&i+k<F0.length&&F0[i+k][1]===b&&F0[i+k][0]===a+k&&resto(a+k,nx))k++;stendi(N.fb,resto(a,nx)*TL,resto(b,ny)*TL,k*TL,TL,a*TL/s,b*TL/s,s,rdy);for(let q=i;q<i+k;q++){const r=F0[q];if(r[4])manca--;N.k[r[2]]=kT(r[0],r[1]);N.v[r[2]]=1}i+=k}}
  if(!manca&&N!==A){A.s=0;A.v.fill(0);G.cu=N.i;A=N}}
 const vw=VW/s,vh=VH/s,x0=X/s,y0=Y/s,R=[];if(N===A&&!manca)return[[19+A.i,A.nx*TL,A.ny*TL,s,[x0,y0,vw,vh],0,0]];
 const pezzi=C=>{const q=TL/C.s,l=[];for(let n=0;n<C.v.length;n++){if(!C.v[n])continue;const a=kA(C.k[n]),b=kB(C.k[n]);if((a+1)*q>x0&&a*q<x0+vw&&(b+1)*q>y0&&b*q<y0+vh)l.push(a*q,b*q,q,q)}return l},V=A!==N?pezzi(A):[];let sup=0;
 for(let i=0;i<V.length;i+=4)sup+=Math.max(0,Math.min(V[i]+V[i+2],x0+vw)-Math.max(V[i],x0))*Math.max(0,Math.min(V[i+1]+V[i+3],y0+vh)-Math.max(V[i+1],y0));
 if(sup<vw*vh*.999){const l=G.lar;if(!l.ok||x0<l.x-.5||y0<l.y-.5||x0+vw>l.x+l.w+.5||y0+vh>l.y+l.h+.5||s/l.s>9||s/l.s<1.5){l.w=vw*1.35;l.h=vh*1.35;l.x=x0-(l.w-vw)/2;l.y=y0-(l.h-vh)/2;l.s=l.pw/l.w;stendi(G.lf,0,0,l.pw,l.ph,l.x,l.y,l.s,rdy);l.ok=true}R.push([21,l.pw,l.ph,l.s,[l.x,l.y,l.w,l.h],l.x,l.y])}
 if(V.length)R.push([19+A.i,A.nx*TL,A.ny*TL,A.s,V,0,0]);if(N)R.push([19+N.i,N.nx*TL,N.ny*TL,s,pezzi(N),0,0]);return R}
/* quante piastrelle preparare a ogni quadro: di più se il telefono è svelto, di meno se fatica */
function ritmo(){const t=performance.now(),d=t-fl;fl=t;if(d<250&&d>0)BUD=d>26?Math.max(3,BUD-2):Math.min(24,BUD+1)}
/* ---------- che cosa è cambiato ---------- */
/* strade (D = caselle cambiate), edifici e giacimenti nuovi o spariti: l'erba, i sassi e la ghiaia lì attorno si ricontrollano */
function cambiate(D){for(const[x,y,a,b]of D){sporcaC(x,y,x+a,y+b);for(let j=y;j<y+b;j++)for(let i=x;i<x+a;i++){const l=CL[j*W+i];if(l)TOC.push(...l)}}if(D.length)G.rp=1;if(FR%8)return;const m=new Map(),tocca=(x,y,w,h)=>{G.rp=1;sporcaC(x,y,x+w,y+h);for(let b=Math.max(0,y-2);b<Math.min(H,y+h+2);b++)for(let a=Math.max(0,x-2);a<Math.min(W,x+w+2);a++){const l=CL[b*W+a];if(l)TOC.push(...l)}};
 for(const b of blds)m.set(b.id,[b.x,b.y,b.w,b.h]);if(G.rr!==res||G.rl!==res.length){G.rr=res;G.rl=res.length;G.rm=new Map();for(const r of res)if(!r.vg)G.rm.set('r'+(r.y*W+r.x),[r.x,r.y,1,1])}for(const[k,v]of G.rm)m.set(k,v);
 const p=G.bl;G.bl=m;if(!p){G.rp=1;return}for(const[i,v]of m){const q=p.get(i);if(!q)tocca(...v);else if(q!==v&&q.join()!==v.join()){tocca(...q);tocca(...v)}}for(const[i,v]of p)if(!m.has(i))tocca(...v)}
/* strade: se cambia il materiale si rifà tutto, se cambia la forma solo lì */
function stradeL(){const k=G.rdk,m=G.rdm,r=strade();if(k!==G.rdk||m!==G.rdm)sporca(-1e9,-1e9,1e9,1e9);cambiate(G.rdd||[]);return r}
/* ---------- acqua ----------
   Il fiume è la cosa più cara da calcolare per ogni pixel. Prima si rifaceva tutto a ogni quadro; ora (28/12/2026, Carlo: «forse il fiume potrebbe essere meno animato») si tengono due copie in due momenti distanti QT secondi e a ogni quadro
   si mescolano: il movimento resta continuo e a ogni quadro si ricalcola solo qualche fila di piastrelle (una fila ogni QT secondi, a turno). Chi non è ancora pronto (zoom appena cambiato, fila appena entrata) si disegna come prima. */
let QA=null,QT=.066,QD=.0167,QL=0,QNO=false;
function vascheA(nx,ny){const{gl}=G;if(QA&&QA.G===G&&QA.nx===nx&&QA.ny===ny)return QA;if(QA&&QA.G===G)for(const q of QA.q){gl.deleteTexture(q.tx);gl.deleteFramebuffer(q.fb)}
 QA={G,nx,ny,s:0,r:[],pe:new Float32Array(40),q:[0,1].map(i=>{const tx=gl.createTexture(),fb=gl.createFramebuffer();gl.activeTexture(gl.TEXTURE27+i);gl.bindTexture(gl.TEXTURE_2D,tx);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,nx*TL,ny*TL);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.REPEAT],[gl.TEXTURE_WRAP_T,gl.REPEAT]])gl.texParameteri(gl.TEXTURE_2D,k,v);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tx,0);return{tx,fb}})};return QA}
const cista=(D,y,h)=>{const lim=v=>Math.max(0,Math.min(D.length-1,v));return D[lim(Math.ceil((y+h+LMAX*M0.passo-M0.oy)/24)+1)]>D[lim(Math.floor((y-M0.oy)/24)-2)]};
/* calcola la fila b, colonne da a0 ad a1, com'è all'istante tm, nella copia già scelta */
function filaA([b,a0,a1,tm],s){const{gl}=G,u=G.ua,h=TL/s;for(let a=a0;a<=a1;){const c=resto(a,QA.nx),k=Math.min(a1-a+1,QA.nx-c),w=k*TL/s,x=a*TL/s,y=b*h;gl.viewport(c*TL,resto(b,QA.ny)*TL,k*TL,TL);gl.scissor(c*TL,resto(b,QA.ny)*TL,k*TL,TL);gl.clear(gl.COLOR_BUFFER_BIT);gl.uniform4f(u.cam,x+w/2,y+h/2,2/w,2/h);gl.uniform1f(u.tm,(tm%600+600)%600);fetta(G.wa0,y,h,gl.UNSIGNED_SHORT,2);a+=k}}
/* X,Y = angolo della vista in pixel veri; pronta = lo zoom è fermo. Torna le file da disegnare come prima, [da, a] in pixel di schermo */
function preparaA(s,X,Y,w,h,pronta){const{gl}=G,t=performance.now()/1000,d=t-QL,nx=Math.ceil(w/TL)+1,ny=Math.ceil(h/TL)+1;QL=t;if(d>0&&d<.25)QD+=(d-QD)*.08;QT=Math.max(.066,Math.min(.2,QD*4));
 const no=[[0,h]];if(QNO||!pronta||ny>40||nx>G.mt0)return no;const A=vascheA(nx,ny);if(A.s!==s){A.s=s;A.r=[]}
 const a0=Math.floor(X/TL),a1=Math.floor((X+w-1)/TL),b0=Math.floor(Y/TL),b1=Math.floor((Y+h-1)/TL),u=G.ua,D=[],J=[[],[]];/* lavori per copia: si fanno tutti insieme, così la scheda grafica cambia tela al massimo due volte */let n=3,g=Math.ceil((b1-b0+1)*Math.min(1,d/QT)*1.3);A.pe.fill(-1);
 for(let b=b0;b<=b1;b++){const k=resto(b,ny);let R=A.r[k];if(!cista(G.wa0,b*TL/s,TL/s))continue;
  if(!R||R.b!==b||R.a0>a1||R.a1<a0){/* fila nuova: le due copie insieme, poche per quadro */
   if(n<=0){D.push([b*TL-Y,(b+1)*TL-Y]);continue}n-=1;R=A.r[k]={b,a0,a1,v:0,t0:t,t1:t+QT*(.35+.65*(resto(b*7,10)/10))};J[0].push([b,a0,a1,R.t0]);J[1].push([b,a0,a1,R.t1])}
  else{/* colonne entrate spostando la vista */
   for(const[p,q]of[[a0,R.a0-1],[R.a1+1,a1]])if(p<=q){J[R.v].push([b,p,q,R.t0]);J[1-R.v].push([b,p,q,R.t1])}R.a0=a0;R.a1=a1;
   if(t>=R.t1&&g-->0){const o=R.v;R.v=1-o;R.t0=R.t1;R.t1=Math.max(R.t1+QT,t+QT*.7);J[o].push([b,a0,a1,R.t1])}}
  const m=Math.max(0,Math.min(1,.5+((t-R.t0)/(R.t1-R.t0)-.5)*1.5));/* più tempo sulle copie nette che a metà */A.pe[k]=R.v?1-m:m}
 if(J[0].length+J[1].length){gl.useProgram(G.PA);gl.uniform1f(u.oz,0);gl.uniform1f(u.px,s);gl.uniform1f(u.lod,Math.max(0,Math.log2(512/520/s)));gl.bindVertexArray(G.wa);gl.enable(gl.SCISSOR_TEST);gl.clearColor(0,0,0,0);for(const i of[0,1])if(J[i].length){gl.bindFramebuffer(gl.FRAMEBUFFER,A.q[i].fb);for(const l of J[i])filaA(l,s)}gl.disable(gl.SCISSOR_TEST)}
 return D}
/* ---------- un quadro ---------- */
function terra(){if(!G||G.lost)return;const{gl}=G,w=cv.width,h=cv.height,s=dpr*Z,vw=w/s,vh=h/s,c4=[cam.x+vw/2,cam.y+vh/2,2/vw,-2/vh],sw=w>>1,s2=h>>1;if(cvw.width!==w||cvw.height!==h){cvw.width=w;cvw.height=h}
 const tela=(k,fk,un,f0,f1,a,b)=>{if(!G[k]){G[k]=gl.createTexture();G[fk]=gl.createFramebuffer()}gl.activeTexture(gl.TEXTURE0+un);gl.bindTexture(gl.TEXTURE_2D,G[k]);gl.texImage2D(gl.TEXTURE_2D,0,f0,a,b,0,f1,gl.UNSIGNED_BYTE,null);for(const[q,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,q,v);gl.bindFramebuffer(gl.FRAMEBUFFER,G[fk]);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,G[k],0)};
 if(sw!==G.fw||s2!==G.fh){G.fw=sw;G.fh=s2;tela('ft','fb',11,gl.R8,gl.RED,sw,s2);tela('st','sb',24,gl.R8,gl.RED,sw,s2);G.kw=Math.max(1,w>>2);G.kh=Math.max(1,h>>2);tela('kt','kf',22,gl.R8,gl.RED,G.kw,G.kh);const l=G.lar;l.pw=Math.max(64,Math.round(w*.36));l.ph=Math.max(64,Math.round(h*.36));l.ok=false;tela('lt','lf',21,gl.RGBA8,gl.RGBA,l.pw,l.ph);
  G.fila=8;G.ow=Math.max(G.fila*TL+16,l.pw+16)+1>>1;G.oh=Math.max(TL+16,l.ph+16)+1>>1;tela('ot','of',23,gl.R8,gl.RED,G.ow,G.oh)}
 const R=piastrelle(s,stradeL()),om=NGON?24:11,X0A=Math.round(cam.x*s),Y0A=Math.round(cam.y*s);gl.disable(gl.BLEND);const DA=preparaA(s,X0A,Y0A,w,h,performance.now()-zT>130);
 /* ombre degli oggetti vivi, poi i buchi */
 gl.bindFramebuffer(gl.FRAMEBUFFER,G.fb);gl.viewport(0,0,sw,s2);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.blendEquation(gl.MAX);gl.blendFunc(gl.ONE,gl.ONE);vivi(G.om,LO,c4);
 if(NGON){gl.bindFramebuffer(gl.FRAMEBUFFER,G.sb);gl.useProgram(G.PS);gl.uniform2f(G.us,2.2*s/w,2.2*s/h);gl.bindVertexArray(G.sv);gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
 const nb=BU.length/5;if(nb){gl.bindFramebuffer(gl.FRAMEBUFFER,G.kf);gl.viewport(0,0,G.kw,G.kh);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(G.PE);gl.uniform4f(G.ue,...c4);gl.bindVertexArray(G.ev);gl.bindBuffer(gl.ARRAY_BUFFER,G.eb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(BU),gl.STREAM_DRAW);gl.enable(gl.BLEND);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,nb);gl.disable(gl.BLEND)}
 gl.blendEquation(gl.FUNC_ADD);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
 /* il terreno pronto */
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,w,h);NGON?gl.clearColor(17/255,15/255,13/255,1):gl.clearColor(.051,.11,.094,1);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(G.PC);gl.uniform4f(G.uc.cam,...c4);gl.uniform2f(G.uc.vp,w,h);gl.uniform1f(G.uc.ng,NGON?1:0);gl.uniform1i(G.uc.om,om);gl.bindVertexArray(G.cv);
 for(const[un,a,b,sc,q,ox,oy]of R){if(!q.length)continue;gl.uniform1i(G.uc.ca,un);gl.uniform4f(G.uc.mu,ox,oy,sc/a,sc/b);gl.bindBuffer(gl.ARRAY_BUFFER,G.cb);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(q),gl.STREAM_DRAW);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,q.length/4)}
 /* l'acqua che scorre, solo sulle caselle del fiume: quella pronta, poi le file che non lo sono ancora */
 {const u=G.ua,q=G.uq;gl.bindVertexArray(G.wa);gl.enable(gl.BLEND);if(DA.length!==1||DA[0][1]-DA[0][0]<h){gl.useProgram(G.PQ);gl.uniform4f(q.cam,...c4);gl.uniform1i(q.om,om);gl.uniform2f(q.vp,w,h);gl.uniform2f(q.og,X0A,Y0A);gl.uniform2f(q.qs,QA.nx*TL,QA.ny*TL);gl.uniform1fv(q.pe,QA.pe);fetta(G.wa0,cam.y,vh,gl.UNSIGNED_SHORT,2)}
  if(DA.length){gl.useProgram(G.PA);gl.uniform1f(u.oz,1);gl.uniform1i(u.om,om);gl.uniform2f(u.vp,w,h);gl.uniform1f(u.px,s);gl.uniform4f(u.cam,...c4);gl.uniform1f(u.lod,Math.max(0,Math.log2(512/520/s)));gl.uniform1f(u.tm,performance.now()/1000%600);gl.enable(gl.SCISSOR_TEST);for(const[a,b]of DA){gl.scissor(0,h-b,w,b-a);fetta(G.wa0,cam.y+a/s,(b-a)/s,gl.UNSIGNED_SHORT,2)}gl.disable(gl.SCISSOR_TEST)}gl.disable(gl.BLEND)}
 gl.useProgram(G.PT);gl.uniform1f(G.og.kb,nb?1:0);gl.uniform2f(G.og.vp,w,h);vivi(G.og,LO,c4);
 /* nebbia; lo stencil fa contare una volta sola le caselle che si sovrappongono */
 let nu=!NVv||NVv.length!==NV.length;for(let k=0;k<NV.length&&!nu;k++)nu=NV[k]!==NVv[k];if(nu){NVv=NV.slice();gl.activeTexture(gl.TEXTURE13);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,W,H,0,gl.RED,gl.UNSIGNED_BYTE,NV);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4)}
 gl.useProgram(G.PN);gl.uniform4f(G.un.cam,...c4);gl.bindVertexArray(G.vn);gl.clear(gl.STENCIL_BUFFER_BIT);gl.enable(gl.BLEND);gl.enable(gl.STENCIL_TEST);gl.stencilFunc(gl.EQUAL,0,255);
 for(const lv of NGON?[0,2,1]:[0,1]){gl.uniform1i(G.un.lv,lv);gl.stencilOp(gl.KEEP,gl.KEEP,lv===2?gl.KEEP:gl.INCR);if(lv===1)NGON?gl.uniform4f(G.un.col,13/255*.42,12/255*.42,10/255*.42,.42):gl.uniform4f(G.un.col,8/255*.42,16/255*.42,13/255*.42,.42);else NGON?gl.uniform4f(G.un.col,17/255,15/255,13/255,1):gl.uniform4f(G.un.col,11/255,21/255,18/255,1);fetta(G.va0,cam.y,vh,gl.UNSIGNED_INT,4)}
 gl.disable(gl.STENCIL_TEST);gl.disable(gl.BLEND);gl.bindVertexArray(null)}
/* ---------- programmi e reti in più ---------- */
const luogo=(p,n)=>G.gl.getUniformLocation(p,n);
function gl1(){const{gl}=G,PA=prog(gl,VS,FA),PC=prog(gl,VC,FC),PE=prog(gl,VE,FE),PS=prog(gl,VS1,FS1),PQ=prog(gl,VS,FQ);
 gl.useProgram(PA);for(const[n,i]of[['A',0],['C',2],['NN',3],['m4',8],['wt',9],['FL',16],['BD',17],['ST',18]])gl.uniform1i(luogo(PA,n),i);gl.useProgram(PQ);gl.uniform1i(luogo(PQ,'q0'),27);gl.uniform1i(luogo(PQ,'q1'),28);gl.useProgram(PS);gl.uniform1i(luogo(PS,'om'),11);gl.useProgram(G.PT);gl.uniform1i(luogo(G.PT,'bu'),22);gl.useProgram(G.PG);gl.uniform1i(luogo(G.PG,'om'),23);
 const ind=(p,l)=>Object.fromEntries(l.map(n=>[n,luogo(p,n)]));Object.assign(G,{PA,PC,PE,PS,PQ,uq:ind(PQ,['cam','vp','om','og','qs','pe']),us:luogo(PS,'d'),lb:gl.createBuffer(),sv:gl.createVertexArray(),ue:luogo(PE,'cam'),ua:ind(PA,['cam','lod','tm','vp','px','om','oz']),uc:ind(PC,['cam','vp','om','ng','ca','mu']),ca:[null,null],cu:0,lar:{ok:false},mt0:Math.floor(gl.getParameter(gl.MAX_TEXTURE_SIZE)/TL),cb:gl.createBuffer(),eb:gl.createBuffer(),q4:gl.createBuffer(),cv:gl.createVertexArray(),ev:gl.createVertexArray(),ft:null});G.u.vo=luogo(G.PG,'vo');
 gl.bindBuffer(gl.ARRAY_BUFFER,G.q4);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,0,1,0,0,1,1,1]),gl.STATIC_DRAW);const at=(P,n,b,z,st,of,dv)=>{const l=gl.getAttribLocation(P,n);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,z,gl.FLOAT,false,st,of);if(dv)gl.vertexAttribDivisor(l,1)};
 gl.bindVertexArray(G.sv);at(PS,'q',G.q4,2,0,0,0);gl.bindVertexArray(G.cv);at(PC,'q',G.q4,2,0,0,0);at(PC,'r',G.cb,4,16,0,1);gl.bindVertexArray(G.ev);at(PE,'q',G.q4,2,0,0,0);at(PE,'r',G.eb,4,20,0,1);at(PE,'k',G.eb,1,20,16,1);gl.bindVertexArray(null)}
/* per ogni mappa: oggetti, diagonali, caselle con acqua */
function mapGL1(gb,gva){const{gl,PA}=G;for(const P of[PA,G.PQ]){gl.useProgram(P);gl.uniform1f(luogo(P,'ng'),NGON&&G.tv?1:0);gl.uniform1f(luogo(P,'passo'),M0.passo);gl.uniform1f(luogo(P,'oy'),M0.oy);gl.uniform1f(luogo(P,'ox'),X0);gl.uniform2f(luogo(P,'MD'),W,H)}
 for(const E of[G.om,G.og]){E.va=gva();E.dt=luogo(E.P,'dt');gl.bindVertexArray(E.va);for(const[n,b,t,st,dv]of[['q',G.q4,gl.FLOAT,0,0],['h',G.lb,gl.UNSIGNED_SHORT,4,1]]){const l=gl.getAttribLocation(E.P,n);gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,2,t,false,st,0);gl.vertexAttribDivisor(l,dv)}}
 G.og.kb=luogo(G.PT,'kb');G.og.vp=luogo(G.PT,'vp');
 const D=G.va0=new Uint32Array(W+H),DW=G.wa0=new Uint32Array(W+H),AA=KM==='vc'?I['p-a']:I.a,c=document.createElement('canvas'),w=c.width=AA.width,h=c.height=AA.height,g=c.getContext('2d',{willReadFrequently:true});g.drawImage(AA,0,0);const a=g.getImageData(0,0,w,h).data,riva=(x,y)=>a[4*(y*w+x)+1]/100-1,bag=new Uint8Array(W*H),ix=[];
 for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(riva(x,y)<.30)for(const p of[-.3,.3+W/w])for(const r of[-.3,.3+H/h]){const i=x*W/w+p|0,j=y*H/h+r|0;if(i<W&&j<H)bag[j*W+i]=1}
 /* questo punto è in acqua o sull'orlo? */G.fa=(u,v)=>riva(Math.max(0,Math.min(w-1,u*w/W|0)),Math.max(0,Math.min(h-1,v*h/H|0)))<.22;
 for(let s=0,q=0;s<W+H-1;s++){for(let i=Math.max(0,s-H+1);i<=Math.min(W-1,s);i++){q+=6;if(bag[(s-i)*W+i]){const k=(s-i)*(W+1)+i;ix.push(k,k+1,k+W+1,k+1,k+W+2,k+W+1)}}D[s+1]=q;DW[s+1]=ix.length}
 G.wa=gva();gl.bindVertexArray(G.wa);gl.bindBuffer(gl.ARRAY_BUFFER,G.vb);for(const P of[PA,G.PQ]){const lp=gl.getAttribLocation(P,'p');gl.enableVertexAttribArray(lp);gl.vertexAttribPointer(lp,3,gl.FLOAT,false,0,0)}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gb());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,new Uint16Array(ix),gl.STATIC_DRAW);gl.bindVertexArray(null);G.lo=null;G.bl=null;G.rr=null;NVv=null;svuota()}
/* ---------- chi è coperto ---------- */
/* appunti del disegno su personaggi ed edifici: a parte, mai dentro di loro, perché le partite si salvano copiando i loro campi */
const DIS=new WeakMap(),di=e=>{let d=DIS.get(e);if(!d)DIS.set(e,d={});return d};
/* mezza larghezza e mezza altezza del buco, e altezza del suo centro sopra i piedi */
const BUX=e=>e.type==='cart'?[74,64,30]:e.type==='hero'?[46,60,30]:[36,48,20];
/* alberi e rocce: i personaggi si disegnano comunque sopra, e la figura davanti a loro si apre piano */
function coperti(x0,y0,x1,y1){BU=[];const F1=new Set();for(const u of units){const du=di(u);if(u.dead||u.ow!==ME&&!visTo(u,ME)){du.cop=0;du.cl=null;continue}const q=NGON&&u.type!=='cart'?OM.pos(u):u,p=iso(q.x,q.y);if(p[0]<x0||p[0]>x1||p[1]<y0||p[1]>y1){du.cop=0;du.cl=null;continue}
  if(!du.cl||(FR+u.id&3)===0){const iu=u.x|0,iv=u.y|0,ut=u.x+u.y,l=[],b=u.type==='hero'?1.4:u.type==='cart'?2:1;du.cv=0;for(let d=Math.max(0,iv-1);d<=Math.min(H-1,iv+5);d++)for(let a=Math.max(0,iu-1);a<=Math.min(W-1,iu+5);a++){const L=CL[d*W+a];if(L)for(const o of L)if((o.on||o.fuori)&&o.t>ut&&o.h>38&&p[0]+11*b>o.px+o.w*.14&&p[0]-11*b<o.px+o.w*.86&&p[1]-4>o.py+o.h*.10&&p[1]-40*b<o.py+o.h*.86){l.push(o);if(p[0]+3>o.px+o.w*.2&&p[0]-3<o.px+o.w*.8)du.cv=1}}if(l.length||!du.cl)du.cl=l}
  du.cop=(du.cop||0)+((du.cv?1:0)-(du.cop||0))*.16;if(du.cop<.02)continue;const r=BUX(u);for(const o of du.cl)F1.add(o);BU.push(p[0],p[1]-r[2],r[0],r[1],du.cop)}
 for(const o of FLAG)if(!F1.has(o)){FLAG.delete(o);TOC.push(o)}for(const o of F1)FLAG.add(o)}
/* case, mura e luoghi: stanno su #g davanti a chi è dietro, quindi il buco si fa nel loro disegno (F.stampa). MAS = dove una figura è piena, in 48x48 */
const MAS=new WeakMap();let CUD=null,IDF=0;
function piena(q,x,y){const[im,X,Y,w,h,sx,sy,sw,sh]=q,u=(x-X)/w,v=(y-Y)/h;if(u<0||v<0||u>=1||v>=1)return false;let M=MAS.get(im);if(!M)MAS.set(im,M=new Map());const k=sx+','+sy;let m=M.get(k);if(!m){const c=document.createElement('canvas');c.width=c.height=48;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,sx,sy,sw,sh,0,0,48,48);try{const a=g.getImageData(0,0,48,48).data;m=Uint8Array.from({length:2304},(_,i)=>a[4*i+3]>120?1:0)}catch(e){m=new Uint8Array(2304)}M.set(k,m)}return m[(v*48|0)*48+(u*48|0)]===1}
F.apri=L=>{const B=[];L.forEach((it,i)=>{const e=it[1];if(e.kind==='b'||e.kind==='f'){const k=e.kind==='f'?e.p:e,dk=di(k);dk.bu=null;if(dk.im&&!e.gate&&e.type!=='farm')B.push([i,dk])}});
 L.forEach((it,i)=>{const u=it[1];if(u.kind!=='u'||u.dead)return;const du=di(u),r=BUX(u),y=it[3]-r[2]*.9;if(!du.bl||(FR+u.id&3)===0){const l=[];for(const[j,dk]of B)if(j>i&&(piena(dk.im,it[2],y)||piena(dk.im,it[2]-7,y)&&piena(dk.im,it[2]+7,y)))l.push(dk);du.bv=l.length;if(l.length||!du.bl)du.bl=l}
  du.bo=(du.bo||0)+((du.bv?1:0)-(du.bo||0))*.16;if(du.bo>.02)for(const dk of du.bl)(dk.bu||(dk.bu=[])).push(it[2],it[3]-r[2],r[0]*.8,r[1]*.8,du.bo)});fori()};
/* chi si sta disegnando adesso (un edificio o un luogo): le sue figure passano da F.stampa, che ne ricorda la più grande e ci apre i buchi */
F.cur=e=>{CUD=e?di(e.kind==='f'?e.p:e):null;if(CUD){CUD.im=null;CUD.nf=0}};
F.stampa=(im,sx,sy,sw,sh,x,y,w,h)=>{if(CUD&&(!CUD.im||CUD.im[3]*CUD.im[4]<w*h))CUD.im=[im,x,y,w,h,sx,sy,sw,sh];if(CUD&&CUD.bu)buca((CUD.id||(CUD.id=++IDF))+'.'+CUD.nf++,[im,sx,sy,sw,sh,x,y,w,h],CUD,.88);else ctx.drawImage(im,sx,sy,sw,sh,x,y,w,h)};
/* ---------- figure bucate e figure piccole ----------
   Regola (misurata il 27/12/2026 su una scheda grafica vera): mentre si disegna #g non si deve scrivere su un'altra tela e poi copiarla su #g, né usare imageSmoothingQuality 'medium' o 'high'.
   Ogni volta la scheda grafica lascia #g, lavora altrove e ci torna: decine di giri per quadro erano l'80% del peso del gioco, di più a vista larga e sui telefoni.
   ridotta(im,r) = copia della figura già rimpicciolita a metà, un quarto, un ottavo (r = punti della figura per ogni punto dello schermo), preparata una volta sola */
const MIP=new WeakMap();
function ridotta(im,r){const n=r<1.8?0:r<3.6?1:r<7.2?2:3;if(!n)return im;let l=MIP.get(im);if(!l)MIP.set(im,l=[im]);for(let i=l.length;i<=n;i++){const p=l[i-1],c=document.createElement('canvas');c.width=Math.max(1,p.width+1>>1);c.height=Math.max(1,p.height+1>>1);c.getContext('2d').drawImage(p,0,0,c.width,c.height);l.push(c)}return l[n]}
/* figure con i buchi attorno a chi sta dietro: stanno tutte in una tela sola (FO.c), che si aggiorna una volta per quadro prima di cominciare #g (fori), e solo dove un buco si è mosso.
   buca chiede il suo posto a ogni quadro (FO.ora); chi non l'ha ancora, per quel solo quadro, si compone a parte come prima */
const FO={c:null,g:null,s:0,ora:new Map(),posti:new Map()};let CB=null,SFU=null;
function sfuma(){SFU=document.createElement('canvas');SFU.width=SFU.height=64;const g=SFU.getContext('2d'),r=g.createRadialGradient(32,32,0,32,32,32);for(let i=0;i<=10;i++){const t=Math.max(0,(i/10-.38)/.62);r.addColorStop(i/10,`rgba(0,0,0,${1-t*t*(3-2*t)})`)}g.fillStyle=r;g.fillRect(0,0,64,64)}
/* i buchi che toccano davvero la figura (l = x, y, raggi, forza) */
const buchiDi=(l,x,y,w,h)=>{const o=[];if(l)for(let i=0;i<l.length;i+=5)if(l[i+4]>.02&&l[i]+l[i+2]>x&&l[i]-l[i+2]<x+w&&l[i+1]+l[i+3]>y&&l[i+1]-l[i+3]<y+h)o.push(l[i],l[i+1],l[i+2],l[i+3],l[i+4]);return o};
/* compone la figura q = [im, sx, sy, sw, sh, x, y, w, h] con i buchi l nel riquadro a,b,lw,lh di g; X,Y = dove sta sullo schermo il suo angolo */
function componi(g,q,l,f,s,X,Y,a,b,lw,lh){g.save();g.beginPath();g.rect(a,b,lw,lh);g.clip();g.clearRect(a,b,lw,lh);g.drawImage(q[0],q[1],q[2],q[3],q[4],q[5]*s-X+a,q[6]*s-Y+b,q[7]*s,q[8]*s);g.globalCompositeOperation='destination-out';
 for(let i=0;i<l.length;i+=5){g.globalAlpha=l[i+4]*f;g.drawImage(SFU,(l[i]-l[i+2])*s-X+a,(l[i+1]-l[i+3])*s-Y+b,l[i+2]*2*s,l[i+3]*2*s)}g.restore()}
/* prepara la tela dei buchi per questo quadro: chi = di che cosa è la figura (un edificio, un albero), buchi = quelli di adesso */
function fori(){const R=FO.ora,s=dpr*Z;FO.ora=new Map();if(!R.size){FO.posti.clear();return}if(!SFU)sfuma();const N=[];let nuovo=FO.s!==s||!FO.c;
 for(const[k,r]of R){const q=r.q,l=buchiDi(r.d?r.d.bu:BU,q[5],q[6],q[7],q[8]);if(!l.length)continue;const X=Math.floor(q[5]*s),Y=Math.floor(q[6]*s),p={q,l,f:r.f,X,Y,lw:Math.ceil((q[5]+q[7])*s)-X,lh:Math.ceil((q[6]+q[8])*s)-Y},v=FO.posti.get(k);N.push([k,p]);if(!v||v.lw!==p.lw||v.lh!==p.lh)nuovo=true}
 if(nuovo){/* posti nuovi, a scaffali: dal più alto al più basso, larghezza massima 2048 */FO.s=s;FO.posti.clear();N.sort((a,b)=>b[1].lh-a[1].lh);let x=0,y=0,r=0,w=0;for(const[k,p]of N){if(p.lw>2046||p.lh>2046)continue;if(x+p.lw>2046){y+=r+2;x=r=0}if(y+p.lh>2046)continue;p.a=x;p.b=y;x+=p.lw+2;r=Math.max(r,p.lh);w=Math.max(w,x);FO.posti.set(k,p)}
  if(!FO.posti.size)return;const h=y+r;if(!FO.c){FO.c=document.createElement('canvas');FO.c.width=FO.c.height=16;FO.g=FO.c.getContext('2d')}if(FO.c.width<w||FO.c.height<h){FO.c.width=Math.min(2048,Math.max(FO.c.width,w+127&~127));FO.c.height=Math.min(2048,Math.max(FO.c.height,h+127&~127))}for(const p of FO.posti.values())componi(FO.g,p.q,p.l,p.f,s,p.X,p.Y,p.a,p.b,p.lw,p.lh);return}
 const via=new Set(FO.posti.keys());for(const[k,p]of N){via.delete(k);const v=FO.posti.get(k);p.a=v.a;p.b=v.b;const pari=v.f===p.f&&v.q.every((z,i)=>z===p.q[i])&&v.l.length===p.l.length&&v.l.every((z,i)=>Math.abs(z-p.l[i])<(i%5===4?.004:.12));if(pari)continue;FO.posti.set(k,p);componi(FO.g,p.q,p.l,p.f,s,p.X,p.Y,p.a,p.b,p.lw,p.lh)}for(const k of via)FO.posti.delete(k)}
/* disegna su #g la figura q (tutta, o solo i pezzi R) con i buchi di d (un edificio) o degli alberi (d vuoto); k = chi la chiede, sempre lo stesso */
function buca(k,q,d,f,R){const l=buchiDi(d?d.bu:BU,q[5],q[6],q[7],q[8]),[im,sx,sy,sw,sh,x,y,w,h]=q;let t=im,a=sx,b=sy,kx=sw/w,ky=sh/h;
 if(l.length){FO.ora.set(k,{q,d,f});const p=FO.posti.get(k);let s=FO.s,X,Y,c=FO.c,pa,pb;if(p&&p.q.every((z,i)=>z===q[i])){X=p.X;Y=p.Y;pa=p.a;pb=p.b}else{/* primo quadro di un buco */if(!SFU)sfuma();if(!CB)CB=document.createElement('canvas');s=dpr*Z;X=Math.floor(x*s);Y=Math.floor(y*s);const lw=Math.ceil((x+w)*s)-X,lh=Math.ceil((y+h)*s)-Y;if(CB.width<lw||CB.height<lh){CB.width=Math.max(CB.width,lw);CB.height=Math.max(CB.height,lh)}componi(CB.getContext('2d'),q,l,f,s,X,Y,0,0,lw,lh);c=CB;pa=pb=0}
  t=c;kx=ky=s;a=x*s-X+pa;b=y*s-Y+pb;if(!R){/* sui punti veri dello schermo, uno a uno */const lw=Math.ceil((x+w)*s)-X,lh=Math.ceil((y+h)*s)-Y;ctx.drawImage(c,pa,pb,lw,lh,X/s,Y/s,lw/s,lh/s);return}}
 if(!R)ctx.drawImage(im,sx,sy,sw,sh,x,y,w,h);else for(const[u,v,m,n]of R)ctx.drawImage(t,a+(u-x)*kx,b+(v-y)*ky,(m-u)*kx,(n-v)*ky,u,v,m-u,n-v)}
/* ---------- la scena ---------- */
/* mette in L ciò che della mappa va su #g: solo l'albero scelto o che lampeggia, sopra il suo anello (tutto, se la scheda grafica si è persa) */
F.scene=(L,vx0,vy0,vx1,vy1)=>{ritmo();FR++;const okg=G&&!G.lost,x0=vx0+60,y0=vy0+20,x1=vx1-60,y1=vy1-60;if(okg&&G.ngv!==NGON){F.ng(NGON);if(!NGON)G.ngv=NGON}else if(okg&&NGON&&G.rp&&FR%20===0){G.rp=0;ripiedi()}
 if(!okg){BU=[];if(!TA)margini();for(let i=primo((y0-TB-M0.oy)/24),i1=primo((y1+TA-M0.oy)/24+.01);i<i1;i++){const o=O[i];if(o.px>x1||o.px+o.w<x0||o.py>y1||o.py+o.h<y0||!vis[o.c]||!viva(o))continue;const l=o.L;l[2]=o.px+o.ax;l[3]=o.py+o.ay;L.push(l)}return}
 if(G.lo!==O||G.lov!==NGON)prepara();
 const al=e=>e&&(e.vg||KM==='vc'&&e.rt==='tree'),sr=new Set();for(const e of sel)if(al(e))sr.add(e);if(FL&&al(FL.e))sr.add(FL.e);for(const o of FUO)if(!sr.has(resAt[o.c])){o.fuori=0;TOC.push(o);FUO.delete(o)}
 for(const r of sr)for(const o of CL[r.y*W+r.x]||[])if(o.tree&&vis[o.c]&&viva(o)){if(!o.fuori){o.fuori=1;TOC.push(o);FUO.add(o)}const l=o.L;l[2]=o.px+o.ax;l[3]=o.py+o.ay;L.push(l)}
 coperti(x0-40,y0-40,x1+40,y1+40);const[i0,i1]=fascia(LO,cam.y-120,y1+20);stati(i0,i1);elenca(LO,i0,i1,cam.x-4,cam.y-4,x1+4,y1+4,i=>LO.st[i])};
__ING__
/* gli alberi stanno sotto #g: dove un albero o una roccia sta davanti a un edificio o a un resto (X = ciò che sta a terra), se ne ridisegna su #g solo il pezzo che lo copre, subito dopo di lui (F.pezzi).
   Edifici e resti stanno fermi: i loro pezzi si ricalcolano solo se cambia chi c'è (SV) o la nebbia (NB). I personaggi non ne hanno bisogno: davanti a loro le cose si aprono */
const PZ=new WeakMap(),PZP=new WeakMap();let NB=0,NBv=null;
/* pezzi vicini dello stesso albero: un rettangolo solo (prima in fila, poi in colonna), così i disegni sono la metà e non ci sono giunte */
const unisci=R=>{for(const[a,b,c,d]of[[0,1,2,3],[1,0,3,2]]){R.sort((p,q)=>p[b]-q[b]||p[d]-q[d]||p[a]-q[a]);const o=[];for(const r of R){const u=o[o.length-1];if(u&&u[b]===r[b]&&u[d]===r[d]&&u[c]===r[a])u[c]=r[c];else o.push(r)}R=o}return R};
F.copri=(L,X)=>{if(!G||G.lost){NT=[];return}
 if(!GRI||GRI.o!==LO){GRI=new Map();GRI.o=LO;for(const o of LO.A)for(let b=Math.floor(o.py/Q);b<=Math.floor((o.py+o.h)/Q);b++)for(let a=Math.floor(o.px/Q);a<=Math.floor((o.px+o.w)/Q);a++){const k=b*QW+a;if(GRI.has(k))GRI.get(k).push(o);else GRI.set(k,[o])}
  NG=new Map();for(let t=0;t<W*H;t++){const k=t+(t/W|0),k2=k+W+1,y0=Math.min(YS[k],YS[k+1],YS[k2],YS[k2+1])-2,y1=Math.max(YS[k],YS[k+1],YS[k2],YS[k2+1])+2;for(let b=Math.floor(y0/Q);b<=Math.floor(y1/Q);b++)for(let a=Math.floor((XS[k2]-2)/Q);a<=Math.floor((XS[k+1]+2)/Q);a++){const c=b*QW+a;if(NG.has(c))NG.get(c).push(t);else NG.set(c,[t])}}}
 let nb=!NBv||NBv.length!==W*H;for(let k=0;k<W*H&&!nb;k++)nb=vis[k]!==NBv[k];if(nb){NBv=Uint8Array.from(vis);NB++}
 NT=[];NV.set(vis);const neb=t=>{if(NS[t]!==FR){NS[t]=FR;NT.push(t);if(vis[t])NV[t]=3}},quadri=(r,f)=>{for(let b=Math.floor(r[1]/Q);b<=Math.floor(r[3]/Q);b++)for(let a=Math.floor(r[0]/Q);a<=Math.floor(r[2]/Q);a++)f(b*QW+a,a,b)},
 un=(M,e,r,it)=>{let q=M.get(e);if(!q||q.v!==SV||q.n!==NB||q.r.some((v,i)=>v!==r[i])){const T1=new Set(),m=new Map();quadri(r,(k,a,b)=>{for(const t of NG.get(k)||[])if(vis[t]<2)T1.add(t);
    for(const o of GRI.get(k)||[]){if(!o.on)continue;/* ogni quadretto fa solo la sua parte, così un pezzo non si disegna due volte */const x0=Math.max(r[0],o.px,a*Q),y0=Math.max(r[1],o.py,b*Q),x1=Math.min(r[2],o.px+o.w,a*Q+Q),y1=Math.min(r[3],o.py+o.h,b*Q+Q);if(x1<=x0||y1<=y0||it&&depthCmp(o.L,it)<=0)continue;if(m.has(o))m.get(o).push([x0,y0,x1,y1]);else m.set(o,[[x0,y0,x1,y1]])}});
   q={v:SV,n:NB,r,t:[...T1],p:[...m].map(([o,R])=>[o,unisci(R)]).sort((a,b)=>a[0].t-b[0].t)};M.set(e,q)}for(const t of q.t)neb(t);return q.p};
 for(const r of X){const p=un(PZ,r.e||r,r,null);if(p.length)F.pezzi(p)}
 for(const it of L){const e=it[1],r=ing(e,it[2],it[3]);if(e.kind==='u'){if(e.ow!==ME)quadri(r,k=>{for(const t of NG.get(k)||[])if(vis[t]<2)neb(t)});continue}const p=e.kind==='p'?un(PZP,e.b,r,it):un(PZ,e.kind==='f'?e.p:e,r,it);if(p.length)it[5]=p}
 terra()};
/* la figura intera di un albero o di una roccia, già della misura giusta per lo zoom di adesso */
const figura=o=>{const m=M0.meta[o.k],im=ridotta(o.ro?roccia(o.k,o.q):ritaglio(o.k),m[2]/o.w/(dpr*Z));return[im,0,0,im.width,im.height,o.px,o.py,o.w,o.h]};
F.pezzi=l=>{for(const[o,R]of l){const q=figura(o);if(BU.length&&FLAG.has(o))buca(o,q,null,.86,R);else{const kx=q[3]/o.w,ky=q[4]/o.h;for(const[x0,y0,x1,y1]of R)ctx.drawImage(q[0],(x0-o.px)*kx,(y0-o.py)*ky,(x1-x0)*kx,(y1-y0)*ky,x0,y0,x1-x0,y1-y0)}}};
F.draw=o=>{const q=figura(o);if(BU.length&&FLAG.has(o))buca(o,q,null,.86);else ctx.drawImage(...q)};
F.leg=()=>({LO,BO,BU,FLAG,G,BUD,FO,svuota,sporca,QA,QT,acquaDiretta:v=>QNO=v});/* per le prove */
/* LEGGERO fine */
