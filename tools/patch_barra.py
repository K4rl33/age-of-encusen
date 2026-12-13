"""Barra dei comandi più compatta e trascinabile col mouse (alpha 45 / beta 17).
Uso: python tools/patch_barra.py alpha|beta  (si può rilanciare)."""
import sys, pathlib
f = pathlib.Path(__file__).resolve().parent.parent / (sys.argv[1] if len(sys.argv) > 1 else 'alpha') / 'index.html'
s = f.read_text(encoding='utf-8')
CSS = """<style id="barra">/* BARRA: scheda della selezione stretta su più righe, più spazio ai pulsanti */
#info{flex:0 0 auto;width:100px;max-width:100px}
#info b{font-size:12.5px;line-height:1.15;white-space:normal;overflow-wrap:normal;hyphens:auto}
#info small{font-size:11px;line-height:1.2}
#info.on{padding-right:14px}#info .dx{font-size:14px}
#acts{gap:4px;cursor:grab;touch-action:pan-x;overscroll-behavior-x:contain}
#acts.drag{cursor:grabbing}#acts.drag .ab{pointer-events:none}
.ab{min-width:64px;height:68px;font-size:12px;line-height:1.15;max-width:100px;padding:1px 4px}
.ab small{font-size:10.5px;line-height:1.1;white-space:normal}
.ab .ic{width:24px;height:24px;margin-bottom:1px}
@media (orientation:landscape){#panel{width:min(1100px,calc(100vw - 16px));min-height:72px}}
</style>
"""
JS = """/* BARRA: col mouse si trascina con il tasto sinistro (come col dito) e si scorre con la rotella; un clic senza trascinare preme il pulsante */
{const A=$('#acts');let d=null;
 A.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse'||e.button!==0)return;d={x:e.clientX,s:A.scrollLeft,m:false,id:e.pointerId}});
 A.addEventListener('pointermove',e=>{if(!d||e.pointerId!==d.id)return;const dx=e.clientX-d.x;if(!d.m&&Math.abs(dx)>6){d.m=true;A.classList.add('drag');try{A.setPointerCapture(d.id)}catch(_){}}if(d.m)A.scrollLeft=d.s-dx});
 const up=e=>{if(!d)return;const m=d.m;d=null;A.classList.remove('drag');if(m){A.dataset.dr=performance.now()}};
 A.addEventListener('pointerup',up);A.addEventListener('pointercancel',up);
 A.addEventListener('click',e=>{if(A.dataset.dr&&performance.now()-A.dataset.dr<250){e.stopPropagation();e.preventDefault()}},true);
 A.addEventListener('wheel',e=>{if(A.scrollWidth<=A.clientWidth)return;e.preventDefault();A.scrollLeft+=Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY},{passive:false})}
"""
import re
s = re.sub(r'<style id="barra">.*?</style>\n', '', s, flags=re.S)  # toglie la versione vecchia ovunque sia
i = s.rindex('</body>'); s = s[:i] + CSS + s[i:]  # in fondo, così vince sugli stili del gioco
a = "$('#acts').addEventListener('click',ev=>{"
if '/* BARRA: col mouse' not in s:
    assert s.count(a) == 1; s = s.replace(a, JS + a, 1)
f.write_text(s, encoding='utf-8'); print('barra ok', f.parent.name)
