"""Detailed walking raster. Extra wall samples come directly from the model.
Retain the navigable bridge deck instead of the lower DEM at underpasses.
"""
from campus_io import *
import cv2 as cv
cv.setNumThreads(1)
def compact(file,buf):
 payload=np.ascontiguousarray(buf).tobytes()
 (OUT/(file+'.packed')).write_bytes(struct.pack('<I',len(payload))+zstd.compress(payload,level=13))
def height_at(H,p):
 x=np.clip(p[...,0]*2.+2048.,0.,4095.99)
 y=np.clip(p[...,2]*2.+2048.,0.,4095.99)
 u=x.astype('i');v=y.astype('i')
 f=x-u;g=y-v
 return ((1.-g)*((1.-f)*H[v,u]+f*H[v,u+1])+g*((1.-f)*H[v+1,u]+f*H[v+1,u+1]))*.001-16.
def block_shapes(H):
 out=np.zeros((8193,8193),dtype='u1')
 for tag in ['Campus','Props']:
  a=Glb(tag)
  for i,m in enumerate(a.meshes):
   name=m['name']
   if '整地地表' in name or '小白猫'in name or '小黄鸟'in name or name.startswith(('字 · ','litter','skySeat','cover','bench','pathpole','streetpole','bollard','bin')):continue
   T=a.poses(i)
   for k,p,n,u,f,c in a.parts(i):
    if k in WET or k in VEG or k in FOOT or k in ['Marking','PetalGold']:continue
    for q in T:
     coords=p@q[:,:3].T+q[:,3]
     at=coords[:,1]-height_at(H,coords)
     dist=at[f]
     # Surfaces crossing the capsule at torso/knee height. Test relative to
     # the deck beneath each vertex; ignore the landing surfaces themselves.
     mask=(dist.min(axis=1)<1.867)&(dist.max(axis=1)>.406)
     if not np.any(mask):continue
     tri=coords[f[mask]]
     rise=np.ptp(tri[:,:,1],axis=1)
     span=np.ptp(tri[:,:,0],axis=1)+np.ptp(tri[:,:,2],axis=1)
     center=height_at(H,tri.mean(axis=1))
     delta=tri[:,:,1].max(axis=1)-center
     # Large horizontal slabs often reach out over water or sloping ground at
     # their outer vertices. Never classify a whole deck from a bank sample.
     mask=((rise>.105)&(rise>span*.044)|(span<2.15))&(delta>.362)&(tri[:,:,1].min(axis=1)<center+1.865)
     tri=tri[mask]
     # Discard very high ceilings and horizontal decoration.
     if len(tri)==0:continue
     xy=np.rint(tri[:,:,[0,2]]*4+4096.).astype('i')
     for pts in xy:cv.fillConvexPoly(out,pts,255)
  print(tag,'extra',cv.countNonZero(out),flush=True)
 return out
def build():
 import check_nav
 H=np.array(Image.open(NAV/'WalkHeight.png'),dtype='<u2')
 S=np.array(Image.open(NAV/'Surface.png'))
 marked=block_shapes(H)
 cv.imwrite(str(TMP/'walls.png'),marked)
 fit=cv.dilate(marked,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)))[::2,::2]
 f=S.copy()
 f[(fit>0)&(S>=1)&(S<=6)]=8
 ps=json.loads((NAV/'places.json').read_bytes())
 for pt in ps:
  x,y,z=pt['xyz']
  u,v=round(x*2)+2048,round(-y*2)+2048
  if f[v,u]>6:
   print('inspect',pt['id'],pt['name'],'mark',np.count_nonzero(marked[2*v-3:2*v+4,2*u-3:2*u+4]))
 # The central landing is on Runze Plaza. Keep all public points reachable.
 good=check_nav.connection(H,f)
 for pt in ps:
  x,y,z=pt['xyz']
  u,v=round(x*2)+2048,round(-y*2)+2048
  if not good[v,u]:
   area=good[v-60:v+61,u-60:u+61]
   Y,X=np.nonzero(cv.erode(area,None))
   best=np.argsort((X-60)**2+(Y-60)**2)
   if not len(best):print('missing',pt);continue
   dx,dy=int(X[best[0]])-60,int(Y[best[0]])-60
   print('move',pt['id'],pt['name'],dx*.5,dy*-.5)
   pt['xyz']=[x+dx*.5,y-dy*.5,round(float(H[v+dy,u+dx])*.001-16,3)]
 put_data('places.json',ps)
 # Encode only cells connected to the walking graph, retaining the original
 # surface type. The same information is used for safe landing in flight.
 dry=np.where(good,f,0).astype('u1')
 compact('ground',H)
 compact('surface',dry)
 DIST=cv.distanceTransform((dry>0).astype('u1'),cv.DIST_L2,5)
 compact('clearance',np.clip(DIST*4.,0.,64.).astype('u1'))
 np.save(TMP/'walk.npy',dry)
 print('clearance, positions',np.sum(dry>0),len(ps),flush=True)
if __name__=='__main__':build()

