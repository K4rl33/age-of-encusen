# prep_idle.py <cartella_png_idle> <cartella_assets>: scala i fogli idle alla stessa altezza della camminata e li salva in webp
import sys,glob,os
from PIL import Image
src,dst=sys.argv[1],sys.argv[2]
def top(fr):
    b=fr.getbbox();return b[1] if b else 80
def med(v):v=sorted(v);return v[len(v)//2]
for f in sorted(glob.glob(os.path.join(src,'*_idle.png'))):
    n=os.path.basename(f)[:-9]
    im=Image.open(f).convert('RGBA')
    fr=[im.crop((c*112,r*96,c*112+112,r*96+96)) for r in range(2) for c in range(6)]
    w=Image.open(os.path.join(dst,n+'.webp')).convert('RGBA')
    if n.startswith('h_'):wf=[w.crop((c*112,0,c*112+112,96)) for c in range(4)]
    else:wf=[w.crop((4+c*120,4,4+c*120+112,100)) for c in range(4)]
    hw=80-med([top(x) for x in wf]);hi=80-med([top(x) for x in fr]);s=min(1.0,hw/hi)
    out=Image.new('RGBA',(672,192),(0,0,0,0))
    for i,x in enumerate(fr):
        W,H=round(112*s),round(96*s);y=x.resize((W,H),Image.LANCZOS)
        out.alpha_composite(y,((i%6)*112+round(56-56*s),(i//6)*96+round(80-80*s)))
    out.save(os.path.join(dst,n+'_i.webp'),'WEBP',quality=88,method=6)
    print(n,hw,hi,round(s,3))
