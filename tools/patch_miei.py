#!/usr/bin/env python3
"""«I tuoi eroi» mostra solo gli eroi creati dal giocatore; quelli avuti da altri vanno in «Altri eroi», quelli a caso restano nel profilo ma nascosti (Carlo, 27/12/2026).
Uso: python tools/patch_miei.py <cartella canale>, dopo patch_eroi.py. Rilanciabile: se il blocco MIEI c'è già aggiorna solo quello. Codice in tools/miei.js."""
import io,os,re,sys
H=os.path.dirname(os.path.abspath(__file__));C=os.path.join(os.path.dirname(H),sys.argv[1]);p=C+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read();JS=io.open(H+'/miei.js',encoding='utf-8').read().strip()
if '/* MIEI inizio' in s:
    s=re.sub(r'/\* MIEI inizio.*?/\* MIEI fine \*/',lambda m:JS,s,flags=re.S);io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    if s.count(a)!=n:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:110]))
    s=s.replace(a,b)
r("const storeProf=()=>{try{",JS+"\nconst storeProf=()=>{hV=null;try{")
# in partita: solo eroi in vista
r("const h=PROF.heroes.find(x=>x.id===a);if(h)return customDef(h)}","const h=hTrova(x=>x.id===a);if(h)return customDef(h)}")
r("const h2=PROF.heroes.find(x=>x.civ===p.ci);","const h2=hTrova(x=>x.civ===p.ci);")
r("const h=PROF.heroes.find(x=>x.id===a);if(h)return{hk:'c',h}}","const h=hTrova(x=>x.id===a);if(h)return{hk:'c',h}}")
r("const h2=PROF.heroes.find(x=>x.civ===ci);","const h2=hTrova(x=>x.civ===ci);")
# arrivano da altri: cattura in multiplayer, codice, codice con il profilo online
r("PROF.heroes.push(h);if(!PROF.active[h.civ])PROF.active[h.civ]=h.id}}","PROF.heroes.push(h);hDaAltri(h.id);if(hAtt(h.civ)===h.id||!PROF.active[h.civ])PROF.active[h.civ]=h.id}}")
r("PROF.heroes.push(h);if(!PROF.active[h.civ])PROF.active[h.civ]=h.id;saveProf();renderCards();$('#recvBox').hidden=true;","PROF.heroes.push(h);hDaAltri(h.id);if(hAtt(h.civ)===h.id||!PROF.active[h.civ])PROF.active[h.civ]=h.id;saveProf();renderCards();$('#recvBox').hidden=true;")
r("st=>{$('#recvBox').hidden=true;const h=PROF.heroes.find(x=>x.id===st.new);if(h)onlRev(","st=>{$('#recvBox').hidden=true;hDaAltri(st.new);saveProf();renderCards();const h=PROF.heroes.find(x=>x.id===st.new);if(h)onlRev(")
# scheda Eroi
r('<div class="cards" id="mycards"></div>','<div class="cards" id="mycards"></div><h2 id="altT">Altri eroi</h2><div class="cards" id="altri"></div>')
r("use=own&&(PROF.active[n]||'base')==='base'","use=own&&hAtt(n)==='base'")
r(" $('#myT').hidden=!PROF.heroes.length;\n"," const V=hVis(),carte=l=>l.map(h=>{")
a="$('#mycards').innerHTML=PROF.heroes.length?PROF.heroes.map(h=>{const inUse=PROF.active[h.civ]===h.id;"
i=s.index(" "+a);assert s.count(a)==1
fine="data-x=\"${h.id}\">Scambia</button>`)}).join(''):''}";j=s.index(fine,i)
s=s[:i]+"const inUse=hAtt(h.civ)===h.id;"+s[i+1+len(a):j]+"data-x=\"${h.id}\">Scambia</button>`)}).join('');\n $('#myT').hidden=!V.mie.length;$('#mycards').innerHTML=carte(V.mie);$('#altT').hidden=!V.altri.length;$('#altri').innerHTML=carte(V.altri)}"+s[j+len(fine):]
r("if(hzK[0]==='mycards'){const h=PROF.heroes[hzK[1]];","if(hzK[0]==='mycards'||hzK[0]==='altri'){const h=hVis()[hzK[0]==='altri'?'altri':'mie'][hzK[1]];")
r("e.target.closest('#cards>.hc,#mycards>.hc')","e.target.closest('#cards>.hc,#mycards>.hc,#altri>.hc')")
# «Altri eroi» ha lo stesso aspetto: ogni regola di #mycards vale anche per #altri
def css(m):
    return ','.join(x if '#mycards' not in x else x+','+x.replace('#mycards','#altri') for x in m.group(1).split(','))+'{'
s=re.sub(r'(?m)((?:#menu #(?:cards|mycards)[^{},\n]*,)*#menu #mycards[^{},\n]*(?:,#menu #mycards[^{},\n]*)*)\{',css,s)
# «Ricevi un eroe»: rimette in vista quelli nascosti
r('<button class="sec" id="recvNo">Annulla</button></div>','<button class="sec" id="recvNo">Annulla</button></div><div id="recvV" hidden><p class="help"></p><div class="row"><button class="sec" id="recvMo">Mostra gli eroi nascosti</button></div></div>')
r("$('#recvGo').onclick=()=>{$('#recvIn').value='';","$('#recvMo').onclick=()=>{PROF.ric=PROF.heroes.filter(h=>!hCreato(h)||(PROF.ric||[]).includes(h.id)).map(h=>h.id);saveProf();renderCards();$('#recvBox').hidden=true};\n$('#recvGo').onclick=()=>{const n=hNasc();$('#recvV').hidden=!n;$('#recvV p').textContent=n===1?'Nel tuo profilo c\\'è un eroe che non hai creato tu. È nascosto, non cancellato.':'Nel tuo profilo ci sono '+n+' eroi che non hai creato tu. Sono nascosti, non cancellati.';$('#recvIn').value='';")
io.open(p,'w',encoding='utf-8',newline='').write(s)
# profilo online: l'elenco «da altri» viaggia con i dati non critici
p=C+'/online.js';s=io.open(p,encoding='utf-8',newline='').read()
r("'active','fg','rz']","'active','fg','rz','ric']",2)
r("if(p.lvl_paid)lvl.paid=p.lvl_paid;","if(!(p.soft&&p.soft.ric))P.ricv=0;if(p.lvl_paid)lvl.paid=p.lvl_paid;")
r("for(const k of ['fg','rz','chestOpened'])delete P[k];","for(const k of ['fg','rz','chestOpened','ric','ricv'])delete P[k];")
r(" o.active=Object.assign({},q.active,o.active);"," o.active=Object.assign({},q.active,o.active);if(Array.isArray(o.ric))o.ric=[...new Set(o.ric.concat(q.ric||[]))].slice(-200);")
r("for(const k of ['lvl','xp','fg','rz'])if(m[k]","for(const k of ['lvl','xp','fg','rz','ric'])if(m[k]")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('fatto')
