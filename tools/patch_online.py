#!/usr/bin/env python3
"""Profili online (Supabase): collega beta/index.html a online.js.
Uso: python3 patch_online.py <cartella beta> <numero build> [numero cache sw.js]
Riapplicabile: se un pezzo è già stato inserito lo salta; se non trova un punto di aggancio si ferma."""
import sys,re,json,io
d,build=sys.argv[1],int(sys.argv[2])
p=d+'/index.html';s=io.open(p,encoding='utf-8').read()
def rep(old,new,mark=None):
    global s
    if (mark or new) in s: return
    if s.count(old)!=1: sys.exit('AGGANCIO NON TROVATO o non unico (%d): %s'%(s.count(old),old[:90]))
    s=s.replace(old,new)
REV="function onlRev(h,t){$('#revCard').innerHTML=t+heroCardHTML(h,'<button class=\"go\" id=\"revOk\">Prendi</button>');$('#revBox').hidden=false;$('#revOk').onclick=()=>{$('#revBox').hidden=true}}\n"
# 0. tre canali nella stessa pagina: /alpha/ (solo Carlo), /beta/ (amici scelti), radice (tutti)
rep("const KS=(/\\/beta\\//.test(location.pathname)?'encb-':'enc-')+'snd';",
    "const KS=(/\\/alpha\\//.test(location.pathname)?'enca-':/\\/beta\\//.test(location.pathname)?'encb-':'enc-')+'snd';")
rep("const BETA=/\\/beta\\//.test(location.pathname),KP=BETA?'encb-':'enc-',",
    "const CH=/\\/alpha\\//.test(location.pathname)?'alpha':/\\/beta\\//.test(location.pathname)?'beta':'',BETA=!!CH,KP=CH==='alpha'?'enca-':BETA?'encb-':'enc-',")
rep("if(BETA)try{if(!localStorage.getItem('encb-prof')&&localStorage.getItem('enc-prof'))localStorage.setItem('encb-prof',localStorage.getItem('enc-prof'))}catch(e){}",
    "if(BETA)try{if(!localStorage.getItem(KP+'prof')){const o=(CH==='alpha'&&localStorage.getItem('encb-prof'))||localStorage.getItem('enc-prof');if(o)localStorage.setItem(KP+'prof',o)}}catch(e){}")
rep("+(BETA?'beta/':'')+'version.json'","+(CH?CH+'/':'')+'version.json'")
rep("if(BETA){document.title='Encusen BETA';","if(BETA){document.title='Encusen '+CH.toUpperCase();")
rep("vertical-align:middle\">BETA '+APP_VERSION","vertical-align:middle\">'+CH.toUpperCase()+' '+APP_VERSION")
# 1. salvataggio + ponte verso online.js
rep("const saveProf=()=>{try{localStorage.setItem(KP+'prof',JSON.stringify(PROF))}catch(e){}};",
    "const storeProf=()=>{try{localStorage.setItem(KP+'prof',JSON.stringify(PROF))}catch(e){}};const saveProf=()=>{storeProf();if(window.ONL)ONL.dirty()};\n"
    "const ONLN=()=>!!(window.ONL&&ONL.on());\n"
    "window.ENC={KP,CH,get P(){return PROF},cleanHero,store:storeProf,toast:m=>toast(m),redraw:()=>{try{renderCards();renderProf();if(window.ONL)ONL.ui()}catch(e){}}};\n"+REV,
    mark="window.ENC={")
# 2. fine partita
rep("if(win){PROF.wins++;PROF.glory++;saveProf()}","if(win){PROF.wins++;PROF.glory++;saveProf()}if(window.ONL)ONL.match(win);")
# 3. profilo speciale: requisiti saltati (il server controlla comunque)
rep("function renderCards(){const av=PROF.glory-PROF.spent,ok=PROF.wins>=10;","function renderCards(){const av=PROF.adm?999:PROF.glory-PROF.spent,ok=PROF.adm||PROF.wins>=10;")
rep("const fok=PROF.wins>=FORGE_W&&av>=FORGE_G;","const fok=PROF.adm||(PROF.wins>=FORGE_W&&av>=FORGE_G);")
rep(">${PROF.wins<FORGE_W?'Mancano '",">${PROF.adm?'Genera (gratis per te)':PROF.wins<FORGE_W?'Mancano '")
# 4. carte: con il profilo online decide il server
rep("if(t.dataset.f!=null){const n=+t.dataset.f;if(PROF.wins>=10&&av>=10){",
    "if(t.dataset.f!=null){const n=+t.dataset.f;if(ONLN()){ONL.act('forge_legend',{p_n:n},()=>toast('Carta forgiata: '+HERO[n].n));return}if(PROF.wins>=10&&av>=10){")
rep("$('#forgeGo').onclick=()=>{if(!(PROF.wins>=FORGE_W&&PROF.glory-PROF.spent>=FORGE_G))return;",
    "$('#forgeGo').onclick=()=>{if(ONLN()){ONL.act('forge_hero',{p_civ:+$('#forgeCiv').value,p_name:rpick(NM1)+' '+rpick(NM2)},st=>{const h=PROF.heroes.find(x=>x.id===st.new);if(h)onlRev(h,`<p style=\"text-align:center;font-weight:800;font-size:22px;color:${RAR[h.rar].c};margin:0 0 8px\">${RAR[h.rar].n}!</p>`)});return}if(!(PROF.wins>=FORGE_W&&PROF.glory-PROF.spent>=FORGE_G))return;")
