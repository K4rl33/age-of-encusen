/* VALLE GRANDE inizio — mappa 'vg' (192x128 caselle, territorio vero, terreno a livelli). Blocco gestito da tools/patch_vg.py: modifica tools/vg.js e rilancia lo script.
   Dati in assets/vg/ (caricati solo quando si sceglie la mappa), prodotti da tools/valle-grande/gioco.py. Terreno, ombre, alberi e rocce in WebGL2 su #gw, sotto #g; edifici e unità restano su #g. Chi sta dietro un albero: F.copri ridisegna su #g solo il pezzo di albero che lo copre. Anche la nebbia è in WebGL; su #g si disegnano solo le caselle vicine a ciò che sta su #g (F.nebbia).
   mappa.bin: caselle [192*128] (0 prato 1 bosco 2 acqua 3 roccia 4 neve 5 guado o torrente 7 riva 8 pianura di montagna 9 alpeggio), livelli ai vertici ×8 [193*129], bosco a mezza casella [bit 384*256], oggetti.
   Regole: pareti, rocce e acqua fonda bloccano; nei boschi si passa a metà velocità; si costruisce solo in piano e sul terreno libero; oro e pietra ricchi nelle pianure di montagna. */
const VG=(()=>{
const F={ok:false,err:''},W=192,H=128,F12=12;let M0=null,I={},COD,LV,WOOD,O=[],CE,XS,YS,LMAX=0,G=null,cvw=null,cb=[],loading=false,FLATI=false,cut=null,R0=null;
const $s=i=>document.getElementById(i);
F.sup=()=>{try{if(F._s==null){const g=document.createElement('canvas').getContext('webgl2');F._s=!!g;const x=g&&g.getExtension('WEBGL_lose_context');if(x)x.loseContext()}return F._s}catch(e){return F._s=false}};
/* carica i file; poi chiama f(true) o f(false) */
F.need=f=>{if(F.ok){f(true);return}cb.push(f);if(loading)return;loading=true;const end=v=>{loading=false;const l=cb;cb=[];for(const q of l)q(v)};
 const im=n=>new Promise((ok,ko)=>{const i=new Image;i.onload=()=>ok([n,i]);i.onerror=()=>ko(new Error(n));i.src='assets/vg/'+n+'.webp'});
 Promise.all([fetch('assets/vg/mappa.json').then(r=>{if(!r.ok)throw 0;return r.json()}),fetch('assets/vg/mappa.bin').then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}),...['a','b','c','m-prato','m-sottobosco','m-alpeggio','m-roccia','m-greto','acqua','atlas'].map(im)])
 .then(([m,b,...l])=>{M0=m;for(const[n,i]of l)I[n]=i;dati(new Uint8Array(b));gl0();F.ok=true;end(true)}).catch(e=>{F.err=String(e&&e.message||e);end(false)})};
const fz=q=>q-Math.floor(q);
function dati(b){const N0=W*H,NV=(W+1)*(H+1),n=M0.n;COD=b.slice(0,N0);LV=new Float32Array(NV);for(let i=0;i<NV;i++){LV[i]=b[N0+i]/8;if(LV[i]>LMAX)LMAX=LV[i]}
 const wb=b.subarray(N0+NV,N0+NV+W*H/2);WOOD=(u,v)=>{const k=(v*2|0)*W*2+(u*2|0);return wb[k>>3]>>(7-(k&7))&1};
 const ob=b.slice(N0+NV+W*H/2),d=new DataView(ob.buffer),g=(a,i)=>d.getUint16(2*(a*n+i),true);O=[];CE=new Map();
 const cc=Object.values(M0.paesi);
 for(let i=0;i<n;i++){const ki=ob[n*6+i],m=M0.meta[ki],s=ob[n*7+i]/250,x=g(0,i)/4,y=g(1,i)/4,t=g(2,i)/200,dx=(x-6144)/48,u=(t+dx)/2,v=(t-dx)/2,ro=M0.rocce[ki];
  if(cc.some(c=>Math.max(Math.abs(u-c[0]),Math.abs(v-c[1]))<3.2))continue;const c=Math.min(H-1,v|0)*W+Math.min(W-1,u|0);
  /* le rocce hanno 5 tinte (calda ↔ fredda) e 5 luci già pronte */const q=ro?Math.max(0,Math.min(4,Math.round((Math.sin(x*.0021+y*.0034)*.55+fz(x*.017)*.5-.25)*2.5+2))):-1;
  O.push({kind:'o',i:O.length,k:ki,ro,q,c,x:u,y:v,t,px:x-m[6]*s,py:y-m[7]*s,w:m[4]*s,h:m[5]*s,ax:m[6]*s,ay:m[7]*s,f:1,tree:!ro&&M0.keys[ki]!=='ar'})}
 O.sort((a,b)=>a.t-b.t);O.forEach((o,i)=>{o.i=i;o.L=[o.t,o,0,0];CE.has(o.c)?CE.get(o.c).push(o):CE.set(o.c,[o])});
 XS=new Float32Array((W+1)*(H+1));YS=new Float32Array((W+1)*(H+1));for(let j=0,k=0;j<=H;j++)for(let i=0;i<=W;i++,k++){XS[k]=48*(i-j)+6144;YS[k]=24*(i+j)+M0.oy-LV[k]*M0.passo}}
