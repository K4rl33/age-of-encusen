import json,math,numpy as np
from PIL import Image
MW,MH=96,64
H=np.load('/home/user/work/H.npy');R=json.load(open('/home/user/work/riv.json'));riv=[tuple(p) for p in R['riv']]
rng=np.random.RandomState(1918)
def smooth(a,n):
    for _ in range(n):
        p=np.pad(a,1,mode='edge');a=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+p[1:-1,1:-1])/5
    return a
nz=smooth(rng.rand(MH,MW),3);nz=(nz-nz.min())/(nz.max()-nz.min())
nz2=smooth(rng.rand(MH,MW),2);nz2=(nz2-nz2.min())/(nz2.max()-nz2.min())
# distance to river & river elevation
D=np.full((MH,MW),99.);HR=np.zeros((MH,MW))
for j in range(MH):
    for i in range(MW):
        b=min(riv,key=lambda p:(p[0]-i)**2+(p[1]-j)**2);D[j,i]=math.hypot(b[0]-i,b[1]-j);HR[j,i]=H[b[1]][b[0]]
rel=H-HR
C=np.zeros((MH,MW),int)
Hn=H+(nz-.5)*160
C[:]=np.where(Hn>2720,5,np.where(Hn>2260,4,np.where(Hn>1980,3,2)))
C[(C==2)&(H<1250)]=1
# high forest clearings (alpeggi)
#C[(C==2)&(nz2>.72)]=3
floor=((rel<170+(nz-.5)*80)&(D<12))|(D<5.6)
C[floor&(C<=3)]=0
C[floor&(nz2>.7)&(D>3)]=1          # boschetti di fondovalle
C[D<=1.3]=6
# fiume ricavato dal dipinto di ChatGPT (allineato allo schema): casella d'acqua se abbastanza azzurra
import os
if os.path.exists('/home/user/work/dipinto.png'):
    pa=np.array(Image.open('/home/user/work/dipinto.png').convert('RGB').resize((MW*16,MH*16))).astype(int)
    r_,g_,b_=pa[...,0],pa[...,1],pa[...,2]
    teal=((b_>g_-30)&(b_>r_+20)&(g_>r_+5)&(r_<170)&(g_>90)).reshape(MH,16,MW,16).mean((1,3))
    C[C==6]=0
    C[(teal>.28)&(D<=2.6)]=6
    # continuita': ogni punto del tracciato resta acqua
    for i,j in riv:
        if not (C[max(0,j-1):j+2,max(0,i-1):i+2]==6).any():C[j,i]=6
# villages (i,j)
CIV=[('Edolo',9,37),('Incudine',33,24),('Monno',20,18),("Vezza",47,13),('Vione',59,19),('Temu',72,25),('Ponte',87,27)]
out=[]
for n,ci,cj in CIV:
    # snap: at least 5 from water
    best=None
    for dj in range(-7,8):
        for di in range(-7,8):
            a,b=ci+di,cj+dj
            if 9<=a<MW-9 and 9<=b<MH-9 and D[b,a]>=5.2:
                c=math.hypot(di,dj)+abs(D[b,a]-6)*.3
                if best is None or c<best[0]:best=(c,a,b)
    _,cx,cy=best;out.append((n,cx,cy))
    for j in range(cy-9,cy+10):
        for i in range(cx-9,cx+10):
            if not(0<=i<MW and 0<=j<MH) or C[j,i]==6:continue
            d=math.hypot(i-cx,j-cy)
            if d<=8.6-nz[j,i]*1.5:C[j,i]=0
    # corridor to river
    b=min(riv,key=lambda p:(p[0]-cx)**2+(p[1]-cy)**2);n_=int(max(abs(b[0]-cx),abs(b[1]-cy)))
    for s in range(n_+1):
        a=round(cx+(b[0]-cx)*s/n_);bb=round(cy+(b[1]-cy)*s/n_)
        for dj in(-1,0,1):
            for di in(-1,0,1):
                if 0<=a+di<MW and 0<=bb+dj<MH and C[bb+dj,a+di]!=6:C[bb+dj,a+di]=0

