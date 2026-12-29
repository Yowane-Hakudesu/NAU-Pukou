"""Local Source compile support. VPhysics pieces are independent convex
primitives, with shared positions and rotations from the same scene frames."""
from cfg import *
from concurrent.futures import ThreadPoolExecutor
import pickle,re,hashlib,detaillevels
from scipy.spatial import ConvexHull
from functools import lru_cache
BLANK=b'hidden'
MAXTRIS=12600
MAXCOL=54
FACES=np.asarray([[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
TRI=FACES[:,[0,1,2,0,2,3]].reshape(-1,3)
CORNERS=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],'d')*.5
def boxpts(x,y,z,w,d,h,yaw=0):
 pts=CORNERS*[w,d,h]
 if yaw:pts=pts@rot(yaw)
 return pts+V(x,y,z+h*.5)
def extrusion(loop,z1,z2):
 q=np.asarray(loop)
 return np.vstack([np.c_[q,np.broadcast_to(z,(len(q),))] for z in (z1,z2)])
def hull_faces(q):
 if len(q)==8:
  # All corners are accepted even when the upper plane is pitched.
  t=q[TRI]
 else:
  h=ConvexHull(q)
  t=q[h.simplices]
 mid=q.mean(0)
 flip=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])*(t[:,0]-mid)).sum(1)<0
 t[flip]=t[flip,::-1]
 return t
def view_bounds(T,lo=None,hi=None):
 if lo is None:lo=T.min((0,1));hi=T.max((0,1))
 d=hi-lo;center=(hi+lo)*.5
 p=CORNER=CORNERS*np.maximum(d+.24,.5)+center
 xyz=p[:,None,:]+np.array([[0.,0.,0.],[.046,0.,0.],[0.,.046,0.]])[None,:,:]*(-2*CORNERS[:,None,:])
 return xyz
def xyz_normals(t):
 n,a=raw_norm(t)
 return np.repeat(n[:,None,:],3,1)
def append_hidden(T,N,U,J,ext=None):
 if ext is None:q=view_bounds(T)
 else:q=view_bounds(T,*ext)
 return tuple(np.concatenate(v) for v in zip((T,N,U,J),(q,xyz_normals(q),np.zeros((8,3,2),'f'),np.array([BLANK]*8))))
