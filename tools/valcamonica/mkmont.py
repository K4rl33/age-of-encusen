#!/usr/bin/env python3
# Atlante e piazzamento degli elementi di montagna (cime, creste, nevai, laghetti, massi, cascate) di ChatGPT.
# Uso: python3 mkmont.py <cartella sprite png> vmap.json <out vmont.webp> <out vmont.json>
import sys,json,os
from PIL import Image
src,vm,ow,oj=sys.argv[1:5]
d=json.load(open(vm));M=d['vmap'];W,H=96,64
hg=lambda x,y:int(d['hgt'][2*(y*W+x):2*(y*W+x)+2],36)*5
SP={ # nome: (larghezza disegnata px, tipo)  tipo: p=cima n×n, cl/cr=cresta, f=piatto, m=massi
 'cima-roccia-1':(200,'p2'),'cima-roccia-2':(200,'p2'),'cima-roccia-3':(200,'p2'),'cima-roccia-4':(296,'p3'),'cima-roccia-5':(296,'p3'),'cima-roccia-6':(392,'p4'),
 'cima-innevata-1':(296,'s3'),'cima-innevata-2':(296,'s3'),'cima-innevata-3':(488,'s5'),'cima-innevata-4':(488,'s5'),
 'cresta-sinistra-1':(248,'ci'),'cresta-sinistra-2':(248,'ci'),'cresta-destra-1':(248,'cj'),'cresta-destra-2':(248,'cj'),
 'nevaio-2':(290,'f3'),'laghetto-1':(196,'l2'),'laghetto-2':(196,'l2'),'laghetto-3':(196,'l2'),
 'ghiaione-massi-1':(104,'m'),'ghiaione-massi-2':(104,'m'),'ghiaione-massi-3':(104,'m'),'ghiaione-massi-4':(104,'m'),
 'cascata-1':(170,'w'),'cascata-2':(196,'w'),'cascata-3':(196,'w')}
ims={};
for n,(w,t) in SP.items():
    im=Image.open(os.path.join(src,n+'.png')).convert('RGBA');im=im.crop(im.getchannel('A').getbbox())
    h=round(im.height*w/im.width);im=im.resize((w,h),Image.LANCZOS)
    if t[0] in'ps': ay=h-w//4
    elif t[0]=='c': ay=h-62
    elif t[0] in 'fl': ay=h//2
    elif t=='w': ay=h-w//4
    else: ay=h-26
    ims[n]=(im,w//2,ay)
# impacchetta a scaffali
AW=1536;x=y=rh=0;S={};pos={}
for n in sorted(ims,key=lambda n:-ims[n][0].height):
    im=ims[n][0]
    if x+im.width+2>AW:x=0;y+=rh+2;rh=0
    pos[n]=(x,y);S[n]=[x,y,im.width,im.height,ims[n][1],ims[n][2]];x+=im.width+2;rh=max(rh,im.height)
at=Image.new('RGBA',(AW,y+rh),(0,0,0,0))
for n in ims:at.paste(ims[n][0],pos[n])
at.save(ow,quality=86,method=6)
# piazzamento
imp=lambda x,y:0<=x<W and 0<=y<H and M[y*W+x] in '45'
used=set();T=[];names=list(SP)
def hsh(x,y):
    h=(x*374761393+y*668265263)&0xffffffff;h=((h^(h>>13))*1274126177)&0xffffffff;return (h^(h>>16))/4294967296
def blocks(w,h):
    out=[]
    for y in range(H-h+1):
        for x in range(W-w+1):
            c=[(i,j) for j in range(y,y+h) for i in range(x,x+w)]
            if all(imp(i,j) for i,j in c): out.append((sum(hg(i,j) for i,j in c)/len(c),x,y,c))
    return out
def place(w,h,pick,limit=999,order=-1,flat=0,cond=None):
    n=0
    for mh,x,y,c in sorted(blocks(w,h),key=lambda b:(order*b[0],b[1],b[2])):
        if n>=limit:break
        if any(t in used for t in c):continue
        sn=sum(M[j*W+i]=='5' for i,j in c)/len(c)
        if cond and not cond(sn,mh):continue
        nm=pick(sn,hsh(x,y))
        if not nm:continue
        used.update(c);T.append([names.index(nm),2*x+w,2*y+h,flat]);n+=1
    return n
r=[]
r.append(place(5,5,lambda sn,h:'cima-innevata-'+str(3+int(h*2)),cond=lambda sn,mh:sn>=.6))
r.append(place(4,4,lambda sn,h:'cima-roccia-6',cond=lambda sn,mh:sn<.5))
r.append(place(3,3,lambda sn,h:'cima-innevata-'+str(1+int(h*2)),cond=lambda sn,mh:sn>=.5))
r.append(place(3,3,lambda sn,h:'nevaio-2',flat=1,limit=4,cond=lambda sn,mh:sn>=.99))
r.append(place(3,3,lambda sn,h:'cima-roccia-'+str(4+int(h*2))))
r.append(place(2,2,lambda sn,h:'cascata-'+str(1+int(h*3)),limit=3,order=1))
r.append(place(2,2,lambda sn,h:'laghetto-'+str(1+int(h*3)),limit=4,flat=1,cond=lambda sn,mh:hsh(int(mh),7)<.25))
r.append(place(4,1,lambda sn,h:'cresta-sinistra-'+str(1+int(h*2))))
r.append(place(1,4,lambda sn,h:'cresta-destra-'+str(1+int(h*2))))
r.append(place(2,2,lambda sn,h:'cima-roccia-'+str(1+int(h*3))))
r.append(place(1,1,lambda sn,h:'ghiaione-massi-'+str(1+int(h*4)) if h<.55 and sn<1 else None))
tot=sum(1 for k in M if k in '45')
print('piazzati',r,'coperte',len(used),'di',tot,'atlante',at.size)
json.dump({'n':names,'s':[S[n] for n in names],'t':T},open(oj,'w'),separators=(',',':'))
