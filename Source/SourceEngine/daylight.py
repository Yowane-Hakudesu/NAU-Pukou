"""GMod daylight baker. Trace sunlight, local sky and ground-bounce visibility
in the campus ENU frame, before the 16 HU/m transform. No custom client shader.
"""
from model_materials import *
sys.path.append(str(WORK/'godot-dev'/'texlib'))
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
import zlib
CACHE=DEV/'daylight_east'
SUN=np.array([*D,1.],'f')
SUN/=np.linalg.norm(SUN)
def key(T,K):
 return f'{len(K):07d}_{zlib.crc32(np.ascontiguousarray(T),zlib.crc32(np.ascontiguousarray(K))):08x}'
def rowsum(a,b):return np.einsum('ij,ij->i',a,b)
def normalize(v):return v/np.maximum(.00000001,np.linalg.norm(v,axis=-1,keepdims=True))
def canopy_frames(scene):
 for k,items in scene.ids.items():
  if not k.startswith(('tree_','crown','wood','ridge','avenue','conifer','orchard','willow','garden','palm','fan_palm','brush','topiary','shrub','taxodium')):continue
  _,P,_,F,_,c=next(canopy(k,scene.proto.get(k),scene.a,True))
  P=P[:,[0,2,1]];P[:,1]*=-1
  T=P[F]
  for p in items:
   if scene.around(p):yield scene.transform(T,p)
def casts(scene,terrain=True):
 for o,T,K,U in scene.structural():
  if o['group'].split('/')[0] in ['back']:continue
  skip=(K==KEYS.index('ClearStudy')) | WET[K]
  mask=(raw_norm(T)[1]>.00030)&~skip
  if mask.any():yield T[mask]
 for k,pts in scene.ids.items():
  if k.startswith(('streetpole','pathpole','bench','bin','nauPole','walkPole','bollard','campusvan','hoops','lampBanner','tennis')):
   T,K,_=scene.base(k)
   normals,area=raw_norm(T)
   T=T[area>.00076]
  elif k.startswith('car'):
   P=np.array([[-2.06,-.86,.56],[2.06,-.86,.56],[2.06,.86,.56],[-2.06,.86,.56],[-1.37,-.68,1.39],[1.13,-.68,1.39],[1.13,.68,1.39],[-1.37,.68,1.39]],'f')
   T=P[[[0,1,2],[2,3,0],[4,5,6],[6,7,4],[0,1,5],[5,4,0],[1,2,5],[2,6,5],[2,3,6],[6,3,7],[3,0,7],[7,0,4]]]
  else:continue
  for p in pts:
   if scene.around(p):yield scene.transform(T,p)
 if not terrain:return
 y,x=np.mgrid[-R/HU:R/HU:1j*len(scene.field),-R/HU:R/HU:1j*len(scene.field)]
 pts=np.stack([x+E0,y+N0,scene.field/HU-.15],axis=-1).astype('f')
 p=[q.reshape(-1,3)for q in (pts[:-1,:-1],pts[:-1,1:],pts[1:,1:],pts[1:,:-1])]
 for a,b,c in ((0,1,2),(0,2,3)):yield np.stack((p[a],p[b],p[c]),axis=1)
