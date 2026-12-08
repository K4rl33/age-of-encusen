#!/usr/bin/env python3
"""Salvataggio della partita in singolo: 'Salva ed esci' nella pausa, 'Continua la partita' nel menu, salvataggio automatico quando l'app va in background.
Uso: patch_save.py <cartella canale> <build> <cache>"""
import sys,re,pathlib
d=pathlib.Path(sys.argv[1]);build=int(sys.argv[2]);cache=int(sys.argv[3])
p=d/'index.html';s=p.read_text(encoding='utf-8')
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(a[:60],s.count(a));s=s.replace(a,b)
if 'id="bSave"' not in s:
    rep('<div class="row"><button class="sec" id="bNew">Nuova partita</button></div></div></div>',
        '<div class="row"><button class="sec" id="bSave">Salva ed esci</button><button class="sec" id="bNew">Nuova partita</button></div></div></div>')
    rep('<div class="mzf" id="mzf"><button class="go" id="bStart">','<div class="mzf" id="mzf"><button class="sec" id="bLoad" hidden></button><button class="go" id="bStart">')
    css='#menu .mzf{flex-direction:column;align-items:center;gap:6px}#menu #bLoad{min-width:240px;line-height:1.15}#menu #bLoad small{display:block;font-size:12px;opacity:.85;font-weight:400}\n'
    i=s.rfind('</style>');s=s[:i]+css+s[i:]
    rep("$('#pause').hidden=!on;","$('#pause').hidden=!on;$('#bSave').hidden=NET.role!=='local';")
    rep('function showEnd(){{','function showEnd(){dropSave(1);{')
    rep("function renderProf(){$('#prof').innerHTML=profHTML();","function renderProf(){updSaveBtn();$('#prof').innerHTML=profHTML();")
    rep("function setupMatch(cfg){M={};","function setupMatch(cfg){MID=(Math.random()*1e9|0).toString(36);M={};")
    rep("sched.push({at:now+Math.hypot(wx-cx,wy-cy)*1.1+8,run:()=>{","sched.push({at:now+Math.hypot(wx-cx,wy-cy)*1.1+8,wv:{a:army,t},run:()=>{")
    rep("$('#bNew').onclick=()=>{netLeave();","$('#bNew').onclick=()=>{if(NET.role==='local')dropSave(1);netLeave();")
    js=r'''
/* ---------- salvataggio della partita (solo in singolo; un posto, in localStorage <prefisso>save) ----------
   Le entità sono copiate per valore; i riferimenti tra loro diventano {$u:id} {$b:id} {$r:casella} {$p:giocatore} {$c:paese} {$f:paese}.
   Non si salvano proiettili, effetti e le azioni a tempo dell'IA (sched). */
var MID='';
function readSave(){try{const s=JSON.parse(localStorage.getItem(KP+'save'));return s&&s.v===1?s:null}catch(e){return null}}
function dropSave(cur){const s=readSave();if(!s||(cur&&s.mid!==MID))return;try{localStorage.removeItem(KP+'save')}catch(e){}updSaveBtn()}
function saveGame(){if(NET.role!=='local'||!players.length||over||meDone)return false;
 const civI=new Map(CIVS.map((c,i)=>[c,i])),fxI=new Map(CIVS.map((c,i)=>[c.fx,i])),pI=new Map(players.map(p=>[p,p.id])),seen=new Set();
 const enc=(v,top)=>{if(typeof v==='function')return undefined;if(v==null||typeof v!=='object')return typeof v==='number'&&!isFinite(v)?(v>0?1e9:-1e9):v;
  if(!top){if(v.kind==='u')return{$u:v.id};if(v.kind==='b')return{$b:v.id};if(v.kind==='r')return{$r:v.y*MW+v.x};if(pI.has(v))return{$p:pI.get(v)};if(civI.has(v))return{$c:civI.get(v)};if(fxI.has(v))return{$f:fxI.get(v)}}
  if(seen.has(v))return null;seen.add(v);let o;
  if(ArrayBuffer.isView(v))o=Array.from(v);else if(Array.isArray(v))o=v.map(x=>{const y=enc(x);return y===undefined?null:y});else{o={};for(const k in v){const y=enc(v[k]);if(y!==undefined)o[k]=y}}
  seen.delete(v);return o};
 const p=players[ME],s={v:1,ver:APP_VERSION+'.'+BETA_N,at:Date.now(),mid:MID,
  cfg:{seed:SEED,mapk:MAPK,dk:curDiff,ag:'equilibrata',civs:players.map(q=>q.ci),ai:players.map(q=>!!q.ai),teams:players.map(q=>q.team),me:ME},
  info:{ci:p.ci,civ:p.civ.name,age:p.age,t:Math.floor(now)},
  now,nextId,M:enc(M,true),lastAlert,tipDone:enc(tipDone,true),speed,cam:{x:cam.x,y:cam.y},Z,
  P:players.map(q=>enc(q,true)),U:units.filter(u=>!u.dead).map(u=>enc(u,true)),B:blds.filter(b=>!b.dead).map(b=>enc(b,true)),R:res.filter(r=>!r.dead).map(r=>enc(r,true)),
  DC:enc(decals,true),SC:sched.filter(q=>q.wv).map(q=>({at:q.at,a:q.wv.a.map(u=>u.id),t:enc(q.wv.t)})),vis:Array.from(vis).join('')};
 try{localStorage.setItem(KP+'save',JSON.stringify(s));return true}catch(e){return false}}
function loadGame(){const s=readSave();if(!s)return false;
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
 decals=s.DC||[];M=s.M||{};now=s.now;nextId=s.nextId;lastAlert=s.lastAlert;HL=units.filter(u=>u.type==='hero');
 const vs=s.vis||'';for(let k=0;k<N;k++)vis[k]=+vs[k]||0;
 for(const q of players)if(q.age>1)loadEp(q.age);setAccent();
 tipDone=s.tipDone||{};tipLast=now;$('#tip').hidden=true;$('#bSpd').hidden=false;speed=s.speed||1;$('#bSpd').textContent='x'+speed;
 resize();Z=s.Z||.8;updVis();cam.x=s.cam.x;cam.y=s.cam.y;clampCam();running=true;updTop();resize();renderPanel(true);return true}
function updSaveBtn(){const b=document.getElementById('bLoad');if(!b)return;const s=readSave();b.hidden=!s;if(!s)return;const i=s.info||{},t=i.t|0;
 b.innerHTML='Continua la partita<small>'+(i.civ||'')+' · '+((EP[(i.age||1)-1]||EP[0]).n)+' · '+Math.floor(t/60)+':'+String(t%60).padStart(2,'0')+'</small>'}
$('#bSave').onclick=()=>{if(!saveGame()){toast('Non riesco a salvare la partita');return}running=false;$('#pause').hidden=true;$('#menu').hidden=false;renderProf();toast('Partita salvata: la ritrovi in «Continua la partita»')};
$('#bLoad').onclick=()=>{if(loaded<LIST.length){toast('Sto caricando la grafica…');return}$('#menu').hidden=true;
 let ok=false;try{ok=loadGame()}catch(e){console.error(e)}if(ok){toast('Partita ripresa');return}
 running=false;players=[];try{localStorage.removeItem(KP+'save')}catch(e){}$('#menu').hidden=false;renderProf();toast('Il salvataggio non è più valido per questa versione')};
/* l'app va in background (telefono): salvataggio automatico se si sta giocando da soli */
const autoSave=()=>{if(document.hidden&&NET.role==='local'&&players.length&&!over&&!meDone&&$('#menu').hidden)saveGame()};
document.addEventListener('visibilitychange',autoSave);addEventListener('pagehide',()=>{if(NET.role==='local'&&players.length&&!over&&!meDone&&$('#menu').hidden)saveGame()});
'''
    anchor="$('#bAgain').onclick="
    i=s.index(anchor);j=s.index('\n',i)+1;s=s[:j]+js+s[j:]
s=re.sub(r"BETA_N=\d+",f"BETA_N={build}",s,count=1)
p.write_text(s,encoding='utf-8')
v=d/'version.json';v.write_text('{"version": "1.5.1", "build": %d, "note": "salvataggio della partita: Salva ed esci nella pausa, Continua la partita nel menu"}'%build,encoding='utf-8')
w=d/'sw.js';ws=w.read_text(encoding='utf-8');ws2=re.sub(r"C=P\+'\d+'","C=P+'%d'"%cache,ws,count=1);assert "C=P+'%d'"%cache in ws2;w.write_text(ws2,encoding='utf-8')
print('ok')
