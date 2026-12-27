#!/usr/bin/env python3
"""Volume di musica ed effetti: cursori nella pausa e in Profilo > Audio, al posto dei tasti sì/no.
Uso: python tools/patch_volume.py <cartella canale>   (dopo patch_voci.py, patch_forgia.py e patch_resistenza.py)
I cursori stanno in tools/volume.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci
(window.SND, le due righe nella pagina). tools/forgia.js e tools/resistenza.js chiamano già SND.media: se mancano nell'index vengono sistemati qui."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'volume.js'),encoding='utf-8').read().strip()
if '/* VOLUME inizio' in s:
    s=re.sub(r'/\* VOLUME inizio.*?/\* VOLUME fine \*/',lambda m:JS,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte: %s'%(c,a[:110]))
    s=s.replace(a,b)
# ---- window.SND: livelli
r("Impostazioni in localStorage <prefisso>snd = {m:musica,e:effetti}. */",
"""Impostazioni in localStorage <prefisso>snd = {m:musica,e:effetti,vm,ve}: accesi o spenti e livello 0..1.
   window.SND.vol(k) dice il livello scelto (anche da spento), vol(k,v) lo cambia (0 = spento); set(k,sì/no) spegne e riaccende allo stesso livello.
   Livello .7 = volume di sempre, 1 = circa il doppio. window.SND.media(el,k,base) dà quel volume a un file audio o video. */""")
r("let O={m:true,e:true};try{const v=JSON.parse(localStorage.getItem(KS));if(v&&typeof v==='object')O={m:v.m!==false,e:v.e!==false}}catch(e){}",
"""const VN=.7,lvl=v=>typeof v==='number'&&v>0&&v<=1?v:VN,BG={m:.55,e:.9}; /* BG = guadagno dei due canali al livello normale */
let O={m:true,e:true,vm:VN,ve:VN};try{const v=JSON.parse(localStorage.getItem(KS));if(v&&typeof v==='object')O={m:v.m!==false,e:v.e!==false,vm:lvl(v.vm),ve:lvl(v.ve)}}catch(e){}
const rel=k=>O[k]?(O['v'+k]/VN)**2:0,amp=k=>BG[k]*rel(k);""")
r("out.connect(A.destination);","""
 /* freno finale: col volume alto i suoni forti insieme non gracchiano. Il compressore alza da solo di circa 1,7 dB, il guadagno dopo li toglie */
 const fr=A.createDynamicsCompressor(),fg=A.createGain();fr.threshold.value=-3;fr.knee.value=0;fr.ratio.value=20;fr.attack.value=.001;fr.release.value=.1;fg.gain.value=.82;out.connect(fr);fr.connect(fg);fg.connect(A.destination);""")
r("mBus.gain.value=O.m?.55:0;","mBus.gain.value=amp('m');")
r("sBus.gain.value=O.e?.9:0;","sBus.gain.value=amp('e');")
# iPhone: l'audio si sblocca solo al rilascio del dito
r("addEventListener('pointerdown',unlock,true);addEventListener('keydown',unlock,true);","for(const k of['pointerdown','touchend','click','keydown'])addEventListener(k,unlock,true);")
r("""function set(k,on){O[k]=!!on;save();if(!A)return;const b=k==='m'?mBus:sBus,v=k==='m'?.55:.9;b.gain.setTargetAtTime(on?v:0,A.currentTime,.1);
 if(k==='m'){if(on&&want>=0&&!cur)start(want);if(!on)setTimeout(()=>{if(!O.m)stopCur(.2)},600)}}
return{want:setWant,sfx,carica,voce,set,get:k=>O[k],_ev:ev};""",
"""function set(k,on){O[k]=!!on;save();appl(k,.1)}
function vol(k,v){if(v===undefined)return O['v'+k];v=Math.max(0,Math.min(1,+v||0));if(v)O['v'+k]=v;O[k]=v>0;save();appl(k,.03)}
function appl(k,t){if(!A)return;(k==='m'?mBus:sBus).gain.setTargetAtTime(amp(k),A.currentTime,t);
 if(k==='m'){if(O.m&&want>=0&&!cur)start(want);if(!O.m)setTimeout(()=>{if(!O.m)stopCur(.2)},600)}}

/* ---- file audio e video (fumetti, filmati, trailer): canale 'm' = musica, 'f' = filmato (volume della musica o, se è spenta, degli effetti).
   Su iPhone e iPad el.volume non si può cambiare, vale sempre 1: lì il suono passa da Web Audio. sfuma() abbassa, ferma e libera il file. ---- */
const VOLOK=(()=>{const a=document.createElement('audio');a.volume=.5;return a.volume===.5})();
function media(el,k,base=1){const v=Math.min(1,base*rel(k==='f'?O.m?'m':'e':k));let g=null;
 if(!VOLOK&&A&&A.state==='running')try{const q=A.createMediaElementSource(el);g=A.createGain();q.connect(g);g.connect(A.destination)}catch(e){g=null}
 const liv=x=>{if(g)g.gain.value=x;else el.volume=x};liv(v);if(!v)el.muted=true;
 return{sfuma(){let x=1;const f=setInterval(()=>{x-=.1;if(x>.05){liv(v*x);return}clearInterval(f);el.pause();el.removeAttribute('src');if(g)g.disconnect()},50)}}}
return{want:setWant,sfx,carica,voce,set,vol,media,get:k=>O[k],_ev:ev};""")
# ---- pagina: due righe al posto dei quattro tasti
r("""<div class="row"><button class="sec" id="sMus2"></button><button class="sec" id="sFx2"></button></div>""","""<div class="vols" id="volP"></div>""")
r("""<div class="row"><button class="sec" id="sMus"></button><button class="sec" id="sFx"></button></div>""","""<div class="vols" id="volM"></div>""")
r("/* opzioni audio: musica ed effetti accesi o spenti (menu e pausa) */\n","")
# solo le tre righe dei tasti sì/no: subito prima c'è quella dei suggerimenti ($('#tip'), $('#bTips')), che deve restare
a=s.index("const SBT=[");fine="SND.set(k,!SND.get(k));sndUI()}}sndUI();";b=s.index(fine,a)+len(fine)
assert s.count("const SBT=[")==1 and s[a:b].count('\n')==2,s[a:b]
s=s[:a]+JS+s[b:]
assert "$('#bTips').onclick=" in s
# ---- fumetti, filmati e trailer (già così in tools/forgia.js e tools/resistenza.js)
if 'SND.media(' not in s.split('window.SND=(()=>{',1)[1].split('})();',1)[1]:
    r("au=null;\n  const music=","au=null,af=null;\n  const music=")
    r("if(au){const a=au,f=setInterval(()=>{if(a.volume>.08)a.volume-=.08;else{clearInterval(f);a.pause();a.removeAttribute('src')}},50)}","if(au){if(af)af.sfuma();else au.pause()}")
    r("au.volume=.8;","if(window.SND)af=SND.media(au,'m',.8);")
    r("vd.src=url;vd.onended=end;","vd.src=url;if(window.SND)SND.media(vd,'f');vd.onended=end;",2)
    r(".querySelector('.fgskip').onclick=end;vd.onended=end;vd.onerror=end;",".querySelector('.fgskip').onclick=end;vd.onended=end;vd.onerror=end;if(window.SND)SND.media(vd,'f');")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('fatto')
