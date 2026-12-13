import sys,re
p=sys.argv[1];s=open(p,encoding='utf-8').read()
if 'const STAT=' in s: print('gia presente',p); sys.exit()
STAT=r"""
/* statistiche anonime: codice casuale del dispositivo, nessun dato personale (vedi server/schema4.sql) */
const STAT=(()=>{const U='https://utbttuexxugelfqkjfjo.supabase.co/rest/v1/rpc/stat_log',K='sb_publishable_mP-dP47ggS1FxtHOGzt9kQ_7CkCsKzh',QK='enc-statq',DK='enc-statid';
 const off=navigator.webdriver||/[?&]nostat/.test(location.search);let dev='';
 try{dev=localStorage.getItem(DK)||'';if(!/^[a-z0-9]{8,40}$/.test(dev)){const a=new Uint8Array(12);(window.crypto&&crypto.getRandomValues)?crypto.getRandomValues(a):a.forEach((_,i)=>a[i]=Math.random()*256);dev=Array.from(a,b=>(b%36).toString(36)).join('')+Date.now().toString(36);localStorage.setItem(DK,dev)}}catch(e){dev=''}
 const ua=navigator.userAgent||'',pl=(window.EncusenApp||location.protocol==='file:')?'apk':/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1)?'iphone':/Android/.test(ua)?'android':'pc';
 const ch=CH||'stabile',ver=APP_VERSION+(CH?'.'+BETA_N:'');
 const q=()=>{try{const v=JSON.parse(localStorage.getItem(QK));return Array.isArray(v)?v:[]}catch(e){return[]}},sq=v=>{try{localStorage.setItem(QK,JSON.stringify(v.slice(-30)))}catch(e){}};
 const post=b=>fetch(U,{method:'POST',keepalive:true,headers:{apikey:K,Authorization:'Bearer '+K,'Content-Type':'application/json'},body:JSON.stringify(b)}).then(r=>{if(!r.ok)throw 0});
 let busy=false;async function flush(){if(busy)return;busy=true;try{let v=q();while(v.length){await post(v[0]);v=q();v.shift();sq(v)}}catch(e){}busy=false}
 return function(ev,info){if(off||!dev)return;try{const v=q();v.push({p_dev:dev,p_ev:ev,p_ch:ch,p_ver:ver,p_pl:pl,p_info:info||null});sq(v);flush()}catch(e){}};
})();
STAT('avvio',(matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone||window.EncusenApp||location.protocol==='file:'?'installata':'browser');
"""
def rep(old,new,count=1):
    global s
    n=s.count(old)
    if n!=count: raise SystemExit(f'{p}: atteso {count} trovato {n}: {old[:60]}')
    s=s.replace(old,new)
# definizione subito dopo la riga APP_VERSION
m=re.search(r"const APP_VERSION='[^']+',UPDATE_URL=[^\n]*\n",s); assert m
s=s[:m.end()]+STAT.lstrip('\n')+s[m.end():]
rep("function start(ci,fo,dk,mode,ag){","function start(ci,fo,dk,mode,ag){STAT('inizio','pc');")
rep("NET.cfg=cfg;NET.started=true;setupMatch({...cfg,me:0});","NET.cfg=cfg;NET.started=true;setupMatch({...cfg,me:0});STAT('inizio','amici');")
rep("if(!re)profBonus(true);setupMatch({...m.cfg,me:m.me});","if(!re){profBonus(true);STAT('inizio','amici')}setupMatch({...m.cfg,me:m.me});")
if "setupMatch({seed:(Math.random()*9999)|0,mapk:'vc',dk:'normale',ag:'equilibrata',civs:[n,n?0:1]" in s:
    rep("setupMatch({seed:(Math.random()*9999)|0,mapk:'vc',dk:'normale',ag:'equilibrata',civs:[n,n?0:1]","STAT('inizio','forgia');setupMatch({seed:(Math.random()*9999)|0,mapk:'vc',dk:'normale',ag:'equilibrata',civs:[n,n?0:1]")
rep("const win=players[ME].alive;S(win?'win':'lose');","const win=players[ME].alive;S(win?'win':'lose');STAT('fine',win?'vittoria':'sconfitta');")
open(p,'w',encoding='utf-8').write(s); print('ok',p)
