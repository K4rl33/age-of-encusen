#!/usr/bin/env python3
"""Partite multiplayer miste: giocatori reali + computer nella stanza, squadre scelte da chi ospita.
Uso: patch_misto.py <cartella canale> <build> <cache>   (es. alpha 23 7)"""
import sys,re,json
d,build,cache=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
p=d+'/index.html';s=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    if n!=cnt: sys.exit('trovate %d occorrenze (attese %d) di: %s'%(n,cnt,a[:90]))
    s=s.replace(a,b)
if 'function fixPcs' in s: sys.exit('patch gia applicata')
# --- testo e opzioni della stanza
rep("Difficoltà e avversari del computer li sceglie chi crea.","Chi crea la stanza può aggiungere anche giocatori del computer e decide le squadre: chi ha lo stesso numero di squadra è alleato.")
a=s.index('<div id="mpOpt" hidden class="row">');b=s.index('</div>',a)+6
aggo=re.search(r'<select id="agg">(.*?)</select>',s).group(1)
s=s[:a]+s[b:]
rep('<div id="mpRoom" class="mpl"></div>','<div id="mpRoom" class="mpl"></div>'+('<div id="mpOpt" hidden><div class="row"><button class="sec" id="mpAddPc">+ Aggiungi computer</button><label for="mpAgg">Aggressività</label><select id="mpAgg">'+aggo+'</select></div>'
 '<p class="help" style="margin:4px 0 0">Tocca <b>Squadra</b> per cambiarla: stesso numero = alleati. Sul computer tocca lo stemma per cambiare paese e il livello per la bravura; ✕ lo toglie.</p></div>'))
rep("function mpJoinUI(){netLeave();$('#mpHostV').hidden=true;","function mpJoinUI(){netLeave();$('#mpHostV').hidden=true;$('#mpOpt').hidden=true;")
# --- CSS
css=('.mpl .pr>div:not(.rt){flex:1;min-width:0}.mpl .pr .rt{margin-left:auto;display:flex;gap:4px;align-items:center;flex:none}'
 '.mpl .pr .rt .q,.mpl .pr .rt .lv,.mpl .pr .rt .x{font:700 12px/1 system-ui,sans-serif;color:#fff;border-radius:8px;padding:7px 7px;min-height:30px;border:1px solid #0006;background:#0005;white-space:nowrap;display:inline-flex;align-items:center}'
 '.mpl .pr .rt .x{background:#7a2318}.mpl .pr .rt .lv{background:#3b3020;color:#ffe9b0}.mpl .pr button.em{border:0;padding:0;flex:none}'
 '.mpl .pr.pc b{color:#cfe3ff}\n')
