import numpy as np, rasterio, io, urllib.request, heapq, sys
from rasterio.windows import from_bounds
from rasterio.warp import transform
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter as gf
from concurrent.futures import ThreadPoolExecutor
X0,X1,Y0,Y1=597000,622500,5107500,5131500
B='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/32/T/%s/2026/7/S2C_32T%s_20260709_0_L2A/%s.tif'
def band(n):
    # PS copre da 599970 in poi; a ovest si usa NS (stesso fuso, stesso giorno)
    with rasterio.open(B%('NS','NS',n)) as r:w=r.read(window=from_bounds(X0,Y0,602000,Y1,r.transform))
    with rasterio.open(B%('PS','PS',n)) as r:e=r.read(window=from_bounds(602000,Y0,X1,Y1,r.transform))
    return np.concatenate([w,e],2)
import time
def get(u):
    for k in range(5):
        try:return urllib.request.urlopen(u,timeout=20).read()
        except Exception:
            if k==4:raise
            time.sleep(1+k)
z=12;n=2**z
def dem(x0,x1,y0,y1,s):
    gx,gy=np.meshgrid(np.arange(x0+s/2,x1,s),np.arange(y1-s/2,y0,-s))
    lon,lat=transform('EPSG:32632','EPSG:4326',gx.ravel(),gy.ravel());lon=np.array(lon);la=np.radians(np.array(lat))
    u=(lon+180)/360*n;v=(1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2*n
    i0,i1,j0,j1=int(u.min()),int(u.max()),int(v.min()),int(v.max());M=np.zeros(((j1-j0+1)*256,(i1-i0+1)*256))
    def g(t):
        d=get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png');p=np.array(Image.open(io.BytesIO(d)).convert('RGB')).astype(float);return t,p[...,0]*256+p[...,1]+p[...,2]/256-32768
    with ThreadPoolExecutor(8) as ex:
        for (i,j),p in ex.map(g,[(i,j) for i in range(i0,i1+1) for j in range(j0,j1+1)]):M[(j-j0)*256:(j-j0+1)*256,(i-i0)*256:(i-i0+1)*256]=p
    return map_coordinates(M,[(v-j0)*256-.5,(u-i0)*256-.5],order=1,mode='nearest').reshape(gx.shape)
import os
if not os.path.exists('f_dem.npy'):np.save('f_dem.npy',dem(X0,X1,Y0,Y1,10).astype('f4'))
# reticolo dei corsi d'acqua dalle quote, su un'area piu' larga
x0,x1,y0,y1,s=590000,634000,5100000,5140000,40
H=gf(dem(x0,x1,y0,y1,s),.6);h,w=H.shape;F=H.copy().ravel();N=h*w;done=np.zeros(N,bool);par=np.full(N,-1);q=[];order=[]
for k in list(range(w))+list(range(N-w,N))+list(range(0,N,w))+list(range(w-1,N,w)):
    if not done[k]:done[k]=True;heapq.heappush(q,(F[k],k))
while q:
    f,k=heapq.heappop(q);order.append(k);i,j=divmod(k,w)
    for a in(-1,0,1):
        for b in(-1,0,1):
            y,x=i+a,j+b
            if 0<=y<h and 0<=x<w:
                m=y*w+x
                if not done[m]:done[m]=True;par[m]=k;heapq.heappush(q,(max(F[m],f+1e-4),m))
ac=np.ones(N)
for k in reversed(order):
    if par[k]>=0:ac[par[k]]+=ac[k]
ac=ac*s*s/1e6;L=[]
for k in np.nonzero(ac>9)[0]:
    if par[k]>=0:
        i,j=divmod(k,w);a,b=divmod(par[k],w);L.append((x0+(j+.5)*s,y1-(i+.5)*s,x0+(b+.5)*s,y1-(a+.5)*s,ac[k]))
np.save('f_riv.npy',np.array(L));print(len(L),ac.max())
from PIL import ImageDraw
im=Image.open('f_s2.png').convert('RGB');d=ImageDraw.Draw(im)
for a,b,c,e,q_ in L:d.line(((a-X0)/10,(Y1-b)/10,(c-X0)/10,(Y1-e)/10),fill=(0,200,255) if q_>60 else (255,220,0),width=5)
im.resize((im.width//2,im.height//2)).save('f_s2.jpg')
