#!/usr/bin/env python3
"""Chi lavora sta accanto al bersaglio: bacche, alberi, oro, pietra, campi, cantieri, riparazioni e consegne.
Uso: python tools/patch_vicino.py <cartella canale>   (dopo patch_vg.py, patch_tocchi.py e patch_fede.py)
Il codice sta in tools/vicino.js: se il blocco c'è già viene solo aggiornato, altrimenti si collegano anche i ganci.
VG.tronco (il tronco disegnato più vicino in una casella) sta in tools/vg.js."""
import io,re,sys,os
H=os.path.dirname(os.path.abspath(__file__));p=sys.argv[1]+'/index.html'
s=io.open(p,encoding='utf-8',newline='').read()
JS=io.open(os.path.join(H,'vicino.js'),encoding='utf-8').read().strip()
if '/* VICINO inizio' in s:
    s=re.sub(r'/\* VICINO inizio.*?/\* VICINO fine \*/',lambda m:JS,s,flags=re.S)
    io.open(p,'w',encoding='utf-8',newline='').write(s);print('blocco aggiornato');sys.exit()
def r(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n:sys.exit('gancio trovato %d volte: %s'%(c,a[:110]))
    s=s.replace(a,b)
r("/* MURA inizio",JS+"\n/* MURA inizio")
r("F.gone=r=>{if(r.vg)cut[r.y*MW+r.x]=1};","F.gone=r=>{if(r.vg)cut[r.y*MW+r.x]=1};\n/* il tronco disegnato più vicino a (x,y) nella casella k; null se lì non ci sono alberi disegnati */\nF.tronco=(k,x,y)=>{let b=null,bd=1e9;for(const o of CE&&CE.get(k)||[])if(o.tree){const d=(o.x-x)**2+(o.y-y)**2;if(d<bd){bd=d;b=o}}return b?[b.x,b.y]:null};")
# il posto di lavoro può stare un po' dentro allo spazio di un edificio
r("if(u.path.length&&!pas(u.path[0][0]|0,u.path[0][1]|0)){","if(u.path.length&&!pas(u.path[0][0]|0,u.path[0][1]|0)&&!(u.wq&&u.path.length===1&&u.path[0][0]===u.wq[1]&&u.path[0][1]===u.wq[2])){")
# raccolta
r("if(distRect(u.x,u.y,r.x,r.y,1,1)<=1.05){u.path=[];u.work=true;const gb=","if(vAl(u,r)){u.work=true;const gb=")
r("setDir(u,r.x+.5-u.x,r.y+.5-u.y);\n   if(r.amt<=0)","vGuarda(u,r);\n   if(r.amt<=0)")
r("RATE[r.rt]*(p.fx[r.rk]||1)","RATE[r.rt]*VRIT*(p.fx[r.rk]||1)")
r("r=nearestRes(u.x,u.y,u.gk,12);u.tgt=r;","r=vRis(u,u.gk,12);u.tgt=r;")
r("j.gk?nearestRes(u.x,u.y,j.gk,14):null","j.gk?vRis(u,j.gk,14):null")
# consegna: fino al muro
r("if(distRect(u.x,u.y,b.x,b.y,b.w,b.h)<=1.05){p.res[u.ck]+=u.carry;","if(vAl(u,b)){p.res[u.ck]+=u.carry;")
# campo
r("if(u.x>f.x&&u.x<f.x+f.w&&u.y>f.y&&u.y<f.y+f.h){u.path=[];u.work=true;","if(vAl(u,f)){u.work=true;")
r("RATE.farm*(p.fx.food||1)","RATE.farm*VRIT*(p.fx.food||1)")
# cantieri e riparazioni
r("if(distRect(u.x,u.y,b.x,b.y,b.w,b.h)<=1.05){u.path=[];u.work=true;setDir(u,b.x+b.w/2-u.x,b.y+b.h/2-u.y);","if(vAl(u,b)){u.work=true;vGuarda(u,b);")
r("if(distRect(u.x,u.y,b.x,b.y,b.w,b.h)<=1.05){u.path=[];setDir(u,b.x+b.w/2-u.x,b.y+b.h/2-u.y);","if(vAl(u,b)){vGuarda(u,b);")
io.open(p,'w',encoding='utf-8',newline='').write(s);print('fatto')
