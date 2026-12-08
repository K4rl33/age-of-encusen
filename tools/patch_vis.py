# a ogni epoca gli edifici vedono +1 piu' lontano. uso: python3 tools/patch_vis.py <cartella> <build> <cache>
import sys,re
d=sys.argv[1]; build=sys.argv[2]; cache=sys.argv[3]
f=d+'/index.html'; s=open(f,encoding='utf-8',newline='').read()
def rep(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
rep("BT[e.type].sight+e.w/2)+(players[e.ow].fx.sight||0)","BT[e.type].sight+e.w/2+(Math.max(1,players[e.ow].age|0)-1))+(players[e.ow].fx.sight||0)")
rep("const ageBonus=a=>'+'+(a-1)+' attacco e +'+(5*(a-1))+'% vita alle truppe';","const ageBonus=a=>'+'+(a-1)+' attacco e +'+(5*(a-1))+'% vita alle truppe, edifici vedono +'+(a-1)+' più lontano';")
rep("edifici e truppe migliorano,","edifici e truppe migliorano e gli edifici vedono più lontano,")
s=re.sub(r"BETA_N=\d+;","BETA_N=%s;"%build,s,count=1)
open(f,'w',encoding='utf-8',newline='').write(s)
w=d+'/sw.js'; t=open(w,encoding='utf-8',newline='').read(); t=re.sub(r"C=P\+'\d+'","C=P+'%s'"%cache,t,count=1); open(w,'w',encoding='utf-8',newline='').write(t)
v=d+'/version.json'; open(v,'w',encoding='utf-8',newline='').write('{"version": "1.6.2", "build": %s, "note": "a ogni nuova epoca gli edifici vedono più lontano"}'%build)
print('ok')