# --- sentieri d'alta quota: percorsi alternativi lontani dal fondovalle
import heapq
def trail(src,dst,side):
    dist={src:0};prev={};pq=[(0,src)]
    while pq:
        c,(i,j)=heapq.heappop(pq)
        if (i,j)==dst:break
        if c>dist[(i,j)]:continue
        for di in(-1,0,1):
            for dj in(-1,0,1):
                if not(di or dj):continue
                a,b=i+di,j+dj
                if not(1<=a<MW-2 and 1<=b<MH-10) or C[b,a]>=6:continue
                near=min(math.hypot(a-src[0],b-src[1]),math.hypot(a-dst[0],b-dst[1]))
                pen=0 if near<11 else max(0,9-D[b,a])*6
                rk=14 if C[b,a] in(4,5) else 0
                nc=c+math.hypot(di,dj)*(1+pen+rk)+abs(H[b,a]-H[j,i])/25
                if nc<dist.get((a,b),1e18):dist[(a,b)]=nc;prev[(a,b)]=(i,j);heapq.heappush(pq,(nc,(a,b)))
    p=[dst]
    while p[-1] in prev:p.append(prev[p[-1]])
    return p
TR=[]
def nearfloor(i,j):
    return min(((a,b) for b in range(1,MH-10) for a in range(1,MW-2) if C[b,a]==0),key=lambda q:(q[0]-i)**2+(q[1]-j)**2)
for src,dst in [((out[0][1],out[0][2]+3),nearfloor(82,34)),((out[2][1],out[2][2]-3),(out[6][1],out[6][2]-4))]:
    p=trail(src,dst,0);TR.append(p)
    for i,j in p:
        for a,b in((i,j),(i+1,j),(i,j+1)):
            if C[b,a] in(1,2,3,4,5):C[b,a]=3 if H[b,a]>1300 else 0
        if C[j,i] in(0,3) and min(math.hypot(i-c[1],j-c[2]) for c in out)>8:C[j,i]=9
    print('trail',len(p),'max h',int(max(H[j,i] for i,j in p)),'min D mid',round(min(D[j,i] for i,j in p[12:-12]),1))
# fords every ~8 steps
k=6;nf=0
while k<len(riv)-3:
    i,j=riv[k];a=riv[max(0,k-3)];b=riv[min(len(riv)-1,k+3)]
    if abs(b[0]-a[0])>=abs(b[1]-a[1]):
        for jj in range(max(0,j-3),min(MH,j+4)):
            if C[jj,i]==6:C[jj,i]=7
    else:
        for ii in range(max(0,i-3),min(MW,i+4)):
            if C[j,ii]==6:C[j,ii]=8
    nf+=1;k+=8
for (i,j),(a,b) in zip(riv,riv[1:]):
    if i!=a and j!=b and (C[j,i]==6 or C[b,a]==6) and C[j,a]!=7:C[j,a]=6
gy,gx=np.gradient(H)
slope=np.hypot(gx,gy)
C[(C==4)&(slope<95)]=3
for i,j in riv:
    if C[j,i]!=6 and 0<i<MW-1 and 0<j<MH-1:
        for b in range(j-1,j+2):
            for a in range(i-1,i+2):
                if C[b,a]!=6 and D[b,a]<=1.3:C[b,a]=7
# clean: forest/rock next to water -> meadow
W=(C>=6)
for j in range(MH):
    for i in range(MW):
        if C[j,i] in(1,2,4,5) and W[max(0,j-1):j+2,max(0,i-1):i+2].any():C[j,i]=0
# connectivity check among bases over walkable (0,3,7,8)
from collections import deque
walk=np.isin(C,[0,3,7,8,9]);seen=np.zeros_like(walk);q=deque([(out[0][1],out[0][2])]);seen[out[0][2],out[0][1]]=1
while q:
    i,j=q.popleft()
    for di,dj in((1,0),(-1,0),(0,1),(0,-1)):
        a,b=i+di,j+dj
        if 0<=a<MW and 0<=b<MH and walk[b,a] and not seen[b,a]:seen[b,a]=1;q.append((a,b))
print('civ',out,'conn',[bool(seen[c[2],c[1]]) for c in out],'fords',nf)
print('classes',{c:int((C==c).sum()) for c in range(10)})
vmap=''.join(str(v) for v in C.flatten())
json.dump({'vmap':vmap,'civ':[[c[1],c[2]] for c in out]},open('/home/user/work/vmap.json','w'))
col={0:(127,170,60),1:(40,90,40),2:(30,70,45),3:(165,160,90),4:(128,123,114),5:(235,238,240),6:(63,127,154),7:(160,110,60),8:(190,130,60),9:(230,200,150)}
im=np.zeros((MH,MW,3),np.uint8)
for c,v in col.items():im[C==c]=v
for n,cx,cy in out:im[cy-1:cy+2,cx-1:cx+2]=(220,30,30)
Image.fromarray(im).resize((MW*8,MH*8),Image.NEAREST).save('/home/user/work/prev_c.png')
