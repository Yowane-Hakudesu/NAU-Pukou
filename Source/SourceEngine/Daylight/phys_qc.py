"""Map the actual convex pieces from the most recent StudioMDL inputs into the
BSP's static-prop coordinates. Produce a stream of lines for an in-engine
test. These vectors are only used during QA, never included in the addon."""
from campusmap import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from functools import lru_cache
from hashlib import sha256
import re
def spmatrix(item):
 r,p,y=np.radians([item.get('roll',0),item.get('pitch',0),item['yaw']])
 a=V(1,0,0)
 return (np.array([[1,0,0],[0,cos(r),sin(r)],[0,-sin(r),cos(r)]])@
         np.array([[cos(p),0,-sin(p)],[0,1,0],[sin(p),0,cos(p)]])@
         rot(degrees(y)))
def author(name):
 src=(SMD/(name+'_phys.smd')).read_bytes().partition(b'\ntriangles\n')[2].partition(b'end\n')[0]
 # VPhysics hulls are the disconnected components, using the same quantized
 # corner positions read by studiomdl. The model builder rejects merged hulls.
 f=np.fromstring(src.replace(b'ramp\n',b' '),sep=' ',dtype='f').reshape(-1,9)
 v=np.ascontiguousarray(f[:,[2,1,3]]*np.array([-1.,1.,1.],'f'))
 v[v==0]=0.
 r,ix=np.unique(v.view('V12').ravel(),return_inverse=True)
 q=r.view('f').reshape(-1,3)
 edges=ix.reshape(-1,3);a=edges.ravel();b=edges[:,[1,2,0]].ravel()
 graph=coo_matrix((np.ones(len(a),'B'),(a,b)),shape=(len(q),len(q))).tocsr()
 n,c=connected_components(graph,directed=False)
 centers=np.c_[tuple(np.bincount(c,weights=col)for col in q.T)]/np.bincount(c)[:,None]
 return centers
def coordinates():
 cache=TMP/'convex_centres'
 cache.mkdir(exist_ok=True)
 out=[]
 meta=[]
 families=list(resources(False))
 rows={o['name']:o for f in families for o in f['models']}
 for family in families:
  loc={};ct=0
  for j,r in enumerate(family['instances']):
   if not r['solid']:continue
   name=r['model'];m=rows[name]
   if name not in loc:
    f=cache/(m['hash'][:24]+'.npy')
    if f.exists():a=np.load(f)
    else:
     a=author(name)
     np.save(f,a)
    if len(a)!=m['pieces']:raise RuntimeError(f'{name} {len(a)} / {m["pieces"]}')
    loc[name]=a
   pt=loc[name]@spmatrix(r)+r['origin']
   size=len(pt)
   out.append(pt)
   meta.extend([[family['name'],j,name,k]for k in range(size)])
   ct+=size
  if ct:print(years(),family['name'],len(loc),ct,flush=True)
 c=np.concatenate(out)
 assert len(meta)==len(c) and np.isfinite(c).all()
 return c,meta
def test_points():
 c,m=coordinates()
 d=np.tile([0.,0.,.267],(len(c),1))
 return np.c_[c,c+d],m
def write(label='bodies'):
 a,b=test_points()
 save(label,a,b)
def save(label,a,b):
 assert len(b)==a.shape[0]and a.shape[1]==6
 a=a.astype('<f4');a.tofile(TEST/(label+'.bin'))
 writejs(TEST/(label+'.json'),b)
 print('Test segment count',len(b),'bytes',a.nbytes)
def read(run,label='bodies'):
 src=HERE/('qa'+run)/'proberesults.txt'
 dat=src.read_text('utf8').splitlines()
 count=int(dat[-1].split()[1])
 v=np.fromfile(TEST/(label+'.bin'),'<f4').reshape(-1,6)
 r=js(TEST/(label+'.json'))
 rows=[int(x)-1 for x in dat[:-1] if x and x[0].isdigit()]
 assert count==len(v)==len(r)
 print(count,'tested,',len(rows),'misses')
 print(Counter(r[i][0]for i in rows))
 for i in rows[:16]:print(i,r[i],v[i,:3].round(3))
 return rows,v,r
if __name__=='__main__':
 if '--read'in sys.argv:read(sys.argv[2])
 else:write()
