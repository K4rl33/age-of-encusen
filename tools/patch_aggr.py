import sys
p=sys.argv[1];s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
assert 'AGG=' not in s
rep('<option value="esperto">Esperto</option></select></div>','<option value="esperto">Esperto</option></select><label for="agg">Avversari</label><select id="agg"><option value="pacifica">Pacifici</option><option value="equilibrata" selected>Equilibrati</option><option value="aggressiva">Aggressivi</option><option value="furiosa">Furiosi</option></select></div><p class="help" style="margin:2px 0 0">Difficoltà: quanto sono bravi gli avversari. Avversari: quanto presto e quanto spesso ti attaccano.</p>')
rep("const DIFF={","const AGG={pacifica:{f:1.8,e:1.8,a:1.4},equilibrata:{f:1,e:1,a:1},aggressiva:{f:.65,e:.7,a:.85},furiosa:{f:.42,e:.5,a:.7}};\nconst DIFF={")
rep("const d=DIFF[cfg.dk]||DIFF.normale;","const d0=DIFF[cfg.dk]||DIFF.normale,G=AGG[cfg.ag]||AGG.equilibrata,d={...d0,first:Math.round(d0.first*G.f),every:Math.round(d0.every*G.e),army:Math.max(2,Math.round(d0.army*G.a))};")
rep("function start(ci,fo,dk,mode){const seed=(Math.random()*9999)|0,mapk='vc';\n setupMatch({seed,mapk,dk,","function start(ci,fo,dk,mode,ag){const seed=(Math.random()*9999)|0,mapk='vc';\n setupMatch({seed,mapk,dk,ag:ag||'equilibrata',")
rep("const dk=$('#diff').value;try{localStorage.setItem(KP+'diff',dk)}catch(e){}$('#menu').hidden=true;start(pick,fo,dk,$('#mode').value","const dk=$('#diff').value,ag=$('#agg').value;try{localStorage.setItem(KP+'diff',dk);localStorage.setItem(KP+'agg',ag)}catch(e){}$('#menu').hidden=true;start(pick,fo,dk,$('#mode').value,ag")
rep("try{const v=localStorage.getItem(KP+'diff');if(v&&DIFF[v])$('#diff').value=v}catch(e){}","try{const v=localStorage.getItem(KP+'diff');if(v&&DIFF[v])$('#diff').value=v;const a=localStorage.getItem(KP+'agg');if(a&&AGG[a])$('#agg').value=a}catch(e){}")
rep("const H=hc.length,cfg={seed:(Math.random()*9999)|0,mapk:'vc',dk,","const H=hc.length,cfg={seed:(Math.random()*9999)|0,mapk:'vc',dk,ag:$('#agg').value,")
open(p,'w',encoding='utf-8').write(s);print('ok')
s=open(p,encoding='utf-8').read();a='<p class="note">Prototipo. Il territorio'
assert s.count(a)==1;s=s.replace(a,'<p class="note">Il territorio');open(p,'w',encoding='utf-8').write(s);print('prototipo tolto')
