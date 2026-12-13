"""Uniforma le ombre disegnate nei PNG (alpha 37).
Uso: python tools/prep_ombre.py <cartella canale>   (es. alpha)
- Edifici (e1..e7_b.webp) e luoghi della Forgia: stessa forma, ombra portata al 45%.
- Risorse (res.webp, vres.webp): l'ombra piatta verso destra diventa un'ombra verso destra-basso
  come quella degli edifici (stessa luce da in alto a sinistra), al 45%; i cespugli che non
  l'avevano la ricevono. Le caselle passano da 176x176 a 176x204 (28 px in più sotto) per farla
  stare nella tela: le coordinate in index.html (D.res e VA.vr) vanno aggiornate da questo script.
Va lanciato UNA sola volta sugli atlanti originali: se le caselle sono già alte 204 si ferma.
"""
import sys,re,glob,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.spatial import ConvexHull
CH=sys.argv[1];A=CH+'/assets/'
SC=np.array([31,19,11]);PEAK=115;K=PEAK/93.0
def shmask(a,amax=140,dist=30):
    d=np.abs(a[:,:,:3].astype(int)-SC).sum(2)
    return (a[:,:,3]>0)&(a[:,:,3]<=amax)&(d<dist)
def boost(path):
    im=Image.open(path).convert('RGBA');a=np.array(im);m=shmask(a)
    a[:,:,3][m]=np.minimum(np.round(a[:,:,3][m]*K),PEAK+3).astype(np.uint8)
    out=Image.fromarray(a)
    if path.endswith('.webp'):out.save(path,'WEBP',lossless=True,quality=100,method=6)
    else:out.save(path,optimize=True)
    print('ombra rinforzata',path,int(m.sum()))
def cell(c,ax,ay,H2):
    """c: casella 176x176 RGBA -> casella 176xH2 con l'ombra nuova."""
    h,w=c.shape[:2];out=np.zeros((H2,w,4),np.uint8);m=shmask(c)
    band=np.zeros_like(m);band[max(0,ay-36):ay+24,:]=True;m&=band   # solo l'ombra a terra, non il fogliame scuro
    spr=c.copy();spr[:,:,3][m]=0
    ys,xs=np.where(m&(c[:,:,3]>30))
    if len(xs)>=60:pts=np.stack([xs,ys],1).astype(float)
    else:
        op=c[:,:,3]>200;oy,ox=np.where(op)
        if not len(ox):out[:h]=spr;return out
        base=ox[oy>oy.max()-10];rx=max(14,(base.max()-base.min())*.62);cx=ax+rx*.45
        t=np.linspace(0,6.283,40);pts=np.stack([cx+rx*np.cos(t),ay-2+rx*.3*np.sin(t)],1)
    pts[:,1]+=.42*(pts[:,0]-ax)            # verso destra-basso, come gli edifici
    hull=pts[ConvexHull(pts).vertices]
    S=4;layer=Image.new('L',(w*S,H2*S),0)
    ImageDraw.Draw(layer).polygon([(float(x)*S+S/2,float(y)*S+S/2) for x,y in hull],fill=255)
    layer=layer.resize((w,H2),Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2))
    sa=np.array(layer).astype(float)/255*PEAK
    out[:,:,0],out[:,:,1],out[:,:,2]=SC;out[:,:,3]=np.round(sa).astype(np.uint8)
    sp=np.zeros((H2,w,4),np.uint8);sp[:h]=spr
    return np.array(Image.alpha_composite(Image.fromarray(out),Image.fromarray(sp)))
def repack(name,coords):
    """coords: lista di [x,y,w,h,ax,ay,...] presa da index.html; restituisce la mappa vecchio->nuovo."""
    path=A+name+'.webp';a=np.array(Image.open(path).convert('RGBA'));P,P2,H2=184,212,204
    rows=sorted({v[1] for v in coords});assert all((y-4)%P==0 for y in rows),rows
    assert all(v[3]==176 for v in coords),'atlante già convertito?'
    out=np.zeros((4+len(rows)*P2,a.shape[1],4),np.uint8);mp={}
    for v in coords:
        x,y,w,h,ax,ay=v[:6];r=(y-4)//P;ny=4+r*P2
        if (x,y) not in mp:out[ny:ny+H2,x:x+w]=cell(a[y:y+h,x:x+w],ax,ay,H2);mp[(x,y)]=ny
    Image.fromarray(out).save(path,'WEBP',lossless=True,quality=100,method=6);print('risorse rifatte',path,out.shape)
    return P,P2,H2
html=open(CH+'/index.html',encoding='utf-8',newline='').read()
def fix(block_re,name):
    global html
    m=re.search(block_re,html);assert m,name;blk=m.group(0)
    ent=[list(map(int,e.split(','))) for e in re.findall(r'\[(\d+(?:,\d+){5,6})\]',blk)]
    P,P2,H2=repack(name,ent)
    def sub(mm):
        v=list(map(int,mm.group(1).split(',')));v[1]=4+(v[1]-4)//P*P2;v[3]=H2;return '['+','.join(map(str,v))+']'
    html=html.replace(blk,re.sub(r'\[(\d+(?:,\d+){5,6})\]',sub,blk))
fix(r'"res":\{[^}]*\}','res');fix(r'"vr":\{[^}]*\}','vres')
open(CH+'/index.html','w',encoding='utf-8',newline='').write(html)
for f in sorted(glob.glob(A+'e?_b.webp'))+sorted(glob.glob(A+'forgia/luoghi/*.png')):boost(f)
