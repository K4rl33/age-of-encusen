/* PERCORSI inizio — le strade dei gruppi si calcolano un po' per quadro (Carlo, 28/12/2026: «Secondo me anche le truppe facevano scattare»). Blocco gestito da tools/patch_truppe.py: modifica tools/percorsi.js e rilancia lo script.
   Prima, con un ordine a 100 soldati, si calcolavano 100 strade nello stesso quadro, e nell'attacco si rifacevano tutte insieme ogni 1,2 secondi: il gioco si fermava ogni volta.
   Ora: 1) la ricerca è la stessa, casella per casella, ma con meno lavoro; 2) ogni quadro ha un tetto di caselle da esaminare (PCMAX) e chi resta fuori parte nei quadri dopo, intanto segue la strada che aveva;
   3) chi attacca rifà la strada solo se il nemico si è spostato davvero; 4) se una meta non si raggiunge, i compagni usano la risposta già trovata invece di cercare di nuovo in tutta la mappa. */
let G=new Float32Array(N),GS=new Int32Array(N),CL=new Int32Array(N),CF=new Int32Array(N),stamp=0;
const PCMAX=3500,PV={q:PCMAX,Q:new Map(),R:new WeakMap(),A:null,hf:new Float64Array(8192),hk:new Int32Array(8192),fuori:null};
function astar(fx,fy,goal,hx,hy,maxIt=MAPK==='vg'?25000:7000){const vg=MAPK==='vg',HF=rdHf();const sx=Math.max(0,Math.min(MW-1,fx|0)),sy=Math.max(0,Math.min(MH-1,fy|0));if(psMeta(goal,sx,sy,[fx,fy]))return[];
 const s=sy*MW+sx,X=pcFuori(s,goal,hx,hy);if(X){if(X===s)return[];const a=X%MW,b=(X/MW)|0;goal=(i,j)=>i===a&&j===b;hx=a+.5;hy=b+.5}
 stamp++;if(!PV.A||PV.A.length!==N)PV.A=new Int32Array(N);
 /* pas() una volta sola per casella: A = 3*giro se non si passa, +1 se è libera, +2 se è il bordo di un edificio (tools/passa.js), dove si va solo dritti */
 const A=PV.A,s3=stamp*3,va=(i,j)=>{if(i<0||j<0||i>=MW||j>=MH)return 0;const k=j*MW+i,a=A[k]-s3;if(a>=0)return a;const v=pas(i,j)?1:psBordo(k)?2:0;A[k]=s3+v;return v};
 const H=(i,j)=>{const dx=Math.abs(i+.5-hx),dy=Math.abs(j+.5-hy);return HF*(Math.max(dx,dy)+.414*Math.min(dx,dy))};
 let hf=PV.hf,hk=PV.hk,L=0;
 const push=(f,k)=>{if(L===hf.length){const a=new Float64Array(L*2),b=new Int32Array(L*2);a.set(hf);b.set(hk);hf=PV.hf=a;hk=PV.hk=b}let n=L++;while(n>0){const p=(n-1)>>1;if(hf[p]<=f)break;hf[n]=hf[p];hk[n]=hk[p];n=p}hf[n]=f;hk[n]=k};
 const pop=()=>{const k=hk[0];L--;if(L){const f=hf[L],q=hk[L];let n=0;for(;;){const l=2*n+1,r=l+1;let m=n,v=f;if(l<L&&hf[l]<v){m=l;v=hf[l]}if(r<L&&hf[r]<v)m=r;if(m===n)break;hf[n]=hf[m];hk[n]=hk[m];n=m}hf[n]=f;hk[n]=q}return k};
 G[s]=0;GS[s]=stamp;CF[s]=-1;let best=s,bh=H(sx,sy),it=0,ok=false;push(bh,s);
 while(L&&it++<maxIt){const k=pop();if(CL[k]===stamp)continue;CL[k]=stamp;const i=k%MW,j=(k/MW)|0;
  if(k!==s&&psMeta(goal,i,j)){best=k;ok=true;break}
  const h=H(i,j);if(h<bh&&!psCasa(k)){bh=h;best=k}
  const g=G[k],V=[va(i,j-1),va(i-1,j),va(i+1,j),va(i,j+1)];
  for(let dj=-1;dj<=1;dj++)for(let di=-1;di<=1;di++){if(!di&&!dj)continue;let c=1;
   if(di&&dj){if(V[di<0?1:2]!==1||V[dj<0?0:3]!==1||va(i+di,j+dj)!==1)continue;c=1.414}else{const v=V[di?(di<0?1:2):dj<0?0:3];if(!v||v===2&&!va(i,j))continue;if(v===2)c=PSC}
   const ni=i+di,nj=j+dj,nk=nj*MW+ni;if(CL[nk]===stamp)continue;const ng=g+c*rdCost(nk,ni,nj,vg);if(GS[nk]!==stamp||ng<G[nk]){G[nk]=ng;GS[nk]=stamp;CF[nk]=k;push(ng+H(ni,nj),nk)}}}
 PV.q-=it;PV.it=it;if(!ok&&!L)pcNota(best,hx,hy);
 const path=[];let k=best,n=-1;while(k!==s&&k>=0){const i=k%MW,j=(k/MW)|0;path.push(psCasa(k)?psPt(i,j):[i+.5,j+.5]);n=k;k=CF[k]}return psVia(path.reverse(),s,n,fx,fy)}
