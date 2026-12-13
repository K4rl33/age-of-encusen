"""Ombra di contatto e ombra diffusa alla base di edifici e luoghi (alpha 38): una striscia scura e
stretta sotto il bordo inferiore del disegno più un alone largo e leggero, perché non sembrino staccati dal terreno.
Uso: python tools/prep_contatto.py <cartella canale> [file...]   (senza file: e?_b.webp e forgia/luoghi)
Da lanciare UNA sola volta per atlante (dopo prep_ombre.py o su atlanti nuovi)."""
import sys,glob,json,re,numpy as np
from PIL import Image,ImageFilter
CH=sys.argv[1];A=CH+'/assets/';DEPTH=13;PEAK=185;DIFF_D=40;DIFF_P=95;DIFF_B=7;COL=(22,13,7)
def contact(c):
    al=c[:,:,3];op=al>200;h,w=op.shape
    if op.sum()<200:return c
    has=op.any(0);bot=np.where(has,h-1-np.argmax(op[::-1],0),-1)
    yb=bot.max();xb=int(np.median(np.where(bot>=yb-1)[0]))
    xs=np.arange(w);ok=has&(bot>=yb-.5*np.abs(xs-xb)-12)
    def strip(depth,peak,blur):
        ao=np.zeros((h,w),float)
        for x in np.where(ok)[0]:
            y0=bot[x];y1=min(h,y0+1+depth);ao[y0-1:y1,x]=np.clip(1-(np.arange(y0-1,y1)-y0)/depth,0,1)
        ao=np.array(Image.fromarray((ao*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))).astype(float)/255*peak
        return ao*np.clip((h-1-np.arange(h))/8,0,1)[:,None]     # sfuma prima del bordo della casella
    # contatto (stretta e scura) + diffusa (larga e leggera), sommate come due veli
    c1=strip(DEPTH,PEAK,1.6)/255;c2=strip(DIFF_D,DIFF_P,DIFF_B)/255;ao=(1-(1-c1)*(1-c2))*255
    lay=np.zeros((h,w,4),np.uint8);lay[:,:,0],lay[:,:,1],lay[:,:,2]=COL;lay[:,:,3]=np.round(ao).astype(np.uint8)
    return np.array(Image.alpha_composite(Image.fromarray(lay),Image.fromarray(c)))
def save(a,path):
    im=Image.fromarray(a)
    if path.endswith('.webp'):im.save(path,'WEBP',lossless=True,quality=100,method=6)
    else:im.save(path,optimize=True)
html=open(CH+'/index.html',encoding='utf-8').read()
cells=[list(map(int,e.split(','))) for e in re.findall(r'\[(\d+(?:,\d+){5})\]',re.search(r'"b1":\{[^}]*\}',html).group(0))]
files=sys.argv[2:] or sorted(glob.glob(A+'e?_b.webp'))+sorted(glob.glob(A+'forgia/luoghi/*.png'))
for f in files:
    a=np.array(Image.open(f).convert('RGBA'))
    if f.endswith('_b.webp'):
        for x,y,w,h,_,_ in cells:a[y:y+h,x:x+w]=contact(a[y:y+h,x:x+w])
    else:a=contact(a)
    save(a,f);print('contatto',f)