/* altezza (in livelli) in un punto; F.up = pixel */
F.z=(x,y)=>{x=x<0?0:x>W-.001?W-.001:x;y=y<0?0:y>H-.001?H-.001:y;const i=x|0,j=y|0,a=x-i,b=y-j,k=j*(W+1)+i;return(LV[k]*(1-a)+LV[k+1]*a)*(1-b)+(LV[k+W+1]*(1-a)+LV[k+W+2]*a)*b};
F.up=(x,y)=>FLATI?0:F.z(x,y)*M0.passo;
/* dal punto sullo schermo alla casella: la superficie più vicina a chi guarda */
F.inv=(sx,sy)=>{const P=M0.passo,at=l=>{const a=(sx-OX)/48,b=(sy+l*P-OY)/24;return[(a+b)/2,(b-a)/2]};let hi=LMAX,p=at(hi);for(let l=LMAX;l>=0;l-=.125){const q=at(l);if(q[0]>=0&&q[1]>=0&&q[0]<=W&&q[1]<=H&&F.z(q[0],q[1])>=l-1e-4){let lo=l;for(let n=0;n<8;n++){const m=(lo+hi)/2,r=at(m);if(F.z(r[0],r[1])>=m)lo=m;else hi=m}return at(lo)}hi=l;p=q}return p};
F.flat=(x,y,s)=>{const l=LV[y*(W+1)+x];for(let j=y;j<=y+s;j++)for(let i=x;i<=x+s;i++)if(LV[j*(W+1)+i]!==l)return false;return true};
F.noB=(i,j,s)=>COD[j*W+i]===7;
const alb=k=>{const r=resAt[k];return!!r&&r.vg===1};
F.wood=(x,y)=>x>=0&&y>=0&&x<W&&y<H&&WOOD(x,y)&&!cut[(y|0)*W+(x|0)];
/* terreno, boschi e risorse di una partita: tutto dipende solo dal seme */
F.gen=()=>{cut=new Uint8Array(N);for(let k=0;k<N;k++){const c=COD[k];T[k]=[GR,FO,WA,RO,SN,FD,GR,GR,GR,GR][c];EL[k]=[.5,.7,.3,2,3,.3,.5,.5,1.3,1.3][c]}
 for(const c of CIVS){const p=M0.paesi[c.name];c.cx=p[0];c.cy=p[1]}
 if(GV)gFords();ghiaia();
 for(const[k,l]of CE)if(T[k]===FO&&l.some(o=>o.tree)){const r={kind:'r',rt:'tree',rk:'wood',x:k%MW,y:(k/MW)|0,amt:90,max:90,sp:'v-abete-1',vg:1};res.push(r);resAt[k]=r}else if(T[k]!==RO&&T[k]!==SN&&T[k]!==WA)for(const o of l)if(o.tree&&!resAt[k]){const r={kind:'r',rt:'tree',rk:'wood',x:k%MW,y:(k/MW)|0,amt:60,max:60,sp:'v-abete-1',vg:1};res.push(r);resAt[k]=r}
 const ok=(k,z)=>T[k]===GR&&!resAt[k]&&COD[k]!==7&&(z==null||COD[k]===z),far=(i,j,m)=>CIVS.every(c=>Math.hypot(i-c.cx,j-c.cy)>=m);
 /* stesse risorse per tutti: i gruppi stanno alla stessa distanza dal Centro, solo dove si arriva */
 const clu=(rt,c,ang,dist,n,amt)=>{let best=null,bd=1e9;for(let j=c.cy-dist-4;j<=c.cy+dist+4;j++)for(let i=c.cx-dist-4;i<=c.cx+dist+4;i++){if(!inb(i,j)||!ok(j*MW+i))continue;const d=Math.hypot(i-c.cx,j-c.cy);if(d<4.2)continue;let da=Math.abs(Math.atan2(j-c.cy,i-c.cx)-ang)%6.2832;if(da>3.1416)da=6.2832-da;const s=Math.abs(d-dist)*1.6+da*d*.55;if(s<bd){bd=s;best=[i,j]}}if(best)blob(rt,best[0],best[1],n,amt,c)};
 const blob=(rt,x,y,n,amt,c,z)=>{const q=[[x,y]],seen=new Set();let p=0;while(q.length&&p<n&&seen.size<200){const[i,j]=q.shift(),k=j*MW+i;if(!inb(i,j)||seen.has(k))continue;seen.add(k);if(ok(k,z)&&(!c||Math.hypot(i-c.cx,j-c.cy)>=4.2)){addRes(rt,i,j,amt);p++}q.push([i+1,j],[i-1,j],[i,j+1],[i,j-1])}return p};
 for(const c of CIVS){const a=(hash(c.ix,99)*6.28)-3.14;clu('berry',c,a,5,6,160);clu('gold',c,a+2,7,4,400);clu('stone',c,a+3.6,7,3,350);clu('gold',c,a+1,13,3,400);clu('berry',c,a+4.6,11,5,160)}
 for(let n=0,t=0;n<54&&t<20000;t++){const i=(hash(t,501)*MW)|0,j=(hash(t,502)*MH)|0;if(!ok(j*MW+i,0)||!far(i,j,14))continue;blob(n%3===0?'berry':n%3===1?'gold':'stone',i,j,n%3?3:5,n%3?400:160);n++}
 /* pianure di montagna: giacimenti ricchi, vale la pena salire */
 for(let n=0,t=0;n<16&&t<40000;t++){const i=(hash(t,601)*MW)|0,j=(hash(t,602)*MH)|0;if(!ok(j*MW+i,8))continue;let vic=false;for(let b=j-5;b<=j+5&&!vic;b++)for(let a=i-5;a<=i+5;a++)if(inb(a,b)&&resAt[b*MW+a]&&resAt[b*MW+a].amt>=600){vic=true;break}if(vic)continue;blob(n%2?'gold':'stone',i,j,2,700,null,8);n++}
 R0=new Map(res.map(r=>[r.y*MW+r.x,r.amt]))};
/* la ghiaia dei guadi sta nel verde della texture C (2 punti per casella): con i guadi di partita (GV) si ridisegna a ogni inizio */
function ghiaia(){if(GV){const w=I.c.width,h=I.c.height,c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(I.c,0,0);const d=g.getImageData(0,0,w,h),a=d.data;
  for(let y=0,k=1;y<h;y++)for(let x=0;x<w;x++,k+=4){let m=9;for(const f of GVF)m=Math.min(m,Math.hypot((x+.5)*W/w-f[0],(y+.5)*H/h-f[1]));a[k]=Math.round(255*Math.max(0,Math.min(1,(2.4-m)/.9)))}g.putImageData(d,0,0);I.cg=c}else I.cg=null;
 if(G&&!G.lost){const gl=G.gl;gl.activeTexture(gl.TEXTURE2);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,I.cg||I.c)}}
