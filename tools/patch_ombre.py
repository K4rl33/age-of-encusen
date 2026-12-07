import sys
p=sys.argv[1];s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));s=s.replace(a,b)
assert 'SHD' not in s,'gia applicata'
rep("function render(){","""/* ombre morbide: luce da in alto a sinistra, ombra verso destra-basso */
const SHD=(()=>{const c=document.createElement('canvas');c.width=128;c.height=64;const g=c.getContext('2d'),r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(12,9,4,.7)');r.addColorStop(.55,'rgba(12,9,4,.45)');r.addColorStop(1,'rgba(10,8,4,0)');g.setTransform(1,0,0,.5,0,0);g.fillStyle=r;g.fillRect(0,0,128,128);return c})();
function drawShadows(L){for(const[,e,x,y]of L){if(e.kind==='m')continue;let rx,ry,ox,oy,a;
 if(e.kind==='u'){if(e.dead)continue;rx=e.type==='hero'?17:14;ry=rx*.42;ox=3;oy=1;a=.7}
 else if(e.kind==='b'){const w=e.w;rx=w*48;ry=w*22;ox=w*20;oy=w*7;a=e.built<1?.5:.9}
 else{const t=e.rt==='tree';rx=t?32:22;ry=rx*.42;ox=t?17:8;oy=t?5:3;a=t?1:.75}
 ctx.globalAlpha=a;ctx.drawImage(SHD,x+ox-rx,y+oy-ry,rx*2,ry*2)}ctx.globalAlpha=1}
function render(){""")
rep(" L.sort(depthCmp);\n"," L.sort(depthCmp);drawShadows(L);\n")
open(p,'w',encoding='utf-8').write(s);print('ok')
