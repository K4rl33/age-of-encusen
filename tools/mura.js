/* MURA inizio — palizzata e porte (grafica di Codex in assets/mura/e1). Blocco gestito da tools/patch_mura.py: modifica tools/mura.js e rilancia lo script. */
/* tratto di mura = edificio 'wall' di una casella. Porta: b.gate=1 (porticina, 1 casella) o 2 (porta cittadina, 3 caselle in fila).
   Le porte lasciano passare le unità del proprietario e degli alleati (PO = giocatore che sta cercando la strada), i nemici no. */
const MURI={},MURN=['dritto-a','dritto-b','angolo-nord','angolo-est','angolo-sud','angolo-ovest','pilastro','cantiere-a','cantiere-b','rovina-a','rovina-b','porticina-chiusa-a','porticina-chiusa-b','porticina-aperta-a','porticina-aperta-b','portacitta-chiusa-a','portacitta-chiusa-b','portacitta-aperta-a','portacitta-aperta-b','portacitta-cantiere-a','portacitta-cantiere-b','portacitta-rovina-a','portacitta-rovina-b'];
function mImg(n){let i=MURI[n];if(!i){i=MURI[n]=new Image();i.onload=()=>{i.ok=1};i.src='assets/mura/e1/'+n+'.png'}return i.ok?i:null}
const muraLoad=()=>{for(const n of MURN)mImg(n)};
function mTint(n,ow){const k='mu'+n+ow;if(TINT[k])return TINT[k];const im=mImg(n);if(!im)return null;return TINT[k]=tintCanvas(im,0,0,im.naturalWidth,im.naturalHeight,players[ow].color)}
const wallAt=(i,j)=>{const q=inb(i,j)&&bAt[j*MW+i];return q&&q.type==='wall'&&!q.dead?q:null};
/* direzione del tratto: 'i' = lungo x della griglia (sullo schermo da in alto a sinistra a in basso a destra, sprite "-b"), 'j' = l'altra (sprite "-a") */
function wallDir(b){if(b.gate===2)return b.w>1?'i':'j';const i=b.x,j=b.y,E=!!wallAt(i+1,j),W=!!wallAt(i-1,j),S=!!wallAt(i,j+1),N=!!wallAt(i,j-1);
 if((E||W)&&!(N||S))return'i';if((N||S)&&!(E||W))return'j';return null}
const gOpen=b=>units.some(u=>!foe(u.ow,b.ow)&&Math.abs(u.x-(b.x+b.w/2))<1.4+b.w/2&&Math.abs(u.y-(b.y+b.h/2))<1.4+b.h/2);
function wallSpr(b){const d=wallDir(b),ax=d==='i'?'b':'a';
 if(b.gate===2)return'portacitta-'+(b.built<1?'cantiere':gOpen(b)?'aperta':'chiusa')+'-'+ax;
 if(b.gate)return b.built<1?'cantiere-'+ax:'porticina-'+(gOpen(b)?'aperta':'chiusa')+'-'+ax;
 if(b.built<1)return'cantiere-'+ax;
 const i=b.x,j=b.y,E=!!wallAt(i+1,j),W=!!wallAt(i-1,j),S=!!wallAt(i,j+1),N=!!wallAt(i,j-1),n=E+W+S+N;
 if(d==='i')return'dritto-b';if(d==='j')return'dritto-a';
 if(n===2){if(E&&S)return'angolo-nord';if(W&&N)return'angolo-sud';if(W&&S)return'angolo-est';if(E&&N)return'angolo-ovest'}
 return'pilastro'}