/* salvataggio: si scrivono solo le risorse toccate */
F.saveR=()=>{const g=[],c=[];for(const[k,a]of R0){const r=resAt[k];if(!r)g.push(k);else if(r.amt!==a)c.push([k,Math.round(r.amt*100)/100])}return{g,c}};
F.loadR=s=>{for(const k of s.g){const r=resAt[k];if(!r)continue;if(r.vg)cut[k]=1;resAt[k]=null}for(const[k,a]of s.c)if(resAt[k])resAt[k].amt=a;res=res.filter(r=>resAt[r.y*MW+r.x]===r)};
F.gone=r=>{if(r.vg)cut[r.y*MW+r.x]=1};
/* il tronco disegnato più vicino a (x,y) nella casella k; null se lì non ci sono alberi disegnati */
F.tronco=(k,x,y)=>{let b=null,bd=1e9;for(const o of CE&&CE.get(k)||[])if(o.tree){const d=(o.x-x)**2+(o.y-y)**2;if(d<bd){bd=d;b=o}}return b?[b.x,b.y]:null};
/* ---------- WebGL: terreno, acqua e ombre ---------- */
const VS=`#version 300 es
in vec3 p;uniform vec4 cam;uniform float passo,oy;out vec2 uv;out vec2 w;out float z;
void main(){uv=p.xy;z=p.z;w=vec2(48.*(p.x-p.y)+6144.,24.*(p.x+p.y)+oy-p.z*passo);gl_Position=vec4((w-cam.xy)*cam.zw,0,1);}`,FS=`#version 300 es
precision highp float;precision highp sampler2D;in vec2 uv;in vec2 w;in float z;out vec4 o;
uniform sampler2D A,B,C,NN,m0,m1,m2,m3,m4,wt,om,RM;uniform highp sampler2DArray RA;uniform float ron;uniform int rs[8];uniform vec2 vp;uniform float lod,tm,px;
vec4 N(vec2 p,float s,float k){return texture(NN,vec2(p.x,p.y*2.)/s/256.+k*vec2(.137,.271))-.5;}
float S(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
float mk;
vec3 T(sampler2D t){vec2 q=w/520.;return mix(textureLod(t,q,lod).rgb,textureLod(t,q+vec2(.61,.43),lod).rgb,mk);}
/* strade: il materiale di ogni epoca è un foglio di 24x24 caselle (Astra, tools/prep_astra.py), steso nel mondo: continua uguale dalla strada alla piazza. rs = strato di RA per epoca, -1 se non è ancora caricato */
vec3 rdM(vec2 u,int e){return textureGrad(RA,vec3(u/24.,float(rs[e])),dFdx(u)/24.,dFdy(u)/24.).rgb;}
void main(){
 vec4 a1=N(w,120.,1.),a2=N(w,40.,2.),a3=N(w,12.,3.),a4=N(w,9.,4.),big=N(w,260.,5.);
 vec4 nn=a1*.7+a2*.45+a3*.2;float n1=nn.r,n2=nn.g,fine=a4.r;mk=S((N(w,170.,6.).r+a2.b*.4)*3.+.5);
 vec2 k=(uv+nn.rg*1.1)/vec2(192.,128.);vec4 b=texture(B,k),c=texture(C,k),a=texture(A,uv/vec2(192.,128.));
 vec3 pr=T(m0),al=T(m2),ro=T(m3)*1.08;
 vec3 g=mix(pr,al,S((b.g-c.b-b.r*.5+fine*.5)*2.2+.5));g=mix(g,al*vec3(1.04,1.05,.92),S(big.r*2.2-.35)*.55);
 float fk=S((b.r-.5+fine*.35)*3.2+.5)*.9;if(fk>.01)g=mix(g,mix(pr*.8,T(m1)*1.12,S(a1.b*2.4+.55)),fk);
 g=mix(g,ro,S((b.b-.47+fine*.45)*4.+.5));g=mix(g,vec3(.91,.933,.965)*(1.+fine*.05),S((c.r-.47+fine*.4+n1*.35)*5.+.5));
 g*=1.+N(w,420.,7.).r*.16+a1.a*.12;
 vec2 cu=(uv+vec2(n1*.22+fine*.1,n2*.22-fine*.1))/vec2(192.,128.);float bl=texture(A,cu).b*1.012;
 float b2=texture(A,cu-vec2(.46,.12)/vec2(192.,128.)).b,cmp=1.-S((length(dFdy(uv))*px-.040)/.03);
 if(bl>.05||b2>.05){
  bl+=(a4.g*.10+N(w,20.,8.).r*.16)*S(bl*8.);float bu=texture(A,cu-vec2(.3)/vec2(192.,128.)).b,bd=texture(A,cu+vec2(.3)/vec2(192.,128.)).b;
  float up=S((bd-bu)*3.+.5),F=S((bl-.42)*26.);float col=cmp*N(vec2(w.x+w.y*.12,w.y*.1),7.,9.).r*.8+N(vec2(w.x-w.y*.2,w.y*.16),19.,10.).r*1.1;
  float sr=fract(z*4.2+N(vec2(w.x,w.y*1.6),46.,11.).r*1.5+a3.b*.45),gd=.70+.42*S(sr*1.5)+.5*S((sr-.8)*12.)*S((.99-sr)*40.);
  float lu=dot(ro,vec3(.3333));vec3 rk=(ro*.45+lu*vec3(1.06,1.,.9)*.55)*1.22*clamp(1.+.42*col,.5,1.5)*gd;
  gd=mix(.95,gd,cmp);rk=mix(rk,pr*.95,S((sr-.74)*10.)*S((.93-sr)*16.)*S(a2.a*5.-.1)*.75);
  g*=1.-.55*S((b2-.44)*14.)*(1.-F);g=mix(g,rk,F);float ed=cmp*S((bl-.40)*26.)*S((.50-bl)*18.);
  g=mix(g,vec3(.87,.83,.70)*(1.+fine*.4),ed*up*.62);g*=1.-.55*ed*(1.-up)*.7;}
 g*=1.+(a.r*255./255.-.498);
 float f=texture(A,(uv+nn.rg*.16)/vec2(192.,128.)).g*2.55-1.;
 if(f<1.3){float br=.30+a1.b*.75+fine*.12;vec3 gr=T(m4);g*=1.-.14*S((br+.16-f)/.12);g=mix(g,gr*.98,S((br-f)/.07));
  if(f<.1){float dp=S(-f/.55);vec3 wa=texture(wt,uv/2.+vec2(tm*.012,0.)).rgb*(1.12-.30*dp)+vec3(.04,.08,.03)*(1.-dp);
   vec3 gb=gr*.62+vec3(0.,.10,.133);wa=mix(wa,gb,(1.-S(-f/.2))*.55);
   float gu=texture(C,uv/vec2(192.,128.)).g;wa=mix(wa,gr*.8+vec3(.016,.08,.086),S(gu+n1*.6)*(.62+.3*S(a3.a*5.)));
   vec2 q=vec2(w.x+w.y*.6-tm*26.,w.y*1.3-w.x*.25);float fl=N(q,26.,12.).r+N(q,8.,13.).r*.6;
   float fo=S((fl-.40)/.1)*.5+S(1.-abs(f+.05)/.035)*S((N(w+vec2(tm*4.,0.),22.,14.).r+.12)*5.)*.75;wa=mix(wa,vec3(.84,.91,.91),clamp(fo,0.,1.)*.8);
   g*=1.-.38*S(1.-abs(f-.015)/.05)*.8;g=mix(g,wa,S(.5-f/.03));}}
 /* strade: q.r e q.g = distanza dal bordo di strada e piazza, b = epoca, a = strada in testa a un ponte; f = distanza dall'acqua: la strada si ferma prima del greto (tools/strade.js) */
 if(ron>.5){vec4 q=texture(RM,uv/vec2(192.,128.));int e=int(texelFetch(RM,ivec2(uv*8.),0).b*255.+.5);if(e>0&&rs[e]>=0&&max(q.r,q.g)>.01){
  float nz=(fine*.30+n1*.35)*(e==1?.42:e==2?.30:.07),d=max(min(.5-q.r,.5-q.g),min((.84-f)*.6,.5-q.a))+nz,aw=max(.045,length(fwidth(uv))*.7);
  vec3 c=rdM(uv,e);if(e>2)c*=1.-.2*S((d+.07)/.03);
  c*=(1.+(a.r*255./255.-.498))*(1.+a1.a*.12)*(1.+n1*.10);g=mix(g,vec3(.36,.29,.17)*(1.+fine*.5),S((.13+nz-d)/.17)*.55);g=mix(g,c,S(.5-d/aw));}}
 g=pow(clamp(g,0.,1.),vec3(.9))*1.03;
 g*=mix(vec3(1.),vec3(.40,.44,.50),texture(om,gl_FragCoord.xy/vp).r);
 o=vec4(g,1.);}`,VO=`#version 300 es
in vec2 q;in vec4 r;in vec4 t;in vec2 e;uniform vec4 cam;uniform vec2 as;out vec2 uv;
void main(){uv=(t.xy+q*t.zw)/as;vec2 p=r.xy+q*r.zw,a=r.xy+e;float h=a.y-p.y;p=vec2(a.x+(p.x-a.x)*.9+h*.62,a.y+h*.30);gl_Position=vec4((p-cam.xy)*cam.zw,0,1);}`,FO2=`#version 300 es
precision mediump float;in highp vec2 uv;uniform sampler2D at;out vec4 o;void main(){o=vec4(texture(at,uv).a);}`;
const VT=`#version 300 es
in vec2 q;in vec4 r;in vec4 t;in vec2 e;uniform vec4 cam;uniform vec2 as;out vec2 uv;flat out vec2 k;
void main(){uv=(t.xy+q*t.zw)/as;k=e;gl_Position=vec4((r.xy+q*r.zw-cam.xy)*cam.zw,0,1);}`,FT=`#version 300 es
precision mediump float;in highp vec2 uv;flat in vec2 k;uniform sampler2D at;out vec4 o;
void main(){vec4 c=texture(at,uv,-.6);float w=abs(k.x);vec3 t=k.x>0.?vec3(1.12,1.,.82):vec3(.93,1.,1.05);o=vec4(min((c.rgb*(1.-w)+dot(c.rgb,vec3(.33333))*t*w)*k.y,c.a),c.a);}`,VN=`#version 300 es
in vec2 p;uniform vec4 cam;uniform int lv;uniform highp sampler2D V;
void main(){int k=gl_VertexID/4,c=gl_VertexID%4;int v=int(texelFetch(V,ivec2(k%192,k/192),0).r*255.+.5);
 if(v!=lv){gl_Position=vec4(2,2,0,1);return;}float e=lv==0?2.:0.;vec2 d=c==0?vec2(0,-e):c==1?vec2(e,0):c==2?vec2(0,e):vec2(-e,0);gl_Position=vec4((p+d-cam.xy)*cam.zw,0,1);}`,FN=`#version 300 es
precision mediump float;uniform vec4 col;out vec4 o;void main(){o=col;}`;
const prog=(gl,v,f)=>{const p=gl.createProgram();for(const[t,x]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const s=gl.createShader(t);gl.shaderSource(s,x);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s)||'shader');gl.attachShader(p,s)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p)||'link');return p};
function gl0(){cvw=$s('gw');const lost=!G;const gl=cvw.getContext('webgl2',{antialias:false,alpha:false,stencil:true});if(!gl)throw Error('webgl2');
 if(lost){cvw.addEventListener('webglcontextlost',e=>{e.preventDefault();if(G)G.lost=true});cvw.addEventListener('webglcontextrestored',()=>{gl0()})}
 const tex=(u,src,rep,mip,pre)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+u);gl.bindTexture(gl.TEXTURE_2D,t);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!!pre);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
  if(src instanceof Uint8Array)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,256,256,0,gl.RGBA,gl.UNSIGNED_BYTE,src);else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);
  if(mip)gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);const w=rep?gl.REPEAT:gl.CLAMP_TO_EDGE;gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,w);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,w)};
 const ns=new Uint8Array(262144);let sd=1918;for(let i=0;i<ns.length;i++){sd=(sd*1664525+1013904223)>>>0;ns[i]=sd>>>24}
 tex(0,I.a);tex(1,I.b);tex(2,I.cg||I.c);tex(3,ns,1);tex(4,I['m-prato'],1,1);tex(5,I['m-sottobosco'],1,1);tex(6,I['m-alpeggio'],1,1);tex(7,I['m-roccia'],1,1);tex(8,I['m-greto'],1,1);tex(9,I.acqua,1,1);tex(10,I.atlas,0,1,1);
 const PG=prog(gl,VS,FS),PO=prog(gl,VO,FO2),PT=prog(gl,VT,FT),U=(p,n)=>gl.getUniformLocation(p,n);
 gl.useProgram(PO);gl.uniform1i(U(PO,'at'),10);gl.uniform2f(U(PO,'as'),...M0.atlas);gl.useProgram(PT);gl.uniform1i(U(PT,'at'),10);gl.uniform2f(U(PT,'as'),...M0.atlas);gl.useProgram(PG);['A','B','C','NN','m0','m1','m2','m3','m4','wt'].forEach((n,i)=>gl.uniform1i(U(PG,n),i));gl.uniform1i(U(PG,'om'),11);gl.uniform1i(U(PG,'RM'),14);gl.uniform1i(U(PG,'RA'),15);gl.uniform1f(U(PG,'passo'),M0.passo);gl.uniform1f(U(PG,'oy'),M0.oy);
 const nv=(W+1)*(H+1),vb=new Float32Array(nv*3);for(let j=0,k=0;j<=H;j++)for(let i=0;i<=W;i++){vb[k++]=i;vb[k++]=j;vb[k++]=LV[j*(W+1)+i]}
 const ib=new Uint16Array(W*H*6);let q=0;for(let s=0;s<W+H-1;s++)for(let i=Math.max(0,s-H+1);i<=Math.min(W-1,s);i++){const a=(s-i)*(W+1)+i;ib.set([a,a+1,a+W+1,a+1,a+W+2,a+W+1],q);q+=6}
 const va=gl.createVertexArray();gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,vb,gl.STATIC_DRAW);const lp=gl.getAttribLocation(PG,'p');gl.enableVertexAttribArray(lp);gl.vertexAttribPointer(lp,3,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,ib,gl.STATIC_DRAW);
 /* due elenchi di figure da mandare alla scheda grafica: ombre e oggetti */
 const elenco=P=>{const va=gl.createVertexArray(),d=new Float32Array(O.length*F12);gl.bindVertexArray(va);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,0,1,0,0,1,1,1]),gl.STATIC_DRAW);const lq=gl.getAttribLocation(P,'q');gl.enableVertexAttribArray(lq);gl.vertexAttribPointer(lq,2,gl.FLOAT,false,0,0);
  const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,d.byteLength,gl.DYNAMIC_DRAW);for(const[nm,sz,of]of[['r',4,0],['t',4,16],['e',2,32]]){const l=gl.getAttribLocation(P,nm);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,sz,gl.FLOAT,false,F12*4,of);gl.vertexAttribDivisor(l,1)}
  return{P,va,b,d,cam:U(P,'cam')}};
 /* nebbia: 4 vertici per casella, lo stato di ognuna sta in una texture (13) */
 const PN=prog(gl,VN,FN),vn=gl.createVertexArray(),fv=new Float32Array(W*H*8),fi=new Uint32Array(W*H*6);for(let k=0;k<W*H;k++){const a=(k/W|0)*(W+1)+k%W,b=a+W+1;[a,a+1,b+1,b].forEach((n,i)=>{const u=n%(W+1),v=n/(W+1)|0,p=(u===W)-(u===0),q=(v===H)-(v===0);fv[k*8+i*2]=XS[n]+8*(p-q);fv[k*8+i*2+1]=YS[n]+4*(p+q)});/* sul margine la nebbia esce di qualche pixel dalla mappa: a mappa coperta non si deve vedere nemmeno il filo del terreno */fi.set([k*4,k*4+1,k*4+2,k*4,k*4+2,k*4+3],k*6)}
 gl.bindVertexArray(vn);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,fv,gl.STATIC_DRAW);const ln=gl.getAttribLocation(PN,'p');gl.enableVertexAttribArray(ln);gl.vertexAttribPointer(ln,2,gl.FLOAT,false,0,0);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,fi,gl.STATIC_DRAW);
 gl.activeTexture(gl.TEXTURE13);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);gl.useProgram(PN);gl.uniform1i(U(PN,'V'),13);
 gl.bindVertexArray(null);G={gl,PN,vn,nn:fi.length,un:{cam:U(PN,'cam'),lv:U(PN,'lv'),col:U(PN,'col')},PG,va,om:elenco(PO),og:elenco(PT),n:ib.length,ft:gl.createTexture(),fb:gl.createFramebuffer(),fw:0,fh:0,tt:gl.createTexture(),tb:gl.createFramebuffer(),tw:0,th:0,u:Object.fromEntries(['cam','lod','tm','vp','px','ron','rs'].map(n=>[n,U(PG,n)])),lost:false}}
