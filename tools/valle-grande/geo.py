import numpy as np, rasterio, math, io, urllib.request
from rasterio.windows import from_bounds
from rasterio.warp import transform
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from concurrent.futures import ThreadPoolExecutor
S='https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/32/T/PS/2026/7/S2C_32TPS_20260709_0_L2A/'
X0,X1,Y0,Y1=599970,623000,5109000,5127000
with rasterio.open(S+'TCI.tif') as r:
    w=from_bounds(X0,Y0,X1,Y1,r.transform); a=r.read(window=w)
Image.fromarray(a.transpose(1,2,0)).save('s2.png')
# DEM z13 -> UTM 10 m
z=13;n=2**z
def tx(lon,lat):
    la=np.radians(lat);return (np.asarray(lon)+180)/360*n,(1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2*n
h,wd=a.shape[1:]
xs=X0+5+np.arange(wd)*10;ys=Y1-5-np.arange(h)*10
gx,gy=np.meshgrid(xs,ys)
lon,lat=transform('EPSG:32632','EPSG:4326',gx.ravel(),gy.ravel())
u,v=tx(np.array(lon),np.array(lat))
i0,i1,j0,j1=int(u.min()),int(u.max()),int(v.min()),int(v.max())
def g(t):
    d=urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{t[0]}/{t[1]}.png').read()
    p=np.array(Image.open(io.BytesIO(d)).convert('RGB')).astype(float);return t,p[...,0]*256+p[...,1]+p[...,2]/256-32768
M=np.zeros(((j1-j0+1)*256,(i1-i0+1)*256))
with ThreadPoolExecutor(8) as ex:
    for (i,j),p in ex.map(g,[(i,j) for i in range(i0,i1+1) for j in range(j0,j1+1)]):M[(j-j0)*256:(j-j0+1)*256,(i-i0)*256:(i-i0+1)*256]=p
H=map_coordinates(M,[(v-j0)*256-.5,(u-i0)*256-.5],order=1,mode='nearest').reshape(h,wd)
np.save('dem10.npy',H.astype('f4'));print(H.min(),H.max(),a.shape)
V={'Edolo':(46.1786,10.3300),'Incudine':(46.2219,10.3572),'Monno':(46.2125,10.3411),"Vezza":(46.2397,10.3978),'Vione':(46.2483,10.4486),'Temu':(46.2497,10.4683),'Ponte':(46.2594,10.5097)}
for k,(la,lo) in V.items():
    x,y=transform('EPSG:4326','EPSG:32632',[lo],[la]);c,r_=int((x[0]-X0)/10),int((Y1-y[0])/10);print(k,x[0],y[0],c,r_,H[r_,c] if 0<=r_<h and 0<=c<wd else None)
im=Image.open('s2.png');im.resize((1150,900)).save('s2s.jpg')
