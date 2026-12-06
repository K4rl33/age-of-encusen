import json,numpy as np
from PIL import Image
P='/home/claude/pack/';O='/home/claude/valle/assets/'
TEAM=[(47,111,214),(214,73,51)]
def recolor(im,c):
    a=np.array(im.convert('RGBA')).astype(np.float32)
    r,g,b,al=a[...,0],a[...,1],a[...,2],a[...,3]
    m=(r>90)&(b>90)&(g<np.minimum(r,b)*.62)&(al>0)
    lum=np.maximum(r,b)/255.;hl=g/255.
    for n in range(3):
        v=c[n]*lum+ (255-c[n]*lum)*hl*.7
        a[...,n]=np.where(m,v,a[...,n])
    return Image.fromarray(a.clip(0,255).astype(np.uint8))
def save(im,name,q=88):
    im.save(O+name,'WEBP',quality=q,method=6)
D={}
# terrain
t=json.load(open(P+'01-Terreno/terreno.json'))['tiles']
save(Image.open(P+'01-Terreno/Age-of-Encusen-Tavola-01.png'),'terrain.webp',90)
D['tiles']={k:v['rect'][:2] for k,v in t.items()}
D['trans']={}
for k,v in t.items():
    if v['tipo']=='transizione':D['trans'][k.rsplit('-',1)[0]+'|'+','.join(v['vertici'])]=k
# resources
m=json.load(open(P+'02-Risorse/manifest.json'))['sprites']
save(Image.open(P+'02-Risorse/atlante.png'),'res.webp',88)
D['res']={k:v['rect']+v['ancora'] for k,v in m.items()}
# buildings (0.5)
for age,f in [(1,'03-Edifici-Bronzo'),(2,'04-Edifici-Ferro')]:
    im=Image.open(P+f+'/atlante.png');im=im.resize((im.width//2,im.height//2),Image.LANCZOS)
    for o in (0,1): save(recolor(im,TEAM[o]),f'b{age}_{o}.webp',86)
    m=json.load(open(P+f+'/manifest.json'))['sprites']
    D[f'b{age}']={k:[round(x/2) for x in v['rect']+v['ancora']] for k,v in m.items()}
# units
D['u']={}
for u in ['uomo','donna','guerriero','arciere']:
    im=Image.open(P+f'05-Unita/{u}/atlante.png')
    for o in (0,1): save(recolor(im,TEAM[o]),f'u_{u}_{o}.webp',90)
    m=json.load(open(P+f'05-Unita/{u}/manifest.json'))['sprites']
    seq={}
    for k,v in m.items():
        seq.setdefault(v['direzione']+'|'+v['azione'],[]).append((v['fotogramma'],v['rect'][:2]))
    D['u'][u]={k:[r for _,r in sorted(l)] for k,l in seq.items()}
# icons, emblems, portraits
save(Image.open(P+'07-Interfaccia-Menu/icone/atlante.png'),'icons.webp',90)
D['icons']={k:v['rect'][:2] for k,v in json.load(open(P+'07-Interfaccia-Menu/icone/manifest.json'))['sprites'].items()}
im=Image.open(P+'06-Sette-Civilta/stemmi/atlante.png');im=im.resize((im.width//2,im.height//2),Image.LANCZOS);save(im,'stemmi.webp',88)
D['stemmi']={k:[x//2 for x in v['rect'][:2]] for k,v in json.load(open(P+'06-Sette-Civilta/stemmi/manifest.json'))['sprites'].items()}
Image.open(P+'07-Interfaccia-Menu/sfondo-menu-mobile-1080x1920.png').convert('RGB').save(O+'menu.jpg',quality=80,optimize=True)
json.dump(D,open('/home/claude/build/data.json','w'),separators=(',',':'))
print(len(json.dumps(D,separators=(',',':'))))
