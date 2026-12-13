# 1.7.1 (Claude, 13/12): video leggende nell'APK, "Crea il tuo eroe - In arrivo" ovunque, leggende sbloccate solo con la missione.
# Uso: python tools/patch_171.py index.html beta/index.html alpha/index.html  (si può rilanciare: le modifiche già fatte vengono saltate)
import re,sys
# Mostra "Crea il tuo eroe · In arrivo" in TUTTI i canali (anche stabile). Uso: python patch_in_arrivo.py index.html beta/index.html

def p0(f):
    s=open(f,encoding='utf8').read(); n=0
    a="(BETA?'<div class=\"hc hnew\" id=\"mkCard\">"; i=s.find(a)
    if i>=0:
        j=s.find("</div></div>':'')",i); s=s[:i]+"('<div class=\"hc hnew\" id=\"mkCard\">"+s[i+len(a):j]+"</div></div>')"+s[j+len("</div></div>':'')"):]; n+=1
    a="(BETA?'<button class=\"fgm fgnew\""; i=s.find(a)
    if i>=0:
        j=s.find("</button>':'')",i); s=s[:i]+"('<button class=\"fgm fgnew\""+s[i+len(a):j]+"</button>')"+s[j+len("</button>':'')"):]; n+=1
    open(f,'w',encoding='utf8',newline='').write(s); print(f,n)

# Video leggende nell'APK: fetch() non legge file:///android_asset, quindi se fetch fallisce si usa l'indirizzo diretto del video.

def p1(f):
    s=open(f,encoding='utf8').read()
    pat=r"fetch\((A\+'video/[^)]*?)\)\.then\(r=>\{(.{0,120}?)return r\.blob\(\)\}\)\.then\((\w+)=>\{if\(fin\)return;url=URL\.createObjectURL\(\3\);"
    rep=lambda m:"fetch("+m.group(1)+").then(r=>{"+m.group(2)+"return r.blob()}).then(x=>URL.createObjectURL(x)).catch(()=>"+m.group(1)+").then("+m.group(3)+"=>{if(fin)return;url="+m.group(3)+";"
    s,n=re.subn(pat,rep,s,flags=re.S)
    # niente più blocco dei video fuori dal sito (nell'APK l'indirizzo è file://)
    for a in ["\n  if(!/^https?:/.test(location.protocol)){end();return}","\n  if(!/^https?:/.test(location.protocol)){anim();return}"]:
        n+=s.count(a); s=s.replace(a,'')
    open(f,'w',encoding='utf8',newline='').write(s); print(f,n)

# Regola di Carlo (13/12): un eroe leggenda si sblocca SOLO vincendo la sua missione; si usa solo con sblocco + 10 vittorie.
# Niente acquisto con la gloria. Uso: python patch_leggende.py index.html ...

R=[
 # sblocco solo con la missione
 ("F.unl=n=>!!(PROF.cards[n]||(fgP()[n]&&fgP()[n].done));","F.unl=n=>!!(fgP()[n]&&fgP()[n].done);"),
 # schede Eroi: carta posseduta conta solo se sbloccata; niente Forgia con gloria
 ("const own=!!PROF.cards[n],use=","const own=!!PROF.cards[n]&&FG.unl(n),use="),
 ("(ok&&av>=10?`<button class=\"bf\" data-f=\"${n}\">Forgia (10 gloria)</button>`:`<span class=\"tag\" style=\"color:#ccc\">${ok?'Mancano '+(10-av)+' gloria':'Si sblocca dopo 10 vittorie (ora '+PROF.wins+')'}</span>`)",
  "`<span class=\"tag\" style=\"color:#ccc\">Si sblocca solo vincendo la sua leggenda</span>`"),
 ("if(PROF.wins>=10&&av>=10){PROF.spent+=10;PROF.cards[n]=true;","if(FG.unl(n)&&PROF.wins>=10&&av>=10){PROF.spent+=10;PROF.cards[n]=true;"),
 # in partita: carta base solo se sbloccata con la missione (e 10 vittorie, già controllate prima)
 ("if(PROF.cards[p.ci])return baseDef(p.ci);","if(PROF.cards[p.ci]&&FG.unl(p.ci))return baseDef(p.ci);"),
 ("if(PROF.cards[ci])return{hk:'b'};","if(PROF.cards[ci]&&FG.unl(ci))return{hk:'b'};"),
 # messaggio di fine partita
 ("const nx=PROF.wins<10?'Ti mancano '+(10-PROF.wins)+' vittorie per poter forgiare la prima carta eroe.':av>=10?'Puoi forgiare una carta eroe!':'Ti mancano '+(10-av)+' gloria per la prossima carta eroe.';",
  "const nx=PROF.wins<10?'Ti mancano '+(10-PROF.wins)+' vittorie per poter usare gli eroi.':'Gli eroi si sbloccano vincendo la loro leggenda nella Forgia.';"),
]
def p2(f):
    s=open(f,encoding='utf8').read(); out=[]
    for a,b in R:
        c=s.count(a); s=s.replace(a,b); out.append(c)
    open(f,'w',encoding='utf8',newline='').write(s); print(f,out)

for f in sys.argv[1:]:
    p0(f);p1(f);p2(f)
