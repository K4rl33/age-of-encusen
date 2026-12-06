import json,sys,numpy as np
from PIL import Image
SRC='/tmp/vcpack/';OUT=sys.argv[1];OLD=sys.argv[2]
A=json.load(open(SRC+'atlanti.json'))
old=Image.open(OLD).convert('RGBA')
def mean(im):
    a=np.array(im).astype(float);m=a[...,3]>200;return a[m][:,:3].mean(0)
ref={'prato-fondovalle':(4,4),'sottobosco':(4,108),'prato-alta-quota':(804,4),'roccia':(4,212),'ghiaione':(4,212)}
T=Image.open(SRC+'01-Terreno.png').convert('RGBA')
at=Image.new('RGBA',(800,524),(0,0,0,0));VT={}
for n,(name,r) in enumerate(A['01-Terreno.png'].items()):
    t=T.crop((r[0],r[1],r[0]+r[2],r[1]+r[3])).resize((198,99),Image.LANCZOS).crop((3,1,195,97))
    base=name.rsplit('-',1)[0]
    if base in ref:
        o=old.crop((ref[base][0],ref[base][1],ref[base][0]+192,ref[base][1]+96));a=np.array(t).astype(float)
        sh=(mean(o)-mean(t))*.55;a[...,:3]=np.clip(a[...,:3]+sh,0,255);t=Image.fromarray(a.astype(np.uint8))
    # hard rhombus alpha like the old atlas
    x=4+200*(n%4);y=4+104*(n//4);at.paste(t,(x,y));VT.setdefault(base,[]).append([x,y,1])
at.save(OUT+'vterr.webp','WEBP',quality=88,method=6)
VT['roccia']+=VT['ghiaione']
N=Image.open(SRC+'02-Natura.png').convert('RGBA')
ar=Image.new('RGBA',(4+184*6,4+184*4),(0,0,0,0));VR={}
for n,(name,r) in enumerate(A['02-Natura.png'].items()):
    c=N.crop((r[0],r[1],r[0]+256,r[1]+256))
    al=np.array(c)[...,3];ys=np.where(al.max(1)>60)[0];bot=ys.max();band=al[max(0,bot-14):bot+1];xs=np.where(band.max(0)>60)[0]
    big=name.startswith(('abete','larice','gruppo','castagno','noce','faggio'))
    cx=(xs.min()+xs.max())/2 if big else None
    if not big:
        xa=np.where(al.max(0)>60)[0];cx=(xa.min()+xa.max())/2
    s=176/256;c=c.resize((176,176),Image.LANCZOS)
    x=4+184*(n%6);y=4+184*(n//6);ar.paste(c,(x,y))
    VR[name]=[x,y,176,176,int(round(cx*s)),int(round((bot-(6 if big else 14))*s)),1]
ar.save(OUT+'vres.webp','WEBP',quality=88,method=6)
json.dump({'vt':VT,'vr':VR},open('/home/user/work/vassets.json','w'),separators=(',',':'))
print(VT.keys(),len(VR),VR['abete-1'],VR['incisioni-1'])
