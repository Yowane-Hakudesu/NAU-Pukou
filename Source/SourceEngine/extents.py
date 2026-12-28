"""At three outer ponds clip the crossing triangles to the Source play area.
Keep the original full inside triangles and only add their exact complements."""
from ponds import *
from compile_models import Pool
def build():
 from day_materials import init_names
 init_names()
 scene=World()
 pool=Pool('wateredge',n=1)
 window=shp.box(E0-R/HU+.5,N0-R/HU+.5,E0+R/HU-.5,N0+R/HU-.5)
 for o in scene.a.objects:
  if o['group'].split('/')[0] not in ['water','back'] or not set(o['mats'])&WATER:continue
  T,K,_=scene.tris(o,False)
  wet=WET[K]
  if not wet.any():continue
  j=water_id(T[wet].mean((0,1)))
  if j not in (15,20,21):continue
  N,A=raw_norm(T)
  top=wet&(N[:,2]>.81)&(A>1.e-6)
  inside=(np.max(np.abs(T[:,:,:2]-ORIENT[:2]),axis=(1,2))<R/HU-.345)&(A>.00074)
  edges=shp.polygons(T[top&~inside,:,:2].astype('d'))
  trimmed=shp.intersection(shp.union_all(edges),window)
  pieces=shp.constrained_delaunay_triangles(trimmed)
  z=T[top,:,2].mean()
  xy=np.array([shp.get_coordinates(shp.orient_polygons(p))[:3] for p in pieces.geoms if p.area>.00015],'f')
  t=np.dstack([xy,np.full(xy.shape[:2],z,'f')])
  print('Water extension',j,round(float(trimmed.area),2),'m2',len(t),'faces',flush=True)
  v=xyz(t)
  a=(v.max((0,1))+v.min((0,1)))*.5
  n=np.zeros(t.shape,'f');n[:,:,2]=1
  q=np.concatenate([v-a,v[:,::-1]-a-[0.,0.,.345*HU]])
  u=np.concatenate([xy,xy[:,::-1]])/scale(j)
  name='wateredge_%02d'%j
  pool.send(name,q,np.concatenate([n,-n]),u,np.full(len(q),NAMES.index(stylename(j)),'i'))
  pool.instance(name,a,src=o['name'])
 from edge_woods import strip
 strip(pool,scene);strip(pool,scene,True)
 pool.done()
if __name__=='__main__':init();build()