/* risoluzione del solo terreno: scende da sola se il telefono fatica */
let RS=1,ft=0,fn=0,fl=0;function ritmo(){const t=performance.now(),d=t-fl;fl=t;if(d>250||d<=0)return;ft+=d;if(++fn<90)return;const m=ft/fn;ft=fn=0;if(m>27&&RS>.5)RS=RS>.8?.7:.5}
F.q=()=>RS;
F.show=v=>{const c=$s('gw');if(c)c.style.display=v?'block':'none'};
/* disegna un elenco di figure in un colpo solo */
function figure(E,l,f,c4){const{gl}=G,D0=E.d;let b=0;for(const o of l){const a=M0.meta[o.k];D0[b]=o.px;D0[b+1]=o.py;D0[b+2]=o.w;D0[b+3]=o.h;D0[b+4]=a[0];D0[b+5]=a[1];D0[b+6]=a[2];D0[b+7]=a[3];f(D0,b+8,o);b+=F12}if(!b)return;
 gl.bindBuffer(gl.ARRAY_BUFFER,E.b);gl.bufferSubData(gl.ARRAY_BUFFER,0,D0,0,b);gl.useProgram(E.P);gl.uniform4f(E.cam,...c4);gl.bindVertexArray(E.va);gl.enable(gl.BLEND);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,l.length);gl.disable(gl.BLEND)}