def write_part(name,T,N,U,J,hulls=(),surface='concrete',ext=None):
 # Bounds are independent of UV seams. A broad shell has extra transparent
 # registration faces at its real extrema to avoid flat VRAD hull slivers.
 if not len(T):
  q=np.concatenate(hulls);T=view_bounds(q[None]);N=xyz_normals(T);U=np.zeros((len(T),3,2),'f');J=np.array([BLANK]*len(T))
 elif ext is not None or not hulls:
  T,N,U,J=append_hidden(T,N,U,J,ext)
  guarded={'n2_campus_%04d'%i for i in [51,53,54,64,81,111,134,156,162,216,117]}
  if name in guarded or any(k.startswith(b'basin_')for k in np.unique(J)) or name.startswith(('n2_sign_','lx_','a2_','gym_','c2_','sup_','jn_')):
   reg=[(T,N,U,J)]
   for mat in np.unique(J):
    if mat==BLANK:continue
    mask=J==mat
    if not mask.any():continue
    q=view_bounds(T[mask])
    reg.append((q,xyz_normals(q),np.tile(U[mask][:1],(8,1,1)),np.repeat(mat,8)))
   T,N,U,J=(np.concatenate(v)for v in zip(*reg))
 assert len(T)<21400 and len(T)==len(N)==len(U)==len(J),(name,len(T))
 ident=hashlib.blake2s()
 for k in [T,N,U,J,*hulls]:ident.update(np.ascontiguousarray(k).tobytes())
 ident.update(('rev2h'+surface).encode())
 lod=detaillevels.rules(name,len(T))
 if lod:ident.update(('MIP1'+str(lod)).encode('ascii'))
 signature=ident.hexdigest()
 sigfile=SMD/(name+'.json')
 want=['mdl','vvd','dx80.vtx','dx90.vtx']+(['phy'] if hulls else [])
 if sigfile.is_file() and all((MODEL/(name+'.'+ext)).is_file() for ext in want):
  st=js(sigfile)
  if st.get('hash')==signature:return st
 sigfile.unlink(missing_ok=True)
 mats,ids=np.unique(J,return_inverse=True);ids=ids.ravel()
 order=np.argsort(ids,kind='stable')
 assert len(mats)<64,(name,mats)
 writesmd(SMD/(name+'.smd'),T[order],N[order],U[order],ids[order],[k.decode()for k in mats])
 qc=SMD/(name+'.qc')
 text=f'''$modelname "nau/{name}.mdl"
$body "main" "{name}.smd"
$staticprop
$surfaceprop "{surface}"
$cdmaterials "nau/"
$sequence idle "{name}.smd" fps 1
'''
 if lod:text+=detaillevels.generate(name,lod,T,N,U,J,ids,order,mats)
 if hulls:
  # All collision-model triangles share just one surface. Avoid welding
  # disconnected adjacent pieces through exactly coincident vertices.
  tris=[]
  for i,q in enumerate(hulls):
   o=q.mean(0)
   diff=q-o
   delta=(.038+.00044*i)/max(.3,np.abs(diff).max())
   t=hull_faces(q-diff*delta)
   tris.append(t)
  p=np.concatenate(tris)
  assert np.isfinite(p).all()
  writesmd(SMD/(name+'_phys.smd'),p,np.broadcast_to([0.,0.,1.],p.shape),np.zeros((len(p),3,2)),np.zeros(len(p),'i'),['ramp'])
  text+=f'''$collisionmodel "{name}_phys.smd"
{{
 $mass 180
 $concave
 $maxconvexpieces 96
}}
'''
 qc.write_text(text,encoding='ascii')
 out,status,dt=bc.call('studiomdl',qc,cwd=SMD,log='mdl_'+name,must=False)
 if status or 'completed "'not in out.lower() or any(not (MODEL/(name+'.'+ext)).is_file()for ext in want):
  raise RuntimeError(f'{name} {status}\n'+out[-1100:])
 flags=[s for s in out.splitlines() if any(x in s.lower()for x in ['warning','error','degenerate','too many','invalid','dropped '])]
 if hulls:
  m=re.search(r'Model has (\d+) convex sub-parts',out)
  got=int(m[1])if m else 1
  if got!=len(hulls) or 'Collision model completed.' not in out:
   raise ArithmeticError(f'{name} physics wrote {got}/{len(hulls)} '+out[:970])
 b=(MODEL/(name+'.vvd')).read_bytes();n=struct.unpack_from('<I',b,16)[0];s=struct.unpack_from('<I',b,56)[0]
 assert 0<n<65536,(name,n)
 if lod:
  cnt=struct.unpack_from('<I',b,12)[0]
  assert cnt==len(lod)+1,(name,cnt,out[-600:])
 xyz=np.frombuffer(b,dtype='<f4',count=n*12,offset=s).reshape(-1,12)[:,4:7]
 delta=float(np.max(np.abs(np.stack([T.min((0,1))-xyz.min(0),T.max((0,1))-xyz.max(0)]))))
 assert delta<.5,(name,delta)
 st=dict(name=name,verts=n,faces=len(T),pieces=len(hulls),hash=signature,err=round(delta,4),flags=flags)
 writejs(sigfile,st)
 return st
