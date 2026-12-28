/* VICINO inizio — chi lavora sta accanto a quello che fa. Blocco gestito da tools/patch_vicino.py: modifica tools/vicino.js e rilancia lo script.
   Prima ci si fermava appena entro una casella dal bersaglio, cioè fino a tre passi più in là (Carlo, 27/12). Ora si arriva alla casella accanto e da lì si va al posto di lavoro:
   a un palmo dal cespuglio, dalla roccia o dal muro; davanti al tronco vero dell'albero; dentro al campo. In più persone ci si dispone attorno. */
const VDA=.12,VTRO=.4;/* distanza dal bordo del bersaglio e dal tronco, in caselle */
const VRIT=1.28;/* chi raccoglie fa qualche passo in più a ogni giro: lavora un po' più svelto, così in un minuto porta a casa quanto prima */
/* metà del lato del disegno di ogni edificio, in caselle (misurato sui fogli delle sette epoche) */
const VB={house:.47,depot:.68,barracks:1.31,market:.8,church:.78,tower:.45,tc:1.25};
const vKey=e=>e.kind==='b'?'b'+e.id:e.y*MW+e.x;
/* spostamento di lato: diverso per ognuno, così due vicini non si coprono */
const vLat=u=>(u.id*.37)%1-.5;
/* strada dal punto in cui si è (già accanto al bersaglio) al posto di lavoro; null = si lavora dove si è */
function vPosto(u,e){PO=u.ow;const w=e.w||1,h=e.h||1,l=vLat(u),k=vKey(e);
 if(u.st==='farm')return[[e.x+e.w*.5+l*.8,e.y+e.h*.5+.2]];
 /* albero della mappa grande: davanti al tronco (a sud-est o a sud-ovest), dove si vede; dietro solo se davanti non c'è posto */
 const t=e.rt==='tree'&&VG.tronco(e.y*MW+e.x,u.x,u.y),col=units.filter(v=>v!==u&&!v.dead&&v.wq&&v.wq[0]===k&&v.tgt===e);
 if(t&&e.vg){const A=[[1,0],[0,1],[-1,0],[0,-1]];if(u.id&1)A.unshift(A.splice(1,1)[0]);let b=null,bn=9e9;for(const[a,c]of A){const q=[t[0]+a*VTRO+c*l*.5,t[1]+c*VTRO+a*l*.5];if(!pas(q[0]|0,q[1]|0))continue;const n=col.filter(v=>Math.hypot(v.wq[1]-q[0],v.wq[2]-q[1])<.3).length;if(n<bn){bn=n;b=q}}return b&&[b]}
 /* il resto: caselle attorno al bersaglio, a piedi da quella in cui si è; si prende la meno affollata, poi la più vicina. Agli angoli ci si ferma solo se non c'è altro */
 const i0=u.x|0,j0=u.y|0,dentro=(i,j)=>i>=e.x&&i<e.x+w&&j>=e.y&&j<e.y+h,bordo=adjG(e.x,e.y,w,h);if(dentro(i0,j0)||!bordo(i0,j0))return null;
 const gente=new Map();for(const v of col){gente.set(v.wq[3],(gente.get(v.wq[3])||0)+1)}
 const Q=[[i0,j0,0,null]],visti=new Set([j0*MW+i0]);let best=null,bv=1e9;
 for(const q of Q){const[i,j,d]=q,lato=(i>=e.x&&i<e.x+w)||(j>=e.y&&j<e.y+h),v=(gente.get(j*MW+i)||0)*3+d+(lato?0:50);if(v<bv){bv=v;best=q}if(d>=4)continue;
  for(const[a,b]of[[1,0],[0,1],[-1,0],[0,-1]]){const x=i+a,y=j+b,c=y*MW+x;if(visti.has(c)||!bordo(x,y)||dentro(x,y)||!pas(x,y))continue;visti.add(c);Q.push([x,y,d+1,q])}}
 /* gli edifici sono disegnati più piccoli del loro spazio: si arriva fino al muro disegnato (VB), un po' dentro allo spazio */
 const[i,j]=best,B=VB[e.type]*(MAPK==='vg'?.75:1),cx=e.x+w/2,cy=e.y+h/2;let P;
 if(B){const p=B+VDA,q=(c,v)=>c+Math.max(-B*.75,Math.min(B*.75,v-c)),li=q(cx,i+.5+l*.6),lj=q(cy,j+.5+l*.6);P=[[i<e.x?cx-p:i>=e.x+w?cx+p:li,j<e.y?cy-p:j>=e.y+h?cy+p:lj]]}
 else{const m=(q,a)=>Math.max(a+.12,Math.min(a+.88,q)),li=t?m(t[0]+l*.6,i):i+.5+l*.6,lj=t?m(t[1]+l*.6,j):j+.5+l*.6;P=[[i<e.x?e.x-VDA:i>=e.x+w?e.x+w+VDA:li,j<e.y?e.y-VDA:j>=e.y+h?e.y+h+VDA:lj]]}
 P.lato=j*MW+i;for(let q=best[3];q&&q[3];q=q[3])P.unshift([q[0]+.5,q[1]+.5]);return P}
/* vero quando u è al suo posto di lavoro presso e. Se è già accanto ce lo porta; se è ancora lontano la strada la cerca chi chiama (goTo) */
function vAl(u,e){if(u.path.length)return false;const q=u.wq,k=vKey(e);if(q&&q[0]===k&&Math.hypot(u.x-q[1],u.y-q[2])<.06)return true;
 if(u.st==='farm'?!(u.x>e.x&&u.x<e.x+e.w&&u.y>e.y&&u.y<e.y+e.h):dEnt(u,e)>.75)return false;
 const P=vPosto(u,e);if(!P){u.wq=[k,u.x,u.y];return true}const f=P[P.length-1];u.wq=[k,f[0],f[1],P.lato||0];if(Math.hypot(u.x-f[0],u.y-f[1])<.06)return true;u.path=P;return false}
/* finita una risorsa, la prossima dello stesso tipo contando i passi veri e non in linea d'aria: niente alberi di là dal fiume. Se a piedi non ce n'è entro 20 passi si cerca come prima */
function vRis(u,rk,d){PO=u.ow;const i0=u.x|0,j0=u.y|0;if(!inb(i0,j0))return null;const Q=[[i0,j0,0]],visti=new Set([j0*MW+i0]);
 for(const[i,j,n]of Q){for(const[a,b]of[[0,0],[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,1],[1,-1],[-1,-1]]){const x=i+a,y=j+b,k=y*MW+x;if(!inb(x,y))continue;const r=resAt[k];if(r&&!r.dead&&r.rk===rk&&accessible(r))return r;if(a&&b||n>=20||visti.has(k)||!psVa(i,j,x,y))continue;visti.add(k);Q.push([x,y,n+1])}}
 return nearestRes(u.x,u.y,rk,d)}
/* dove guarda chi lavora: il tronco o il punto più vicino del bersaglio */
function vGuarda(u,e){const t=e.rt==='tree'&&VG.tronco(e.y*MW+e.x,u.x,u.y),w=e.w||1,h=e.h||1,x=t?t[0]:w===1?e.x+.5:Math.max(e.x+.4,Math.min(e.x+w-.4,u.x)),y=t?t[1]:h===1?e.y+.5:Math.max(e.y+.4,Math.min(e.y+h-.4,u.y));setDir(u,x-u.x,y-u.y)}
/* VICINO fine */
