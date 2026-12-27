"""X per chiudere i fumetti delle missioni (Carlo, 27/12/2026: «nelle missioni togli quei fumetti o meglio metti la x per toglierli»).
Uso: python tools/patch_chiudi.py <cartella>   (alpha; la beta si genera con alpha_a_beta.py). Rilanciabile: poi aggiorna solo il blocco CHIUDI (tools/chiudi.js).
Gli stessi agganci vanno in tools/forgia.js e tools/resistenza.js, che non sono uguali ai blocchi del gioco (la grafica nuova ha ritoccato solo quelli)."""
import sys,re,pathlib
T=pathlib.Path(__file__).resolve().parent;P=T.parent/sys.argv[1]/'index.html'
s=P.read_bytes().decode('utf8');JS=(T/'chiudi.js').read_text(encoding='utf8').strip()+'\n';ORA='/* suggerimenti in partita (scheda Aiuto'
def r(t,a,b):
    if b in t:return t
    if t.count(a)!=1:sys.exit('punto trovato %d volte: %s'%(t.count(a),a[:100]))
    return t.replace(a,b)
def forgia(t):
    t=r(t,"""if(!h){document.body.insertAdjacentHTML('beforeend','<div id="fgHud"></div>');h=$('#fgHud');h.onclick=e=>{const b=e.target.closest('button');if(b&&b.dataset.k==='pick'){""","if(!h)h=riq('fgHud',()=>{hudSig=''},b=>{if(b&&b.dataset.k==='pick'){")
    t=r(t,"else if(u)centerOn(u.x,u.y);return}hudOpen=!hudOpen;hudSig=''}}","else if(u)centerOn(u.x,u.y);return}hudOpen=!hudOpen;hudSig=''});")
    t=r(t,"const ic=k=>'<img src=\"'+A+'interfaccia/'+k+'.png\" alt=\"\">';\n","""const ic=k=>'<img src="'+A+'interfaccia/'+k+'.png" alt="">';
  /* chiuso: solo la targhetta, con quello che serve comunque (conto alla rovescia, avanzamento, «Scegli») */
  if(chiuso.fgHud){h.lastChild.innerHTML='<div class="fgh">'+ic(ST.won?'completato':'obiettivo')+'<b>'+(ST.won?'Leggenda compiuta!':tl>=0?'Rinforzi tra '+fmtT(tl):'Obiettivo')+'</b></div>'+(canPick?'<button class="go" data-k="pick">Scegli</button>':'')+(ST.pr>0&&!ST.won?'<div class="fgb"><i style="width:'+Math.round(ST.pr*100)+'%"></i></div>':'');return}
""")
    t=r(t,"+q.t+'</li>').join('')+'</ol>';\n  h.innerHTML=x}","+q.t+'</li>').join('')+'</ol>';\n  h.lastChild.innerHTML=x}")
    # tavole a fumetti: la X fa come «Salta» (end() ferma anche la musica)
    t=r(t,"""<i class="fgbar"></i><button class="sec fgskip">Salta ›</button></div>');""","""<i class="fgbar"></i><button class="sec fgskip">Salta ›</button>'+XCH+'</div>');""")
    return r(t,"sk.onclick=e=>{e.stopPropagation();end()};","sk.onclick=box.querySelector('.xch').onclick=e=>{e.stopPropagation();end()};")
def resist(t):
    t=r(t,"""if(!h){document.body.insertAdjacentHTML('beforeend','<div id="rzHud"></div>');h=$('#rzHud');h.onclick=()=>{if(!ST)return;""","if(!h)h=riq('rzHud',()=>{sig='';hud()},()=>{if(!ST)return;")
    t=r(t,"p=PASS[L[(ST.v=(ST.v|0)+1)%L.length]];centerOn(p.x,p.y)}}","p=PASS[L[(ST.v=(ST.v|0)+1)%L.length]];centerOn(p.x,p.y)});")
    return r(t,"if(s===sig)return;sig=s;\n  h.innerHTML='<b>'","if(s===sig)return;sig=s;\n  if(chiuso.rzHud){h.lastChild.innerHTML='<b>'+(ST.won?'Hai resistito!':last?'Ultima ondata':'Ondata '+(ST.w+1)+' tra <span class=\"rzt'+(tl<=15?' on':'')+'\">'+fmtT(tl)+'</span>')+'</b>';return}\n  h.lastChild.innerHTML='<b>'")
if '/* CHIUDI inizio' in s:s=re.sub(r'/\* CHIUDI inizio.*?/\* CHIUDI fine \*/\n',lambda m:JS,s,flags=re.S)
else:s=r(s,ORA,JS+ORA)
s=resist(forgia(s))
s=r(s,"function showTip(m){const t=$('#tip');t.innerHTML=m+'<i>✕</i>';","function showTip(m,k){const t=$('#tip');tipK=k||'';t.innerHTML=m+XCH;")
s=r(s,"if(!tipDone[k]&&c){tipDone[k]=1;tipLast=now;showTip(m);return}","if(!tipDone[k]&&!tipX[k]&&c){tipDone[k]=1;tipLast=now;showTip(m,k);return}")
s=r(s,"$('#tip').onclick=()=>{$('#tip').hidden=true};","$('#tip').onclick=tipOff;")
s=r(s,"tipsUI();if(!TIPS)$('#tip').hidden=true};","tipsUI();if(!TIPS)$('#tip').hidden=true;else for(const k in tipX)delete tipX[k]};")
P.write_bytes(s.encode('utf8'))
for n,f in(('forgia.js',forgia),('resistenza.js',resist)):
    p=T/n;p.write_bytes(f(p.read_bytes().decode('utf8')).encode('utf8'))
print('fatto')
