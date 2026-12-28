"""Read the numeric campus archive without Blender. All positions here are
east/north/up, in metres. Shared by the game exporter and the elevation tests.
"""
from pathlib import Path
import json,zipfile
import numpy as np
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
class Archive:
 def __init__(self,path='geometry.nau'):
  self.file=zipfile.ZipFile(SRC/path)
  self.scene=self.read('scene.json')
  self.objects=self.scene['objects']
  self.sites={s['code']:s for s in self.scene['manifest']}
 def read(self,key):
  return json.loads(self.file.read(key).decode('utf8'))
 def mesh(self,h):
  data=self.file.read(h['mesh'])
  i=0
  def get(t,n):
   nonlocal i
   a=np.frombuffer(data,dtype=t,count=n,offset=i)
   i+=a.nbytes
   return a
  n=h['nf'];m=h['nc']
  result=get('<f4',3*h['nv']).reshape(-1,3),get('B',n),get('<i4',m),get('B',n),get('<f4',2*m).reshape(-1,2)
  assert i==len(data),h['name']
  return result
 @staticmethod
 def coords(h,p):
  x,y,z,a=h['frame']
  c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
  return np.stack([x+c*p[:,0]-s*p[:,1],y+s*p[:,0]+c*p[:,1],z+p[:,2]],axis=-1)
class Height:
 """Evaluate the saved triangulation. No image-grid approximation.
 The nearest-centroid candidates are followed by an exact full test on miss.
 """
 def __init__(self,path='ground.npz'):
  from scipy.spatial import cKDTree
  with np.load(SRC/path) as data:
   self.verts=np.c_[data['xy'],data['z']].astype('f8')
   self.f=data['f']
  self.tri=self.verts[self.f];cen=self.tri[:,:,:2].mean(axis=1)
  self.tree=cKDTree(cen)
  self.maxr=np.sqrt(np.max(np.sum((self.tri[:,:,:2]-cen[:,None,:])**2,axis=2)))+.01
 def __call__(self,p,detail=False):
  p=np.asarray(p)
  query=p.reshape(-1,2)
  result=np.full(len(query),np.nan)
  idx=np.full(len(query),-1,'i')
  left=np.arange(len(query))
  for k in [6,36,180,None]:
   if not len(left):break
   for block in np.array_split(left,max(1,len(left)//(1 if not k else int(125000/k))+1)):
    if not len(block):continue
    q=query[block]
    if k:
     d,ids=self.tree.query(q,k=k)
    else:
     ids=np.array(self.tree.query_ball_point(q[0],self.maxr),dtype=int)[None,:]
     if not ids.size:continue
    tri=self.tri[ids]
    x,y,z=tri[:,:,0,:].transpose(2,0,1)
    a,b,d=tri[:,:,1,:].transpose(2,0,1)
    c,e,g=tri[:,:,2,:].transpose(2,0,1)
    det=(a-x)*(e-y)-(c-x)*(b-y)
    u=((q[:,0,None]-x)*(e-y)-(q[:,1,None]-y)*(c-x))/det
    v=((q[:,1,None]-y)*(a-x)-(q[:,0,None]-x)*(b-y))/det
    valid=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)
    i=np.flatnonzero(valid.any(axis=1))
    j=np.argmax(valid[i],axis=1)
    result[block[i]]=(z+u*(d-z)+v*(g-z))[i,j];idx[block[i]]=ids[i,j]
   left=left[idx[left]<0]
  return (result.reshape(p.shape[:-1]),idx.reshape(p.shape[:-1])) if detail else result.reshape(p.shape[:-1])

