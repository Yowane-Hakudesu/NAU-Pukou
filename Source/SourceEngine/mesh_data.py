"""Source data adapter for both the walkable surfaces and the prop compiler."""
from build_config import *
from valve_texture import COLORS,KEYS,SPEC
from exchange import tri_map
from nau_io import Archive
from functools import lru_cache
from scipy.spatial.transform import Rotation
from collections import defaultdict,Counter
from vmf import field
from fast import *
from math import radians
PITCH={'hoops','hoops_blue','tennis'}
FLOOR_COLORS={'Concrete','Track','Pitch0','Pitch1','CourtBlue','CourtRed','CourtGrey','CourtGreen','Line','LineYellow','LineBlue','PetalCrimson','Dirt'}
FLOOR_IDS=np.array([k in FLOOR_COLORS for k in KEYS])
WATER={'Water','WaterStill','Pond'}
GROUND='浦口校区 · 整地地表'
class World:
 def __init__(self):
  self.a=Archive();self.scene=self.a.scene
  self.proto={o['name']:o for o in self.a.objects if o['group']=='proto'}
  self.field=field()
  self.ids=defaultdict(list)
  for name,g,pts in self.scene['instances']:self.ids[name].extend(pts)
 @lru_cache(None)
 def base(self,k):return self.tris(self.proto[k])
 def tris(self,o,uv=True):
  P,L,I,mi,U=self.a.mesh(o)
  if (L==3).all():
   T=np.arange(len(I),dtype='i').reshape(-1,3)
  else:
   T,J=tri_map(P,L,I);mi=mi[J]
  V=self.a.coords(o,P).astype('f') if any(o['frame']) else P
  K=np.array([KEYS.index(k) for k in o['mats']],dtype='u2')[mi]
  return V[I[T]],K,(U[T] if uv else None)
 def around(self,p):
  # Omit out-of-bounds background prototypes.
  return abs(p[0]-E0)<R/HU-1.5 and abs(p[1]-N0)<R/HU-1.5
 def surface(self,X,Y):
  # Source displacement triangles in alternating fans, SW start position.
  d=len(self.field)-1
  x=np.clip(((X-E0)*(HU/R)+1)*.5*d,.0001,d-.0001)
  y=np.clip(((Y-N0)*(HU/R)+1)*.5*d,.0001,d-.0001)
  ix=np.floor(x).astype('i');iy=np.floor(y).astype('i')
  x=x-ix;y=y-iy
  F=self.field
  a,b,c,e=F[iy,ix],F[iy,ix+1],F[iy+1,ix],F[iy+1,ix+1]
  diag=np.where((ix+iy)%2==0,np.minimum(x,y),np.maximum(0.,x+y-1))
  return (a+x*(b-a)+y*(c-a)+diag*(a+e-b-c))/HU
 def transform(self,T,p,correct=False):
  x,y,z,sx,sy,sz,r,*ori=p
  if correct:z=self.surface(x,y)+.012
  V=T*np.array([sx,sy,sz],'f')
  if r or ori:
   M=Rotation.from_euler('xyz',(*(ori or (0.,0.)),r)).as_matrix()
   V=V@M.T.astype('f')
  return V+np.array([x,y,z],'f')
 def ground_objects(self):
  for o in self.a.objects:
   name=o['name'];group=o['group'];code=o.get('code')
   if '环路与入口铺地'in name or '润园餐厅前 · 香樟树池'in name or '观景台 · 防滑石铺'in name or '东岸 · 下沉栈道'in name:
    T,K,_=self.tris(o,False)
    ok=upward(T)&np.isin(K,[KEYS.index(k)for k in ('Paver','Concrete','Marking','Road','Granite','StoneBorder','Tarmac','WetSlate','MossPaver')])
    yield T[ok],K[ok]
   elif name==GROUND or name[:3].isdigit() or group in ('site/停车区','street/步道细部') or '停车带'in name:
    T,K,_=self.tris(o,False)
    if name!=GROUND:
     ok=upward(T)
     if name[:3].isdigit():ok&=np.isin(K,[KEYS.index(k)for k in ('Paver','Concrete','Marking','Road','Line','StoneBorder','Edge','Tarmac')])
     T,K=T[ok],K[ok]
    yield T,K
   elif self.pitch(o):
    T,K,_=self.tris(o,False)
    keep=upward(T)&FLOOR_IDS[K]
    yield T[keep],K[keep]
  for k in PITCH:
   T,K,_=self.base(k)
   ok=upward(T)&FLOOR_IDS[K]&(T[:,:,2].mean(1)<.22)
   for p in self.ids[k]:yield self.transform(T[ok],p),K[ok]
 def pitch(self,o):
  return (o['group'].split('/')[0]in ('sport','back')) and ('田径场'in o['name']or '运动场'in o['name']or '场地'in o['name'])
 def structural(self,include_back=True):
  for o in self.a.objects:
   name=o['name'];group=o['group'];code=o.get('code')
   base=group.split('/')[0]
   if base in ('proto','future','proxy','plants') or name==GROUND or name[:3].isdigit() or '停车带'in name or '停车区'in group:continue
   if base=='back' and not (include_back and '城市水面'in group):continue
   if group.startswith('water/实拍推定'):continue
   T,K,U=self.tris(o)
   if self.pitch(o):
    keep=~FLOOR_IDS[K] | (T[:,:,2].max(1)-T[:,:,2].min(1)>.45)
    T,K,U=T[keep],K[keep],U[keep]
   if len(T):yield o,T,K,U
 def signs(self):
  with np.load(ROOT/'Source/geometry_signs.npz')as f:
   for i,item in enumerate(self.scene['texts']):
    key='p%d'%i
    if key not in f:continue
    T=f[key][f['t%d'%i]].reshape(-1,3,3)
    n=len(T)
    angle=math.radians(item['a']);N,A=raw_norm(T)
    T=T[((N@np.array([math.sin(angle),-math.cos(angle),0]))>.9985)&(A>5.e-7)]
    if not len(T):continue
    mat=KEYS.index(item['mat'])
    yield item['body'],T.astype('f'),np.full(len(T),mat,'u2')