const wallName=b=>b.gate===2?'Porta cittadina':b.gate?'Porta':'Mura';
const wallUse=b=>b.gate?'Le tue unità passano, i nemici no.':'Fermano i nemici. Tocca un tratto dritto e premi «Metti porta» per aprire un passaggio.';
function drawWall(b,x,y){const nm=wallSpr(b),im=mTint(nm,b.ow),big=nm.startsWith('portacitta');
 if(sel.includes(b)){ctx.lineWidth=2;poly([P(b.x,b.y),P(b.x+b.w,b.y),P(b.x+b.w,b.y+b.h),P(b.x,b.y+b.h)],null,'#a6ff8f')}
 if(im)ctx.drawImage(im,x-(big?140:96),y-(big?220:184));else{ctx.fillStyle='#7a5530';poly([P(b.x,b.y),P(b.x+b.w,b.y),P(b.x+b.w,b.y+b.h),P(b.x,b.y+b.h)],'#7a5530')}
 const ty=y-(big?150:72);if(b.built<1)bar(x,ty,b.built,'#f2c14e');else if(b.hp<b.maxhp||sel.includes(b))bar(x,ty,b.hp/b.maxhp)}
/* linea di mura da a a b: dritta lungo la direzione principale; se è molto storta fa una L (prima il lato lungo) */
function wallLine(a,b){const di=b[0]-a[0],dj=b[1]-a[1],ai=Math.abs(di),aj=Math.abs(dj),si=Math.sign(di),sj=Math.sign(dj),pts=[];
 const seg=(i0,j0,i1,j1)=>{const n=Math.max(Math.abs(i1-i0),Math.abs(j1-j0));for(let k=0;k<=n;k++){const p=[i0+Math.sign(i1-i0)*k,j0+Math.sign(j1-j0)*k];if(!pts.some(q=>q[0]===p[0]&&q[1]===p[1]))pts.push(p)}};
 if(Math.min(ai,aj)<=Math.max(ai,aj)/3){if(ai>=aj)seg(a[0],a[1],b[0],a[1]);else seg(a[0],a[1],a[0],b[1])}
 else if(ai>=aj){seg(a[0],a[1],b[0],a[1]);seg(b[0],a[1],b[0],b[1])}else{seg(a[0],a[1],a[0],b[1]);seg(a[0],b[1],b[0],b[1])}
 return pts.slice(0,48)}
/* porta: cittadina se il tratto ha due tratti dritti uguali ai lati, altrimenti porticina */
function gatePlan(b){if(b.type!=='wall'||b.gate||b.built<1||b.w>1||b.h>1)return null;const d=wallDir(b);if(!d)return null;
 const[dx,dy]=d==='i'?[1,0]:[0,1],A=wallAt(b.x-dx,b.y-dy),B=wallAt(b.x+dx,b.y+dy),ok=q=>q&&!q.gate&&q.built>=1&&q.w===1&&q.h===1&&q.ow===b.ow&&wallDir(q)===d;
 if(ok(A)&&ok(B))return{big:true,d,A,B,cost:{wood:60,stone:30}};return{big:false,d,cost:{wood:20}}}
function makeGate(b,g,ready){const f=b.hp/b.maxhp;
 if(g.big){for(const q of[g.A,g.B]){q.dead=true;blds.splice(blds.indexOf(q),1);sel=sel.filter(s=>s!==q)}if(g.d==='i'){b.x-=1;b.w=3}else{b.y-=1;b.h=3}for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)bAt[j*MW+i]=b;b.gate=2;b.maxhp=900}
 else{b.gate=1;b.maxhp=450}
 if(ready){b.hp=b.maxhp;return}b.hp=Math.max(1,b.maxhp*f*.3);b.built=.3;
 const vs=units.filter(u=>u.ow===b.ow&&u.type==='villager'&&Math.hypot(u.x-b.x,u.y-b.y)<14).sort((a,c)=>(a.st==='idle'?0:1)-(c.st==='idle'?0:1)||Math.hypot(a.x-b.x,a.y-b.y)-Math.hypot(c.x-b.x,c.y-b.y)).slice(0,2);
 for(const u of vs)setBuild(u,b);if(isHum(b.ow))say(b.ow,vs.length?'Porta in costruzione':'Porta in costruzione: manda un villico a finirla')}