/* strade: carica sulla scheda grafica la forma (solo i pezzi cambiati) e i materiali delle epoche che hanno strade */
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
const TLU=[.94,1.05,1,.97,1.06];
function terra(sh,og){if(!G||G.lost)return;const{gl,u}=G,w=Math.round(cv.width*RS),h=Math.round(cv.height*RS);if(cvw.width!==cv.width||cvw.height!==cv.height){cvw.width=cv.width;cvw.height=cv.height}
 const vw=cv.width/dpr/Z,vh=cv.height/dpr/Z,c4=[cam.x+vw/2,cam.y+vh/2,2/vw,-2/vh],px=Z*dpr*RS,sw=w>>1,s2=h>>1;
 if(sw!==G.fw||s2!==G.fh){G.fw=sw;G.fh=s2;gl.activeTexture(gl.TEXTURE11);gl.bindTexture(gl.TEXTURE_2D,G.ft);gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,sw,s2,0,gl.RED,gl.UNSIGNED_BYTE,null);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);gl.bindFramebuffer(gl.FRAMEBUFFER,G.fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,G.ft,0)}
 gl.bindFramebuffer(gl.FRAMEBUFFER,G.fb);gl.viewport(0,0,sw,s2);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.blendEquation(gl.MAX);gl.blendFunc(gl.ONE,gl.ONE);figure(G.om,sh,(D,b,o)=>{D[b]=o.ax;D[b+1]=o.ay},c4);gl.blendEquation(gl.FUNC_ADD);
 /* se il telefono fatica solo il terreno scende di risoluzione: si disegna a parte e si ingrandisce, gli alberi restano nitidi */
 const low=w!==cv.width||h!==cv.height;if(low&&(w!==G.tw||h!==G.th)){G.tw=w;G.th=h;gl.activeTexture(gl.TEXTURE12);gl.bindTexture(gl.TEXTURE_2D,G.tt);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.bindFramebuffer(gl.FRAMEBUFFER,G.tb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,G.tt,0)}
 gl.bindFramebuffer(gl.FRAMEBUFFER,low?G.tb:null);gl.viewport(0,0,w,h);gl.clearColor(.051,.11,.094,1);gl.clear(gl.COLOR_BUFFER_BIT);const rdy=strade();gl.useProgram(G.PG);gl.uniform1f(u.ron,rdy);gl.uniform1iv(u.rs,RDL);gl.uniform2f(u.vp,w,h);gl.uniform1f(u.px,px);gl.uniform4f(u.cam,...c4);gl.uniform1f(u.lod,Math.max(0,Math.log2(512/520/px)));gl.uniform1f(u.tm,performance.now()/1000%600);gl.bindVertexArray(G.va);gl.drawElements(gl.TRIANGLES,G.n,gl.UNSIGNED_SHORT,0);
 if(low){gl.bindFramebuffer(gl.READ_FRAMEBUFFER,G.tb);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,null);gl.blitFramebuffer(0,0,w,h,0,0,cv.width,cv.height,gl.COLOR_BUFFER_BIT,gl.LINEAR);gl.bindFramebuffer(gl.FRAMEBUFFER,null)}
 gl.viewport(0,0,cv.width,cv.height);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);figure(G.og,og,(D,b,o)=>{D[b]=o.ro?(o.q-2)/2*.75:0;D[b+1]=o.ro?TLU[o.q]:1},c4);
 /* nebbia; lo stencil fa contare una volta sola le caselle che si sovrappongono */
 gl.activeTexture(gl.TEXTURE13);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,W,H,0,gl.RED,gl.UNSIGNED_BYTE,NV);gl.useProgram(G.PN);gl.uniform4f(G.un.cam,...c4);gl.bindVertexArray(G.vn);gl.clear(gl.STENCIL_BUFFER_BIT);gl.enable(gl.BLEND);gl.enable(gl.STENCIL_TEST);gl.stencilFunc(gl.EQUAL,0,255);gl.stencilOp(gl.KEEP,gl.KEEP,gl.INCR);
 for(const lv of[0,1]){gl.uniform1i(G.un.lv,lv);if(lv)gl.uniform4f(G.un.col,8/255*.42,16/255*.42,13/255*.42,.42);else gl.uniform4f(G.un.col,11/255,21/255,18/255,1);gl.drawElements(gl.TRIANGLES,G.nn,gl.UNSIGNED_INT,0)}
 gl.disable(gl.STENCIL_TEST);gl.disable(gl.BLEND);gl.bindVertexArray(null)}
