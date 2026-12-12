# Corregge gli omini che si bloccano mentre lavorano (uso: python tools/patch_omini.py <cartella>)
# 1) goTo: se l'omino e' gia' nella casella giusta ma fuori centro (e quindi troppo lontano per lavorare),
#    lo porta al centro della casella invece di restare fermo per sempre.
# 2) rete di sicurezza: un villico che "lavora" ma non si muove e non lavora per 8 s torna inattivo
#    (o porta a casa quello che ha raccolto), cosi' compare tra gli inattivi.
import sys
f=sys.argv[1].rstrip('/')+'/index.html'
s=open(f,encoding='utf-8').read()
a="function goTo(u,goal,hx,hy){if(now-u.lp<.5)return;u.lp=now;u.path=astar(u.x,u.y,goal,hx,hy)}"
b="function goTo(u,goal,hx,hy){if(now-u.lp<.5)return;u.lp=now;u.path=astar(u.x,u.y,goal,hx,hy);if(!u.path.length){const i=u.x|0,j=u.y|0;if(inb(i,j)&&goal(i,j)&&(Math.abs(u.x-i-.5)>.02||Math.abs(u.y-j-.5)>.02))u.path=[[i+.5,j+.5]]}}"
assert s.count(a)==1,'goTo'
s=s.replace(a,b)
a=" }}\nfunction spawnFrom("
b=(" }\n if(u.type==='villager'){if(u.mv||u.work||u.st==='idle'||u.st==='move'||u.st==='attack'||u.wst!==u.st){u.wk=now;u.wst=u.st}"
   "else if(now-(u.wk||0)>8){u.wk=now;u.path=[];if(u.carry>0&&u.st!=='ret'&&nearestDrop(u)){u.prev=null;u.st='ret'}else{u.st='idle';u.tgt=null;u.prev=null}u.wst=u.st}}}\n"
   "function spawnFrom(")
assert s.count(a)==1,'updU end'
s=s.replace(a,b)
open(f,'w',encoding='utf-8',newline='').write(s)
print('ok',f)
