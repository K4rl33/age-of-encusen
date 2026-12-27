/* GRAFICA NUOVA inizio — aspetto da foto di un modellino (Carlo, 27/12/2026). Blocco gestito da tools/patch_grafica.py: modifica tools/grafica/*.js e rilancia lo script, sempre per ultimo.
   NGC = il canale ce l'ha (per ora solo l'alpha), NGON = accesa: lo è da subito, si cambia da Pausa o Profilo. Chi non ha ancora il disegno nuovo tiene quello di oggi, con i colori avvicinati (vecchio). */
const NGC=CH==='alpha';let NGON=NGC;try{if(localStorage.getItem(KP+'gr')==='0')NGON=false}catch(e){}
const NGJ=__J__,NGI={},NGB={'centro-villaggio--completo':'centro','casa--completo':'casa','fattoria--completo':'orto','deposito--completo':'deposito','caserma--completo':'caserma',mercato:'mercato'},NGH=['casa','casa2','casa3','casa4'];
/* immagini nuove: si chiedono solo se la grafica nuova è accesa */
function ngLoad(){if(!NGON||NGI.edifici)return;for(const n of['edifici','edifici2','ponti','natura']){const i=new Image();i.onload=()=>{i.ok=true;BRI={}};i.src='assets/ng/'+n+'.webp';NGI[n]=i}OM.via()}
function ngSwitch(v){NGON=NGC&&!!v;try{localStorage.setItem(KP+'gr',NGON?'1':'0')}catch(e){}ngLoad();for(const k in TINT)delete TINT[k];for(const k in HZI)delete HZI[k];BRI={};rdIC={};rdV++;rdH=new Map();for(let k=0;k<N;k++)if(rdO[k])rdD.add(k);ngUI();if(players.length)renderPanel(true)}
let NGS=null;const I_ng=()=>{if(NGS)return NGS;const i=VG.im('ng-strada');if(!i)return null;NGS=document.createElement('canvas');NGS.width=NGS.height=1536;const g=NGS.getContext('2d');for(let y=0;y<3;y++)for(let x=0;x<3;x++)g.drawImage(i,x*512,y*512);return NGS};
/* quattro case diverse: la scelta dipende solo dalla casella, quindi resta sempre quella */
const ngP=(nm,ow,b)=>{let p=NGB[nm];if(p==='casa'&&b)p=NGH[(b.x*5+b.y*3+(b.x*b.y>>1))&3];if(p==='orto'&&b&&(b.x+b.y)%2)p='orto2';const k='ng'+p+ow,e2=NGJ.e2[p];return TINT[k]||(TINT[k]=tintCanvas(e2?NGI.edifici2:NGI.edifici,...(e2||NGJ.ed[p]),players[ow].color,1))};
/* disegni di oggi accanto ai nuovi: stessi segni, colori da foto (meno accesi, luci più fredde) */
function vecchio(a,i){const r=a[i],g=a[i+1],b=a[i+2],L=r*.3+g*.59+b*.11,k=.60,q=L<128?L/128:1;a[i]=(L+(r-L)*k)*.98;a[i+1]=(L+(g-L)*k)*.955;a[i+2]=(L+(b-L)*k)*(.93+.05*(1-q))}
const GIM={};const gI=n=>gV(n,IMG[n]);const gV=(n,im)=>{if(!NGON||!im||!im.ok&&!im.complete)return im;if(GIM[n])return GIM[n];const c=document.createElement('canvas');c.width=im.naturalWidth;c.height=im.naturalHeight;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);try{const d=g.getImageData(0,0,c.width,c.height),a=d.data;for(let i=0;i<a.length;i+=4)if(a[i+3])vecchio(a,i);g.putImageData(d,0,0)}catch(e){}c.ok=true;c.naturalWidth=c.width;c.naturalHeight=c.height;return GIM[n]=c};
/* interfaccia: ogni foglio di stile ha il suo gemello con i colori spenti (legno stagionato, ferro, corda) e i disegni di assets/nu/; si accende l'uno o l'altro */
const UIG=(()=>{const T=new Map(),lim=v=>Math.max(0,Math.min(1,v));
 const tono=(r,g,b)=>{r/=255;g/=255;b/=255;const L=.3*r+.59*g+.11*b,mx=Math.max(r,g,b),mn=Math.min(r,g,b),m=Math.max(mx,1e-3),cal=r>=g*.98?lim((r-b)/m*1.6):0,ar=cal*lim((mx-mn)/m*1.4-.35),k=.5-.2*ar,f=1+.16*lim(1-L*3);
  return[(L+(r-L)*k-.045*ar*L)*f,(L+(g-L)*k-.012*cal*L)*f*.995,(L+(b-L)*k)*f*.965].map(v=>Math.round(lim(v)*255))};
 const hex=(t,h)=>{const q=h.length<5?[...h].map(c=>parseInt(c+c,16)):h.match(/../g).map(c=>parseInt(c,16));return'#'+[...tono(q[0],q[1],q[2]),...q.slice(3)].map(v=>v.toString(16).padStart(2,'0')).join('')};
 const css=t=>t.replace(/#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])(?=[^{}]*\})/g,hex).replace(/(rgba?)\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)/g,(t,f,r,g,b)=>f+'('+tono(+r,+g,+b).join()).replace(/assets\/((?:ui2?_[\w-]+|icons|icone-ep|stemmi)\.webp)/g,'assets/nu/$1');
 return()=>{if(NGON)for(const e of document.querySelectorAll('style:not([data-ui])')){if(T.has(e))continue;const g=document.createElement('style');g.dataset.ui='nuova';g.textContent=css(e.textContent);T.set(e,g);e.after(g)}for(const[e,g]of T){e.media=NGON?'not all':'all';g.media=NGON?'all':'not all'}document.documentElement.classList.toggle('ng',NGON)}})();
function ngUI(){UIG();for(const i of['#sGr','#sGr2']){const b=$(i);if(!b)continue;b.closest('[data-gr]').hidden=!NGC;b.textContent='Grafica: '+(NGON?'nuova':'di prima');b.setAttribute('aria-pressed',NGON?'true':'false')}}
function ngVia(){ngLoad();for(const i of['#sGr','#sGr2'])$(i).onclick=()=>ngSwitch(!NGON);ngUI();if(NGC)new MutationObserver(l=>{if(l.some(m=>[...m.addedNodes].some(n=>n.tagName==='STYLE'&&!n.dataset.ui)))UIG()}).observe(document.head,{childList:true})}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ngVia);else ngVia();
/* GRAFICA NUOVA fine (il resto sono agganci nei punti dove si disegna) */
