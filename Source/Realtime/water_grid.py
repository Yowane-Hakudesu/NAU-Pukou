"""Clip a metre-scale triangular wave grid to the original shore geometry.
Wave amplitude is pinned to zero at the existing waterline. Distances and
samples are also used by the gameplay visibility and ambient audio systems.
"""
from campus_io import *
import shapely as sh

def biotope(label,material,area):
 # Channel, tree cover and exposed fetch influence the shape of the waves.
 if material=='WaterStill':return 5
 if '音乐台'in label:return 4
 if '睡莲池'in label:return 6
 if '朗溪'in label or '溪涧'in label:return 3
 if any(k in label for k in ['莲池','点曦池','进湖','退湖','澄园北池']):return 2
 if any(k in label for k in ['西南林池','侧林塘','润园西侧','澄园南池','研修区','外围 · 公园']):return 1
 return 0

def fetch_strength(coords,zone,area,kind):
 # Integrate upwind open water. A tree-lined channel broadside to the
 # prevailing breeze stays protected even near its midpoint.
 power=[1.,.697,.536,.738,.39,.113,.163][kind]
 if kind>=4:return np.full(len(coords),power,'f')
 sh.prepare(zone)
 length=np.zeros(len(coords),'f')
 ok=np.ones(len(length),bool)
 for dist in (.54,1.8,4.,7.,11.,17.,24.,34.,47.,64.,87.,116.,147.):
  ok&=sh.contains_xy(zone,coords[:,0]-.96152*dist,coords[:,1]-.27472*dist)
  length[ok]=dist
 return power*(.536+.534*np.tanh(np.sqrt(length/37.)))

def lake_grid(label,p,f,material,level):
 zone=sh.union_all(sh.polygons(p[f][:,:,[0,2]]))
 if not zone.is_valid:zone=sh.make_valid(zone)
 shore=zone.boundary
 a=zone.area
 small='主水面' not in label
 kind=biotope(label,material,a)
 pitch=.912 if not small else (2.05 if a>56000 else 1.24 if a>2400 else .935 if a>600 else .584)
 if material=='WaterStill':pitch=1.4
 x0,y0,x1,y1=zone.bounds
 x=np.arange(x0-pitch*.37,x1+pitch,pitch)
 y=np.arange(y0-pitch*.31,y1+pitch,pitch)
 a0,b0=np.meshgrid(x,y)
 points=np.column_stack((a0.ravel(),b0.ravel()))
 centers=points+.5*pitch
 edge=sh.distance(sh.points(centers),shore)
 inside=sh.contains_xy(zone,centers[:,0],centers[:,1])
 inner=(edge>pitch*.7071073)&inside
 pads=np.array([[0.,0.],[0.,pitch],[pitch,pitch],[pitch,0.]])
 quads=points[inner,None,:]+pads
 full=quads[:,[[0,1,2],[2,3,0]],:].reshape(-1,3,2)
 border=points[edge<=pitch*.7071073]
 sq=sh.box(border[:,0],border[:,1],border[:,0]+pitch,border[:,1]+pitch)
 chips=sh.intersection(sq,zone)
 tris=sh.constrained_delaunay_triangles(chips)
 around=sh.get_coordinates(sh.get_parts(tris)).reshape(-1,4,2)[:,:3,:]
 triangles=np.concatenate((full,around),axis=0)
 coords,index=np.unique(np.round(triangles.reshape(-1,2),5),axis=0,return_inverse=True)
 f=index.reshape(-1,3).astype('i')
 pts=coords[f]
 u=pts[:,1]-pts[:,0];v=pts[:,2]-pts[:,0]
 signed=u[:,1]*v[:,0]-u[:,0]*v[:,1]
 f[signed<0]=f[signed<0][:,[0,2,1]]
 f=f[np.abs(signed)>.00000071]
 area=np.abs(signed).sum()*.5
 assert abs(area-a)<max(.002,a*.000005),(label,area,a)
 height=np.full(len(coords),level,'f')
 pos=np.stack((coords[:,0],height,coords[:,1]),axis=1).astype('f')
 n=np.zeros_like(pos);n[:,1]=1.
 dist=sh.distance(sh.points(coords),shore).clip(0.,25.)
 amp=fetch_strength(coords,zone,a,kind)
 uv=np.stack((dist,amp),axis=1).astype('f')
 val=value(material,len(pos),height)
 val[:,0]=kind
 # Near-shore samples for the mirror culler. Keep a spatial spread and favour
 # points near but just inside the visible water line rather than the bank.
 samples=[]
 cell_width=4.15 if kind==3 else max(2.7,min(12.86,math.sqrt(a)*.103))
 lo=np.floor((coords-coords.min(0))/cell_width).astype('i')
 pick=lo[:,1]*8192+lo[:,0]
 order=np.argsort(np.abs(dist-2.46))
 _,ii=np.unique(pick[order],return_index=True)
 use=order[ii]
 use=use[dist[use]>.28]
 if kind==4:
  # The stage and its raised scallops obscure most of the interior disc.
  dx,dz=(coords[use]-.5*(coords.min(0)+coords.max(0))).T
  use=use[(np.hypot(dx,dz)>10.93)&(np.hypot(dx,dz)<13.61)]
 samples=np.round(coords[use],3).tolist()
 print('wave surface',label,len(pos),len(f),int(a),len(samples),flush=True)
 return (pos,n,uv,val,f),dict(samples=samples,area=a,grid=pitch,biotope=kind,wind=[float(amp.min()),float(amp.max())])

