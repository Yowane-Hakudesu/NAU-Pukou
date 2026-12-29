"""Bake sun, filtered leaf transmission and contact light without a runtime
shadow overlay. Atlas cells include a margin for their shared filtering kernel."""
from rayworld2 import *
import gc
BASECOLOR=TMP/'neutral'
SHADES=TMP/'illumination'
SHADES.mkdir(exist_ok=True)
PREVIEW=TMP/'graded'
PREVIEW.mkdir(exist_ok=True)
def cacheid():
 h=hashlib.sha256()
 h.update(Path(__file__).read_bytes().partition(b'def tint(')[0])
 h.update(cache().name.encode())
 h.update(terrain2.field().tobytes())
 for nm in LEAVES:h.update(str((ASSET/(nm.decode()+'.vtf')).stat().st_mtime_ns).encode())
 return h.hexdigest()[:14]
def ambient(scene,p,steps=14,reach=5.13):
 # Cosine-weighted upper hemisphere. Short contacts should be most visible
 # at the wheels, plinths and tree roots. No repeated darkening of sky.
 occ=np.zeros(len(p),'f')
 for j in range(steps):
  s=(j+.517)/steps
  yaw=2.39996323*j+.48
  d=np.array([math.sqrt(s)*cos(yaw),math.sqrt(s)*sin(yaw),math.sqrt(1-s)],'f')
  dist=scene.body.dist(p,d,reach)
  occ+=np.maximum(1.-dist/reach,0.)/(1.+.824*dist)
 return occ/steps
def sunlight(scene,p):
 b=scene.body.dist(p,SUN,111.)
 k=b>110.
 v=np.zeros(len(p),'f')
 t=scene.through(p[k])
 v[k]=np.where(t<61.,.881,0.)
 v[~k]=1.
 b[k]=np.where(t<61.,t,0.)
 return v,b
def field(scene,size,position,texels,steps=14,ao_step=4):
 # d is distance to the blocker. Penumbra grows with travel, while contact
 # shadows remain sharp. Visibility is smoothed in linear illumination.
 u=np.arange(size,dtype='f')+.5
 visibility=np.empty((size,size),'f')
 depth=np.empty_like(visibility)
 for start in range(0,size,72):
  sl=slice(start,start+72)
  p=position(*np.meshgrid(u,u[sl]))
  v,d=sunlight(scene,p)
  visibility[sl]=v.reshape(-1,size)
  depth[sl]=d.reshape(-1,size)
 low=size//ao_step
 a=(np.arange(low,dtype='f')+.5)*(size/low)
 ao=np.empty((low,low),'f')
 for start in range(0,low,146):
  sl=slice(start,start+146)
  p=position(*np.meshgrid(a,a[sl]))
  ao[sl]=ambient(scene,p,steps).reshape(-1,low)
 ao=cv2.resize(cv2.GaussianBlur(ao,(0,0),.624),(size,size),interpolation=cv2.INTER_CUBIC)
 d0=max(.64,.026*texels)
 d1=max(.932,.073*texels)
 d2=max(1.462,.189*texels)
 def blur(a,sigma):return cv2.GaussianBlur(a,(0,0),sigma,borderType=cv2.BORDER_REPLICATE)
 # Propagate distance outside the silhouettes, so the softness remains
 # continuous at each edge instead of leaving a razor-thin outline.
 depth=cv2.dilate(depth,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
 soft=blur(depth,d1)
 del depth
 strength=blur(visibility,d0)
 strength+=np.clip(soft*.124-.05,0.,1.)*(blur(visibility,d1)-strength)
 strength+=np.clip((soft-6.)*.061,0.,1.)*(blur(visibility,d2)-strength)
 return np.rint(np.clip(strength,0.,1.)*255.).astype('B'),np.rint(np.clip(ao,0.,1.)*255.).astype('B')
def lookup(x0,y0,cells,size,name,scene):
 scale=cells*672./size
 pad=24
 left=x0*672.-R-pad*scale
 top=(y0+cells)*672.-R+pad*scale
 def position(u,v):
  q=np.empty((u.size,3),'f')
  q[:,0]=left+u.ravel()*scale
  q[:,1]=top-v.ravel()*scale
  q[:,2]=terrain2.ground(q[:,:2])+1.116
  q/=M
  return q
 rows=field(scene,size+pad*2,position,M/scale,steps=14,ao_step=4 if size==2048 else 3)
 return np.dstack([r[pad:-pad,pad:-pad]for r in rows])
def tint(base,light,sky=(.653,.714,.797),sun=(1.083,1.048,.984),ao=.484):
 # Lit and unlit endpoints are balanced in sRGB, then blended as radiance.
 sky=np.array(sky,'f')**2
 sun=np.array(sun,'f')**2
 result=np.empty_like(base)
 for j in range(0,len(base),104):
  sl=slice(j,j+104)
  shade=light[sl,:,0,None].astype('f')/255.
  dark=light[sl,:,1,None].astype('f')/255.
  ratio=np.sqrt(sky+(sun-sky)*(1.-shade))
  y=base[sl].astype('f')*ratio*(1.-ao*dark)
  mx=np.maximum(y-216.,0.)
  y=np.minimum(y,216.)+mx/(1.+mx*.0093)
  result[sl]=(y+.5).clip(0,255).astype('B')
 return result
def process():
 start=time.time()
 scene=None
 tag=cacheid()
 tables=list(terrain2.choices())
 if '--only'in sys.argv:tables=[t for t in tables if t[-1]in sys.argv]
 if '--first'in sys.argv:tables.sort(key=lambda r:r[-1]not in sys.argv)
 for x0,y0,n,size,name in tables:
  base=BASECOLOR/(name+'.npy')
  if not base.is_file():raise FileNotFoundError(str(base))
  path=SHADES/(name+'_'+tag+'.npy')
  fresh=not path.is_file()
  if fresh:
   if scene is None:scene=Scene()
   fields=lookup(x0,y0,n,size,name,scene)
   with path.with_suffix('.incomplete').open('wb')as f:np.save(f,fields)
   path.with_suffix('.incomplete').replace(path)
  elif '--skip'in sys.argv:continue
  else:fields=np.load(path)
  out=tint(np.load(base),fields)
  if '--preview'in sys.argv or name in ('walk1009','walk0908','ground03','walk0807','walk0114'):
   im=Image.fromarray(out);im.thumbnail((1910,1910));im.save(PREVIEW/(name+'.jpg'),quality=95)
  if '--dry'not in sys.argv:
   folder=ASSET if '--install'in sys.argv else PREVIEW
   vtf(folder/name,out,clamp=True,extra=18)
  print('Outdoor',name,'new' if fresh else 'cached',tag,np.round(fields.mean(axis=(0,1))/255,3),round(time.time()-start,2),years(),flush=True)
  del fields,out
  gc.collect()
if __name__=='__main__':process()
