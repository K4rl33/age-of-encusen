#!/usr/bin/env python3
"""La gente parla quando la tocchi o le dai un ordine.
Uso: python tools/patch_voci.py <cartella canale>   (dopo patch_tocchi.py e patch_inattivi.py; non tocca la grafica)
Il codice sta in tools/voci.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci.
Gli audio si preparano con tools/prep_voci.py."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'voci.js'),encoding='utf-8').read().strip()
if '/* VOCI inizio' in s:
    s=re.sub(r'/\* VOCI inizio.*?/\* VOCI fine \*/',lambda m:JS,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte: %s'%(c,a[:110]))
    s=s.replace(a,b)
# audio: file registrati, sullo stesso canale degli effetti
r("function set(k,on){O[k]=!!on;","""/* ---- voci registrate: carica(url) scarica il file e lo tiene (compresso, pesa poco); voce(url,volume,velocità) suona, zittisce la voce di prima e dice quanto dura (0 = non è partita) ---- */
const VB={};let VC=null;
function carica(u){return VB[u]=VB[u]||fetch(u).then(q=>{if(!q.ok)throw 0;return q.arrayBuffer()}).catch(()=>{delete VB[u];return null})}
function voce(u,vol=1,rate=1){if(!A||!O.e||A.state!=='running')return Promise.resolve(0);const t=A.currentTime;
 return carica(u).then(b=>b&&new Promise((si,no)=>{const q=A.decodeAudioData(b.slice(0),si,no);if(q&&q.catch)q.catch(no)})).then(b=>{if(!b||!O.e||A.currentTime-t>.8)return 0;const c=A.createBufferSource(),g=A.createGain();c.buffer=b;c.playbackRate.value=rate;g.gain.value=vol;c.connect(g);g.connect(sBus);if(VC)VC.gain.setTargetAtTime(0,A.currentTime,.03);VC=g;c.start();return b.duration/rate}).catch(()=>0)}

function set(k,on){O[k]=!!on;""")
r("return{want:setWant,sfx,","return{want:setWant,sfx,carica,voce,")
r("/* SCHERMO inizio",JS+"\n\n/* SCHERMO inizio")
r("if(running&&p&&!meDone){const a=p.age;","if(running&&p&&!meDone){voPrep();const a=p.age;")
# selezione: tocco, tasto inattivi (breve e lungo), tasto guerrieri, riquadro
r("else sel=[e];lastTap={id:e.id,t:tt};S('select');","else sel=[e];lastTap={id:e.id,t:tt};S('select');voDi(sel);")
r("RLY=PRO=0;sel=l;S('select');renderPanel(true);","RLY=PRO=0;sel=l;S('select');voDi(sel);renderPanel(true);")
r("const u=l[idleIx++%l.length];sel=[u];","const u=l[idleIx++%l.length];sel=[u];voDi(sel);")
r("if(!l.length){toast('Nessuna unità militare');return}sel=l;","if(!l.length){toast('Nessuna unità militare');return}sel=l;voDi(sel);")
r("sel=mil.length&&mil.length<l.length&&false?mil:l}renderPanel(true)}","sel=mil.length&&mil.length<l.length&&false?mil:l;voDi(sel)}renderPanel(true)}")
# ordini del giocatore: passano tutti da issue()
r("if(NET.role==='guest'){if(NET.send)NET.send(cmd);return true}const err=applyCmd(cmd,ME);if(err){toast(err);S('error')}return !err}","if(NET.role==='guest'){if(NET.send)NET.send(cmd);voOrd(cmd);return true}const err=applyCmd(cmd,ME);if(err){toast(err);S('error')}else voOrd(cmd);return !err}")
r("if(u.type==='cart'||u.type==='priest')return;u.st='attack';","if(u.type==='cart'||u.type==='priest')return;voGrida(u);u.st='attack';")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('fatto')