class Pack:
 def __init__(self,name,workers=3):
  self.name=name;self.workers=ThreadPoolExecutor(max_workers=workers)
  self.records=[];self.todo=[];self.instances=[];self.volumes=[];self.extra=[];self.lights=[];self.qa=[]
 def submit(self,n,T,N,U,J,hulls=(),surface='concrete',ext=None):
  if len(self.todo)>=7:self.collect()
  self.todo.append(self.workers.submit(write_part,n,T,N,U,J,hulls,surface,ext))
 def collect(self):
  v=self.todo.pop(0).result()
  if len(self.records)%36==0:print(years(),self.name,len(self.records),v['name'],v['faces'],'tri',v['pieces'],'hulls',flush=True)
  self.records.append(v)
 def place(self,name,origin,yaw=0,pitch=0,roll=0,fade=0,solid=False,src=''):
  self.instances.append(dict(model=name,origin=np.round(origin,4),yaw=round(float(yaw),5),pitch=round(float(pitch),5),roll=round(float(roll),5),fade=int(fade),solid=6 if solid else 0,src=src))
 def addworld(self,n,T,N,U,J,hulls=(),fade=0,surface='concrete',src=''):
  if not len(T) and not hulls:return
  pts=[]
  if len(T):pts=[T.min((0,1)),T.max((0,1))]
  if hulls:
   q=np.concatenate(hulls);pts.extend([q.min(0),q.max(0)])
  lo=np.min(pts,axis=0);hi=np.max(pts,axis=0)
  anchor=np.round(.5*(lo+hi),3)
  assert np.all(np.abs(anchor)<16300),(n,anchor)
  self.submit(n,(T-anchor).astype('f'),N,U,J,[a-anchor for a in hulls],surface,(lo-anchor,hi-anchor) if hulls else None)
  self.place(n,anchor,fade=fade,solid=bool(hulls),src=src)
 def collisions(self,hulls,tag='objects',surface='concrete',limit=MAXCOL,step=1580):
  bins=defaultdict(list)
  for pts in hulls:
   if not len(pts):continue
   if pts.shape[1]!=3 or not np.isfinite(pts).all():raise ValueError(str(pts))
   if not inside(pts).all():continue
   low=pts.min(0);high=pts.max(0)
   if min(high-low)<.05:continue
   bins[tuple(np.floor((low+high)*.5/step).astype('i'))].append(pts)
  num=0
  for key,data in sorted(bins.items()):
   # Interleave shapes spatially to avoid shared mesh corners.
   bins2=[]
   for q in data:
    for a,b in bins2:
     if len(a)==limit:continue
     ids={tuple(v)for v in (np.rint(q*2)).astype('i').tolist()}
     if ids&b:continue
     a.append(q);b.update(ids);break
    else:bins2.append(([q],{tuple(v)for v in np.rint(q*2).astype('i').tolist()}))
   for shapes,_ in bins2:
    num+=1;name=f'h2_{self.name}_{tag}_{num:04}'
    blank=np.empty((0,3,3),'f')
    self.addworld(name,blank,blank,blank[:,:,:2],np.array([],dtype='S1'),shapes,0,surface,tag)
   self.volumes.extend((tag,q)for q in data)
  print('Collision',self.name,tag,num,'models',sum(map(len,bins.values())),'convex pieces',flush=True)
 def save(self):
  while self.todo:self.collect()
  self.workers.shutdown()
  file=dict(name=self.name,models=self.records,instances=self.instances,lights=self.lights,extra=self.extra,qa=self.qa)
  writejs(BUILDS/(self.name+'.json'),file)
  if self.volumes:
   with open(TMP/(self.name+'_phys.bin'),'wb')as f:pickle.dump(self.volumes,f,protocol=4)
  warn=Counter(k[:76]for r in self.records for k in r['flags'])
  print('Built',self.name,len(self.instances),'MDLs',len(self.records),'tris',sum(r['faces']for r in self.records),'pieces',sum(r['pieces']for r in self.records),'warnings',warn.most_common(5),flush=True)
  return file
def base():
 # Single fresh staging game. No files in the installed addon are used as a destination.
 for f in (ORIGINAL/'materials').rglob('*'):
  if not f.is_file()or f.stem.startswith('ground')or f.stem in ['seal_blue','seal_blue_back']:continue
  d=STAGE/f.relative_to(ORIGINAL)
  if d.exists():continue
  d.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,d)
 vmt(ASSET/'hidden','UnlitGeneric',{'$basetexture':'nau/zero','$model':1,'$alphatest':1,'$alphatestreference':'.99','$nocull':1,'$nodraw':1})
if __name__=='__main__':
 base()
 if '--test' in sys.argv:
  p=Pack('test')
  p.collisions([boxpts((j%10)*72+30,60+(j//10)*72,0,39,55,70+(j%2)*110,j%10)for j in range(54)])
  p.save()