i=s.rindex('</style>');s=s[:i]+css+s[i:]
# --- stato
rep("NET.role='host';NET.code=newCode();NET.conns={};NET.lob=[];","NET.role='host';NET.code=newCode();NET.conns={};NET.lob=[];NET.pcs=[];NET.htm=1;$('#mpAgg').value=$('#agg').value;")
rep("renderRoom([{civ:pick,n:'Chi ha creato la stanza'}],0);","renderRoom(roomList(),0,1);")
rep("lob:[],conns:{},started:false,cfg:null}","lob:[],pcs:[],conns:{},started:false,cfg:null}")
# --- ingresso di un amico: i computer fanno posto
rep("if(NET.lob.length>=CIVS.length-1){csend(c,{t:'no'","if(NET.lob.length+1+(NET.pcs||[]).length>=CIVS.length&&(NET.pcs||[]).length){NET.pcs.pop();toast('Tolto un computer per fare posto a un amico')}\n  if(NET.lob.length>=CIVS.length-1){csend(c,{t:'no'")
rep("c.info=m;NET.lob.push(c);","c.info=m;c.tm=NET.htm||1;NET.lob.push(c);")
# --- elenco, disegno e modifica della stanza
a=s.index('function roomList(){');b=s.index('\n',s.index('function renderRoom('))+1
s=s[:a]+r'''const TMC=['#2f6fd6','#c0392b','#1e9e50','#c79a0b','#8e44ad','#d35400','#138d75'];
/* computer nella stanza: paese libero, mai uguale a quello di un giocatore; se non c'è posto il computer viene tolto */
function fixPcs(){const P=NET.pcs||(NET.pcs=[]),used=new Set([pick,...(NET.lob||[]).filter(x=>!x.gone&&x.info).map(x=>x.info.civ)]);
 for(let i=0;i<P.length;i++){const q=P[i];if(used.has(q.civ)){const f=CIVS.findIndex((x,n)=>!used.has(n));if(f<0){P.splice(i--,1);continue}q.civ=f}used.add(q.civ)}}
function roomList(){fixPcs();return [{k:'h',civ:pick,n:'Chi ha creato la stanza',tm:NET.htm||1},...(NET.lob||[]).filter(x=>!x.gone).map((x,k)=>({k:'g'+k,civ:x.info.civ,n:'Amico '+(k+1),tm:x.tm||1})),...NET.pcs.map((q,k)=>({k:'p'+k,civ:q.civ,n:'Computer'+(NET.pcs.length>1?' '+(k+1):''),tm:q.tm,pc:1,d:q.dk}))]}
function renderRoom(L,me,ed){const free=Math.max(0,Math.min(2,CIVS.length-L.length)),B=(a,k,c,t)=>ed?`<button class="${c}" data-a="${a}" data-k="${k}"${a==='tm'?` style="background:${TMC[(t-1)%7]}"`:''}>`:`<span class="${c}"${a==='tm'?` style="background:${TMC[(t-1)%7]}"`:''}>`,E=ed?'</button>':'</span>';
 $('#mpRoom').innerHTML=L.map((r,k)=>{const tm=r.tm||1,em=r.pc&&ed?`<button class="em" data-a="civ" data-k="${r.k}" title="Cambia paese" style="${emSt(r.civ,34)}"></button>`:`<i class="em" style="${emSt(r.civ,34)}"></i>`;
  return `<div class="pr${k===me?' me':''}${r.pc?' pc':''}">${em}<div><b>${esc(r.n)}</b><span>${CIVS[r.civ]?CIVS[r.civ].name:''}${k===me?' · tu':k===0?' · ospita':''}</span></div><div class="rt">${r.pc?B('dk',r.k,'lv')+esc((DIFF[r.d]||DIFF.normale).n)+E:''}${B('tm',r.k,'q',tm)}Squadra ${tm}${E}${r.pc&&ed?B('rm',r.k,'x')+'✕'+E:''}</div></div>`}).join('')+(free?'<div class="pr free"><i class="dot"></i>Posto libero: aspetto un amico…</div>':'')}
'''+s[b:]
rep("const L=roomList(),k=NET.lob.length;renderRoom(L,0);","const L=roomList(),k=NET.lob.length;renderRoom(L,0,1);")
rep("$('#mpOpt').hidden=!k;$('#mpGo').disabled=!k;mpStatus(k?'Nella stanza siete in '+(k+1)+'.","$('#mpOpt').hidden=false;$('#mpGo').disabled=!k;mpStatus(k?'Nella stanza siete in '+(k+1)+(NET.pcs.length?' più '+NET.pcs.length+' computer':'')+'.")
rep("NET.lob.forEach((c,n)=>csend(c,{t:'room',L,me:n+1}))}","NET.lob.forEach((c,n)=>csend(c,{t:'room',L,me:n+1}))}\n"+r'''$('#mpRoom').addEventListener('click',e=>{const b=e.target.closest('button[data-a]');if(!b||NET.role!=='host'||NET.started)return;const a=b.dataset.a,k=b.dataset.k,i=+k.slice(1),P=NET.pcs||[];
 const L=roomList(),nt=Math.max(2,L.length),nx=t=>t%nt+1;
 if(a==='tm'){if(k==='h')NET.htm=nx(NET.htm||1);else if(k[0]==='g'){const c=NET.lob.filter(x=>!x.gone)[i];if(c)c.tm=nx(c.tm||1)}else if(P[i])P[i].tm=nx(P[i].tm)}
 else if(a==='dk'&&P[i]){const K=Object.keys(DIFF);P[i].dk=K[(K.indexOf(P[i].dk)+1)%K.length]}
 else if(a==='rm')P.splice(i,1);
 else if(a==='civ'&&P[i]){const used=new Set(L.filter(r=>r.k!==k).map(r=>r.civ));for(let n=1;n<CIVS.length;n++){const c=(P[i].civ+n)%CIVS.length;if(!used.has(c)){P[i].civ=c;break}}}
 S('click');roomUpd()});
$('#mpAddPc').onclick=()=>{if(NET.role!=='host'||NET.started)return;const L=roomList();if(L.length>=CIVS.length){toast('Non ci sono più paesi liberi');return}const used=new Set(L.map(r=>r.civ)),f=CIVS.findIndex((x,n)=>!used.has(n));
 NET.pcs.push({civ:f,dk:$('#diff').value,tm:(NET.htm||1)===1?2:1});S('click');roomUpd()};
$('#mpAgg').onchange=()=>{$('#agg').value=$('#mpAgg').value;try{localStorage.setItem(KP+'agg',$('#agg').value)}catch(e){}};''')
# --- avvio
a=s.index(" const mode=$('#mpMode').value");b=s.index("NET.cfg=cfg;NET.started=true;",a)
s=s[:a]+r''' fixPcs();const P=NET.pcs,dk=$('#diff').value,tms=[NET.htm||1,...G.map(c=>c.tm||1),...P.map(q=>q.tm)];
 if(new Set(tms).size<2){mpStatus('Siete tutti nella stessa squadra: tocca «Squadra» e metti almeno un giocatore o un computer in un\'altra.');return}
 const cfg={seed:(Math.random()*9999)|0,mapk:'vc',dk,ag:$('#agg').value,civs:[...hc,...P.map(q=>q.civ)],ai:[...hc.map(()=>false),...P.map(()=>true)],teams:tms,dks:[...hc.map(()=>''),...P.map(q=>q.dk)]};
 '''+s[b:]
