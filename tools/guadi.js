/* GUADI inizio — pochi guadi, diversi a ogni partita. Blocco gestito da tools/patch_guadi.py: modifica tools/guadi.js e rilancia lo script. */
/* I guadi dipendono solo dal seme della partita: sono uguali per tutti in multiplayer e nei salvataggi. GV = 1 se la partita li usa (cfg.gv);
   Forgia, Resistenza e salvataggi vecchi non ce l'hanno e tengono i guadi fissi di prima (vFords, COD). */
let GV=0;const GVN={vc:3,vg:5};
/* mappa grande: centri dei guadi fissi disegnati nei dati (texture C, verde): si richiudono e se ne aprono di nuovi */
const GVC=[[65.9,34.3],[78.6,35.2],[53.3,36.9],[91.2,38.4],[103.7,41.6],[43.5,45.2],[115.4,46.9],[127.5,51.2],[34,54],[187.3,53.6],[139.1,56],[151.8,57.6],[22.9,60.6],[164.2,61.1],[177,61],[6.8,62.5],[15.2,70],[18.1,81.3],[11.4,92.1],[2.4,101.2]];
let GVF=[];/* guadi della partita: [x,y] del centro */
function gFill(s,ok,D,d8){const q=[s];D[s]=0;for(let h=0;h<q.length;h++){const k=q[h],i=k%MW,j=(k/MW)|0;for(let b=-1;b<=1;b++)for(let a=-1;a<=1;a++){if((!a&&!b)||(!d8&&a&&b)||!inb(i+a,j+b))continue;const n=(j+b)*MW+i+a;if(D[n]<0&&ok(n)){D[n]=D[k]+1;q.push(n)}}}return q}
function gFords(){const vg=MAPK==='vg',n=GVN[vg?'vg':'vc'];FDO.fill(0);FDK.fill(0);GVF=[];
 for(let k=0;k<N;k++)if(T[k]===FD&&(!vg||GVC.some(c=>Math.hypot(k%MW+.5-c[0],((k/MW)|0)+.5-c[1])<1.9)))T[k]=WA;
 /* il fiume è lo specchio d'acqua più grande; D = distanza lungo il fiume da un capo all'altro */
 const wet=k=>T[k]===WA;let D=new Int32Array(N).fill(-1),R=[];for(let k=0;k<N;k++)if(wet(k)&&D[k]<0){const q=gFill(k,wet,D,1);if(q.length>R.length)R=q}
 D=new Int32Array(N).fill(-1);R=gFill(R[R.length-1],wet,D,1);const L=D[R[R.length-1]]+1;
 /* sponde: zone dove si cammina davvero, anche con gli alberi, separate dal fiume (i torrenti si attraversano); valgono solo quelle con un paese */
 const land=k=>T[k]!==WA&&T[k]!==RO&&T[k]!==SN&&!(resAt[k]&&!resAt[k].vg),Z0=new Int32Array(N).fill(-1),ZS=[],V=new Int32Array(N).fill(-1);for(let k=0;k<N;k++)if(land(k)&&V[k]<0){const q=gFill(k,land,V);for(const x of q)Z0[x]=ZS.length;ZS.push(0)}for(const c of CIVS){const z=Z0[c.cy*MW+c.cx];if(z>=0)ZS[z]=1}
 const cross=(k,a)=>{let i=k%MW,j=(k/MW)|0;const di=a===1?1:0,dj=1-di,w=(x,y)=>inb(x,y)&&T[y*MW+x]===WA;while(w(i-di,j-dj)){i-=di;j-=dj}let m=1;while(w(i+di*m,j+dj*m))if(++m>4)return null;const x0=i-di,y0=j-dj,x1=i+di*m,y1=j+dj*m;if(!inb(x0,y0)||!inb(x1,y1))return null;
  const e=y0*MW+x0,f=y1*MW+x1;if(!land(e)||!land(f)||!ZS[Z0[e]]||!ZS[Z0[f]])return null;const cx=i+(di?m/2:.5),cy=j+(dj?m/2:.5);if(CIVS.some(c=>Math.hypot(c.cx-cx,c.cy-cy)<5))return null;
  if(Z0[e]===Z0[f]&&brSame(x0,y0,x1,y1,40))return null;return{i,j,di,dj,m,a,cx,cy}};
 /* uno per ogni tratto di fiume; se in un tratto non ce n'è di buoni si cerca altrove */
 const DS=[];for(let s=0;s<n*2&&DS.length<n;s++){const C=R.filter(k=>(s>=n||(D[k]>=(s+.03)/n*L&&D[k]<(s+.97)/n*L))&&DS.every(d=>Math.abs(D[k]-d)>=(s<n?.4:.25)*L/n)).map(k=>[hash(k,777),k]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
  for(const[,k]of C){const A=cross(k,1),B=cross(k,2),q=A&&B?(B.m<A.m?B:A):A||B;if(!q)continue;DS.push(D[k]);GVF.push([q.cx,q.cy]);
   for(let t=0;t<q.m;t++){const x=(q.j+q.dj*t)*MW+q.i+q.di*t;T[x]=FD;FDO[x]=q.a}
   if(vg)for(const x of R)if(Math.hypot(x%MW+.5-q.cx,((x/MW)|0)+.5-q.cy)<1.9)T[x]=FD;break}}
 for(const k of R)if(T[k]===FD)EL[k]=.3}
/* ---------- il computer costruisce ponti dove il fiume gli allunga troppo la strada verso il nemico ---------- */
function aiBridge(p,mb,vill,cx,cy){if(!GV||FG.on||RZ.on||now<(p.brN||150)||vill.length<8)return;p.brN=now+20;const c=costOf('bridge',p);if(!afford(p,c)||mb.some(b=>b.type==='bridge'&&b.built<1)||mb.filter(b=>b.type==='bridge').length>=2)return;
 let tg=null,bd=1e9;for(const b of blds){if(b.type==='bridge'||!foe(b.ow,p.id)||!players[b.ow].alive)continue;const d=Math.hypot(b.x-cx,b.y-cy);if(d<bd){bd=d;tg=b}}if(!tg)return;
 PO=p.id;const ok=k=>pas(k%MW,(k/MW)|0),near=(x,y)=>{const t=freeNear(x|0,y|0);return t[1]*MW+t[0]},A=new Int32Array(N).fill(-1),B=new Int32Array(N).fill(-1),kt=near(tg.x+tg.w/2,tg.y+tg.h/2);gFill(near(cx,cy),ok,A);gFill(kt,ok,B);
 const d0=A[kt]<0?1e4:A[kt],Q=[];for(let k=0;k<N;k++){if(T[k]!==WA)continue;const i=k%MW,j=(k/MW)|0;for(const a of[1,2]){const di=a===1?1:0,dj=1-di;if(!inb(i-di,j-dj)||T[k-di-dj*MW]===WA)continue;let m=1;while(inb(i+di*m,j+dj*m)&&T[k+(di+dj*MW)*m]===WA)m++;if(m>BRMAX||!inb(i+di*m,j+dj*m))continue;
   const e=k-di-dj*MW,f=k+(di+dj*MW)*m;for(const[s,t]of[[e,f],[f,e]])if(A[s]>=0&&B[t]>=0){const d=A[s]+B[t]+m+1;if(d0-d>=18&&d0>=d*1.25)Q.push([d+m*2+A[s]*.3,i,j,a,s])}}}
 Q.sort((x,y)=>x[0]-y[0]);for(const[,i,j,a,s]of Q.slice(0,40)){if(!brRun(i,j,a,p.id))continue;const x=s%MW,y=(s/MW)|0,v=vill.filter(v=>v.st!=='build'&&v.st!=='repair').sort((u,w)=>Math.hypot(u.x-x,u.y-y)-Math.hypot(w.x-x,w.y-y)).slice(0,2);if(!v.length)return;if(!brPlace({x:i,y:j,a},v,p,p.id)){p.brN=now+150;return}}}
/* GUADI fine */
