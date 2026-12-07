# Eroi: nella griglia solo volto, nome e breve descrizione; toccando la carta si apre la scheda completa.
# Uso: python3 patch_hz.py <cartella alpha>  (una volta sola)
import sys,pathlib
p=pathlib.Path(sys.argv[1])/'index.html';s=p.read_text(encoding='utf-8')
assert 'id="hz"' not in s
CSS='''
/* HZ inizio: griglia eroi compatta + scheda completa */
#menu #cards,#menu #mycards{grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:6px}
#menu #cards>.hc,#menu #mycards>.hc{padding:4px;gap:2px;cursor:pointer;text-align:center}
#menu #cards>.hc>:not(.hp):not(.top):not(.hcb),#menu #mycards>.hc>:not(.hp):not(.top){display:none}
#menu #cards>.hc .top,#menu #mycards>.hc .top{display:block}
#menu #cards>.hc .top .em,#menu #mycards>.hc .top .em{display:none}
#menu #cards>.hc .hp,#menu #mycards>.hc .hp{aspect-ratio:1;object-position:50% 14%;margin:0 0 2px}
#menu #cards>.hc b,#menu #mycards>.hc b{font-size:13px;line-height:1.15}
#menu #cards>.hc .tt,#menu #mycards>.hc .tt,#menu #mycards>.hc .rar{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:11px;line-height:1.2}
#menu #cards>.hnew .hcb{aspect-ratio:1;margin-bottom:2px}#menu #cards>.hnew .hcb span{width:48px;height:48px;font-size:36px}
#menu .hc.own::after{content:'✓';position:absolute;top:6px;right:8px;color:#ffd76a;font-weight:800;text-shadow:0 1px 3px #000}#menu #cards>.hc,#menu #mycards>.hc{position:relative}
#hz{position:fixed;inset:0;z-index:30;background:#0b0705cc;display:grid;place-items:center;padding:12px}
#hz .hzb{position:relative;width:min(400px,94vw);max-height:92%;overflow:auto;border-style:solid;border-width:20px;border-image:url(assets/ui2_bacheca.webp) 96 fill/24px stretch;padding:4px 6px 8px}
#hz .hc{border:0;border-image:none;padding:0;background:none;box-shadow:none!important;text-align:left}
#hz .hc .hp{aspect-ratio:4/3}
#hzX{position:sticky;top:0;float:right;z-index:2;width:38px;height:38px;border-radius:50%;border:2px solid #c9a24d;background:#1c130bee;color:#ffe7a6;font-weight:800;font-size:18px;margin:0 0 -38px}
@media (orientation:landscape) and (max-height:500px){#hz .hzb{width:min(640px,94vw)}#hz .hc{display:grid;grid-template-columns:200px 1fr;column-gap:12px}#hz .hc>*{grid-column:2}#hz .hc .hp{grid-column:1;grid-row:1/span 9;aspect-ratio:4/5}}
/* HZ fine */
'''
i=s.rindex('</style>');s=s[:i]+CSS+s[i:]
old='function renderCards(){'
assert s.count(old)==1
s=s.replace(old,'function renderCards(){renderCards0();hzSync()}\nfunction renderCards0(){')
JS='''
/* scheda completa dell'eroe: dentro #tabCards, cosi' i pulsanti usano lo stesso gestore dei clic */
let hzK=null;
function hzSync(){const z=document.getElementById('hz');if(!z||z.hidden||!hzK)return;const c=document.querySelectorAll('#'+hzK[0]+'>.hc')[hzK[1]];if(!c){z.hidden=true;hzK=null;return}document.getElementById('hzC').innerHTML=c.outerHTML}
{const tc=$('#tabCards');tc.insertAdjacentHTML('beforeend','<div id="hz" hidden><div class="hzb"><button id="hzX" aria-label="Chiudi">✕</button><div id="hzC"></div></div></div>');
 tc.addEventListener('click',e=>{const z=$('#hz');if(e.target.closest('#hzX')||e.target===z){z.hidden=true;hzK=null;return}
  const c=e.target.closest('#cards>.hc,#mycards>.hc');if(!c||c.id==='mkCard'||e.target.closest('button'))return;
  const box=c.parentElement;hzK=[box.id,[...box.children].indexOf(c)];z.hidden=false;hzSync();z.querySelector('.hzb').scrollTop=0},true)}
'''
anchor='let renId=null;'
assert s.count(anchor)==1
s=s.replace(anchor,JS+anchor)
p.write_text(s,encoding='utf-8');print('ok')
