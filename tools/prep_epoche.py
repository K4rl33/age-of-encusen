# Converte il pack "Dal Bronzo alla Grande Guerra" negli asset della beta.
# Uso: python3 -I prep_epoche.py <cartella-pack> <cartella-assets>
import json,sys,os
from PIL import Image
P,O=sys.argv[1].rstrip('/')+'/',sys.argv[2].rstrip('/')+'/'
os.makedirs(O,exist_ok=True)
E=json.load(open(P+'epoche.json'))['epoche']
def save(im,name,q=90,lossless=False):
    im.save(O+name,'WEBP',quality=q,method=6,lossless=lossless);print(name,os.path.getsize(O+name)//1024,'KB')
def unit_dir(ep):
    return os.path.dirname(P+ep['unita'])
for n,ep in enumerate(E,1):
    im=Image.open(P+os.path.dirname(ep['edifici'])+'/atlante.png').convert('RGBA')
    im=im.resize((im.width//2,im.height//2),Image.LANCZOS)
    save(im,f'e{n}_b.webp',88)
    for u in ['uomo','donna','guerriero','arciere']:
        save(Image.open(unit_dir(ep)+f'/{u}/atlante.png').convert('RGBA'),f'e{n}_u_{u}.webp',90)
# icone per epoca (7 righe da 144) + icone delle epoche e risorse (288) in un solo foglio
sheet=Image.new('RGBA',(360,7*144+288))
for n,ep in enumerate(E):
    sheet.alpha_composite(Image.open(P+os.path.dirname(ep['icone'])+'/atlante.png').convert('RGBA'),(0,n*144))
sheet.alpha_composite(Image.open(P+'07-Interfaccia-Menu/icone-epoche/atlante.png').convert('RGBA'),(0,7*144))
save(sheet,'icone-ep.webp',90)
ui=Image.open(P+'07-Interfaccia-Menu/elementi/atlante.png').convert('RGBA')
for k,v in json.load(open(P+'07-Interfaccia-Menu/elementi/manifest.json'))['sprites'].items():
    x,y,w,h=v['rect'];save(ui.crop((x,y,x+w,y+h)),'ui_'+k+'.webp',88)
def jpg(src,name,w=941,h=1672):
    Image.open(P+src).convert('RGB').resize((w,h),Image.LANCZOS).save(O+name,quality=82,optimize=True,progressive=True);print(name,os.path.getsize(O+name)//1024,'KB')
jpg('07-Interfaccia-Menu/sfondo-menu-mobile-1080x1920.png','menu.jpg')
jpg('00-Caricamento/schermata-caricamento.png','splash-v.jpg')
jpg('08-Esiti/vittoria-mobile.png','vittoria.jpg')
jpg('08-Esiti/sconfitta-mobile.png','sconfitta.jpg')
