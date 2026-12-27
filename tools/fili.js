/* FILI inizio — mura appena ordinate: solo paletti e fili tesi (Carlo, 27/12/2026: «l'inizio delle mura non può essere già un muro realizzato a metà, devono essere semplicemente i fili»). Blocco gestito da tools/patch_fili.py: modifica tools/fili.js e rilancia lo script. */
/* I fili segnano i due lati del muro: girano negli angoli, si chiudono ai capi e continuano nelle caselle vicine. Restano finché il lavoro non arriva a FILIF, poi si vede il cantiere.
   Un disegno per ogni combinazione di vicini, tenuto pronto a misura doppia come gli altri fogli (.ng = appoggio e misure in px di gioco). */
const FILIF=.3,FILI={},filiOn=b=>b.type==='wall'&&!b.gate&&b.built<FILIF;
function filiIm(E,W,S,N,pal,fat){const key=(E?1:0)|(W?2:0)|(S?4:0)|(N?8:0)|(pal?16:0)|(fat?32:0);if(FILI[key])return FILI[key];
 const c=document.createElement('canvas');c.width=300;c.height=168;c.ng=[60,46,150,84];const g=c.getContext('2d');g.scale(2,2);g.translate(60,46);g.lineCap='round';
 const a=.33,b=.67,H=13,F=9,q=(p,z)=>[(p[0]-p[1])*48,(p[0]+p[1]-1)*24-z],om=(p,z)=>[(p[0]-p[1])*48+z*1.4,(p[0]+p[1]-1)*24+z*.47],
  seg=(A,B)=>{g.beginPath();g.moveTo(...A);g.lineTo(...B);g.stroke()},L=[],K=[];
 if(E)L.push([[b,a],[1,a]],[[b,b],[1,b]]);else L.push([[b,a],[b,b]]);if(W)L.push([[0,a],[a,a]],[[0,b],[a,b]]);else L.push([[a,a],[a,b]]);
 if(S)L.push([[a,b],[a,1]],[[b,b],[b,1]]);else L.push([[a,b],[b,b]]);if(N)L.push([[a,0],[a,a]],[[b,0],[b,a]]);else L.push([[a,a],[b,a]]);
 /* un paletto dove il filo gira; nei tratti dritti solo ogni tanto */
 if(W===N)K.push([a,a]);if(E===N)K.push([b,a]);if(W===S)K.push([a,b]);if(E===S)K.push([b,b]);if(!K.length&&pal)K.push(...(E?[[.5,a],[.5,b]]:[[a,.5],[b,.5]]));
 K.sort((s,t)=>s[0]+s[1]-t[0]-t[1]);
 g.strokeStyle='rgba(18,14,8,.3)';g.lineWidth=1.6;for(const[s,t]of L)seg(om(s,F),om(t,F));g.strokeStyle='rgba(18,14,8,.42)';g.lineWidth=2.6;for(const k of K)seg(om(k,0),om(k,H));
 const filo=(s,t)=>{g.strokeStyle='rgba(52,38,20,.75)';g.lineWidth=fat?3:2.2;let A=q(s,F-.6),B=q(t,F-.6);seg(A,B);g.strokeStyle='#efe3c4';g.lineWidth=fat?1.9:1.2;A=q(s,F);B=q(t,F);seg(A,B)};
 const pals=k=>{const A=q(k,0),B=q(k,H);g.fillStyle='rgba(30,22,12,.45)';g.beginPath();g.ellipse(A[0]+.6,A[1]+.4,3.4,1.7,0,0,7);g.fill();
  const l=g.createLinearGradient(A[0]-1.9,0,A[0]+1.9,0);l.addColorStop(0,'#b8966a');l.addColorStop(.45,'#8d6c46');l.addColorStop(1,'#4a3520');g.fillStyle=l;g.beginPath();g.moveTo(A[0]-1.7,A[1]);g.lineTo(B[0]-1.9,B[1]);g.lineTo(B[0]+1.9,B[1]);g.lineTo(A[0]+1.7,A[1]);g.closePath();g.fill();
  g.fillStyle='#d8bd8f';g.beginPath();g.ellipse(B[0],B[1],1.9,1,0,0,7);g.fill();/* il giro di filo attorno al paletto */g.strokeStyle='#efe3c4';g.lineWidth=1.5;seg([A[0]-1.6,A[1]-F+.2],[A[0]+1.6,A[1]-F+.5])};
 /* da dietro in avanti */const O=L.map(l=>[(l[0][0]+l[0][1]+l[1][0]+l[1][1])/2,()=>filo(...l)]).concat(K.map(k=>[k[0]+k[1]+.02,()=>pals(k)]));O.sort((s,t)=>s[0]-t[0]);for(const o of O)o[1]();
 return FILI[key]=c}
function drawFili(b,x,y){const[E,W,S,N]=wNb(b);if(sel.includes(b)){ctx.lineWidth=2;poly([P(b.x,b.y),P(b.x+1,b.y),P(b.x+1,b.y+1),P(b.x,b.y+1)],null,'#a6ff8f')}
 ngD(filiIm(E,W,S,N,(b.x+b.y)%3===0,Z<.62),x,y,null,1);if(b.built>0)bar(x,y-34,b.built,'#f2c14e')}
/* FILI fine */
