"""One sunlight field for the expanded campus. Work in the final Source
coordinate frame at 38.67 Hammer units per indoor metre. Use the production
geometry so moving a facade, railing or tree moves its shadow as well."""
from cfg import *
import campusmap, daylight,hashlib,re
from phys_qc import spmatrix
import terrain2
SUN=(daylight.SUN@rot(A)).astype('f')
CACHE=TMP/'rayworld'
CACHE.mkdir(exist_ok=True)
LEAVES=sorted(f.stem.encode()for f in ASSET.glob('*.vmt')if b'foliage'in f.read_bytes())
OMIT=(b'hidden',b'cg_',b'tx2_',b'n2_rill',b'ripple',b'lake',b'water_',b'glass_',b'rz_',b'lawn',b'caustic',b'foam')
def parse(name):
 # StudioMDL reads reversed triangles on a rotated basis and flips V.
 f=SMD/(name+'.smd')
 h=(name+'-'+str(f.stat().st_mtime_ns))
 out=CACHE/(h+'.npz')
 if out.is_file():
  with np.load(out)as c:return tuple(c[k]for k in ('t','n','uv','mat'))
 src=f.read_bytes().partition(b'\ntriangles\n')[2].partition(b'end\n')[0]
 mat=np.asarray(src.splitlines()[::4])
 src=re.sub(rb'(?m)^(?!0 )[^\n]+\n',b'',src)
 v=np.fromstring(src,sep=' ',dtype='f').reshape(-1,3,9)[:,::-1,:]
 assert len(mat)==len(v),name
 t=np.ascontiguousarray(v[:,:,[2,1,3]]);t[:,:,0]*=-1
 n=np.ascontiguousarray(v[:,:,[5,4,6]]);n[:,:,0]*=-1
 uv=np.ascontiguousarray(v[:,:,7:9])
 np.savez(out,t=t,n=n,uv=uv,mat=mat)
 return t,n,uv,mat
def gather():
 for pack in campusmap.resources():
  if pack['name']in ('sky','shell','border'):continue
  group=defaultdict(list)
  for item in pack['instances']:
   name=item['model']
   if name.startswith(('h2_','a2_desk','a2_lec','jn_desk','jn_bench','jn_pc','jn_lec','lx_furn','gym_ch','c2_table','jn_book')):continue
   group[name].append(item)
  count=0;leaf=0
  for name,inst in group.items():
   t,n,uv,mat=parse(name)
   keys,ids=np.unique(mat,return_inverse=True);ids=ids.ravel()
   labels=np.array([LEAVES.index(k)+1 if k in LEAVES else -1 if k.startswith(OMIT) else 0 for k in keys],'i2')[ids]
   # Retain bolts and rails, discard tiny paint fragments and markings.
   cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
   valid=np.sum(cross*cross,axis=1)>.041
   ix=(labels==0)&valid
   it=(labels>0)&valid
   if not ix.any()and not it.any():continue
   for item in inst:
    basis=spmatrix(item).astype('f')/M
    origin=np.asarray(item['origin'],'f')/M
    if ix.any():
     T=t[ix]@basis+origin
     keep=T[:,:,2].max(1)>-1.814
     # Retain the broad dome / slab / walls, avoid interior trim.
     if name.startswith(('lx_inside','jn_bay','a2_bay','jn_labs','gym_play')):
      keep&=np.sum(cross[ix]**2,axis=1)>7400.
     T=T[keep]
     count+=len(T)
     if len(T):yield (T,None,None)
    if it.any():
     L=t[it]@basis+origin
     leaf+=len(L)
     yield (L,uv[it],labels[it]-1)
  if '--quiet'not in sys.argv:print('Casters',pack['name'],count,leaf,years(),flush=True)
def cache():
 sha=hashlib.sha256()
 sha.update(Path(__file__).read_bytes())
 for pack in campusmap.PACKS:
  if pack not in ('sky','shell','border'):sha.update((BUILDS/(pack+'.json')).read_bytes())
 sha.update(str(LEAVES).encode())
 return CACHE/(sha.hexdigest()[:17]+'.npz')
def ground_mesh():
 a=np.arange(-R,R+1,terrain2.STEP,dtype='f')
 v=np.stack([*np.meshgrid(a,a),terrain2.field()-.48],-1)/M
 p,q,s,t=[w.reshape(-1,3)for w in (v[:-1,:-1],v[:-1,1:],v[1:,1:],v[1:,:-1])]
 mask=((np.arange(len(a)-1)[:,None]+np.arange(len(a)-1))%2).ravel()==0
 return np.concatenate([np.stack([x[use],y[use],z[use]],1) for x,y,z,use in [(p,q,s,mask),(p,s,t,mask),(p,q,t,~mask),(q,s,t,~mask)]])
