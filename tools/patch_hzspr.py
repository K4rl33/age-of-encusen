#!/usr/bin/env python3
"""Sprite animato nella scheda completa dell'eroe (sotto il ritratto): riposo, cammina, attacco.
Uso: patch_hzspr.py <index.html> [--basso]   (riapplicabile: toglie il blocco vecchio)
--basso: animazione in fondo alla scheda, senza riquadro (richiesta di Carlo 8/12 per la beta)"""
import sys,re
p=sys.argv[1];BASSO='--basso' in sys.argv[2:];s=open(p,encoding='utf-8').read()
s=re.sub(r'/\* HZS inizio.*?/\* HZS fine \*/\n','',s,flags=re.S)
s=re.sub(r'/\* HZS css inizio \*/.*?/\* HZS css fine \*/\n','',s,flags=re.S)
s=s.replace("document.getElementById('hzC').innerHTML=c.outerHTML;hzAnim()}","document.getElementById('hzC').innerHTML=c.outerHTML}")
CSS=r"""
/* HZS css inizio */
#hz .hzs{margin:2px 0 6px;text-align:center}
#hz .hzs canvas{display:block;width:100%;max-width:300px;height:auto;margin:0 auto;border-radius:10px;background:radial-gradient(ellipse at 50% 78%,#5b4a2a 0,#2e2414 55%,#1a130b 100%);box-shadow:inset 0 0 0 2px #c9a24d66,inset 0 -10px 24px #0008}
#hz .hzs .hzl{display:flex;justify-content:center;gap:6px;margin-top:4px}
#hz .hzs .hzl span{font:700 11px/1 system-ui,sans-serif;padding:3px 8px;border-radius:10px;color:#cdb98d;background:#1c130b99;border:1px solid #c9a24d44;transition:.2s}
#hz .hzs .hzl span.on{color:#1c130b;background:#ffd76a;border-color:#ffd76a}
@media (orientation:landscape) and (max-height:500px){#hz .hc .hzs{order:9;display:flex;align-items:center;gap:10px;margin:6px 0 0}#hz .hc .hzs canvas{width:210px;margin:0;flex:none}#hz .hzs .hzl{flex-direction:column;align-items:flex-start}}
__CSSB__/* HZS css fine */
"""
JS=r"""
/* HZS inizio: sprite animato dell'eroe nella scheda completa (riposo, cammina, attacco) */
const HZI={},HZA={c:null,raf:0,t0:0,ph:-1},HZBOT=__BASSO__;
function hzImg(n){const o=HZI[n];if(o)return o.c||null;HZI[n]={};const im=new Image();im.onload=()=>{HZI[n].c=tintCanvas(im,0,0,im.naturalWidth,im.naturalHeight,'#3a78d8')};im.src='assets/'+n+'.webp';return null}
function hzSprOf(c){if(!hzK)return null;if(hzK[0]==='mycards'){const h=PROF.heroes[hzK[1]];return h?HSPR[7+h.wpn]:null}
 const im=c.querySelector('img.hp'),m=im&&(im.getAttribute('src')||'').match(/hr_([a-z]+)\.webp/);if(m&&HSPR.includes(m[1]))return m[1];return null}
function hzAnim(){const c=document.querySelector('#hzC>.hc');if(!c)return;const n=hzSprOf(c);if(!n)return;
 const box=document.createElement('div');box.className='hzs'+(HZBOT?' b':'');box.innerHTML='<canvas width="300" height="170"></canvas><div class="hzl"><span>Riposo</span><span>Cammina</span><span>Attacco</span></div>';
 const hp=c.querySelector('img.hp');if(HZBOT)c.append(box);else if(hp)hp.after(box);else c.prepend(box);
 HZA.c=box.querySelector('canvas');HZA.n=n;HZA.t0=performance.now();HZA.ph=-1;hzImg('h_'+n);hzImg('h_'+n+'_i');if(!HZA.raf)HZA.raf=requestAnimationFrame(hzFrame)}
/* fasi: riposo 2,7 s (6 pose a 4,5/s), cammina 2,5 s (4 pose a 8/s), attacco 2,1 s (3 pose a 7/s); poi si gira dall'altra parte */
const HZP=[[2.67,'i',6,4.5,0],[2.5,'w',4,8,0],[2.14,'a',3,7,4]],HZT=HZP.reduce((a,p)=>a+p[0],0);
function hzFrame(tm){HZA.raf=0;const cv=HZA.c,z=document.getElementById('hz');if(!cv||!cv.isConnected||!z||z.hidden){HZA.c=null;return}
 HZA.raf=requestAnimationFrame(hzFrame);const g=cv.getContext('2d'),W=cv.width,H=cv.height;g.clearRect(0,0,W,H);
 let t=(tm-HZA.t0)/1000;const cyc=Math.floor(t/HZT),row=cyc%2;t-=cyc*HZT;let k=0;while(t>=HZP[k][0]&&k<2){t-=HZP[k][0];k++}
 const P=HZP[k],f=Math.floor(t*P[3])%P[2];
 if(k!==HZA.ph){HZA.ph=k;const sp=cv.parentElement.querySelectorAll('.hzl span');sp.forEach((s,i)=>s.classList.toggle('on',i===k))}
 /* terreno: pietruzze che scorrono mentre cammina */
 const S=2.1,cx=W/2,fy=H-20;g.fillStyle='#0006';g.beginPath();g.ellipse(cx,fy,40,12,0,0,7);g.fill();
 const off=k===1?(t*40)%40:0,dir=row?-1:1;
 for(let i=0;i<9;i++){const q=((i*40-off*dir)%360+360)%360-180,al=Math.max(0,1-Math.abs(q)/170);g.fillStyle='rgba(201,162,77,'+(.35*al).toFixed(3)+')';g.fillRect(cx+q-2,fy+q*.5*.35+2+(i%3)*3,4,2)}
 const im=P[1]==='i'?hzImg('h_'+HZA.n+'_i'):hzImg('h_'+HZA.n);if(!im)return;
 const col=P[1]==='i'?f:P[4]+f,cw=112,ch=96;g.imageSmoothingQuality='high';
 g.drawImage(im,col*cw,row*ch,cw,ch,cx-cw*S/2,fy+16*S-ch*S,cw*S,ch*S)}
/* HZS fine */
"""
a="document.getElementById('hzC').innerHTML=c.outerHTML}"
assert s.count(a)==1,'hzSync non trovato'
s=s.replace(a,"document.getElementById('hzC').innerHTML=c.outerHTML;hzAnim()}")
i=s.index('/* scheda completa dell\'eroe')
s=s[:i]+JS.lstrip('\n')+s[i:]
j=s.rindex('</style>');s=s[:j]+CSS.lstrip('\n')+s[j:]
s=s.replace('__BASSO__','true' if BASSO else 'false').replace('__CSSB__',('#hz .hzs.b{margin:10px 0 0}#hz .hzs.b canvas{background:none;box-shadow:none;border-radius:0}\n' if BASSO else ''))
open(p,'w',encoding='utf-8').write(s);print('ok',p)
