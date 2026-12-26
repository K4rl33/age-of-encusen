#!/usr/bin/env python3
"""Villici inattivi (Carlo, 26/12/2026): un tocco sul tasto porta al prossimo, tenendo premuto 0,3 s si selezionano tutti.
Uso: python tools/patch_inattivi.py <cartella canale>   (dopo patch_basso.py; si può rilanciare)"""
import io,sys
p=sys.argv[1]+'/index.html';s=io.open(p,encoding='utf-8',newline='').read()
if 'idleAll' in s:sys.exit('già fatto')
def r(a,b):
    global s
    if s.count(a)!=1:sys.exit('gancio trovato %d volte: %s'%(s.count(a),a[:90]))
    s=s.replace(a,b)
r("$('#bIdle').onclick=()=>{","""/* tasto premuto a lungo: tutti gli inattivi, senza spostare la mappa; il clic che segue la pressione non conta, nemmeno sul tasto che
   finisce sotto il dito quando la barra si alza (da una a due righe) */
let idleT=0,idleHeld=false;
function idleAll(){const l=units.filter(u=>u.ow===ME&&!u.dead&&u.type==='villager'&&u.st==='idle');if(!l.length){toast('Nessun villico inattivo');return}placing=null;moving=null;RLY=PRO=0;sel=l;S('select');renderPanel(true);toast(l.length>1?l.length+' villici inattivi selezionati':'1 villico inattivo selezionato');try{navigator.vibrate&&navigator.vibrate(25)}catch(e){}}
{const b=$('#bIdle'),off=()=>clearTimeout(idleT);b.addEventListener('pointerdown',e=>{off();if(e.button===0&&running)idleT=setTimeout(()=>{idleHeld=true;idleAll()},HOLD_MS)});
 for(const k of['pointerup','pointercancel','pointerleave'])b.addEventListener(k,off);b.addEventListener('contextmenu',e=>e.preventDefault());
 addEventListener('pointerdown',e=>{if(e.isPrimary)idleHeld=false},true);addEventListener('click',e=>{if(idleHeld){idleHeld=false;e.stopPropagation();e.preventDefault()}},true)}
$('#bIdle').onclick=()=>{""")
r('id="bIdle" aria-label="Villici inattivi" title="Villici inattivi"','id="bIdle" aria-label="Villici inattivi" title="Villici inattivi: tieni premuto per selezionarli tutti"')
r("tocca il <b>villico con il numero</b> per trovarli","tocca il <b>villico con il numero</b> per trovarli, tienilo premuto per selezionarli tutti")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('fatto')
