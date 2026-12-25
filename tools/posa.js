/* POSA inizio — un tocco breve sulla sagoma piazza (o sposta) l'edificio, senza tasto di conferma. Blocco gestito da tools/patch_posa.py: modifica tools/posa.js e rilancia lo script. */
/* perché qui non si può: testo breve, vuoto se il posto va bene */
function ghWhy(){if(!GP)return '';if(ghHome())return 'trascinalo nel nuovo posto';const p=players[ME],br=placing==='bridge';
 if(br){if(!brNear(GP.x,GP.y))return 'avvicinalo al fiume'}
 else if(!ghOk()){const s=ghSz(),[x,y]=ghAt(),W=new Set();for(let j=y;j<y+s;j++)for(let i=x;i<x+s;i++){const k=j*MW+i;W.add(!inb(i,j)?'fuori dalla mappa':!vis[k]?'zona non esplorata':bAt[k]&&bAt[k]!==moving?'c\'è già un edificio':T[k]===WA?'c\'è l\'acqua':resAt[k]?'ci sono alberi o rocce':T[k]!==GR&&T[k]!==FO?'terreno non adatto':'')}
  W.delete('');return W.size?W.values().next().value:'terreno in pendenza'}
 return afford(p,moving?movCost(moving):costOf(placing,p))?'':'risorse insufficienti'}
/* rettangolo (in caselle) di ciò che si vede: il ponte è disegnato dove si aggancia, non sotto il dito */
function ghRect(){if(placing==='bridge'){const q=brNear(GP.x,GP.y);if(q)return[q.x,q.y,q.w,q.h];return[Math.floor(GP.x),Math.floor(GP.y),1,1]}const s=ghSz(),[x,y]=ghAt();return[x,y,s,s]}
const ghTall=()=>{const t=moving?moving.type:placing,s=ghSz();return t==='bridge'?s*24+14:Math.max(s*36,BT[t].H+14)};
/* il tocco è proprio sulla sagoma (base o disegno)? */
function ghIn(sx,sy){const[x,y,w,h]=ghRect(),[fx,fy]=inv(cam.x+sx/Z,cam.y+sy/Z),m=Math.min(.6,.22/Z);if(fx>=x-m&&fx<x+w+m&&fy>=y-m&&fy<y+h+m)return true;if(placing==='bridge')return false;
 const c=iso(x+w/2,y+h/2),cx=(c[0]-cam.x)*Z,cy=(c[1]-cam.y)*Z;return Math.abs(sx-cx)<w*30*Z&&sy<=cy&&sy>cy-ghTall()*Z}
/* tocco breve sulla sagoma = piazza; altrove = la porta lì; dito tenuto fermo a lungo = niente */
let POSA_T=0;const POSA_MS=600;
function ghTap(sx,sy,fx,fy){if(!GP)ghStart();if(!ghIn(sx,sy)){GP={x:fx,y:fy};return}if(POSA_T<=POSA_MS)ghConfirm()}
/* scritta sopra la sagoma: cosa fare, oppure perché il posto non va bene */
function ghLabel(){if(!ghOn()||!GP)return;const why=ghWhy(),home=ghHome(),[x,y,w,h]=ghRect(),c=iso(x+w/2,y+h/2),cost=costStr(moving?movCost(moving):costOf(placing,players[ME])),t=why?why[0].toUpperCase()+why.slice(1):moving?'Tocca per spostare':'Tocca per costruire',L=why?[t]:[t,cost||'gratis'];
 ctx.save();ctx.textAlign='center';ctx.lineJoin='round';ctx.font='700 15px Georgia,serif';const tw=ctx.measureText(t).width/2+10,W=cv.clientWidth,top=$('#top').getBoundingClientRect().bottom+22;
 const px=Math.max(tw,Math.min(W-tw,(c[0]-cam.x)*Z)),py=Math.max(top,(c[1]-cam.y-ghTall())*Z-8-(L.length-1)*16);
 L.forEach((s,n)=>{if(n)ctx.font='700 13px Georgia,serif';ctx.lineWidth=4;ctx.strokeStyle='#2a1a0c';ctx.strokeText(s,px,py+n*16);ctx.fillStyle=n?'#ffe9b0':home?'#ffd76a':why?'#ff9c8a':'#c8ff9f';ctx.fillText(s,px,py+n*16)});ctx.restore()}
/* POSA fine */
