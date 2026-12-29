"""Recover independent primitives without ever taking a convex hull across a doorway."""
from city import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import QhullError
import shapely as sh
def pieces(ar,i,local=False):
 o=ar.objects[i]
 P,L,I,K,U=ar.mesh(o)
 if not len(I):return
 V0=P.astype('d')if local else ar.coords(o,P).astype('d')
 off=np.cumsum(L,dtype=np.int64)-L
 J=np.roll(I,-1);J[off+L-1]=I[off]
 graph=coo_matrix((np.ones(len(I),'B'),(I,J)),shape=(len(P),len(P)))
 n,c=connected_components(graph,directed=False,return_labels=True)
 verts=np.argsort(c,kind='stable')
 vf=np.bincount(c,minlength=n)
 fc=c[I[off]]
 fs=np.argsort(fc,kind='stable')
 nf=np.bincount(fc,minlength=n)
 a=b=0
 for nv,nf0 in zip(vf,nf):
  vv=verts[a:a+nv];ff=fs[b:b+nf0];a+=nv;b+=nf0
  if not nf0:continue
  mat=o['mats'][K[ff[0]]]
  t=V0[vv]
  order=I[off[ff[0]]:off[ff[0]]+L[ff[0]]].astype('i')-vv[0]
  if nv==8 and nf0==6 and np.array_equal(order,[3,2,1,0]):form='block'
  elif nv%4==0 and nv>=8 and np.array_equal(order,[0,4,5,1]):form='arch'
  elif nv>=6 and nv%2==0 and len(order)==4 and order[0]==0 and order[1]==1 and order[3]==nv//2:form='post'
  elif nv>=6 and nv%2==0 and np.array_equal(order,[0,2,3,1]):form='pipe'
  elif nv==4 and len(order)==4:form='face'
  elif nv>5 and nv%2==0 and len(order)==3 and np.ptp(t[:nv//2,2])<.0002 and np.ptp(t[nv//2:,2])<.0002 and np.max(np.abs(t[:nv//2,:2]-t[nv//2:,:2]))<.001:form='prism'
  else:form='other'
  yield form,mat,t
def tab(key):
 ar=world().a
 for i in key:
  sets=list(pieces(ar,i))
  stat=Counter()
  for b,k,q in sets:
   side=np.sort(np.ptp(q,axis=0))
   if side[2]<.55 or side[1]<.05:continue
   stat[b]+=1
  print(i,ar.objects[i]['name'][:11],len(sets),str(dict(stat)))
  print(' ',','.join(f'{b}/{k}/{len(q)}/'+','.join('%g'%v for v in np.ptp(q,axis=0).round(1))for b,k,q in sorted(sets,key=lambda p:-np.prod(np.ptp(p[2],axis=0)))[:2]))
if __name__=='__main__':tab(map(int,sys.argv[1:]))

def decompose(geom,tol=.00002):
 """Constrained triangulation then convex joins along shared full edges."""
 if not geom.is_valid:geom=sh.make_valid(geom)
 if geom.is_empty:return
 if geom.geom_type!='Polygon':
  for child in sh.get_parts(geom):
   if child.geom_type=='Polygon':yield from decompose(child,tol)
  return
 if geom.area<1.e-5:return
 if not len(geom.interiors) and geom.convex_hull.area<=geom.area+tol and len(geom.exterior.coords)<19:
  yield np.array(sh.orient_polygons(geom.convex_hull).exterior.coords[:-1]);return
 parts=list(sh.constrained_delaunay_triangles(sh.orient_polygons(geom)).geoms)
 # Use successive adjacency rounds rather than searching all pairs.
 while True:
  used=set();fresh=[]
  tree=sh.STRtree(parts);a,b=tree.query(parts,predicate='touches')
  links=np.where(a<b)[0];p=a[links];q=b[links]
  l=sh.length(sh.intersection(np.take(parts,p),np.take(parts,q)))
  for j in np.argsort(-l):
   if l[j]<.0005:break
   u,v=p[j],q[j]
   if u in used or v in used:continue
   A,B=parts[u],parts[v]
   x=A.union(B).convex_hull
   if x.geom_type!='Polygon' or len(x.exterior.coords)>17 or x.area-A.area-B.area>tol:continue
   used.update((u,v));fresh.append(x)
  if not used:break
  parts=[x for i,x in enumerate(parts) if i not in used]+fresh
 for s in parts:
  if s.area>1.e-5:yield np.asarray(sh.orient_polygons(s).exterior.coords[:-1])
def dims(q):return np.linalg.norm(q[[1,3,4]]-q[0],axis=1)
def thicken(q,min_side=.042):
 d=q[[1,3,4]]-q[0];a=np.linalg.norm(d,axis=1)
 if np.min(a)<.00001:return None
 if np.min(a)<min_side:q=q+CORNERS@(d*np.maximum(min_side/a-1,0)[:,None])
 return q
def cap_hull(q,n=24):
 if len(q)>n:
  # Extremal support points for gently irregular stones.
  phi=np.linspace(-.965,.965,n)
  theta=np.arange(n)*2.3999632
  norm=np.stack([np.sqrt(1-phi*phi)*np.cos(theta),np.sqrt(1-phi*phi)*np.sin(theta),phi],1)
  scale=np.maximum(np.ptp(q,axis=0),.1)
  q=q[np.unique(np.argmax(q/scale@norm.T,axis=0))]
 if len(q)<4 or np.linalg.svd(q-q.mean(0),compute_uv=False)[-1]<.017:return None
 if len(q)==8:
  # Eight arbitrary points do not necessarily use a Blender cuboid's winding.
  q=np.vstack([q,q.mean(0)])
 return q
def convex_shapes(form,mat,q,small=False):
 if form=='block':
  r=thicken(q,.042)
  if r is not None:yield r
 elif form in ('post','pipe'):
  a,b=np.split(q,2)if form=='post'else(q[::2],q[1::2])
  n=len(a)
  ix=np.arange(n)if n<=10 else np.arange(10)*n//10
  r=np.vstack([a[ix],b[ix]])
  if len(r)==8 or np.linalg.svd(r-r.mean(0),compute_uv=False)[-1]>.025:yield r
 elif form=='arch':
  # A series of convex trapezoids. Preserve true radius and risers.
  step=1
  if len(q)>104:
   chord=np.linalg.norm(q[4]-q[0])
   step=max(1,min(7,int(1.42/max(.01,chord))))
  for i in range(0,len(q)-4,4*step):
   j=min(i+4*step,len(q)-4)
   r=q[[i,j,j+3,i+3,i+1,j+1,j+2,i+2]]
   t=thicken(r)
   if t is not None:yield t
 elif form=='prism':
  if np.ptp(q[:,2])<.018:return
  poly=sh.Polygon(q[:len(q)//2,:2]).simplify(.028)
  for loop in decompose(poly):
   if sh.Polygon(loop).area<.004:continue
   yield extrusion(loop,q[:,2].min(),q[:,2].max())
 elif form=='other':
  r=cap_hull(q)
  if r is not None:yield r
def prism3(q,r=.045):
 q=np.asarray(q)
 a=np.cross(q[1]-q[0],q[2]-q[0])
 a*=r/max(.000001,np.linalg.norm(a))
 return np.vstack([q-.5*a,q+.5*a])
