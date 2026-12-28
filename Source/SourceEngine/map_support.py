"""Traversal features that do not fit onto a single displacement height."""
from mesh_data import *
def bridge_paths(scene):
 # Extract the walk surface, in longitudinal order, from the authored quads.
 paths={}
 for o in scene.a.objects:
  code=o.get('code')
  if code not in ['W-04','W-05']:continue
  v,n,I,m,u=scene.a.mesh(o)
  v=scene.a.coords(o,v).astype('d')
  idx=np.cumsum(n,dtype='i')-n
  mat='Granite' if code=='W-04' else 'Paver'
  T=v[I[idx[(n==4)&(m==o['mats'].index(mat)),None]+np.arange(4)]]
  if code=='W-04':
   width=np.linalg.norm(T[:,3]-T[:,0],axis=1)
   length=np.flatnonzero(abs(width-1.334)>.015)[0]
   Q=T[1:length:2,:2]
  else:Q=(T[:,:2]+T[:,[3,2]])*.5
  assert np.max(np.linalg.norm(Q[1:,0]-Q[:-1,1],axis=1))<.005
  P=np.vstack([Q[:,0],Q[-1,1]])
  # Keep bends and grade changes; the individual rail posts are decorative.
  if code=='W-04':indices=sorted(set([*range(0,len(P),3),len(P)-1]))
  else:indices=sorted(set([*range(0,len(P),6),len(P)-1]))
  assert len(indices)>8
  paths[code]=P[indices]
 return paths
def support(m,scene,details=True):
 paths=bridge_paths(scene)
 # Separate, regular brush decks and guard rails allow walking *over* the lake
 # without lifting its bottom or adding stairs in the middle of the water.
 m.begin('func_detail')
 for code,P in paths.items():
  width=2.668 if code=='W-04'else 2.558
  for a,b in zip(P,P[1:]):
   d=b-a;l=np.linalg.norm(d[:2])
   D=d[:2]/l;N=np.array([-D[1],D[0]])
   e=.08;p=a[:2]-D*e;q=b[:2]+D*e
   h0=(a[2]-d[2]*e/l)*HU;h1=(b[2]+d[2]*e/l)*HU
   def slab(lo,hi,z,top):
    base=(np.array([p+N*lo,q+N*lo,q+N*hi,p+N*hi])-ORIENT[:2])*HU
    m.solid(base,min(h0,h1)+z*HU,np.array([h0,h1,h1,h0])+top*HU)
   slab(-width*.5,width*.5,-.42,0.)
   for sign in (-1,1):
    mid=(width*.5-.139)*sign
    slab(mid-.085,mid+.085,-.11,1.06)
 m.end()
 # Folded bridge rail modules start at the leading end of each segment.
 m.begin('func_detail')
 for p in scene.ids['rail']:
  x,y,z,sx,sy,sz,r=p
  if not scene.around(p) or max(abs(x-111),abs(y-1))>78:continue
  a=xyz((x+math.cos(r)*sx*.5,y+math.sin(r)*sx*.5,z))
  m.box(a[0],a[1],a[2]-1.,(sx+.028)*HU,.158*HU,1.073*HU,math.degrees(r))
 m.end()
 if not details:return
 # Only place compact, contiguous obstacle proxies near the walking network.
 surface=np.array(Image.open(NAV/'Surface.png'))
 lanes=((surface==2)|(surface==3)|(surface==5)|(surface==4)|(surface==6)).astype('B')
 near=cv2.dilate(lanes,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
 candidates=[]
 for k,g,items in scene.scene['instances']:
  if g.startswith('back/'):continue
  tree=k.startswith(('tree_','wood','garden','crown','conifer','avenue','palm','fan_palm','willow','taxodium'))
  if tree:shape=(.31,.31,3.1)
  elif k.startswith('car'):shape=(4.28,1.82,1.36)
  elif k=='campusvan':shape=(4.61,1.77,2.14)
  elif k in ('streetpole','walkPole','nauPole','pathpole'):shape=(.21,.21,3.92)
  elif k=='bench':shape=(1.93,.51,.74)
  elif k=='bin':shape=(.645,.54,1.04)
  else:continue
  for p in items:
   x,y,z,sx,sy,sz,a,*_=p
   if not scene.around(p):continue
   i,j=round(2048+x*2),round(2048-y*2)
   if tree and (not near[j,i] or sz<3.1):continue
   if surface[j,i]==8:continue
   if tree:
    w=max(.198,min(sz*.042,.51));d=w;h=3.1;ang=0.
   else:
    w,d,h=shape;ang=math.degrees(a)
   z=float(scene.surface(x,y))
   importance=0 if not tree else (1 if k in ('tree_A','tree_B','taxodium','willow') else 2)
   candidates.append((importance,(x-42)**2+(y-6)**2,x,y,z,w,d,h,ang))
 # Reserve space in BSP brush planes and collision data.
 use=sorted(candidates)[:1210]
 for i,(rank,dist,x,y,z,w,d,h,ang) in enumerate(use):
  if not i%80:m.begin('func_detail')
  q=xyz([x,y,z-.242])
  m.box(*q,w*HU,d*HU,(h+.242)*HU,ang)
  if i%80==79 or i==len(use)-1:m.end()
 print('Navigation proxies',len(use),'curved bridge spans',sum(len(p)-1 for p in paths.values()),flush=True)

