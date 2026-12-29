"""Match the prior edition's baked UVs to source objects. Retain unique texels and shadows during reblocking."""
from cfg import *
from scipy.spatial import cKDTree
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from mesh_data import upward
from io import BytesIO
ORIG=TMP/'old'
def record(k):return js(DEV/f'set_{k}.json')
def loadraw(name,raw=False):
 path=DEV/'sandbox_smd'/(name+'.smd')
 if not path.is_file() or raw:path=DEV/'smd'/(name+'.smd')
 lines=path.read_bytes().splitlines()[9:-1]
 assert len(lines)%4==0 and len(lines)>0,name
 mats=np.array(lines[::4])
 del lines[::4]
 n=len(mats)
 v=np.loadtxt(BytesIO(b'\n'.join(lines)),dtype='f',ndmin=2).reshape(n,3,9)[:,::-1]
 return np.stack([-v[:,:,2],v[:,:,1],v[:,:,3]],-1),np.stack([-v[:,:,5],v[:,:,4],v[:,:,6]],-1),v[:,:,7:9].copy(),mats
@lru_cache(None)
def ids(mode='campus'):
 w=World()
 groups=[]
 keys=[]
 cents=[]
 for o in w.a.objects:
  idx=int(Path(o['mesh']).stem)
  if mode=='core' and idx>=16:break
  if mode=='campus' and (idx<16 or o['group'].split('/')[0] in ['proto','future','back','plants'] or idx==201 or o['name'][:3].isdigit()):continue
  if mode=='sign':break
  T,K,_=w.tris(o,False)
  cents.append(T.mean(1));keys.append(K);groups.append(np.full(len(K),idx,'u2'))
 if mode=='sign':
  for j,(label,T,K) in enumerate(w.signs()):
   k=next(i for i,t in enumerate(w.scene['texts'])if t['body']==label)
   N,A=raw_norm(T)
   cents.append(T.mean(1)+N*.0055);keys.append(K);groups.append(np.full(len(K),k,'u2'))
 return cKDTree(np.concatenate(cents)),np.concatenate(groups),np.concatenate(keys)
def source(r,k):
 name=r['model'];path=ORIG/(name+'.npz')
 if path.exists():return
 T,N,U,J=loadraw(name);pos=np.asarray(r['origin'])
 if k not in ('sky','local'):T=(T+pos.astype('f'))/16.+OLD.astype('f')
 if k in ('campus','core','sign'):
  tree,g,b=ids(k)
  d,i=tree.query(T.mean(1))
  G=g[i];B=b[i]
  mask=d>.09
  if mask.any():G[mask]=65535
 else:G=B=np.zeros(len(T),'u2')
 np.savez(path,T=T,N=N,U=U,J=J,G=G,B=B)
def cache():
 ORIG.mkdir(exist_ok=True)
 for key in ['campus','core','sign','detail','props','grove','garden','border','sky','wateredge']:
  groups={r['model']:r for r in record(key)['instances']}
  if key in ('campus','core','sign') and not all((ORIG/(name+'.npz')).exists()for name in groups):ids(key)
  print('Saving',key,len(groups),years(),flush=True)
  with ThreadPoolExecutor(max_workers=3)as pool:
   list(pool.map(lambda r:source(r,'local' if r['model'].startswith('prop_')else key),groups.values()))
  ids.cache_clear()
def load(name):
 with np.load(ORIG/(name+'.npz')) as f:
  return tuple(f[k]for k in ['T','N','U','J','G','B'])
def yield_mesh(pack):
 seen=set()
 for r in record(pack)['instances']:
  n=r['model']
  if n in seen:continue
  seen.add(n)
  yield r,load(n)
def stats():
 for k in ['campus','core','sign']:
  res=defaultdict(Counter)
  for r,(T,N,U,J,G,B)in yield_mesh(k):
   for i in np.unique(G):
    res[int(i)].update(J[G==i])
  writejs(TMP/f'{k}_stats.json',{i:{m.decode():v for m,v in c.items()}for i,c in res.items()})
  print(k,len(res),sum(sum(c.values()) for c in res.values()),'orphan',sum(res[65535].values()))
if __name__=='__main__':
 cache();stats()