# --- bravura diversa per ogni computer
rep("{const d0=DIFF[cfg.dk]||DIFF.normale,G=AGG[cfg.ag]||AGG.equilibrata,d={...d0,first:Math.round(d0.first*G.f),every:Math.round(d0.every*G.e),army:Math.max(2,Math.round(d0.army*G.a))};let k=0;players.forEach((ai,n)=>{ai.team=cfg.teams[n];if(!ai.ai)return;ai.dv=d;",
    "{const G=AGG[cfg.ag]||AGG.equilibrata,mk=x=>{const d0=DIFF[x]||DIFF[cfg.dk]||DIFF.normale;return{...d0,first:Math.round(d0.first*G.f),every:Math.round(d0.every*G.e),army:Math.max(2,Math.round(d0.army*G.a))}};let k=0;players.forEach((ai,n)=>{ai.team=cfg.teams[n];if(!ai.ai)return;const d=mk(cfg.dks&&cfg.dks[n]);ai.dv=d;")
# --- l'ospite vede squadre e computer
rep(".map(r=>({civ:r.civ,n:String(r.n||'').slice(0,30)}));renderRoom(L,m.me);",".map(r=>({civ:r.civ,n:String(r.n||'').slice(0,30),tm:isI(r.tm,1,7)?r.tm:1,pc:r.pc?1:0,d:DIFF[r.d]?r.d:''}));renderRoom(L,m.me,0);")
# --- numero build
s,n=re.subn(r"BETA_N=\d+;","BETA_N=%d;"%build,s,count=1)
if n!=1: sys.exit('BETA_N non trovato')
open(p,'w',encoding='utf-8').write(s)
v=json.load(open(d+'/version.json',encoding='utf-8'));v['build']=build;v['note']='multiplayer misto: nella stanza si possono aggiungere giocatori del computer e scegliere le squadre'
open(d+'/version.json','w',encoding='utf-8').write(json.dumps(v,ensure_ascii=False))
w=open(d+'/sw.js',encoding='utf-8').read();w,n=re.subn(r"C=P\+'\d+'","C=P+'%d'"%cache,w,count=1)
if n!=1: sys.exit('cache sw non trovata')
open(d+'/sw.js','w',encoding='utf-8').write(w)
print('ok build',build,'cache',cache)
