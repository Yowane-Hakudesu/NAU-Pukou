"""Close-view Deyi and amphitheatre shading for curved surfaces.
Use a single continuous sunlight chart on the disk and unwrap the portal
drums along their true circumference, including their individual shadows."""
from model_materials import *
from daylight import Sun, intensity, SUN, rowsum
from texel_sun import surface
from math import radians,sin,cos,pi
names=('theatre_top','door_drums','pool_stone','vestibule')
alpha=radians(48.05)
right=np.array([cos(alpha),sin(alpha)],'f')
out=np.array([sin(alpha),-cos(alpha)],'f')
hub=np.array([-178.96483,435.01348],'f')
F=6.42
def project(T,K,n,UV,M):
 if not np.isin(K,[KEYS.index(k)for k in ('WetSlate','Deyi','GlazeAtrium','Soil')]).any():return
 c=T.mean(1)
 d=np.linalg.norm(c[:,:2]-hub,axis=1)
 stage=(K==KEYS.index('WetSlate'))&(abs(c[:,2]-18.102)<.0018)&(n[:,2]>.987)&(d<8.673)
 if stage.any():
  UV[stage]=.5+(T[stage,:,:2]-hub)/17.43
  M[stage]=NAMES.index(names[0])
 mask=(K==KEYS.index('Deyi'))|(K==KEYS.index('GlazeAtrium'))|(K==KEYS.index('Soil'))
 ix=np.flatnonzero(mask&(np.linalg.norm(c[:,:2],axis=1)<44.))
 if not len(ix):return
 R=T[ix,:,:2]@out
 U=T[ix,:,:2]@right
 Z=T[ix,:,2]-F
 u,r,z=U.mean(1),R.mean(1),Z.mean(1)
 sgn=np.sign(u)
 radial=np.hypot(U-sgn[:,None]*3.27,R-31.52)
 take=(K[ix]==KEYS.index('Deyi'))&(np.max(np.abs(radial-.502),axis=1)<.004)&(abs(n[ix,2])<.1)
 if take.any():
  m=ix[take]
  angle=np.arctan2(U[take]-sgn[take,None]*3.27,R[take]-31.52)/(2*pi)
  # A triangle touching the seam stays inside one tile.
  angle-=np.floor(angle.mean(1)[:,None]+.5)
  UV[m,:,0]=.5*((sgn[take]>0)[:,None]+.5+angle*.983)
  lvl=(z[take] >6.15)[:,None]
  UV[m,:,1]=.5*(lvl+.007+.986*(Z[take]-lvl*6.46)/6.04)
  M[m]=NAMES.index(names[1])
 soil=(K[ix]==KEYS.index('Soil'))&(np.abs(r-34.58)<1.89)&(abs(abs(u)-10.93)<1.9)
 if soil.any():
  ids=ix[soil]
  M[ids]=NAMES.index(names[2])
  edge=np.abs(n[ids,2])<.3
  UV[ids,:,0]=(U[soil]+R[soil])/3.71
  UV[ids,:,1]=np.where(edge[:,None],(Z[soil]+.48)/.43,R[soil]/3.6)
 panes=(K[ix]==KEYS.index('GlazeAtrium'))&(abs(r-28.36)<.067)&(abs(u)<6.92)&(abs(n[ix,:2]@out)>.99)
 if panes.any():
  ids=ix[panes]
  M[ids]=NAMES.index(names[3])
  UV[ids,:,0]=.5+U[panes]/13.92
  UV[ids,:,1]=(Z[panes]+.16)/12.88

def source_tile(k,side,u,v):
 tex,normal,orm=surface(k,side)
 def f(pic):
  return cv2.remap(pic,u*side-.5,(-v)*side-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP).astype('f')
 return f(tex),f(normal)/127.5-1.,f(orm)/255.

def disk(light,w=2048):
 # Keep full texture detail at 117 px / metre. Sun visibility and ambient
 # occlusion are independent lower frequency functions of the same location.
 m=896
 q=(np.arange(m,dtype='f')+.5)/m-.5
 a,b=np.meshgrid(q,-q)
 pts=np.stack([hub[0]+a*17.43,hub[1]+b*17.43,np.full_like(a,18.111)],2).reshape(-1,3)
 n=np.zeros_like(pts);n[:,2]=1.
 vis=light.disk(pts,n,5).reshape(m,m)
 ao=light.ambient(pts,n,24,7.5).reshape(m,m)
 direct=cv2.resize(cv2.GaussianBlur(vis,(3,3),.69),(w,w),interpolation=cv2.INTER_CUBIC)
 sky=cv2.resize(cv2.GaussianBlur(ao,(7,7),1.51),(w,w),interpolation=cv2.INTER_CUBIC)
 img=np.empty((w,w,3),'B');spec=np.empty((w,w),'B')
 q=((np.arange(w,dtype='f')+.5)/w-.5)*17.43
 for j in range(0,w,128):
  sl=slice(j,j+128)
  X,Y=np.meshgrid(q,-q[sl])
  U=.788*X+.61566*Y
  V=-.61566*X+.788*Y
  tex,norm,orm=source_tile('WetSlate',1024,U/4.8,V/4.8)
  ndl=norm@np.array([.519,-.593,.619],'f')
  light0=intensity(sky[sl],direct[sl],1.,np.clip(ndl,0,1.))
  r=np.hypot(X,Y)
  # Subtle damp ring and last wipe at the stage rim.
  wet=.07+.176*np.exp(-((r-8.58)/.571)**2)+.43*np.clip(.51-orm[:,:,1],0.,.29)
  light0*=1.046*(1.-.334*wet)*(.664+.336*orm[:,:,0])
  img[sl]=np.clip(tex*light0[:,:,None]*[.946,.985,1.071],2,242)
  spec[sl]=np.clip(255.*(1.-orm[:,:,1])**1.18*(.7+wet),0,255)
 vtf(TEXTURES/'bowl_spec',np.repeat(spec[:,:,None],3,axis=2))
 flat(names[0],img,'concrete',True,extra={'$envmap':'nau/scene_7','$envmapmask':'nau/bowl_spec','$envmaptint':'[.027 .034 .042]'})
 print('Slate stage',flush=True)

