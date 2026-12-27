#!/usr/bin/env python3
"""Toglie «Genera un eroe tuo», l'eroe a caso per 25 gloria (Carlo, 27/12/2026: «questa cosa non ci deve essere, ci deve solo essere crea il tuo eroe e deve essere spento»).
Uso: python tools/patch_eroi.py <cartella canale>, prima di patch_grafica.py. Rilanciabile.
Chi ha già eroi generati li conserva: li usa, rinomina, migliora e scambia come prima. «I tuoi eroi» si vede solo se ce n'è almeno uno;
«Ricevi un eroe» resta sempre, perché un eroe ceduto senza profilo online vive solo nel codice mandato all'amico."""
import io,os,re,sys
p=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),sys.argv[1],'index.html')
s=io.open(p,encoding='utf-8',newline='').read()
if 'Genera un eroe tuo' not in s:print('già tolto');sys.exit()
def r(a,b):
    global s
    if s.count(a)!=1:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:110]))
    s=s.replace(a,b)
def via(a,z,b=''):
    """toglie da a (compreso) fino a z (escluso)"""
    global s
    if s.count(a)!=1:sys.exit('inizio trovato %d volte: %s'%(s.count(a),a[:110]))
    i=s.index(a);j=s.index(z,i);s=s[:i]+b+s[j:]
r('<h2>I tuoi eroi</h2><div class="forge" id="forge"></div><div class="cards" id="mycards"></div>','<h2 id="myT">I tuoi eroi</h2><div class="cards" id="mycards"></div><div class="row"><button class="sec" id="recvGo">Ricevi un eroe</button></div>')
r('const FORGE_W=20,FORGE_G=25,UPG_G=5,TR_G=4;','const UPG_G=5,TR_G=4;')
via(' const fok=PROF.adm||(PROF.wins>=FORGE_W'," $('#mycards').innerHTML=PROF.heroes.length?"," $('#myT').hidden=!PROF.heroes.length;\n")
r("""'<p class="help">Non hai ancora eroi tuoi.</p>'""","''")
r("$('#recvNo').onclick=","$('#recvGo').onclick=()=>{$('#recvIn').value='';$('#recvBox').hidden=false};\n$('#recvNo').onclick=")
via('const NM1=[','\n',"");via('const NM2=[','\n',"");via('const rpick=a=>','\n',"")
a=s.index('function genHero(civ){');z=s.index('/* sprite degli eroi: prime 7',a);s=s[:a]+s[z:]
r('se hai una carta del tuo paese (leggendaria o generata)','se hai la carta di un eroe del tuo paese')
for x in('forgeGo','forgeCiv','FORGE_','genHero','rpick','NM1','NM2'):assert x not in s,x
io.open(p,'w',encoding='utf-8',newline='').write(s);print('eroe a caso tolto')
