"""Messaggi grandi del multiplayer spediti a pezzi (26/12/2026).
La libreria PeerJS in modalità json rifiuta i messaggi oltre 16300 byte e chiude il collegamento: in una partita avanzata
l'istantanea li supera, l'ospite cade e non può più rientrare. Qui csend divide, wire ricompone, e se il collegamento è lento si salta un'istantanea.
Uso: python tools/patch_pezzi.py <cartella>   Si può rilanciare."""
import io, sys
p = sys.argv[1] + '/index.html'
s = io.open(p, encoding='utf-8', newline='').read()
if 'PEZZO=' in s: print('già presente'); sys.exit()

def r(a, b):
    global s
    if s.count(a) != 1: sys.exit('punto non trovato o non unico (%d): %s' % (s.count(a), a[:90]))
    s = s.replace(a, b)

r("function csend(c,m){try{if(c&&c.open)c.send(m)}catch(e){}}",
  "/* PeerJS chiude il collegamento se un messaggio json supera 16300 byte: quelli grandi partono a pezzi {t:'#',i,n,d} e wire li ricompone (il canale è ordinato) */\n"
  "const PEZZO=7000;\n"
  "function csend(c,m){try{if(!c||!c.open)return;const j=JSON.stringify(m);if(j.length<=PEZZO/2){c.send(m);return}const n=Math.ceil(j.length/PEZZO);for(let i=0;i<n;i++)c.send({t:'#',i,n,d:j.slice(i*PEZZO,(i+1)*PEZZO)})}catch(e){}}\n"
  "/* il collegamento è indietro: meglio saltare un'istantanea che accumulare ritardo */\n"
  "const csLento=c=>(c.dataChannel&&c.dataChannel.bufferedAmount>48000)||c.bufferSize>0;")
r("c.on('data',d=>{c.last=performance.now();if(d&&d.t&&d.t!=='ping')onMsg(d)});",
  "c.on('data',d=>{c.last=performance.now();if(!d||!d.t||d.t==='ping')return;if(d.t==='#'){if(!d.i)c.pz=[];if(!c.pz||c.pz.length!==d.i||!(d.n<=400)||typeof d.d!=='string')return;c.pz.push(d.d);if(c.pz.length<d.n)return;const j=c.pz.join('');c.pz=null;try{d=JSON.parse(j)}catch(e){return}if(!d||!d.t)return}onMsg(d)});")
r("if(c&&c.open)csend(c,netSnap(c,full))}}", "if(c&&c.open&&(full||!csLento(c)))csend(c,netSnap(c,full))}}")
io.open(p, 'w', encoding='utf-8', newline='').write(s); print('pezzi inseriti')