class Sun:
 def __init__(self,scene,trees=True,terrain=True):
  self.s=rtcore_scene.EmbreeScene();self.keep=[]
  def add(name,source):
   t=time.monotonic()
   T=np.ascontiguousarray(np.concatenate(list(source)),'f')
   self.keep.append(TriangleMesh(self.s,T))
   print(name,len(T),round(time.monotonic()-t,2),flush=True)
  add('Buildings and props',casts(scene,terrain))
  if trees:add('Canopies',canopy_frames(scene))
  q=np.zeros((2,3),'f')
  self.s.run(q,q+SUN,query='DISTANCE')
 def distance(self,q,d,r=112.):
  if not len(q):return np.zeros(0,'f')
  return self.s.run(np.ascontiguousarray(q,'f'),np.ascontiguousarray(np.broadcast_to(d,q.shape),'f'),dists=np.full(len(q),r,'f'),query='DISTANCE')
 def disk(self,q,n,steps=1):
  vis=np.zeros(len(q),'f')
  dot=rowsum(n,np.broadcast_to(SUN,n.shape))
  idx=dot>.001
  q=q[idx]
  if len(q):
   for i in range(steps):
    theta=2.39996323*i
    r=.006*math.sqrt((i+.18)/steps) if steps>1 else 0.
    d=SUN+np.array([r*math.cos(theta),r*math.sin(theta),0.],'f')
    vis[idx]+=(self.distance(q,d,142.)>141.5)
  return vis/max(1,steps)
 def ambient(self,q,n,steps=24,reach=11.,tilt=.0):
  # Fixed spherical sequence gives stable, low-frequency occlusion without
  # blotches across coplanar triangle and atlas boundaries.
  total=np.zeros(len(q),'f');sumocc=total.copy()
  for j in range(steps):
   z=2.*(j+.5)/steps-1.
   theta=2.39996323*j+.739+tilt
   r=math.sqrt(1.-z*z)
   d=np.array([math.cos(theta)*r,math.sin(theta)*r,z],'f')
   w=n[:,0]*d[0]+n[:,1]*d[1]+n[:,2]*d[2]
   valid=w>.012
   if not valid.any():continue
   w=w[valid]*(.78+.37*z)
   depth=self.distance(q[valid],d,reach)
   occ=np.maximum(0.,1.-depth/reach)/(1.+depth*.735)
   sumocc[valid]+=w*occ
   total[valid]+=w
  return np.clip(1.-sumocc/np.maximum(.001,total),0,1)
def intensity(ao,direct,z,cosine):
 # All inputs linear, result is an sRGB illumination ratio. A soft white
 # shoulder is applied separately to bright limestone, stucco and painted metal.
 sky=(.475+.152*z)*(.23+.77*ao)
 bounce=.072+.038*(1.-z)
 return np.sqrt(np.maximum(.042,sky+bounce+.843*np.maximum(cosine,0.)*direct))
def vertices(scene,light,steps=24):
 CACHE.mkdir(exist_ok=True,parents=True)
 t=time.monotonic();count=0;due=0;queue=[];size=0
 def flush(queue):
  t0=time.monotonic()
  T=np.concatenate([e[1]for e in queue])
  nh,A=raw_norm(T)
  off=T.mean(1,keepdims=True)-T
  # Sample just inside each corner. Limit the offset on very long wall strips.
  inside=T+off*np.minimum(.199,.062/np.maximum(.01,np.linalg.norm(off,axis=2,keepdims=True)))
  n=np.repeat(nh,3,axis=0)
  q=np.ascontiguousarray(inside.reshape(-1,3)+n*.0105,'f')
  d=light.disk(q,n)
  a=light.ambient(q,n,steps,9.)
  data=np.clip(np.rint(np.stack((d,a),axis=-1).reshape(-1,3,2)*255.),0,255).astype('B')
  j=0
  for k,T in queue:
   np.save(CACHE/(k+'.npy'),data[j:j+len(T)])
   j+=len(T)
  print('Corner bake',count,round(time.monotonic()-t,1),round(time.monotonic()-t0,2),flush=True)
  queue.clear()
 for o,T,K,U in scene.structural():
  name=key(T,K)
  if (CACHE/(name+'.npy')).is_file()and '--force' not in sys.argv:continue
  queue.append((name,T));size+=len(T);count+=len(T)
  if size>70000:flush(queue);size=0
 if queue:flush(queue)
def read(T,K):
 filepath=CACHE/(key(T,K)+'.npy')
 if not filepath.exists():return None
 data=np.load(filepath).astype('f')/255.
 return data[:,:,0],data[:,:,1]
if __name__=='__main__':
 init()
 scene=World();light=Sun(scene)
 vertices(scene,light,int(os.getenv('SKY_SAMPLES','32')))