/* ---------- oggetti sul canvas del gioco ---------- */
const TINTE=new Map();function roccia(k,q){const id=k*8+q;let c=TINTE.get(id);if(c)return c;const m=M0.meta[k],s=q===2?0:(q-2)/2*.75;c=document.createElement('canvas');c.width=m[2];c.height=m[3];const g=c.getContext('2d');g.drawImage(I.atlas,m[0],m[1],m[2],m[3],0,0,m[2],m[3]);
 try{const d=g.getImageData(0,0,m[2],m[3]),a=d.data,t=s>0?[1.12,1,.82]:[.93,1,1.05],w=Math.abs(s),l=TLU[q];for(let i=0;i<a.length;i+=4){if(!a[i+3])continue;const y=(a[i]+a[i+1]+a[i+2])/3;for(let n=0;n<3;n++)a[i+n]=(a[i+n]*(1-w)+y*t[n]*w)*l}g.putImageData(d,0,0)}catch(e){}
 TINTE.set(id,c);return c}
F.draw=o=>{const m=M0.meta[o.k];if(o.f<1)ctx.globalAlpha=o.f;if(o.ro)ctx.drawImage(roccia(o.k,o.q),o.px,o.py,o.w,o.h);else ctx.drawImage(I.atlas,m[0],m[1],m[2],m[3],o.px,o.py,o.w,o.h);if(o.f<1)ctx.globalAlpha=1};
const viva=o=>{const r=resAt[o.c];if(o.tree){if(!r||!r.vg)return false}else if(r&&!r.vg)return false;return!bAt[o.c]&&!rdVe(o.c)};
let HOT=new Set(),FR=0,GRI=null,NG=null,NT=[],SH=[],OG=[];const NV=new Uint8Array(W*H),NS=new Int32Array(W*H);const Q=128,QW=1e3;
/* mette in L gli oggetti visibili e disegna il terreno; torna i limiti di caselle da guardare */
F.scene=(L,vx0,vy0,vx1,vy1)=>{ritmo();FR++;const okg=G&&!G.lost,og=[],sr=new Set();for(const e of sel)if(e.vg)sr.add(e);if(FL&&FL.e&&FL.e.vg)sr.add(FL.e);const sh=[],n=O.length,x1=vx1-60,y1=vy1-60,x0=vx0+60,y0=vy0+20;for(let i=0;i<n;i++){const o=O[i];if(o.px>x1||o.px+o.w<x0||o.py>y1||o.py+o.h<y0||!vis[o.c]||!viva(o))continue;if(!o.ro)sh.push(o);if(okg&&!HOT.has(o)&&!(sr.size&&o.tree&&sr.has(resAt[o.c]))){o.fr=FR;og.push(o);continue}o.fr=0;const l=o.L;l[2]=o.px+o.ax;l[3]=o.py+o.ay;L.push(l)}
 /* chi sta dietro un albero o una roccia: l'albero si schiarisce appena e la figura si rivede in trasparenza */
 const want=new Set();for(const u of units){if(u.dead||(u.ow!==ME&&!visTo(u,ME)))continue;const p=iso(u.x,u.y);if(p[0]<x0||p[0]>x1||p[1]<y0||p[1]>y1){u.cop=0;continue}u.cop=0;const iu=u.x|0,iv=u.y|0,ut=u.x+u.y;
  for(let b=-1;b<=4;b++)for(let a=-1;a<=4;a++){const l=CE.get((iv+b)*W+iu+a);if(l)for(const o of l)if(o.t>ut&&p[0]+5>o.px+o.w*.22&&p[0]-5<o.px+o.w*.78&&p[1]-8>o.py+o.h*.12&&p[1]-34<o.py+o.h*.8&&viva(o)){want.add(o);u.cop=1}}}
 for(const o of want)HOT.add(o);for(const o of HOT){o.f+=((want.has(o)?.8:1)-o.f)*.18;if(!want.has(o)&&o.f>.99){o.f=1;HOT.delete(o)}}
 SH=sh;OG=og};
