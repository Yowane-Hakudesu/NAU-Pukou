"""Background in the same cardinal frame as the enlarged campus. The sky camera
looks out through a real aperture in the DEM, including on low-angle water views."""
from studio2 import *
import legacy,terrain2
SKY=32
O=V(0,0,-8192)
def dem(p):
 # Use the same saved heights, UV footprint and box boundary as the full
 # sampling grid. Only the remote samples are coalesced. A single continuous
 # triangulation keeps the tree line free from T-junctions and sky cracks.
 from scipy.spatial import Delaunay
 import scenery
 g=scenery.terrain_grid(World())
 Y,X=np.indices(g.shape[:2]);Y-=len(g)//2;X-=len(g)//2
 w=(g[:,:,:2]@ROT+OFFSET)*S
 d=np.abs(w).max(-1)-R
 stride=np.where(d<1892.,1,np.where(d<24779.,2,np.where(d<54431.,3,5)))
 select=(((X%stride)==0)&((Y%stride)==0))|(np.maximum(abs(X),abs(Y))==len(g)//2)
 select&=d>-1688.
 loc=w[select];idx=Delaunay(loc/1000.).simplices
 dd=d[select]
 idx=idx[dd[idx].max(axis=1)>-554.]
 z=g[select,2]*M
 border=np.clip((1250.-dd)/914.,0.,1.)
 z=z*(1.-border)+(terrain2.ground(loc)-41.)*border
 z-=np.clip((175.-dd)/360.,0,1)*1133.
 v=np.c_[loc,z]/SKY+O
 assert abs(v[:,:2]).max()<9210
 assert v[:,2].min()>-10015. and v[:,2].max()<-6078.
 uv=g[select,:2]/16384.+.5
 # Split the ring by azimuth so a street-level camera skips the back side.
 courses=np.floor(np.arctan2(*loc[idx].mean(1).T[::-1])*(4/pi)).astype(int)
 print('Sky DEM',len(g),'samples across to',len(loc),'positions',len(idx),'triangles')
 count=0
 for key in np.unique(courses):
  group=idx[courses==key]
  for part in np.array_split(group,int(np.ceil(len(group)/8655))):
   t=v[part]
   p.addworld(f'n2_skydem_{count:02}',t,xyz_normals(t),uv[part],np.repeat(b'regional',len(t)),src='老山及浦口 · 远地形')
   count+=1
def build():
 p=Pack('sky')
 dem(p)
 for r,(T,N,U,J,G,B) in legacy.yield_mesh('sky'):
  t=T+r['origin']-O+OLD
  w=(t[:,:,:2]@ROT+OFFSET)*S
  d=np.abs(w).max(-1)-R
  z=t[:,:,2]*M
  if J[0]==b'regional':
   continue
  else:
   keep=d.min(1)>20.
  if not keep.any(): continue
  q=np.dstack([w,z])[keep]/SKY+O
  assert np.abs(q[:,:,:2]).max()<9210
  assert q[:,:,2].min()>-10015 and q[:,:,2].max()<-6078
  p.addworld('n2_'+r['model'],q,xyz_normals(q),U[keep],J[keep],src=r['source'])
 p.save()
if __name__=='__main__':build()
