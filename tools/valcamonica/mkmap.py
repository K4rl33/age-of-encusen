import json,sys,heapq,math
import numpy as np
from PIL import Image
MW,MH=96,64
d=json.load(open('/home/user/work/dem.json'))  # {"j0":first row index,"rows":[[48 vals]...]}
J0=d['j0'];rows=np.array(d['rows'],float)       # sampled at i=2c+1 (tile coords), j=row+.5
SH=int(sys.argv[1]) if len(sys.argv)>1 else 0   # map row 0 = sampled row J0+SH... (shift)
H=np.zeros((MH,MW))
for j in range(MH):
    r=rows[j+SH]
    xs=np.arange(48)*2+1.0
    H[j]=np.interp(np.arange(MW)+.5,xs,r)
def tile(lat,lon):
    x=(lon-10.330)*77050;y=(lat-46.178)*111200;s=205.9
    return ((0.8373*x+0.5468*y)/s+7.5,(0.5468*x-0.8373*y)/s+32.5-J0-SH)
V={'Edolo':(46.1786,10.3300),'Incudine':(46.2219,10.3572),'Monno':(46.2125,10.3411),"Vezza":(46.2397,10.3978),'Vione':(46.2483,10.4486),'Temu':(46.2497,10.4683),'Ponte':(46.2594,10.5097)}
VT={k:tile(*v) for k,v in V.items()}
print({k:(round(a,1),round(b,1),int(H[min(MH-1,max(0,int(b)))][min(MW-1,max(0,int(a)))])) for k,(a,b) in VT.items()})
print('H range',H.min(),H.max())
# --- river: least-cost path through low ground, Ponte -> Edolo -> map edge
Hp=np.pad(H,3,mode='edge');loc=H-np.min([Hp[a:a+MH,b:b+MW] for a in range(7) for b in range(7)],axis=0)
def path(src,goal):
    dist={src:0};prev={};pq=[(0,src)]
    while pq:
        c,(i,j)=heapq.heappop(pq)
        if goal(i,j):
            p=[(i,j)]
            while p[-1] in prev:p.append(prev[p[-1]])
            return p[::-1]
        if c>dist[(i,j)]:continue
        for di in(-1,0,1):
            for dj in(-1,0,1):
                if not(di or dj):continue
                ni,nj=i+di,j+dj
                if not(0<=ni<MW and 0<=nj<MH):continue
                up=max(0,H[nj][ni]-H[j][i])
                nc=c+math.hypot(di,dj)*(1+loc[nj][ni]/12)+up/4
                if nc<dist.get((ni,nj),1e18):dist[(ni,nj)]=nc;prev[(ni,nj)]=(i,j);heapq.heappush(pq,(nc,(ni,nj)))
P=lambda k:(int(VT[k][0]),int(VT[k][1]))
seq=['Ponte','Temu','Vezza','Incudine','Edolo']
def low(k):
    i,j=P(k);best=None
    for dj in range(-3,4):
        for di in range(-3,4):
            a,b=i+di,j+dj
            if 0<=a<MW and 0<=b<MH and(best is None or H[b][a]<H[best[1]][best[0]]):best=(a,b)
    return best
pts=[low(k) for k in seq]
riv=[]
for a,b in zip(pts,pts[1:]):
    p=path(a,lambda i,j:(i,j)==b);riv+=p[:-1]
riv+=path(pts[-1],lambda i,j:(i==0 or j==MH-9) and H[j][i]<600)
# upstream stub east of Ponte
i0,j0=pts[0];riv=[(min(MW-1,i0+2),j0),(min(MW-1,i0+1),j0)]+riv
json.dump({'riv':riv,'vt':VT},open('/home/user/work/riv.json','w'))
np.save('/home/user/work/H.npy',H)
# preview
im=np.zeros((MH,MW,3),np.uint8)
g=((H-H.min())/(H.max()-H.min())*255).astype(np.uint8)
im[...,0]=g;im[...,1]=g;im[...,2]=g
for i,j in riv:im[j,i]=(40,120,255)
for k,(a,b) in VT.items():
    if 0<=int(b)<MH and 0<=int(a)<MW:im[int(b),int(a)]=(255,0,0)
Image.fromarray(im).resize((MW*8,MH*8),Image.NEAREST).save('/home/user/work/prev_h.png')
print('river len',len(riv),'elev',[int(H[j][i]) for i,j in riv[::8]])
