#!/usr/bin/env python3
"""Salvataggio della partita in singolo: 'Salva ed esci' nella pausa, 'Continua la partita' nel menu, più salvataggi con nome automatico (paese, epoca, data e ora), solo premendo Salva.
Uso: patch_save.py <cartella canale> <build> <cache>   (build 0 = stabile nella radice: tocca solo index.html)"""
import sys,re,pathlib
d=pathlib.Path(sys.argv[1]);build=int(sys.argv[2]);cache=int(sys.argv[3])
p=d/'index.html';s=p.read_text(encoding='utf-8')
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:60],s.count(a));s=s.replace(a,b)
STABLE=build==0  # radice (stabile): menu e pausa più semplici, niente suggerimenti; versioni a mano
if 'id="bSave"' not in s:
  if STABLE:
    rep('<button class="sec" id="bNew">Nuova partita</button></div></div>','<button class="sec" id="bSave">Salva ed esci</button><button class="sec" id="bNew">Nuova partita</button></div></div>')
    rep('<button class="go" id="bStart">Inizia la partita</button>','<button class="sec" id="bLoad" hidden></button><button class="go" id="bStart">Inizia la partita</button>')
  else:
    rep('<div class="row"><button class="sec" id="bNew">Nuova partita</button></div></div></div>',
        '<div class="row"><button class="sec" id="bSave">Salva ed esci</button><button class="sec" id="bNew">Nuova partita</button></div></div></div>')
    rep('<div class="mzf" id="mzf"><button class="go" id="bStart">','<div class="mzf" id="mzf"><button class="sec" id="bLoad" hidden></button><button class="go" id="bStart">')
  if True:
    rep('<div class="ov ovc" id="chestBox" hidden>','<div class="ov ovc" id="saveBox" hidden><div class="buybox" style="text-align:center;width:min(420px,92vw)"><h2>Partite salvate</h2><div id="saveL" class="savl"></div><button class="sec" id="saveNo">Chiudi</button></div></div><div class="ov ovc" id="chestBox" hidden>')
    css='.savl{max-height:55vh;overflow:auto;margin:6px 0 10px}.savr{display:flex;align-items:center;gap:6px;margin:6px 0}.savr .go{flex:1;text-align:left;line-height:1.15;padding:6px 10px}.savr .go small{display:block;font-size:12px;font-weight:400;opacity:.85}.savr .sec{min-width:44px;padding:6px 10px}#bLoad{line-height:1.15}#bLoad small{display:block;font-size:12px;opacity:.85;font-weight:400}\n'
    if not STABLE: css+='#menu .mzf{flex-direction:column;align-items:center;gap:6px}#menu #bLoad{min-width:240px;line-height:1.15}#menu #bLoad small{display:block;font-size:12px;opacity:.85;font-weight:400}\n'
    i=s.rfind('</style>');s=s[:i]+css+s[i:]
    rep("$('#pause').hidden=!on;","$('#pause').hidden=!on;$('#bSave').hidden=NET.role!=='local';")
    rep('function showEnd(){{','function showEnd(){if(NET.role===\'local\')dropSave();{')
    rep("function renderProf(){$('#prof').innerHTML=profHTML();","function renderProf(){updSaveBtn();$('#prof').innerHTML=profHTML();")
    rep("function setupMatch(cfg){M={};","function setupMatch(cfg){MID=(Math.random()*1e9|0).toString(36);M={};")
    rep("sched.push({at:now+Math.hypot(wx-cx,wy-cy)*1.1+8,run:()=>{","sched.push({at:now+Math.hypot(wx-cx,wy-cy)*1.1+8,wv:{a:army,t},run:()=>{")
    js=r'''
/* ---------- salvataggio della partita (solo in singolo, solo premendo Salva) ----------
   Le entità sono copiate per valore; i riferimenti tra loro diventano {$u:id} {$b:id} {$r:casella} {$p:giocatore} {$c:paese} {$f:paese}.
   Non si salvano proiettili, effetti e le azioni a tempo dell'IA (sched). */
var MID='';
/* più salvataggi con nome automatico: elenco in <prefisso>saves [{id,name,at,info}], dati in <prefisso>save_<id>; una partita risalvata sovrascrive il suo */
function saveList(){try{const a=JSON.parse(localStorage.getItem(KP+'saves'));return Array.isArray(a)?a:[]}catch(e){return[]}}
function setSaveList(a){try{localStorage.setItem(KP+'saves',JSON.stringify(a))}catch(e){}updSaveBtn()}
function readSave(id){try{const s=JSON.parse(localStorage.getItem(KP+'save_'+id));return s&&s.v===1?s:null}catch(e){return null}}
function delSave(id){try{localStorage.removeItem(KP+'save_'+id)}catch(e){}setSaveList(saveList().filter(x=>x.id!==id))}
function dropSave(){if(MID&&saveList().some(x=>x.id===MID))delSave(MID)}
const fmtT=t=>Math.floor(t/60)+':'+String(t%60).padStart(2,'0');
function saveGame(){if(NET.role!=='local'||!players.length||over||meDone)return false;
 const civI=new Map(CIVS.map((c,i)=>[c,i])),fxI=new Map(CIVS.map((c,i)=>[c.fx,i])),pI=new Map(players.map(p=>[p,p.id])),seen=new Set();
 const enc=(v,top)=>{if(typeof v==='function')return undefined;if(v==null||typeof v!=='object')return typeof v==='number'&&!isFinite(v)?(v>0?1e9:-1e9):v;
  if(!top){if(v.kind==='u')return{$u:v.id};if(v.kind==='b')return{$b:v.id};if(v.kind==='r')return{$r:v.y*MW+v.x};if(pI.has(v))return{$p:pI.get(v)};if(civI.has(v))return{$c:civI.get(v)};if(fxI.has(v))return{$f:fxI.get(v)}}
  if(seen.has(v))return null;seen.add(v);let o;
  if(ArrayBuffer.isView(v))o=Array.from(v);else if(Array.isArray(v))o=v.map(x=>{const y=enc(x);return y===undefined?null:y});else{o={};for(const k in v){const y=enc(v[k]);if(y!==undefined)o[k]=y}}
  seen.delete(v);return o};
 const p=players[ME],d=new Date(),info={ci:p.ci,civ:p.civ.name,age:p.age,t:Math.floor(now),dk:curDiff,foes:players.filter(q=>q.ai).length};
 const name=p.civ.name+' · '+(EP[p.age-1]||EP[0]).n+' · '+d.getDate()+'/'+(d.getMonth()+1)+' '+d.getHours()+':'+String(d.getMinutes()).padStart(2,'0');
 const s={v:1,ver:APP_VERSION+'.'+BETA_N,at:Date.now(),mid:MID,name,
  cfg:{seed:SEED,mapk:MAPK,dk:curDiff,ag:'equilibrata',civs:players.map(q=>q.ci),ai:players.map(q=>!!q.ai),teams:players.map(q=>q.team),me:ME},info,
  now,tAi,nextId,M:enc(M,true),lastAlert,tipDone:enc(tipDone,true),speed,cam:{x:cam.x,y:cam.y},Z,
  P:players.map(q=>enc(q,true)),U:units.filter(u=>!u.dead).map(u=>enc(u,true)),B:blds.filter(b=>!b.dead).map(b=>enc(b,true)),R:res.filter(r=>!r.dead).map(r=>enc(r,true)),
  DC:enc(decals,true),SC:sched.filter(q=>q.wv).map(q=>({at:q.at,a:q.wv.a.map(u=>u.id),t:enc(q.wv.t)})),vis:Array.from(vis).join('')};
 const L=saveList().filter(x=>x.id!==MID);
 for(;;){try{localStorage.setItem(KP+'save_'+MID,JSON.stringify(s));break}catch(e){const old=L.shift();if(!old)return false;try{localStorage.removeItem(KP+'save_'+old.id)}catch(e2){}}}
 L.push({id:MID,name,at:s.at,info});setSaveList(L);return name}
function loadGame(id){const s=readSave(id);if(!s)return false;
 setupMatch(s.cfg);MID=s.mid;
 for(const r of res)resAt[r.y*MW+r.x]=null;
 res=s.R;units=s.U;blds=s.B;players=s.P;for(const r of res)resAt[r.y*MW+r.x]=r;
 const um=new Map(units.map(u=>[u.id,u])),bm=new Map(blds.map(b=>[b.id,b]));
 const fix=v=>{if(!v||typeof v!=='object')return v;if(Array.isArray(v)){for(let i=0;i<v.length;i++)v[i]=fix(v[i]);return v}
  if('$u'in v)return um.get(v.$u)||null;if('$b'in v)return bm.get(v.$b)||null;if('$r'in v)return resAt[v.$r]||null;if('$p'in v)return players[v.$p]||null;if('$c'in v)return CIVS[v.$c];if('$f'in v)return CIVS[v.$f].fx;
  for(const k in v)v[k]=fix(v[k]);return v};
 for(const L of[res,units,blds,players])for(const e of L)for(const k in e)e[k]=fix(e[k]);
 for(const q of s.SC||[]){const army=q.a.map(id=>um.get(id)).filter(Boolean),t=fix(q.t);if(t)sched.push({at:q.at,wv:{a:army,t},run:()=>{for(const a of army)if(!a.dead&&a.st!=='attack'&&!t.dead)setAttack(a,t)}})}
 bAt.fill(null);for(const b of blds)for(let j=b.y;j<b.y+b.h;j++)for(let i=b.x;i<b.x+b.w;i++)bAt[j*MW+i]=b;
 decals=s.DC||[];M=s.M||{};now=s.now;tAi=s.tAi||0;nextId=s.nextId;lastAlert=s.lastAlert;HL=units.filter(u=>u.type==='hero');
 const vs=s.vis||'';for(let k=0;k<N;k++)vis[k]=+vs[k]||0;
 for(const q of players)if(q.age>1)loadEp(q.age);setAccent();
 tipDone=s.tipDone||{};tipLast=now;$('#tip').hidden=true;$('#bSpd').hidden=false;speed=s.speed||1;$('#bSpd').textContent='x'+speed;
 resize();Z=s.Z||.8;updVis();cam.x=s.cam.x;cam.y=s.cam.y;clampCam();running=true;updTop();resize();renderPanel(true);return true}
function updSaveBtn(){const b=document.getElementById('bLoad');if(!b)return;const L=saveList();b.hidden=!L.length;if(!L.length)return;const x=L[L.length-1];
 b.innerHTML='Partite salvate ('+L.length+')<small>ultima: '+x.name+'</small>'}
function renderSaves(){const L=saveList().slice().reverse(),el=$('#saveL');if(!L.length){$('#saveBox').hidden=true;return}
 el.innerHTML=L.map(x=>{const i=x.info||{};return '<div class="savr"><button class="go" data-l="'+x.id+'">'+esc(x.name)+'<small>Tempo '+fmtT(i.t|0)+' · '+((DIFF[i.dk]||DIFF.normale).n)+' · '+(i.foes|0)+' avversari</small></button><button class="sec" data-d="'+x.id+'" aria-label="Elimina">✕</button></div>'}).join('')}
function openSave(id){if(loaded<LIST.length){toast('Sto caricando la grafica…');return}$('#saveBox').hidden=true;$('#menu').hidden=true;
 let ok=false;try{ok=loadGame(id)}catch(e){console.error(e)}if(ok){toast('Partita ripresa');return}
 running=false;players=[];delSave(id);$('#menu').hidden=false;renderProf();toast('Questo salvataggio non è più valido per questa versione')}
$('#bSave').onclick=()=>{const n=saveGame();if(!n){toast('Non riesco a salvare la partita');return}running=false;$('#pause').hidden=true;$('#menu').hidden=false;renderProf();toast('Partita salvata: '+n)};
$('#bLoad').onclick=()=>{renderSaves();$('#saveBox').hidden=false};
$('#saveNo').onclick=()=>{$('#saveBox').hidden=true};
$('#saveL').onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.l)openSave(b.dataset.l);else if(b.dataset.d){const x=saveList().find(q=>q.id===b.dataset.d);if(x&&confirm('Eliminare il salvataggio «'+x.name+'»?')){delSave(x.id);renderSaves()}}};
'''
    if STABLE: js=js.replace("tipDone:enc(tipDone,true),","").replace("tipDone=s.tipDone||{};tipLast=now;$('#tip').hidden=true;","")
    anchor="$('#bAgain').onclick="
    i=s.index(anchor);j=s.index('\n',i)+1;s=s[:j]+js+s[j:]
if STABLE:
    p.write_text(s,encoding='utf-8');print('ok stabile');sys.exit()
s=re.sub(r"BETA_N=\d+",f"BETA_N={build}",s,count=1)
p.write_text(s,encoding='utf-8')
v=d/'version.json';v.write_text('{"version": "1.5.1", "build": %d, "note": "salvataggio della partita: Salva ed esci nella pausa, Partite salvate nel menu"}'%build,encoding='utf-8')
w=d/'sw.js';ws=w.read_text(encoding='utf-8');ws2=re.sub(r"C=P\+'\d+'","C=P+'%d'"%cache,ws,count=1);assert "C=P+'%d'"%cache in ws2;w.write_text(ws2,encoding='utf-8')
print('ok')
