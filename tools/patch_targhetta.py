#!/usr/bin/env python3
"""Targhetta del profilo nel menu (solo dove c'e' online.js). Uso: python tools/patch_targhetta.py <cartella>. Riapplicabile."""
import io,sys
p=sys.argv[1]+'/online.js';s=io.open(p,encoding='utf-8',newline='').read()
a=max(s.find('/* riquadro profilo sempre visibile'),s.find('/* targhetta del profilo nel menu'));assert a>=0;b=s.index('function ui(){for(const b of')
new=r'''/* targhetta del profilo nel menu: legno come i pulsanti, medaglione con foto o iniziale, nome e stato. Un tocco apre la scheda Profilo */
const CSS=`#menu #onlChip{position:absolute;z-index:6;display:flex;align-items:center;gap:7px;box-sizing:border-box;height:36px;min-height:36px!important;max-width:260px!important;margin:0;padding:0 5px 0 0!important;border:0 solid;border-width:5px 8px;border-image:url(assets/ui2_puls.webp) 26 fill/5px 8px stretch;background:none;color:#f4e6c8;font-family:Georgia,'Times New Roman',serif;text-shadow:0 1px 2px #000;white-space:nowrap;cursor:pointer}
#menu #onlChip:active{border-image-source:url(assets/ui2_puls-on.webp)}
#onlChip .av{width:24px;height:24px;flex:none;box-sizing:border-box;border-radius:50%;border:2px solid #8a6a35;background:#3a2410;color:#ffe9b0;display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;line-height:1;object-fit:cover}
#onlChip .tx{min-width:0;display:flex;align-items:baseline;gap:7px;line-height:1.3}#onlChip .tx b{min-width:0;overflow:hidden;text-overflow:ellipsis;font-size:15px;color:#ffe9b0}#onlChip .tx i{flex:none;font-size:12px;font-style:normal;color:#cdb88f}
@media(orientation:portrait){#menu #onlChip{top:calc(37vw + env(safe-area-inset-top) + 17px)!important;right:auto!important;left:50%!important;transform:translateX(-50%)}}
@media(orientation:portrait) and (max-width:480px){#menu #onlChip{max-width:110px!important}#onlChip .tx i{display:none}#menu>.mz>h1:first-child small{font-size:9px!important;letter-spacing:0;padding:1px 5px!important;white-space:nowrap}}
@media(orientation:portrait) and (max-width:375px){#menu #onlChip{max-width:92px!important;gap:5px;padding:0!important}#onlChip .av{width:20px;height:20px;font-size:11px}#onlChip .tx b{font-size:13px}#menu>.mz>h1:first-child small{font-size:8px!important;padding:1px 3px!important}}
@media(orientation:landscape){#menu #onlChip{top:auto!important;right:auto!important;left:18vw!important;bottom:calc(10px + env(safe-area-inset-bottom))!important;transform:translateX(-50%);max-width:min(260px,34vw)!important}}`;
/* nome da mostrare: il primo nome; se e' solo un'iniziale (es. "C") si usa il nome intero o la prima parte dell'email */
function nick(){const f=(S.name||'').trim(),w=f.split(/\s+/)[0]||'',m=(S.email||'').split('@')[0];return w.replace(/\W/g,'').length>2?w:f.length>3?f:m||f||'Profilo'}
function chip(){const m=document.getElementById('menu');if(!m)return;let c=document.getElementById('onlChip');
 if(!c){const st=document.createElement('style');st.textContent=CSS;document.head.appendChild(st);
  c=document.createElement('button');c.id='onlChip';c.type='button';
  c.onclick=()=>{const t=document.querySelector('.tb[data-t=tabProf]');if(t)t.click();const o=document.getElementById('onl');if(o&&o.scrollIntoView)o.scrollIntoView({block:'start'})};
  if(getComputedStyle(m).position==='static')m.style.position='relative';m.appendChild(c)}
 const ini=t=>'<span class="av">'+esc(t)+'</span>',tx=(a,b)=>'<span class="tx"><b>'+esc(a)+'</b><i>'+esc(b)+'</i></span>';
 if(on()){const n=nick();
  c.innerHTML=(S.pic&&/^https:\/\//.test(S.pic)?'<img class="av" alt="" referrerpolicy="no-referrer" src="'+esc(S.pic)+'">':ini(n.charAt(0).toUpperCase()))+tx(n,E.P.adm?'Profilo speciale':'Connesso');
  const im=c.querySelector('img');if(im)im.onerror=()=>{S.pic='';ls.s(SK,S);chip()}}
 else c.innerHTML=ini('?')+tx('Accedi','Non connesso')}
'''
s=s[:a]+new+s[b:]
io.open(p,'w',encoding='utf-8',newline='').write(s)