rep(" if(!h){toast('Qualcosa non va: riprova');return}\n",
    " if(!h){toast('Qualcosa non va: riprova');return}\n"
    " if(ONLN()){ONL.act('create_hero',{p_h:h,p_extra:{img:MK.img||'',desc:$('#mkDesc').value.trim().slice(0,220)}},st=>{$('#mkBox').hidden=true;const n=PROF.heroes.find(x=>x.id===st.new);if(n)onlRev(n,'<p style=\"text-align:center;font-weight:800;font-size:22px;color:#ffd76a;margin:0 0 8px\">Ecco il tuo eroe!</p>')});return}\n",
    mark="ONL.act('create_hero'")
rep("else if(t.dataset.up){const h=PROF.heroes.find(h=>h.id===t.dataset.up);",
    "else if(t.dataset.up){const h=PROF.heroes.find(h=>h.id===t.dataset.up);if(ONLN()){ONL.act('hero_upgrade',{p_hero:h.id},()=>{const n=PROF.heroes.find(x=>x.id===h.id);if(n)toast(n.name+' sale al livello '+n.lvl)});return}")
rep("else if(t.dataset.tr){const h=PROF.heroes.find(h=>h.id===t.dataset.tr);",
    "else if(t.dataset.tr){const h=PROF.heroes.find(h=>h.id===t.dataset.tr);if(ONLN()){ONL.act('hero_trait',{p_hero:h.id},st=>{if(st.trait!=null)toast('Nuovo tratto: '+TRAIT[st.trait].n)});return}")
rep("const h=PROF.heroes.find(h=>h.id===renId);if(h&&v){",
    "const h=PROF.heroes.find(h=>h.id===renId);if(h&&v&&ONLN()){ONL.act('hero_rename',{p_hero:renId,p_name:v});$('#nameBox').hidden=true;return}if(h&&v){")
rep("$('#tradeOk').onclick=()=>{const i=PROF.heroes.findIndex(h=>h.id===tradeId);if(i<0)return;",
    "$('#tradeOk').onclick=()=>{const i=PROF.heroes.findIndex(h=>h.id===tradeId);if(i<0)return;if(ONLN()){ONL.act('trade_offer',{p_hero:tradeId},c=>{$('#tradeCode').value=c;$('#tradeStep1').hidden=true;$('#tradeStep2').hidden=false;toast('La carta resta tua finché il tuo amico non usa il codice')});return}")
rep("$('#recvOk').onclick=()=>{const raw=$('#recvIn').value,",
    "$('#recvOk').onclick=()=>{if(ONLN()){const m2=$('#recvIn').value.match(/ENC2-[A-Za-z0-9]{6,}/i);if(!m2){toast('Con il profilo online servono i codici nuovi (ENC2)');return}ONL.act('trade_claim',{p_code:m2[0]},st=>{$('#recvBox').hidden=true;const h=PROF.heroes.find(x=>x.id===st.new);if(h)onlRev(h,'<p style=\"text-align:center;font-weight:800;font-size:20px;margin:0 0 8px\">Eroe ricevuto!</p>')});return}const raw=$('#recvIn').value,")
rep("if(r.glory)PROF.glory+=r.glory}saveProf();\n $('#chestR')","if(r.glory)PROF.glory+=r.glory}saveProf();if(ONLN())ONL.act('open_chest',{});\n $('#chestR')")
# 5. riquadro nella scheda Profilo e caricamento del file
rep('<div id="tabProf" hidden><div id="prof"></div>','<div id="tabProf" hidden><div id="onl"></div><div id="prof"></div>')
rep('</script>\n<script>if("serviceWorker" in navigator','</script>\n<script src="online.js"></script>\n<script>if("serviceWorker" in navigator',mark='<script src="online.js">')
# 6. numeri di versione
s,n=re.subn(r"BETA_N=\d+","BETA_N=%d"%build,s,count=1); assert n==1
io.open(p,'w',encoding='utf-8',newline='').write(s)
v=json.load(io.open(d+'/version.json',encoding='utf-8'));v['build']=build;v['note']='profilo online: accesso con Google o email, progressi e carte salvati sul server'
io.open(d+'/version.json','w',encoding='utf-8').write(json.dumps(v,ensure_ascii=False))
w=io.open(d+'/sw.js',encoding='utf-8').read()
if '"online.js"' not in w: w=w.replace('"index.html", ','"index.html", "online.js", ',1); assert '"online.js"' in w
a="self.location.pathname.includes('/beta/')?'encusen-beta-':'encusen-v'"
if a in w and "'encusen-alpha-'" not in w: w=w.replace(a,"self.location.pathname.includes('/alpha/')?'encusen-alpha-':self.location.pathname.includes('/beta/')?'encusen-beta-':'encusen-v'")
assert "'encusen-alpha-'" in w
if len(sys.argv)>3: w,n=re.subn(r"C=P\+'(\d+)'","C=P+'%d'"%int(sys.argv[3]),w,count=1); assert n==1
io.open(d+'/sw.js','w',encoding='utf-8',newline='').write(w)
print('ok build',build)