/* ingombro sullo schermo (abbondante) di ciò che si disegna su #g */
const ing=(e,x,y)=>{if(e.kind==='u')return e.type==='cart'?[x-75,y-95,x+75,y+35]:e.type==='hero'?[x-60,y-96,x+60,y+34]:[x-34,y-62,x+34,y+18];if(e.kind==='r')return[x-45,y-75,x+45,y+30];if(e.kind==='o')return[Math.min(e.px,x-24),e.py,Math.max(e.px+e.w,x+24),Math.max(e.py+e.h,y+14)];if(e.kind==='p')return[x-8,y-102,x+22,y-50];
 if(e.kind==='b'){const f=(e.w+e.h)*24+4,d=D.b1[BN[e.type]+'--'+(e.built<1?'costruzione':'completo')],a=d&&e.type!=='market'&&e.type!=='wall'?[d[4],d[2]-d[4],d[5]+30]:[150,150,240];return[x-Math.max(f,a[0]),y-Math.max(f/2+30,a[2]),x+Math.max(f,a[1]),y+f/2+30]}return[x-150,y-230,x+150,y+60]};
/* gli alberi stanno sotto #g: dove un albero o una roccia sta davanti a un edificio, a una persona o a un resto (X = ciò che sta a terra), se ne ridisegna su #g solo il pezzo che lo copre */
F.copri=(L,X)=>{if(!GRI){GRI=new Map();for(const o of O)for(let b=Math.floor(o.py/Q);b<=Math.floor((o.py+o.h)/Q);b++)for(let a=Math.floor(o.px/Q);a<=Math.floor((o.px+o.w)/Q);a++){const k=b*QW+a;if(GRI.has(k))GRI.get(k).push(o);else GRI.set(k,[o])}
  NG=new Map();for(let t=0;t<W*H;t++){const k=t+(t/W|0),k2=k+W+1,y0=Math.min(YS[k],YS[k+1],YS[k2],YS[k2+1])-2,y1=Math.max(YS[k],YS[k+1],YS[k2],YS[k2+1])+2;for(let b=Math.floor(y0/Q);b<=Math.floor(y1/Q);b++)for(let a=Math.floor((XS[k2]-2)/Q);a<=Math.floor((XS[k+1]+2)/Q);a++){const c=b*QW+a;if(NG.has(c))NG.get(c).push(t);else NG.set(c,[t])}}}
 NT=[];NV.set(vis);if(!G||G.lost)return;
 const m=new Map(),un=(r,it)=>{for(let b=Math.floor(r[1]/Q);b<=Math.floor(r[3]/Q);b++)for(let a=Math.floor(r[0]/Q);a<=Math.floor(r[2]/Q);a++){const nt=NG.get(b*QW+a);if(nt)for(const t of nt)if(vis[t]<2&&NS[t]!==FR){NS[t]=FR;NT.push(t);if(vis[t])NV[t]=3}const l=GRI.get(b*QW+a);if(!l)continue;for(const o of l){if(o.fr!==FR)continue;/* ogni quadretto fa solo la sua parte, così un pezzo non si disegna due volte */const x0=Math.max(r[0],o.px,a*Q),y0=Math.max(r[1],o.py,b*Q),x1=Math.min(r[2],o.px+o.w,a*Q+Q),y1=Math.min(r[3],o.py+o.h,b*Q+Q);if(x1<=x0||y1<=y0||(it&&depthCmp(o.L,it)<=0))continue;const q=m.get(o);if(q)q.push([x0,y0,x1,y1]);else m.set(o,[[x0,y0,x1,y1]])}}};
 for(const it of L)un(ing(it[1],it[2],it[3]),it);for(const r of X)un(r,null);for(const[o,R]of m)L.push([o.t,{kind:'q',o,R},o.px+o.ax,o.py+o.ay]);terra(SH,OG)};
