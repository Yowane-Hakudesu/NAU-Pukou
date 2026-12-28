"""3D sky derived from the Blender terrain outside the Source playable bounds.
Use an isolated sky camera and its own draw-only meshes, 1:16 relative to the
playable ground. The height field extends over 16 km. No satellite pixels."""
from compile_models import *
from nau_io import Height
from scipy.ndimage import gaussian_filter
from collections import defaultdict
SKY_Z=-8192
SKY_SCALE=16
SKY_KEYS=['regional','building_light','building_shade']
CENTER=np.array((0.,0.,SKY_Z),'f')
CHUNK=13000
def add_room(m):
 m.sky(9300,-10020,-6076,mini=True)
def camera(m):
 m.entity('sky_camera',CENTER,scale=SKY_SCALE,fogenable=1,fogblend=0,fogcolor='184 205 218',fogcolor2='184 205 218',fogstart=5100,fogend=68500,fogmaxdensity='.996',farz=210000)
def terrain_grid(world):
 # Nonuniform metric sampling. Use the exact saved Delaunay triangles near the campus.
 o=next(o for o in world.a.objects if o['group']=='back')
 P=world.a.mesh(o)[0]
 a=np.unique(P[:,0]);b=np.unique(P[:,1])
 dem=P[:,2].reshape(len(b),len(a))
 t=np.r_[np.arange(0,1311,16),np.arange(1320,3301,34),np.arange(3330,8051,67),8160].astype('f')
 t=np.r_[-t[:0:-1],t]
 X,Y=np.meshgrid(t,t)
 ix=np.interp(X,a,np.arange(len(a))).astype('f')
 iy=np.interp(Y,b,np.arange(len(b))).astype('f')
 z=cv2.remap(dem,ix,iy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 inside=np.maximum(abs(X),abs(Y))<1199
 Z=Height()(np.c_[X[inside],Y[inside]])
 z[inside]=np.nan_to_num(Z,nan=1.)
 z-=.58
 grid=np.stack([X,Y,z],axis=2)
 assert np.all(np.isfinite(grid))
 return grid
def transition(col):
 # Sample the same graded ground and street meshes on both sides of the main BSP
 # perimeter. Give trees an irregular transition belt instead of a square rim.
 side=600
 k=side/2400.
 z=np.full((side,side),-99.,'f')
 m=np.full(z.shape,KEYS.index('Grass'),'u2')
 draw_grounds(z,m,-1200,1200,k)
 tx,gain=make_tileset(64,side)
 occ=np.full(z.shape,255,'B')
 tone=np.full(z.shape,128,'B')
 field=np.empty((side,side,3),'B')
 lib().groundtex(side,side,ptr(z),ptr(m),ptr(tx),tx.shape[1],ptr(gain),ptr(field),-1200,1200,k,ptr(occ),ptr(tone))
 field=cv2.GaussianBlur(field,(3,3),.7)
 inner=col[1748:2348,1748:2348]
 t=(np.arange(-300,300)+.5)*4.
 e,n=np.meshgrid(t,t[::-1])
 d=np.maximum(abs(e-E0),abs(n-N0))
 edge=np.maximum(abs(e),abs(n))
 a=np.clip((1199-edge)/82,0.,1.)*np.clip((1140-d)/124.,0.,1.)
 a=(a*a*(3.-2.*a))[:,:,None]
 inner[:]=np.clip(inner*(1.-a)+a*field,0.,255.)
def landtexture(grid,world):
 side=4096
 # Blend the local OSM land use map into the DEM beyond its limits.
 t=(np.arange(side,dtype='f')+.5)*4.-8192.
 x=np.interp(t,grid[0,:,0],np.arange(len(grid))).astype('f')
 z=cv2.remap(grid[:,:,2],*np.meshgrid(x,x[::-1]),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
 dx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)*(-.03125)
 dy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)*(-.03125)
 shade=np.clip((.55*dx+.67*dy+.86)/np.sqrt(1.+dx*dx+dy*dy),.17,1.27)
 del dx,dy
 rng=np.random.default_rng(8356)
 col=np.empty((side,side,3),'B')
 noise=np.zeros((side,side),'f')
 for f,p in [(66,7.5),(228,6.8),(720,7),(2710,5.5)]:
  noise+=cv2.resize(rng.normal(0,p,(f,f)).astype('f'),(side,side),interpolation=cv2.INTER_CUBIC)
 factor=np.clip((z-15)*.014,0,1)
 for c,(lo,hi) in enumerate([(81,51),(96,76),(67,54)]):
  col[:,:,c]=np.clip(lo+factor*(hi-lo)+noise,9,191).astype('B')
 del z,noise,factor
 # Forest and development around Lao Shan, using the same OSM-derived texture.
 area=np.asarray(Image.open(ROOT/'Textures'/'Site'/'Regional_Colour_4K.png').resize((2048,2048),Image.Resampling.LANCZOS),'f')
 u=np.arange(-1024,1024,dtype='f')+.5
 alpha=np.clip((1024-np.maximum(abs(u[:,None]),abs(u[None,:])))*.015,0,1)[:,:,None]
 part=col[1024:3072,1024:3072]
 part[:]=area*alpha+part*(1.-alpha)
 del area,alpha
 # A few pixels of contact darkening on each block and belt of woodland.
 mask=np.zeros((side,side),'B')
 for k,pts in world.ids.items():
  if k.startswith('ridge'):
   for x,y,z,sx,sy,sz,a in pts:
    cv2.circle(mask,(round(2048+(x-.45*sz)/4),round(2048-(y+.51*sz)/4)),max(1,round(sx*.132)),82,-1)
  if k.startswith(('context','district')):
   T,_,_=world.base(k)
   w,d,h=np.ptp(T,axis=(0,1))
   for x,y,z,sx,sy,sz,a in pts:
    center=(2048+(x-.426*h*sz)/4,2048-(y+.499*h*sz)/4)
    q=cv2.boxPoints((center,(float(w*sx/4),float(d*sy/4)),-math.degrees(a)))
    cv2.fillConvexPoly(mask,np.rint(q).astype('i'),98)
 cv2.GaussianBlur(mask,(5,5),.94,dst=mask)
 power=.32+.891*shade-mask.astype('f')*.003
 for c in range(3):col[:,:,c]=np.clip(col[:,:,c]*power+3.,0,251)
 transition(col)
 flat('regional',col)
 for name,pow in [('building_light',1.),('building_shade',.694)]:
  facade=np.full((256,256,3),(179,174,161),dtype='B')
  for j in range(8):
   for i in range(6):
    u,v=i*42+8,j*32+7
    light=int(rng.integers(65,139));value=(light-7,light+6,light+13)
    cv2.rectangle(facade,(u,v),(u+25,v+18),value,-1)
    cv2.line(facade,(u+12,v),(u+12,v+18),(148,150,140),2)
   cv2.line(facade,(0,j*32+28),(256,j*32+28),(142,133,125),3)
  flat(name,np.clip(facade*pow,0,255).astype('B'))
 print("Land texture ready",flush=True)