/* meta che non si raggiunge: si tiene a mente tutta la zona esplorata (vale due secondi). Chi parte dalla stessa zona verso lo stesso posto va dritto alla casella migliore più vicina a lui */
function pcNota(best,hx,hy){const F=PV.fuori&&PV.fuori.R.length===N?PV.fuori:PV.fuori={R:new Int32Array(N)};F.n=stamp;for(let k=0;k<N;k++)if(CL[k]===stamp)F.R[k]=stamp;F.b=best;F.x=hx;F.y=hy;F.t=now;F.o=PO}
function pcFuori(s,goal,hx,hy){const F=PV.fuori;if(!F||F.R.length!==N||F.R[s]!==F.n||F.o!==PO||now<F.t||now-F.t>2||Math.abs(hx-F.x)+Math.abs(hy-F.y)>9)return 0;
 const bi=F.b%MW,bj=(F.b/MW)|0;let b=0,m=1e9;for(let j=Math.max(0,bj-5);j<=Math.min(MH-1,bj+5);j++)for(let i=Math.max(0,bi-5);i<=Math.min(MW-1,bi+5);i++){const k=j*MW+i;if(F.R[k]!==F.n)continue;if(psMeta(goal,i,j))return 0;if(psCasa(k))continue;const d=Math.hypot(i+.5-hx,j+.5-hy);if(d<m){m=d;b=k}}return b}
function goTo(u,goal,hx,hy){if(now-u.lp<.5)return;u.lp=now;PO=u.ow;u.path=astar(u.x,u.y,goal,hx,hy);if(u.st==='attack'&&UT[u.type].mil)wallBlock(u,goal,hx,hy);if(!u.path.length){const i=u.x|0,j=u.y|0;if(inb(i,j)&&!psCasa(j*MW+i)&&goal(i,j)&&(Math.abs(u.x-i-.5)>.02||Math.abs(u.y-j-.5)>.02))u.path=[[i+.5,j+.5]]}}
function moveU(u,x,y){PO=u.ow;u.st='move';u.tgt=null;PV.Q.delete(u);const ti=x|0,tj=y|0;u.path=astar(u.x,u.y,(i,j)=>i===ti&&j===tj,x,y);u.lp=now}
/* ordine a un gruppo: finché c'è posto in questo quadro la strada si calcola subito, se no si mette in fila. r = punto preciso da raggiungere dentro l'ultima casella (schieramenti) */
function moveG(u,x,y,r){if(PV.q>0){pcVia(u,x,y,r);return}u.st='move';u.tgt=null;PV.Q.set(u,[x,y,r])}
function pcVia(u,x,y,r){moveU(u,x,y);if(!r)return;const P=u.path,z=P[P.length-1];if(z&&(z[0]|0)===(r[0]|0)&&(z[1]|0)===(r[1]|0))P[P.length-1]=r;else if(!z&&(u.x|0)===(r[0]|0)&&(u.y|0)===(r[1]|0))u.path=[r]}
/* a ogni quadro: tetto nuovo e avanti con la fila; tutto = la si finisce subito (prima di un salvataggio) */
function pcGiro(tutto){PV.q=PCMAX;for(const[u,v]of PV.Q){if(PV.q<=0&&!tutto)break;PV.Q.delete(u);if(!u.dead&&u.st==='move'&&units.includes(u))pcVia(u,v[0],v[1],v[2])}}
/* chi attacca deve rifare la strada? R = distanza da cui colpisce */
function pcServe(u,e,R){const P=u.path,t=now-u.lp;if(!P.length){const r=PV.R.get(u);return PV.q>0&&!(r&&now<r.t&&r.e===e)}if(t<=1.2)return false;
 const z=P[P.length-1],d=e.kind==='u'?Math.hypot(z[0]-e.x,z[1]-e.y):distRect(z[0],z[1],e.x,e.y,e.w,e.h);return PV.q>0&&(d<=R+.05?t>6+u.id%7*.5:d<=R+P.length*.15?t>2.5+u.id%5*.3:true)}
/* dopo la ricerca: se il bersaglio non si raggiunge si riprova sempre più di rado (fino a tre secondi) */
function pcEsito(u,e){if(u.path.length||u.tgt!==e||u.st!=='attack'){PV.R.delete(u);return}const r=PV.R.get(u),n=r&&r.e===e?Math.min(3,r.n+1):0;PV.R.set(u,{e,n,t:now+[.5,1,2,3][n]+u.id%5*.1})}
/* PERCORSI fine */
