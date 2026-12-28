"""Conservative render bounds for static chunks with long circular arcs.
The Source compiler obtains PVS leaves by taking a 3D hull of the visual vertices
even with solid=0. Eight sub-millimeter facets prevent the hull's lower cap from
being defined by hundreds of almost collinear vertices along stairs or curbs.
They have no walk collision. Visible structural geometry remains unchanged."""
from build_config import *
PARTS=[f'campus_{i:04d}' for i in (51,53,54,64,111,134,156,162)]
def expand(name,T,N,U,J,names):
 if name not in PARTS and not any(names[i].startswith('basin_') for i in np.unique(J)):return T,N,U,J
 u=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]],'f')
 result=[(T,N,U,J)]
 for mat in np.unique(J):
  if names[mat] not in ['ramp','ripple'] and not names[mat].startswith('basin_'):
   if name not in PARTS or (J==mat).sum()<3:continue
  which=J==mat
  cluster=T[which]
  lo=cluster.min((0,1))-.062;hi=cluster.max((0,1))+.062
  p=lo+(hi-lo)*u
  delta=.0152
  offsets=np.array([[0,0,0],[delta,0,0],[0,delta,0]],'f')
  q=p[:,None,:]+offsets[None,:,:]*(1-2*u[:,None,:])
  n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
  n/=np.linalg.norm(n,axis=1,keepdims=True)
  result.append((q,np.repeat(n[:,None],3,1),np.tile(U[which][:1],(8,1,1)),np.repeat(mat,8)))
 return tuple(np.concatenate(o) for o in zip(*result))
