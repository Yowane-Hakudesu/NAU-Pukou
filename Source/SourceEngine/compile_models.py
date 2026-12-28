"""Generate the model tiles in a separate gameinfo root. No stock game models."""
from model_materials import *
import re,concurrent.futures as futures
from collections import defaultdict
LIMIT=int(os.environ.get('NAU_PROP_SIZE','9400'))
def check_geometry(name,P,limit=.28):
 # Read positions back from the compiled VVD rather than trusting QC axes.
 f=(MODELS/(name+'.vvd')).read_bytes()
 tag,version,crc,lods,n=struct.unpack_from('<4s4I',f)
 assert tag==b'IDSV' and version==4 and n<65536 and n>0
 start=struct.unpack_from('<I',f,56)[0]
 v=np.frombuffer(f,'<f4',n*12,start).reshape(-1,12)[:,4:7]
 x=P.reshape(-1,3)
 diff=max(np.max(np.abs(x.min(0)-v.min(0))),np.max(np.abs(x.max(0)-v.max(0))))
 assert diff<limit,(name,diff)
 return n,round(float(diff),5)
def studio(name,T,N,U,id,mats=NAMES):
 SMD.mkdir(parents=True,exist_ok=True)
 src=SMD/(name+'.smd')
 old=src.read_bytes() if src.is_file() and (MODELS/(name+'.dx90.vtx')).is_file() else None
 from support_bounds import expand
 T,N,U,id=expand(name,T,N,U,id,mats)
 writesmd(src,T,N,U,id,mats)
 if old and src.read_bytes()==old and not os.environ.get('RECOMPILE'):
  n,d=check_geometry(name,T)
  return dict(name=name,triangles=len(T),vertices=n,drift_hu=d,seconds=0.,reuse=True)
 qc=SMD/(name+'.qc')
 qc.write_text(f'''$modelname "nau/{name}.mdl"
$body "main" "{name}.smd"
$staticprop
$surfaceprop "concrete"
$cdmaterials "nau/"
$sequence idle "{name}.smd" fps 1
''',encoding='ascii')
 out,status,dt=call('studiomdl',qc,cwd=SMD,log='compile_'+name,timeout=240,must=False)
 if status or 'completed "' not in out.lower():
  raise RuntimeError(name+' studio error '+str(status)+'\n'+out[-880:])
 n,d=check_geometry(name,T)
 return dict(name=name,triangles=len(T),vertices=n,drift_hu=d,seconds=round(dt,2))