def build():
 f=cache()
 if not f.is_file()or '--new'in sys.argv:
  trees=[];tex=[];mats=[];geo=[]
  for t,uv,k in gather():
   if k is None:geo.append(t)
   else:trees.append(t);tex.append(uv);mats.append(k)
  v,q,m=(np.concatenate(x)for x in (trees,tex,mats))
  del trees,tex,mats
  q[:,:,1]=1.-q[:,:,1]
  q[:,1:]-=q[:,0,None]
  t=np.concatenate(geo)
  del geo
  target=f.with_suffix('.tmp')
  with target.open('wb')as handle:np.savez(handle,T=t,V=v,U=q,K=m)
  target.replace(f)
 else:
  with np.load(f)as x:t,v,q,m=(x[k]for k in ('T','V','U','K'))
 print('Ray scene',len(t),'opaque and',len(v),'leaf triangles',f.name,flush=True)
 return t,v,q,m
class Rays:
 def __init__(self,t):
  self.s=daylight.rtcore_scene.EmbreeScene()
  self.data=daylight.TriangleMesh(self.s,np.ascontiguousarray(t,'f'))
  self.dist(np.zeros((1,3),'f'),SUN)
 def dist(self,p,d,r=128.,detail=0):
  if len(p)==0:return np.zeros(0,'f')
  return self.s.run(np.ascontiguousarray(p,'f'),np.ascontiguousarray(np.broadcast_to(d,p.shape),'f'),dists=np.full(len(p),r,'f'),query='INTERSECT'if detail else 'DISTANCE',output=detail)
def leaves():
 # Pack the actual alpha silhouettes for barycentric lookup on the cards.
 dim=[];off=[];atlas=[];lim=[];n=0
 for nm in LEAVES:
  data=(ASSET/(nm.decode()+'.vtf')).read_bytes()
  w,h=struct.unpack_from('<HH',data,16)
  assert w==h and struct.unpack_from('<i',data,52)[0]==0
  cut=re.search(rb'\$alphatestreference"\s+"([.0-9]+)"',(ASSET/(nm.decode()+'.vmt')).read_bytes())
  alpha=np.frombuffer(data[-w*h*4:],dtype='B')[3::4]
  lim.append(255.*float(cut.group(1))if cut else 82.)
  dim.append(w);off.append(n);n+=len(alpha);atlas.append(alpha)
 return np.concatenate(atlas),np.array(dim,'i'),np.array(off,'i'),np.array(lim,'f')
class Scene:
 def __init__(self):
  t,v,self.uv,self.labels=build()
  self.body=Rays(np.concatenate([t,ground_mesh()]))
  del t
  self.trees=Rays(v)
  del v
  self.alpha,self.width,self.off,self.cut=leaves()
  print('Daylight BVH built',years(),SUN,flush=True)
 def through(self,p,d=SUN,reach=62.,steps=4):
  z=np.full(len(p),reach,'f')
  idx=np.arange(len(p),dtype='i')
  # Continue through the gaps between individual leaves. No opaque
  # rectangles for crossed cards, including the horizontal crown polygons.
  shift=np.zeros(len(p),'f')
  for i in range(steps):
   if not len(idx):break
   info=self.trees.dist(p[idx]+shift[idx,None]*d,d,reach,1)
   hit=info['primID']>=0
   idx=idx[hit]
   if not len(idx):break
   j=info['primID'][hit]
   depth=info['tfar'][hit]+shift[idx]
   uv=self.uv[j]
   s=uv[:,0]+uv[:,1]*info['u'][hit,None]+uv[:,2]*info['v'][hit,None]
   k=self.labels[j];w=self.width[k]
   xy=(s*w[:,None]).astype('i')&(w[:,None]-1)
   alpha=self.alpha[self.off[k]+xy[:,1]*w+xy[:,0]]
   cover=alpha>=self.cut[k]
   z[idx[cover]]=np.minimum(depth[cover],reach)
   idx=idx[~cover]
   shift[idx]=depth[~cover]+.008
  return z
if __name__=='__main__':
 s=Scene()
 p=np.random.default_rng(23).uniform(-227.,227.,(161072,3)).astype('f')
 p[:,2]=terrain2.ground(p[:,:2]*M)/M+.036
 for fun in [s.body.dist,s.through]:
  t=time.time();v=fun(p,SUN)
  print('Timing',fun.__name__,round(time.time()-t,3),(v<55).mean(),v.min())