F.pezzi=e=>{const o=e.o,m=M0.meta[o.k],im=o.ro?roccia(o.k,o.q):I.atlas,ox=o.ro?0:m[0],oy=o.ro?0:m[1],kx=m[2]/o.w,ky=m[3]/o.h;for(const[x0,y0,x1,y1]of e.R)ctx.drawImage(im,ox+(x0-o.px)*kx,oy+(y0-o.py)*ky,(x1-x0)*kx,(y1-y0)*ky,x0,y0,x1-x0,y1-y0)};
/* nebbia: la disegna terra() sotto #g; qui solo le caselle (NT) che possono coprire qualcosa di #g. Quelle in penombra il WebGL le salta (valore 3), così non si scuriscono due volte */
F.nebbia=(vx0,vy0,vx1,vy1)=>{if(G&&!G.lost){for(const lv of[0,1]){const e=lv?0:2;ctx.beginPath();for(const t of NT){if(vis[t]!==lv)continue;const k=t+(t/W|0),k2=k+W+1;ctx.moveTo(XS[k],YS[k]-e);ctx.lineTo(XS[k+1]+e,YS[k+1]);ctx.lineTo(XS[k2+1],YS[k2+1]+e);ctx.lineTo(XS[k2]-e,YS[k2])}ctx.fillStyle=lv?'rgba(8,16,13,.42)':'#0b1512';ctx.fill()}return}
 const lim=(x,y)=>{const a=(x-OX)/48,b=(y-OY)/24;return[(a+b)/2,(b-a)/2]},P=LMAX*M0.passo,i0=Math.max(0,Math.floor(lim(vx0,vy0)[0])),i1=Math.min(W-1,Math.ceil(lim(vx1,vy1+P)[0])),j0=Math.max(0,Math.floor(lim(vx1,vy0)[1])),j1=Math.min(H-1,Math.ceil(lim(vx0,vy1+P)[1]));
 for(const lv of[0,1]){ctx.beginPath();for(let j=j0;j<=j1;j++)for(let i=i0;i<=i1;i++){if(vis[j*W+i]!==lv)continue;const k=j*(W+1)+i,k2=k+W+1;if(XS[k2]>vx1||XS[k+1]<vx0||YS[k]>vy1&&YS[k2+1]>vy1||YS[k2+1]<vy0&&YS[k]<vy0)continue;const e=lv?0:1;ctx.moveTo(XS[k],YS[k]-1-e);ctx.lineTo(XS[k+1]+1+e,YS[k+1]);ctx.lineTo(XS[k2+1],YS[k2+1]+1+e);ctx.lineTo(XS[k2]-1-e,YS[k2])}ctx.fillStyle=lv?'rgba(8,16,13,.42)':'#0b1512';ctx.fill()}};
/* ---------- minimappa (in piano) ---------- */
const MC=[[127,156,60],[62,84,40],[63,127,154],[128,123,114],[232,236,239],[96,140,130],0,[127,156,60],[150,160,74],[163,156,82]];let mb=null,mf=null,md=null;
const px=(f)=>{const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d'),d=g.createImageData(W,H);f(d.data);g.putImageData(d,0,0);return c};
F.miniB=()=>{mb=px(a=>{for(let k=0;k<W*H;k++){const c=MC[COD[k]===5&&T[k]===WA?2:COD[k]===2&&T[k]===FD?5:COD[k]],s=1+Math.max(-.25,Math.min(.25,(LV[(k/W|0)*(W+1)+k%W]-LV[((k/W|0)+1)*(W+1)+k%W+1])*.3));for(let n=0;n<3;n++)a[k*4+n]=Math.min(255,c[n]*s);a[k*4+3]=255}});mf=document.createElement('canvas');mf.width=W;mf.height=H;md=mf.getContext('2d').createImageData(W,H)};
F.mini=(g,w,h)=>{if(!mb)F.miniB();const sx=w/WW,sy=h/WH;g.setTransform(1,0,0,1,0,0);g.fillStyle='#0d1c18';g.fillRect(0,0,w,h);const a=md.data;for(let k=0;k<W*H;k++){a[k*4]=5;a[k*4+1]=10;a[k*4+2]=8;a[k*4+3]=vis[k]===2?0:vis[k]?105:245}mf.getContext('2d').putImageData(md,0,0);
 g.setTransform(sx*48,sy*24,-sx*48,sy*24,OX*sx,OY*sy);g.imageSmoothingEnabled=true;g.drawImage(mb,0,0);g.drawImage(mf,0,0);g.setTransform(sx,0,0,sy,0,0);FLATI=true;
 for(const b of blds){if(b.ow!==ME&&!visTo(b,ME))continue;const p=iso(b.x+b.w/2,b.y+b.h/2);g.fillStyle=players[b.ow].color;g.fillRect(p[0]-110,p[1]-110,220,220)}
 for(const u of units){if(u.ow!==ME&&!visTo(u,ME))continue;const p=iso(u.x,u.y);g.fillStyle=PC[u.ow][2];g.fillRect(p[0]-85,p[1]-85,170,170)}FLATI=false;
 const vw=cv.clientWidth/Z,vh=cv.clientHeight/Z,q=F.inv(cam.x+vw/2,cam.y+vh/2),d=F.z(q[0],q[1])*M0.passo;g.strokeStyle='#fff';g.lineWidth=2/sx;g.strokeRect(cam.x,cam.y+d,vw,vh)};
F.miniPt=(wx,wy)=>{const a=(wx-OX)/48,b=(wy-OY)/24;centerOn(Math.max(0,Math.min(W,(a+b)/2)),Math.max(0,Math.min(H,(b-a)/2)))};
F.dbg=()=>({COD,LV,O,CE,LMAX});
/* ---------- scelta nel menu ---------- */
/* dalla build 69 è l'unica mappa della partita classica; dalla 106 anche di Forgia e Resistenza; la vecchia ('vc') resta per multiplayer, salvataggi vecchi e telefoni senza WebGL2 */
F.pick=()=>F.sup()?'vg':'vc';
F.init=()=>{if(!F.sup())$s('mapTxt').textContent="Questo dispositivo non può disegnare l'Alta Valcamonica: si gioca su una mappa più piccola."};
/* prepara la mappa e poi parte */
F.go=(k,f,no)=>{if(k!=='vg'||F.ok){f();return}toast('Preparo l\'Alta Valcamonica…');F.need(v=>{if(v)f();else if(no){toast('Non riesco a caricare l\'Alta Valcamonica: si gioca sulla mappa più piccola');no()}else toast('Non riesco a caricare l\'Alta Valcamonica: controlla la connessione')})};
return F})();
/* VALLE GRANDE fine */
