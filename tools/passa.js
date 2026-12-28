/* PASSA inizio — si passa tra le case (Carlo, 28/12/2026: «vorrei che si potesse passare tra le case perché se costruisco 4 case attorno resto chiuso dentro»). Blocco gestito da tools/patch_passa.py: modifica tools/passa.js e rilancia lo script.
   Gli edifici sono disegnati più piccoli del loro spazio: si cammina lungo il BORDO di quello spazio, quindi anche tra due edifici attaccati, e mai attraverso i muri disegnati.
   Regola: solo mura, porte e torri chiudono. Le caselle di bordo di ogni altro edificio lasciano passare tutti (amici, nemici, computer, carretti), un passo dritto alla volta;
   non quelle che toccano una difesa, anche solo d'angolo: una casa dentro a un giro di mura continua a chiuderlo, due case attaccate no.
   pas() non cambia: dice dove ci si può FERMARE (schieramenti, nascite, piazzamenti). Le caselle di bordo servono solo di passaggio, nelle strade di astar e nelle ricerche a piedi (psVa). */
const PSB=.05,PSC=2;/* distanza dal bordo dello spazio, in caselle; quanto costa una casella di bordo (2 = come due passi: se c'è una strada libera quasi uguale si preferisce quella) */
const psDif=b=>b.type==='wall'||b.type==='tower',psCasa=k=>{const b=bAt[k];return !!b&&!BT[b.type].walk&&!psDif(b)};
/* la casella k è un bordo su cui si passa? Contano solo le caselle di fuori che toccano il suo pezzo di bordo (allo spigolo anche quella in diagonale) */
function psBordo(k){if(!psCasa(k))return false;const b=bAt[k],i=k%MW,j=(k/MW)|0,x0=i===b.x?i-1:i,x1=i===b.x+b.w-1?i+1:i,y0=j===b.y?j-1:j,y1=j===b.y+b.h-1?j+1:j;if(x0===x1&&y0===y1)return false;
 for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){const q=inb(x,y)&&bAt[y*MW+x];if(q&&q!==b&&psDif(q))return false}return true}
/* da (i,j) si va alla casella accanto (a,b)? */
const psVa=(i,j,a,b)=>pas(a,b)?a===i||b===j||(pas(a,j)&&pas(i,b)):(a===i||b===j)&&inb(a,b)&&psBordo(b*MW+a)&&(pas(i,j)||psBordo(j*MW+i));
/* dove si mettono i piedi in una casella di bordo: spostati verso l'esterno dell'edificio. Il terzo valore segna il punto di passaggio */
function psPt(i,j){const b=bAt[j*MW+i];return[i===b.x?i+PSB:i===b.x+b.w-1?i+1-PSB:i+.5,j===b.y?j+PSB:j===b.y+b.h-1?j+1-PSB:j+.5,1]}
/* la meta è raggiunta da questa casella? Sul bordo di un edificio conta anche il punto vero in cui si sta */
const psMeta=(goal,i,j,p)=>goal(i,j)&&(!psCasa(j*MW+i)||(p=p||psPt(i,j),goal(p[0]-.5,p[1]-.5)));
/* chi parte già dentro allo spazio di un edificio va prima sul lato che percorrerà, o sullo spigolo, senza tagliare dentro i muri. P = strada trovata, n = prima casella */
function psVia(P,s,n,x,y){if(n<0||!psCasa(s))return P;const b=bAt[s],i=s%MW,j=(s/MW)|0;let q;
 if(bAt[n]===b)q=((n/MW)|0)===j?[x,j===b.y?j+PSB:j+1-PSB,1]:[i===b.x?i+PSB:i+1-PSB,y,1];
 else{const f=(a,c)=>Math.min(a-b.x,b.x+b.w-a,c-b.y,b.y+b.h-c),[u,v]=P[0];let m=0;for(let t=.1;t<1;t+=.1)m=Math.max(m,f(x+(u-x)*t,y+(v-y)*t));if(m<=Math.max(f(x,y)+.02,PSB*2))return P;q=psPt(i,j)}
 if(Math.hypot(q[0]-x,q[1]-y)>.02)P.unshift(q);return P}
/* il prossimo punto della strada è ancora libero? */
const psOk=q=>pas(q[0]|0,q[1]|0)||!!q[2]&&psBordo((q[1]|0)*MW+(q[0]|0));
/* PASSA fine */