class Skypool(Pool):
 def __init__(self):super().__init__('sky',2)
 def skygroup(self,T,N,U,J,tag,edge):
  # Positions use the real camera origin as their centre of perspective.
  T=((T-ORIENT)*(HU/SKY_SCALE)+CENTER).astype('f')
  x,y,z=T.mean(1).T
  parts=np.floor(x/edge).astype('i')+np.floor(y/edge).astype('i')*96
  ids=np.argsort(parts,kind='stable')
  for idx in np.split(ids,np.flatnonzero(np.diff(parts[ids]))+1):
   for i in np.array_split(idx,math.ceil(len(idx)/CHUNK)):
    self.count+=1;name=f'sky_{self.count:04d}'
    c=(T[i].min((0,1))+T[i].max((0,1)))*.5
    self.send(name,T[i]-c,np.repeat(N[i,None,:],3,axis=1),U[i],J[i])
    self.instance(name,c,src=tag)
def terrain(pool,g):
 n=len(g)
 a=np.arange(n*n).reshape(n,n)
 lo=a[:-1,:-1].ravel()
 ids=(lo[:,None]+np.array([0,1,n+1,n+1,n,0])).reshape(-1,3)
 T=g.reshape(-1,3)[ids]
 UV=T[:,:,:2]/16384.+.5
 N,A=raw_norm(T)
 pool.skygroup(T,N,UV,np.full(len(T),NAMES.index("regional"),'i'),'老山及浦口 · 远地形',4100)