class Pool:
 """Gather sparse details into frustum-cullable parts. Identical props share MDLs."""
 def __init__(self,key,n=2):
  self.key=key;self.count=0
  self.queue=defaultdict(list);self.sizes=Counter()
  self.pending=[];self.records=[];self.instances=[]
  self.worker=futures.ThreadPoolExecutor(n)
 def send(self,name,T,N,U,J):
  assert len(T)>0 and len(J)==len(T)
  ids=np.flatnonzero(J>=0)
  assert len(ids),name
  ids=ids[np.argsort(J[ids],kind='stable')]
  if len(self.pending)>=3:self.collect()
  self.pending.append(self.worker.submit(studio,name,T[ids],N[ids],U[ids],J[ids]))
 def collect(self):
  prop=self.pending.pop(0).result()
  self.records.append(prop)
  if len(self.records)%24==1:print(self.key,len(self.records),prop,flush=True)
 def instance(self,n,pos,yaw=0,fade=0,shadow=False,src=''):
  self.instances.append(dict(model=n,origin=np.round(pos,4).tolist(),yaw=round(float(yaw),4),fade=fade,shadow=shadow,source=src))
 def add(self,T,K,U,kind='shell',fade=0,cell=136,label='',clip=True):
  if not len(T):return
  N,A=raw_norm(T)
  if kind=='detail':minimum=.00000032
  elif kind=='sign':minimum=.000002
  elif kind=='tree':minimum=.00012
  elif kind=='street':minimum=.00044
  else:minimum=.00074
  sun=os.getenv('NAU_USE_SUN','0')=='1' and kind in ('shell','street')
  if sun:
   import day_materials as dm
   ident=dm.key(T,K);ds=dm.read(T,K)
  okay=A>minimum
  if sun:okay|=(K==KEYS.index('OldGranite'))&(A>.0000001)
  if label.startswith(('归来 · ','三旗台 · ','亲水木台 · ','润泽广场 · 灰岩')):okay|=A>.00000002
  if clip:
   q=T[:,:,:2]-ORIENT[:2]
   okay&=np.max(np.abs(q),axis=(1,2))<R/HU-.345
  if not okay.any():return
  if U is None:U=np.zeros((len(T),3,2),'f')
  if not okay.all():T,K,U,N,A=T[okay],K[okay],U[okay],N[okay],A[okay]
  u,j=materialize(T,K,U,N,A,kind)
  if sun:u,j=dm.assign(ident,okay,T,K,U,N,A,kind,u,j,ds)
  # Keep actual inside geometry visible behind panes. The glass frames,
  # furniture and mullions remain in the native map.
  if kind=='shell':j[K==KEYS.index("ClearStudy")]=-1
  if kind=='sign':T=T+N[:,None,:]*.0055
  # Keep complete building masses visible during flight. Fine detailing,
  # gutters, downspouts etc. fade only in the far distance.
  if kind=='shell' and not fade:
   maxd=np.ptp(T,axis=1).max(axis=1)
   close=(A<.113)&(maxd<2.4)&~WET[K]&~SHINY[K]
   fade=np.where(close,334,0)
  # Stable bins in ENU, independent of how study scenes are loaded.
  x,y,z=T.mean(1).T
  col=np.floor(x/cell+.5).astype('i')+48;row=np.floor(y/cell+.5).astype('i')+48
  keys=(col+128*row).astype('int64')*1000+fade
  order=np.argsort(keys,kind='stable');keys=keys[order]
  breaks=np.flatnonzero(keys[1:]!=keys[:-1])+1
  for ids in np.split(order,breaks):
   cellid=int((col[ids[0]]+row[ids[0]]*128)*1000)+(int(fade[ids[0]])if isinstance(fade,np.ndarray)else int(fade))
   ti=T[ids];ni=N[ids];ui=u[ids];ji=j[ids]
   bucket=(cellid,cell)
   self.queue[bucket].append((ti,ni,ui,ji,label))
   self.sizes[bucket]+=len(ids)
   while self.sizes[bucket]>=LIMIT:self.flush(bucket,tail=False)
 def flush(self,key,tail=True):
  batch=self.queue[key];fade=int(key[0]%1000)
  if not batch:return
  label=' '.join(dict.fromkeys(a[-1]for a in batch))
  T,N,U,J=[np.concatenate(k) for k in zip(*[b[:4]for b in batch])]
  batch.clear();self.sizes[key]=0
  if tail:
   bins=np.array_split(np.arange(len(T)),(len(T)+LIMIT-1)//LIMIT)
  else:bins=[np.arange(LIMIT)]
  for ix in bins:
   if not len(ix):continue
   self.count+=1
   name=f'{self.key}_{self.count:04d}'
   pos=xyz(T[ix].astype('d'))
   normals=N[ix];uv=U[ix];materials=J[ix]
   if np.ptp(pos[:,:,2])<.005 and all(m in (2,3) or (m>=0 and NAMES[m].startswith('basin_')) for m in np.unique(materials)):
    # A duplicate underside just below the surface closes the support volume
    # for VRAD's static model hull. No solid flag and no swimming collision.
    lower=pos[:,::-1].copy();lower[:,:,2]-=.345*HU
    pos=np.concatenate([pos,lower])
    normals=np.concatenate([normals,-normals])
    uv=np.concatenate([uv,uv[:,::-1]])
    materials=np.concatenate([materials,materials])
   anchor=np.round((pos.min(axis=(0,1))+pos.max(axis=(0,1)))*.5,3)
   # Garry's Mod draws the thin central flag from either side. Carry the
   # gold stars around the fabric, preserving the same static prop origin.
   if self.key=='campus' and '三旗台' in label:
    star=(materials==0)&(np.floor((1.-uv[:,0,1])*SLOTS)==KEYS.index('PetalGold'))
    x,y,h=pos.mean(1).T
    star&=(h>12*HU)&(x>(184-E0)*HU)&(y<(-176-N0)*HU)
    if star.any():
     print('Back print',name,int(star.sum()),flush=True)
     offset=np.array([-.032*.70710678,.032*.70710678,0.])*HU
     pos=np.concatenate((pos,pos[star,::-1]+offset))
     normals=np.concatenate((normals,-normals[star]))
     uv=np.concatenate((uv,uv[star,::-1]))
     materials=np.concatenate((materials,materials[star]))
    if os.getenv('NAU_USE_SUN')=='1':
     import silk
     remaining=silk.extract(pos,normals,uv,materials)
     if remaining is not None:
      assert remaining.any(),name
      pos,normals,uv,materials=(q[remaining]for q in (pos,normals,uv,materials))
   self.send(name,(pos-anchor).astype('f'),np.repeat(normals[:,None,:],3,axis=1),uv,materials)
   self.instance(name,anchor,fade=fade,src=label[:160])
  if not tail and len(T)>LIMIT:
   self.queue[key].append((T[LIMIT:],N[LIMIT:],U[LIMIT:],J[LIMIT:],label))
   self.sizes[key]=len(T)-LIMIT
 def done(self):
  for key in list(self.queue):self.flush(key)
  while self.pending:self.collect()
  self.worker.shutdown()
  save_pack(self.key,self.records,self.instances)
def save_pack(key,records,instances):
 out=dict(pack=key,models=records,count=len(records),instances=instances,placements=len(instances),tris=sum(i['triangles'] for i in records))
 (DEV/('set_'+key+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')
 print(key,'unique',len(records),'drawn',len(instances),'tri',out['tris'],'max err',max((r['drift_hu']for r in records),default=0),flush=True)
def solids(subset):
 scene=World()
 pool=Pool(subset)
 for o,T,K,U in scene.structural():
  k=o['group'].split('/')[0]
  if subset=='core' and k!='library':continue
  if subset=='campus' and k=='library':continue
  if k=='street'and '小白猫'in o['name']:
   # keep a little white cat, skip the tessellated fur shell at long range
   pool.add(T,K,U,'street',68,118,o['name']);continue
  if k=='site' and '剖竹片'in o['name']:
   pool.add(T,K,U,'street',172,92,o['name']);continue
  pool.add(T,K,U,'shell',0,144,o['name'])
 pool.done()
 if subset=='campus' and os.getenv('NAU_USE_SUN')=='1':
  import silk
  silk.build()
def details():
 scene=World()
 pool=Pool('detail')
 for o in scene.a.objects:
  name=o['name']
  if '小黄鸟' in name:threshold=.00074
  elif '小白猫' in name:threshold=.00044
  elif '晚归' in name:threshold=.00074
  else:continue
  T,K,U=scene.tris(o)
  N,A=raw_norm(T)
  ix=(A<=threshold)&(K!=KEYS.index('ClearStudy'))
  pool.add(T[ix],K[ix],U[ix],'detail',48,112,name)
 pool.done()
def signs():
 scene=World();pool=Pool('sign')
 for name,T,K in scene.signs():
  pool.add(T,K,None,'sign',224,238,name)
 pool.done()
if __name__=='__main__':
 init()
 for key in sys.argv[1:]:
  if key in ('core','campus'):solids(key)
  elif key=='sign':signs()
  elif key=='detail':details()