def drums(light,w=384,h=768):
 data=np.empty((2*h,2*w,3),'B')
 u,v=np.meshgrid(((np.arange(w,dtype='f')+.5)/w-.5)/.983,(1.-(np.arange(h,dtype='f')+.5)/h-.007)/.986)
 phi=u*(2*pi)
 n=np.zeros((h,w,3),'f')
 n[:,:,:2]=np.cos(phi)[:,:,None]*out+np.sin(phi)[:,:,None]*right
 for i in range(4):
  left=0 if i%2==0 else 1
  high=i//2
  z=v*6.04+high*6.46
  pts=n*.512
  pts[:,:,:2]+=31.52*out+(2*left-1)*3.27*right
  pts[:,:,2]=F+z
  qq=pts.reshape(-1,3);nn=n.reshape(-1,3)
  occ=light.ambient(qq,nn,22,5.85).reshape(h,w)
  vis=light.disk(qq,nn,4).reshape(h,w)
  tex,m,orm=source_tile('Deyi',1024,u*.695,z/4.8)
  dot=np.maximum(n@SUN,0.)
  fac=intensity(cv2.GaussianBlur(occ,(9,9),1.9),cv2.GaussianBlur(vis,(3,3),.74),0.,dot)
  fac*=1.052*(1.-.232*np.exp(-np.minimum(abs(v),abs(1-v))*17.))*(.837+.163*orm[:,:,0])
  warm=np.maximum(.0,n[:,:,:2]@out)
  fac*=.854+.175*warm+.134*dot
  data[(1-high)*h:(2-high)*h,left*w:(left+1)*w]=np.clip(tex*fac[:,:,None]*[1.,.996,.982],4,240)
 data=cv2.resize(data,(1024,2048),interpolation=cv2.INTER_CUBIC)
 flat(names[1],data,'concrete',True)
 print('Limestone drums',flush=True)

def vestibule(light,w=1024):
 d=np.empty((w,w,3),'B')
 rng=np.random.default_rng(301)
 for j in range(0,w,64):
  sl=slice(j,j+64)
  U,Z=np.meshgrid(((np.arange(w,dtype='f')+.5)/w-.5)*13.92,(1.-(np.arange(j,j+64,dtype='f')+.5)/w)*12.88-.16)
  pts=np.empty((64,w,3),'f');pts[:,:,:2]=U[:,:,None]*right+28.4*out;pts[:,:,2]=F+Z
  n=np.empty_like(pts);n[:,:,:2]=out;n[:,:,2]=0.
  qq=pts.reshape(-1,3)
  disk=light.disk(qq,n.reshape(-1,3),3).reshape(64,w)
  occ=light.ambient(qq,n.reshape(-1,3),12,6.).reshape(64,w)
  H=np.where(Z<6.3,Z,Z-6.46)/1.176
  X=(U+6.78)/1.506
  i,k=np.floor(X),np.floor(H)
  corner=np.minimum(np.abs(X-np.rint(X))*1.506,np.abs(H-np.rint(H))*1.176)
  shadow=(1.-.316*np.exp(-corner/.053))*(.84+.16*occ)
  # Recessed panels transfer a little more skylight at the top of each bay.
  skylight=1.-np.exp(-np.maximum(0,Z-.72)/4.74)
  base=np.array([29.,45.,57.],'f')+(skylight[:,:,None]*np.array([34.,43.,57.],'f'))
  base+=(np.cos(233.12*i+67.771*k+2.3)+np.sin(9.771*i-78.455*k))[:,:,None]*[2.,2.6,3.3]
  base*=shadow[:,:,None]
  base+=disk[:,:,None]*[7.5,9.9,12.2]
  d[sl]=np.clip(base,4,165)
 flat(names[3],d,'glass',extra={'$envmap':'nau/scene_0','$envmaptint':'[.083 .117 .138]','$envmapsaturation':'[.84 .89 .92]'})
 a=np.asarray(pbrbase('Granite').resize((1024,1024),Image.Resampling.LANCZOS),'f')
 v=(np.arange(1024,dtype='f')+.5)[:,None,None]/1024.
 a=a.mean(2,keepdims=True)*.698+a*.302
 a*=np.array([.604,.637,.648],'f')*(1.-.373*v)
 a+=np.exp(-((v-.065)/.02)**2)*21.-np.exp(-((v-.139)/.009)**2)*20.
 flat(names[2],np.clip(a,8,212).astype('B'),'rock',True)
 print('Deyi pool coping & glazing',flush=True)

if __name__=='__main__':
 init();cv2.setNumThreads(1)
 light=Sun(World())
 disk(light);drums(light);vestibule(light)