def upward(T):
 n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
 return (np.abs(n[:,2])>.00001)&(np.abs(n[:,2])>np.linalg.norm(n[:,:2],axis=1)*1.4)
def raw_norm(T):
 N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
 mag=np.linalg.norm(N,axis=1)
 return N/np.maximum(mag[:,None],1.e-12),mag*.5
def write_ground_cache():
 scene=World()
 root=DEV/'surface'
 root.mkdir(exist_ok=True)
 rows=[]
 for j,(T,K)in enumerate(scene.ground_objects()):
  if len(K)==0:continue
  np.savez(root/f'g{j:03d}.npz',T=T,K=K)
  b=np.stack((T.min(axis=(0,1)),T.max(axis=(0,1))))
  rows.append([j,b.tolist()])
 (root/'index.json').write_text(json.dumps(rows))
 print('terrain layers',len(rows),'distinct materials',len(KEYS))
def draw_grounds(z,m,x0,y1,s):
 root=DEV/'surface';h,w=z.shape
 rect=json.loads((root/'index.json').read_text())
 base=max(rect,key=lambda p: (p[1][1][0]-p[1][0][0])*(p[1][1][1]-p[1][0][1]))
 top=np.full(z.shape,-99.,'f')
 for j,(b,c)in [base]+[p for p in rect if p!=base]:
  if b[0]>x0+w/s or b[1]>y1 or c[0]<x0 or c[1]<y1-h/s:continue
  with np.load(root/f'g{j:03d}.npz') as src:
   # Painted asphalt and plaza footprints survive the coarser
   # displacement triangulation even where slightly lower than the turf.
   draw(src['T'],src['K'],z if j==base[0] else top,m,x0,y1,s)
 np.maximum(top,z,out=z)
if __name__=='__main__':
 init();write_ground_cache()

