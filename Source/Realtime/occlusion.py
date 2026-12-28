"""Offline sky visibility at the actual corners of each campus primitive.
The game adds high-resolution screen-space AO and directional shadows at run time.
"""
from campus_io import *
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
def filtered(a):
 for i,m in enumerate(a.meshes):
  if a.name=='Campus' and ('字 · ' in m['name'] or '字标 · 'in m['name']):continue
  if a.name=='Props' and '小白猫'in m['name']:continue
  if a.name=='Actors' and not m['name'].startswith(('car','campusvan')):continue
  if a.name=='Trees' and not m['name'].startswith(('tree_','wood','crown','avenue','brush','shrub','willow','conifer','taxodium','orchard','topiary')):continue
  poses=a.poses(i)
  for k,p,n,u,f,c in a.parts(i):
   if k in PANES or k in WET:continue
   if a.name=='Actors':
    if k not in ('CarPaint','BodyWhite','CarRoof','Tyre','VanWhite','CarRed','CarInk','CarWhite','CarSteel','CarBlue','CarBlack','CarGrey') or len(f)>1700:continue
   if len(poses)==1:
    yield ((p@poses[0,:,:3].T)+poses[0,:,3])[f]
    continue
   if len(f)*len(poses)>240000 and a.name!='Trees':continue
   for j in range(0,len(poses),128):
    Q=poses[j:j+128]
    shape=p[None,:,:]@Q[:,:,:3].transpose(0,2,1)+Q[:,None,:,3]
    yield shape[:,f,:].reshape(-1,3,3)
def trace_setup(items):
 s=rtcore_scene.EmbreeScene()
 shapes=[]
 i=0
 for key in items:
  clusters=list(filtered(Glb(key)))
  if not clusters:continue
  tris=np.ascontiguousarray(np.concatenate(clusters),'f')
  del clusters
  i+=len(tris)
  shapes.append(TriangleMesh(s,tris))
  print('basis',key,len(tris),flush=True)
  del tris
 d=np.array([[0.,1.,0.]],'f')
 print('triangles',i,s.run(d,d,query='DISTANCE'),flush=True)
 return s,shapes
def observations(key):
 a=Glb(key)
 for i,m in enumerate(a.meshes):
  T=a.poses(i)
  if len(T)!=1:continue
  for k,p,n,u,f,c in a.parts(i,T[0]):
   if k in WET or k in PANES:continue
   # Nudge away from seams and through the local footprint of the polygon.
   # Blunt this term for shade/terrain seams.
   offsets=p+n*.038
   if len(p)<160000 and len(f)>0:
    mid=p[f].mean(axis=1)
    res=f.ravel()
    den=np.maximum(1,np.bincount(res,minlength=len(p)))
    near=np.column_stack([np.bincount(res,np.repeat(dim,3),minlength=len(p))/den for dim in mid.T]).astype('f')-p
    near-=n*np.sum(near*n,axis=1)[:,None]
    offsets+=near*(np.minimum(.138,.054/np.maximum(.001,np.linalg.norm(near,axis=1))))[:,None]
   yield np.c_[offsets,n]
def traces(s,q,steps,indoors=False):
 p=np.ascontiguousarray(q[:,:3],'f')
 n=np.ascontiguousarray(q[:,3:],'f')
 total=np.zeros(len(n),'f')
 visible=total.copy()
 # A low-discrepancy hemisphere. Compute the local normalized, cosine-weighted
 # visibility to avoid a gray halo under overhangs and dark streaks at curb edges.
 for j in range(steps):
  y=((j+.5)*1./steps)if not indoors else (((j+.5)/steps)*2.-1.)
  theta=2.39996323*j+.729
  r=math.sqrt(1.-y*y)
  d=np.array([math.cos(theta)*r,y,math.sin(theta)*r],'f')
  weight=n[:,0]*d[0]+n[:,1]*d[1]+n[:,2]*d[2]
  valid=weight>.002
  dirs=np.empty((np.count_nonzero(valid),3),'f')
  dirs[:]=d
  # Bound the reach of local occlusion. The fade is independent of materials.
  if not len(dirs):continue
  depth=s.run(p[valid],dirs,dists=np.full(len(dirs),22.0 if not indoors else 2.8,'f'),query='DISTANCE')
  weight=weight[valid]
  weight_sum=np.maximum(0.,1.-depth/(2.8 if indoors else 22.))/(1.+depth*(.633 if indoors else .23))
  visible[valid]+=weight*weight_sum
  total[valid]+=weight
 occ=visible/np.maximum(.05,total)
 return (1.-np.clip(occ*(.65 if indoors else .79),0.,.78)).astype('<f4')
def bake(steps=32,key='Campus'):
 begin=time.monotonic()
 indoor=key!='Campus'
 s,shapes=trace_setup([key] if indoor else [key,'Props','Trees','Actors'])
 rows=list(observations(key));q=np.concatenate(rows)
 del rows
 print('rays',q.shape,steps,'elapsed',time.monotonic()-begin,flush=True)
 target=TMP/(key+'_ao.npy')
 ao=[]
 for i in range(0,len(q),97536):
  v=traces(s,q[i:i+97536],steps,indoor)
  ao.append(v)
  if i%390144==0:print(i,np.round(np.percentile(v,[5,50,95]),3),round(time.monotonic()-begin,1),flush=True)
 a=np.concatenate(ao).astype('<f4')
 np.save(target,a)
 print(target,len(a),np.round(np.percentile(a,[5,50,95]),3),round(time.monotonic()-begin,1))
if __name__=='__main__':bake(int(sys.argv[1]) if len(sys.argv)>1 else 32,sys.argv[2] if len(sys.argv)>2 else 'Campus')

