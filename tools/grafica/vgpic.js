/* ---------- due mappe, una scheda grafica ----------
   Lo stesso disegno serve l'Alta Valcamonica ('vg', 192x128, coi livelli) e la mappa piccola di multiplayer, salvataggi vecchi e telefoni deboli ('vc', 96x64, in piano: tools/valle-piccola.py).
   F.mappa(k) mette da parte lo stato di una e riprende quello dell'altra; sulla scheda grafica restano i materiali, cambiano solo i pezzi della mappa (mapGL). */
const SAL={};let vs=0;
F.mappa=k=>{if(k===KM&&(k==='vg'||SAL.ok===res))return;
 if(k!==KM){SAL[KM]={COD,LV,WOOD,O,CE,XS,YS,LMAX,cut,R0,PIE,vs};KM=k}
 if(k==='vg'){W=192;H=128;X0=6144;M0.oy=480;({COD,LV,WOOD,O,CE,XS,YS,LMAX,cut,R0,PIE,vs}=SAL.vg)}else{W=96;H=64;X0=3072;M0.oy=150;SAL.ok=res;piccola()}
 I.cg=null;HOT.clear();GRI=null;NG=null;NT=[];SH=[];OG=[];TA=TB=0;FIR=-1;mb=null;if(G&&!G.lost){mapGL();G.ngv=null}};
/* boschi (un albero o due per ogni casella che ha legna), montagne e ghiaioni della mappa piccola */
function piccola(){const N0=W*H,NV=(W+1)*(H+1),K=n=>M0.keys.indexOf(n),h=(a,b)=>{const q=Math.sin(a*41.3+b*289.1)*21943.713;return q-Math.floor(q)},A0=M0.m0||M0.meta;
 COD=new Uint8Array(N0);for(let i=0;i<N0;i++)COD[i]=[0,1,1,9,3,4,2,2,2,9][VMAP.charCodeAt(i)-48];LV=new Float32Array(NV);LMAX=0;PIE=null;vs=0;WOOD=(u,v)=>COD[(v|0)*W+(u|0)]===1;cut=new Uint8Array(N0);R0=new Map();O=[];CE=new Map();
 const met=(n,u,v,s,q,tree)=>{const k=K(n),m=A0[k],x=48*(u-v)+X0,y=24*(u+v)+M0.oy;O.push({kind:'o',i:O.length,k,ro:M0.rocce[k],q,c:Math.min(H-1,v|0)*W+Math.min(W-1,u|0),x:u,y:v,t:u+v,px:x-m[6]*s,py:y-m[7]*s,w:m[4]*s,h:m[5]*s,ax:m[6]*s,ay:m[7]*s,f:1,tree:!!tree})};
 for(const r of res)if(r.rt==='tree'){const i=r.x,j=r.y,alto=VMAP[j*W+i]==='2',z=h(i>>2,j>>2),n=h(i,j)<.38?2:1;
  for(let a=0;a<n;a++){const e=h(i*3+a,j*5),f=h(j*3+a,i*7),L=alto?(z<.3?['la1','la2','la3','la4','ab2']:['ab1','ab2','ab3','ab4','ab5','ab6','la2']):z<.55?['fa','faggio-01--piena','ca1','ca2','fa','la3']:['ab2','ab4','fa','ca1','la1','ab5'];met(L[h(i+a*9,j*2)*L.length|0],i+.5+(e-.5)*.62,j+.5+(f-.5)*.62,(.50+.24*h(j+a,i*3))*(a?.78:1),2,1)}}
 const CI=[],cq=(i,j)=>i<0||j<0||i>=W||j>=H?3:COD[j*W+i];
 for(const[t,x,y]of VMT.t){const n=VMT.n[t],u=x/2,v=y/2;if(/^cima/.test(n)){CI.push([u,v]);met(n,u,v,.82+.3*h(x,y),2)}else if(/^cresta/.test(n)){if(COD[Math.min(H-1,v|0)*W+Math.min(W-1,u|0)]!==4&&v<H-1.5&&u<W-1.5)met(K(n)<0?'cresta-destra-1':n,u,v,.82+.3*h(x,y),2)}else if(n[0]==='g')met('ghi'+(1+(h(x,y)*4|0)),u,v,.8+.4*h(y,x),2)}
 /* dove il ghiacciaio o la roccia larga restano scoperti si alza un'altra cima */
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){const c=COD[j*W+i],u=i+.3+.4*h(i,j),v=j+.3+.4*h(j,i);if(c!==4&&c!==3)continue;let d=1;for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++)if(cq(i+a,j+b)!==3&&cq(i+a,j+b)!==4)d=0;if(!d&&!(c===4&&(i>W-3||j>H-3)))continue;if(CI.some(q=>Math.hypot(q[0]-u,q[1]-v)<2.7))continue;CI.push([u,v]);met(c===4?'cima-innevata-'+(1+(h(i,j*3)*2|0)):'cima-roccia-'+(4+(h(i*3,j)*2|0)),u,v,.62+.25*h(j*3,i),2)}
 for(let j=1;j<H-1;j++)for(let i=1;i<W-1;i++){const c=COD[j*W+i],p=h(i*5+1,j*3+2);if(c===3&&p<.16||c===9&&p<.012)met('affioramento-0'+(1+(p*1e3&1)),i+h(j,i),j+h(i+3,j),.42+.4*h(i,j+9),2)}
 semina();ordina()}
/* guadi di sassi dell'inizio partita, anche dove sono fissi (missioni salvate prima dell'alpha 104) */
const guadi=()=>{if(KM!=='vc'||GV)return GV?GVF.map(f=>[f[0],f[1],KM==='vc'?1.9:2.4]):null;const l=[];for(let k=0;k<N;k++)if(T[k]===FD&&!FDK[k])l.push([k%MW+.5,((k/MW)|0)+.5,1.7]);return l};
/* la mappa piccola è disegnata da qui? */
F.vc=()=>KM==='vc'&&NGON&&MAPK==='vc'&&!!G&&!G.lost;
F.piccola=()=>{if(!NGON||!F.sup())return;F.need(v=>{if(!v||MAPK!=='vc'||!NGON)return;F.mappa('vc');ghiaia();F.show(true)})};
/* passerelle di legno fisse sul fiume (missioni salvate prima dell'alpha 104): si disegnano come i ponti di adesso */
let PAS=null,PAK=null;F.pas=()=>{if(!F.vc())return[];if(PAK===FDK&&PAS.t===T)return PAS;PAK=FDK;PAS=[];PAS.t=T;PAS.m=new Map();const v=new Uint8Array(N);for(let k=0;k<N;k++)if(T[k]===FD&&FDK[k]&&!v[k]){const s=FDO[k]===1?1:MW;let n=1;v[k]=1;while(k+s*n<N&&T[k+s*n]===FD&&FDK[k+s*n]){v[k+s*n]=1;n++}const b={type:'bridge',built:1,ow:null,hp:1,maxhp:1,x:k%MW,y:(k/MW)|0,w:s===1?n:1,h:s===1?1:n};PAS.push(b);for(let q=0;q<n;q++)PAS.m.set(k+s*q,b)}return PAS};
F.pasIn=k=>F.pas().m?PAS.m.get(k):null;
