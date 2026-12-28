"""A forest with projected crowns for medium-to-far views and actual 3D
branch/leaf geometry inside the camera's local neighborhood."""
from geometry import *
from nau_io import Archive
from exchange import faces
from functools import lru_cache
FOL=WORK/'mapdev'/'foliage'
KEYSET=['tree_A','tree_B','crown0','crown1','crown2','wood0','wood4','conifer','willow','taxodium','palm','fan_palm','shrubB','shrubC','shrubL','brush1']
TABLE=json.loads((FOL/'bounds.json').read_bytes())
def first(k):
 if k in KEYSET:return k
 if k.startswith(('ridge','wood')):return ['wood0','wood4','tree_B','tree_A','crown2','crown1'][int(k[-1])%6]
 if k.startswith('avenue'):return 'crown'+k[-1]
 if k.startswith(('brush','shrub')):return KEYSET[12+int(k[-1])%4]
 if k in ('garden','orchardFruit'):return 'crown0'
 if k=='topiary':return 'shrubC'
 return None
@lru_cache
def card(key,simple):
 slot=KEYSET.index(key)
 d=TABLE[key]
 cx,cy,cz=d['center']
 L=d['span']
 lo,hi=d['low'][2],d['high'][2]
 bush=key.startswith(('shrub','brush'))
 pts=[];normal=[];uv=[];vs=[];F=[]
 def vertex(x,y,z,u,v,kind,n):
  pts.append([x,z,-y])
  normal.append([n[0],n[2],-n[1]])
  uv.append([(slot%4+.003+.994*u)/4,(slot//4+.003+.994*(1.-v))/4])
  vs.append([float(kind),float(slot)])
 def quad(j):
  F.extend([[j,j+1,j+2],[j,j+2,j+3]])
 count=2 if simple else 3
 for j in range(count):
  a=math.pi*j/count
  tx,ty=math.cos(a),math.sin(a)
  low=0. if simple or bush else np.clip((.253*(hi-lo)+lo-cz)/L+.5,0.,.39)
  zbase=cz+(low-.5)*L
  idx=len(pts)
  for v in (low,1.):
   for u in (0.,1.):
    x=cx+(u-.5)*L
    vertex(x*tx,x*ty,cz+(v-.5)*L,u,v,0,((u-.5)*tx,(u-.5)*ty,.64 if v>low else .28))
  F.extend([[idx,idx+1,idx+3],[idx,idx+3,idx+2]])
 idx=len(pts)
 for u,v in [(0.,0.),(1.,0.),(1.,1.),(0.,1.),(.5,.5)]:
  z=lo+(hi-lo)*(.934 if u==.5 else .499)
  vertex(cx+(u-.5)*L,cy+(v-.5)*L,z,u,v,1,(u-.5,v-.5,.83))
 for j in range(4):F.append([idx+j,idx+(j+1)%4,idx+4])
 if not simple and not bush:
  radius=(.013 if key in ('willow','palm')else .0174)*(hi-lo)
  sides=6
  for j in range(sides):
   idx=len(pts)
   for u,v in ((j/sides,0),((j+1)/sides,0),((j+1)/sides,1),(j/sides,1)):
    a=math.tau*u;tx,ty=math.cos(a),math.sin(a)
    r=radius*(1.28-.61*v)
    vertex(tx*r+v*cx*.35,ty*r,lo+(hi-lo)*(.557*v-.027),u,v,2,(tx,ty,0.))
    uv[-1]=[u,v]
   quad(idx)
 return np.array(pts,'f'),normalise(np.array(normal,'f')),np.array(uv,'f'),np.array(vs,'f'),np.array(F,'i')
def transformed(part,T,brightness=True):
 p,n,u,v,f=part
 series=p[None,:,:]@T[:,:,:3].transpose((0,2,1))+T[:,None,:,3]
 r=n[None,:,:]@np.linalg.inv(T[:,:,:3])
 d=np.tile(v,(len(T),1,1))
 if brightness:
  tint=np.sin(T[:,0,3]*9.38+T[:,2,3]*138.79)
  d[:,:,1]+=(.49+.43*tint)[:,None]
 index=f[None,:,:]+np.arange(len(T),dtype='i')[:,None,None]*len(p)
 return series.reshape(-1,3),normalise(r.reshape(-1,3)),np.tile(u,(len(T),1)),d.reshape(-1,2),index.reshape(-1,3)
def planes():
 w=AssetWriter('Groves')
 chunks=defaultdict(list)
 for tag in ('Horizon','Trees'):
  a=Glb(tag)
  for i,m in enumerate(a.meshes):
   label=m['name'];key=first(label)
   if key is None:continue
   T=a.poses(i)
   simple=label.startswith('ridge')
   if label=='topiary':T[:,:,:3]*=np.array([1.29,1.59,1.29],'f')[None,None,:]
   if simple:T[:,:,:3]*=np.array([1.24,1.07,1.24],'f')[None,None,:]
   shrub=label.startswith(('brush','shrub','topiary'))
   if shrub and label!='topiary':
    T[:,:,:3]*=np.array([1.1,1.14,1.1],'f')[None,None,:]
   kind='ridge' if simple else 'shrub' if shrub else 'tree'
   s=545. if simple else 128.
   for j,ix in group(cell(T[:,:,3],s)):
    chunks[kind,j].append(transformed(card(key,simple),T[ix]))
 for (kind,j),groups in sorted(chunks.items()):
  w.mesh(kind+'_'+str(j),batch(groups),'grove',419 if kind=='shrub' else 0,casts=kind!='ridge',layer=64 if kind=='ridge' else 128,meta={'kind':kind})
 w.done()
 for k in ['canopy','crown_top']:
  shutil.copyfile(WORK/'mapdev'/(k+'.png'),OUT/(k+'.png'))
def small():
 a=Glb('Trees')
 archive=Archive();proto={o['name']:o for o in archive.objects if o['group']=='proto'}
 w=AssetWriter('Understory');items=[]
 for i,m in enumerate(a.meshes):
  label=m['name']
  if first(label) is not None:continue
  T=a.poses(i)
  main=label.startswith('东岸')
  if main:
   m=batch([(p,n,u,value(k,len(p)),f) for k,p,n,u,f,c in a.parts(i,T[0])])
   w.mesh('old_tree',m,'leaf',208,casts=True,layer=128)
   continue
  if label.startswith('litter'):continue
  if label not in proto:print('skipping',label);continue
  pieces=[]
  for k,p,n,f,u,c in faces(archive,proto[label]):
   pieces.append((p,n,u if u is not None else np.zeros((len(p),2),'f'),value(k,len(p)),f))
  limit=61 if label in ('shortgrass','meadow')else 86 if label.startswith(('rush','salvia'))else 190 if label.startswith(('reed','bamboo')) else 143
  meshes=batch(pieces)
  j=w.mesh(label,meshes,'leaf',limit,True,casts=not label.startswith(('rush','shortgrass','meadow')),layer=32)
  for idx,ix in group(cell(T[:,:,3],69. if limit<100 else 121.)):
   items.append((j,label+'_'+str(idx),T[ix]))
 for it in items:w.place(*it)
 w.done()
if __name__=='__main__':
 if not sys.argv[1:] or 'grove' in sys.argv:planes()
 if not sys.argv[1:] or 'small' in sys.argv:small()