/* dopo un tratto il villico passa al tratto non finito più vicino */
function nextWall(u){let best=null,bd=10;for(const b of blds)if(b.type==='wall'&&b.ow===u.ow&&b.built<1&&!b.dead){const d=distRect(u.x,u.y,b.x,b.y,b.w,b.h);if(d<bd){bd=d;best=b}}return best}
/* un soldato che deve attaccare oltre delle mura nemiche e non trova la strada abbatte il tratto più vicino */
function wallBlock(u,goal,hx,hy){const p=u.path,e=p.length?p[p.length-1]:[u.x,u.y];if(goal(e[0]|0,e[1]|0)||Math.hypot(e[0]-hx,e[1]-hy)<1.6)return;
 let best=null,bd=2.6;for(const b of blds){if(b.type!=='wall'||b.dead||!foe(b.ow,u.ow))continue;const d=distRect(e[0],e[1],b.x,b.y,b.w,b.h)+distRect(hx,hy,b.x,b.y,b.w,b.h)*.05;if(d<bd){bd=d;best=b}}
 if(best&&u.tgt!==best){u.wb=u.tgt;setAttack(u,best)}}
/* disegno della linea mentre la si traccia */
let WD=null;
function wallGhost(){if(placing==='road'){rdGhost();return}if(placing!=='wall'){WD=null;return}const p=players[ME],c=costOf('wall',p);let pts;
 if(WD)pts=wallLine(WD.a,WD.b);else if(hover){const[fx,fy]=inv(cam.x+hover[0]/Z,cam.y+hover[1]/Z);pts=[[Math.floor(fx),Math.floor(fy)]]}else return;
 let n=0,left={...p.res};ctx.globalAlpha=.55;for(const[i,j]of pts){let ok=valid(i,j,1,ME);if(ok){let af=true;for(const k in c)if((left[k]||0)<c[k])af=false;if(af){for(const k in c)left[k]-=c[k];n++}else ok=false}poly([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)],ok?'#7ee36a':'#e5533d','#fff')}ctx.globalAlpha=1;
 if(WD){const l=pts[pts.length-1],q=P(l[0]+.5,l[1]+.5),tot={};for(const k in c)tot[k]=c[k]*n;const s=n+' tratti · '+(costStr(tot)||'gratis');ctx.font='700 13px Georgia,serif';ctx.textAlign='center';ctx.lineWidth=4;ctx.strokeStyle='#3a2410';ctx.strokeText(s,q[0],q[1]-30);ctx.fillStyle='#ffe9b0';ctx.fillText(s,q[0],q[1]-30)}}
const tileOf=(sx,sy)=>{const[fx,fy]=inv(cam.x+sx/Z,cam.y+sy/Z);return[Math.floor(fx),Math.floor(fy)]};
function wallFinish(){if(placing==='road'){rdFinish();return}const pts=wallLine(WD.a,WD.b).filter(([i,j])=>valid(i,j,1,ME));WD=null;
 if(!pts.length){toast('Qui non si possono fare mura');S('error');return}
 const r=issue({c:'wall',pts,u:ids(sel.filter(s=>s.kind==='u'&&s.type==='villager'))});if(r!==false){S('place');placing=null}renderPanel(true)}
/* tocco/clic sulla mappa in modalità mura: trascina da A a B, oppure tocca A e poi B */
function wallUp(e,d){if(d.btn===2){placing=null;WD=null;renderPanel(true);return}const t=tileOf(e.clientX,e.clientY);
 if(!WD)WD={a:t,b:t};if(d.moved){WD.b=t;wallFinish();return}
 if(WD.fix){WD.b=t;wallFinish();return}WD={a:t,b:t,fix:true};toast(placing==='road'?'Ora tocca dove finisce':'Ora tocca dove finiscono le mura')}
/* MURA fine */