def city(pool,w):
 X=[];M=[];Q=[]
 for k,pts in w.ids.items():
  if not k.startswith(('district','context')):continue
  T,K,U=w.base(k)
  a,b=T.min((0,1)),T.max((0,1))
  top=KEYS.index('CityRoof') if k[-1] not in '08' else KEYS.index('CityRed')
  A=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]],'f')
  p=a+(b-a)*A
  idx=np.array([[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]])[:,[0,1,2,2,3,0]].reshape(-1,3)
  P=p[idx]
  uv=np.stack([P[:,:,0]+P[:,:,1],P[:,:,2]],axis=2)/np.array([17.2,26.2])
  for pt in pts:
   x,y,z,sx,sy,sz,r=pt
   if w.around(pt) and max(abs(x-E0),abs(y-N0))<R/HU-24:continue
   X.append(w.transform(P,pt))
   Q.append(uv*[sx,sz])
   M.append(np.r_[[KEYS.index('CityGlass')]*8,top,top])
 T=np.concatenate(X);K=np.concatenate(M).astype('i')
 N,A=raw_norm(T)
 light=N@np.array([.533,-.618,.93])
 UV=np.concatenate(Q).astype('f')
 roof=N[:,2]>.8
 UV[roof]=ramp_uv(K[roof],np.full((roof.sum(),3),.92,'f'))
 mat=np.where(light>.09,NAMES.index('building_light'),NAMES.index('building_shade')).astype('i')
 mat[roof]=NAMES.index('ramp')
 pool.skygroup(T,N,UV,mat,'浦口 · 城市轮廓',2150)
 print('Suburban blocks',len(T)//10,flush=True)
def wood(pool,w):
 chain=[]
 rgen=np.random.default_rng(590)
 for k,pts in w.ids.items():
  if k.startswith('ridge'):
   chain.extend(pts)
  elif k.startswith(('wood','crown','tree','avenue')):
   chain.extend(p for p in pts if not w.around(p))
 # Very distant crowns are also baked into the ground.
 data=np.array(chain,'f')
 data=data[(np.hypot(data[:,0]-112,data[:,1]-128)<2850)&(np.max(np.abs(data[:,:2]-ORIENT[:2]),axis=1)>886)]
 rr=np.max(np.abs(data[:,:2]-ORIENT[:2]),axis=1)
 belt=np.clip((rr-876+np.cos(data[:,0]/53.)*49.+np.sin(data[:,1]/64.)*45.)*.0038,.106,1.)
 data=data[rgen.random(len(data))<belt*np.clip(1.75-np.hypot(data[:,0],data[:,1])*.00046,.4,1.)]
 x,y,z,w,d,h,r=data.T
 if not len(x):return
 # The neighbouring woods face the campus at eye level. Use silhouettes from
 # the same crown atlas and the same height frame as the walkable terrain.
 from forest import card_mesh
 groups=rgen.choice(6,len(data),p=[.24,.13,.17,.18,.16,.12])
 leaves=[]
 for j,k in enumerate(['wood0','wood4','crown2','crown1','crown0','tree_B']):
  batch=data[groups==j]
  if not len(batch):continue
  T,U,J=card_mesh(k)
  V=T[None,:,:,:]*batch[:,None,None,3:6]
  X=V[:,:,:,0].copy();Y=V[:,:,:,1].copy()
  cs=np.cos(batch[:,6,None,None]);sn=np.sin(batch[:,6,None,None])
  V[:,:,:,0]=(X*cs-Y*sn)*1.114
  V[:,:,:,1]=(X*sn+Y*cs)*1.114
  V+=batch[:,None,None,:3]
  V[:,:,:,2]-=.534
  leaves.append((V.reshape(-1,3,3),np.tile(U,(len(batch),1,1)),np.tile(J,len(batch))))
 T,UV,M=[np.concatenate(parts)for parts in zip(*leaves)]
 N,A=raw_norm(T)
 pool.skygroup(T,N,UV,M,'林冠 · 半远景',1650)
 print('Regional trees',len(x),flush=True)
def main():
 init();cv2.setNumThreads(3)
 sky()
 w=World()
 g=terrain_grid(w)
 print('Region',g.shape,flush=True)
 if '--skiptex' not in sys.argv:landtexture(g,w)
 if '--onlytex' in sys.argv:return
 pool=Skypool()
 terrain(pool,g)
 city(pool,w)
 wood(pool,w)
 pool.done()
if __name__=='__main__':main()

