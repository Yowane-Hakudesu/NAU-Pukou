"""Make material-preserving index LODs for static props, cars and grasses."""
from campus_io import *
import subprocess
DATA=TMP/'decimation'
DATA.mkdir(exist_ok=True)
def arr(f,ty,n):
 plen,expanded=struct.unpack('<II',f.read(8))
 a=zstd.decompress(f.read(plen))
 assert len(a)==expanded
 d=np.frombuffer(a,ty,offset=8)
 return d.reshape(-1,n) if n>1 else d
def read(key):
 d=json.loads((OUT/(key+'.json')).read_bytes())
 with (OUT/(key+'.geo')).open('rb')as f:
  assert f.read(4)==b'NAU3'
  for m in d['meshes']:
   if not m['template'] or m['faces']<64:
    for j in range(5):
     n,e=struct.unpack('<II',f.read(8));f.seek(n,1)
   else:
    p=arr(f,'f',3);n=arr(f,'f',3);u=arr(f,'f',2);v=arr(f,'f',2);idx=arr(f,'I',3)
    yield m,p,n,u,v,idx
def grass_lods(m,p,n,u,v,f):
 name=m['label']
 if name.startswith(('rush','meadow')):
  # Each blade has five longitudinal sections, four corner indices reused
  # in each. Reconstruct a two- and one-segment arc with the very same tip.
  assert len(p)==len(f)*2 and len(f)%10==0
  start=np.arange(0,len(p),20,dtype='I')[:,None]
  def blade(skip,two):
   sample=start[::skip]
   if two:tri=[[0,2*4+1,2*4+2],[0,2*4+2,3],[2*4+1,17,18],[2*4+1,18,2*4+2]]
   else:tri=[[0,17,18],[0,18,3]]
   return (sample+np.uint32(tri).reshape(-1)).reshape(-1,3)[:,[0,2,1]]
  return [(.012,blade(1,True)),(.024,blade(1,False)),(.041,blade(2,False)),(.068,blade(4,False))]
 if name.startswith('shortgrass'):
  return [(.019,f[::2]),(.032,f[::4]),(.049,f[::6])]
 if name.startswith(('reed','flower','salvia','bamboo')):
  # Keep intact triangular leaf pairs, tubular stems and the pot silhouettes.
  g=np.random.default_rng(38191+len(f))
  keep=g.random(len(f)//2+1)
  important=np.isin(v[f[:,0],0],[KEYS.index(t)for t in ('Clay','Terracotta','Soil','Bamboo')])
  out=[]
  for d,ratio in [(.012,.56),(.024,.283),(.054,.137),(.095,.059)]:
   use=keep[np.arange(len(f))//2]<ratio
   use[important]=True
   out.append((d,f[use]))
  return out
 return []
def process(key):
 raw=list(read(key))
 jobs=[];sets={};choices={}
 for m,p,n,u,v,idx in raw:
  k=m['label']
  if key=='Understory':
   sets[k]=grass_lods(m,p,n,u,v,idx)
   continue
  if k.startswith(('car','campusvan')):
   plan=[(.016,.314,.0065),(.026,.143,.013),(.054,.063,.026),(.117,.024,.083)]
   mode='vehicle'
  elif k.startswith(('streetpole','pathpole','bollard','nauPole','bin','bench','skySeat','bike','hoop','cover')):
   plan=[(.038,.492,.023),(.073,.228,.038),(.146,.104,.112)]
   mode='prop'
  elif k.startswith(('walker','district','context')):
   plan=[(.022,.458,.014),(.053,.184,.044),(.112,.074,.089)]
   mode='figure'
  else:continue
  code=key+str(m['id'])
  with (DATA/(code+'.bin')).open('wb') as f:
   p.astype('<f4').tofile(f);v[:,0].astype('<u4').tofile(f);idx.astype('<u4').tofile(f)
  jobs.append([code,len(p),mode,[(i,ratio,err) for i,(d,ratio,err)in enumerate(plan)]])
  choices[k]=code,plan
 (DATA/'tasks.json').write_text(json.dumps(jobs))
 if jobs:
  lib=Path(os.getenv('MESHOPT',WORK/'studio'/'node_modules'/'meshoptimizer'))
  subprocess.run(['node',str(BASE/'reduce.mjs'),str(DATA),str(lib)],cwd=DATA,check=True)
 for k,(code,plan)in choices.items():
  sets[k]=[(d,np.fromfile(DATA/(code+'_'+str(i)+'.out'),'<u4').reshape(-1,3))for i,(d,_,_)in enumerate(plan)]
 file=OUT/(key+'.json')
 doc=json.loads(file.read_bytes())
 for m in doc['meshes']:m.pop('lod',None)
 with (OUT/(key+'.lod')).open('wb') as side:
  side.write(b'LOD1')
  for m in doc['meshes']:
   name=m['label'];last=m['faces'];l=[]
   for d,idx in sets.get(name,[]):
    if len(idx)<4 or len(idx)>last*.932:continue
    assert idx.max()<m['nv']
    last=len(idx)
    offset=side.tell();put(side,idx.ravel(),30)
    l.append([float(d),offset,last])
   if l:
    m['lod']=l
    if name in ('streetpole','salvia','flower1','reed','rush','shortgrass','car0','walker0'):print(key,name,m['faces'],[i[-1] for i in l])
 file.write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':')),encoding='utf8')
if __name__=='__main__':
 for k in (sys.argv[1:]or ['Understory','Actors','Horizon','Props']):process(k)

