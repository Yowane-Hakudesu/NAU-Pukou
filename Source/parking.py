"""Road-edge parking. Chains share a curb cut and slope-matched corners.
The bays are context dressing. They do not document campus parking capacity.
"""
from terrain import *
import shapely as sh
from scipy.spatial import cKDTree
from collections import defaultdict
parked=[]
# Street, reference station, side of increasing station, target count.
# Counterclockwise turn from the road tangent is +1. All coordinates in metres.
locations=[
 ('得一西排','图书馆停车区',1034,1088,-1,12),('得一东排','图书馆停车区',1034,1088,1,11),
 ('中和东侧','中和 · 东侧',1390,1146,1,9),('中和南侧','中和 · 东侧',1361,1168,-1,10),
 ('行政区','东区山道',1407,1203,1,9),('敏行南侧','润泽西路',990,1396,-1,10),
 ('敏知楼前','敏知楼前',1063,1335,1,14),('竞秀南侧','竞秀南侧',1219,1252,-1,14),
 ('沁园东一排','沁园 · 楼前步道',1663,1082,1,15),('沁园东二排','沁园 · 楼前步道',1615,1111,1,10),
 ('研修中心','南区 · 横街 2',842,1666,-1,11),('体育馆南侧','澄园路',1150,1770,1,16),
 ('润园生活区','润园北街',1137,746,1,11),('报告厅前','敏达楼前',896,1254,1,9)]
pitch=2.72
depth=5.451
def tiltXY(sx,sy,a):
 # Rz(yaw) Ry(pitch) Rx(roll) maps the tyre plane to the road normal.
 dx,dy=rot(sx,sy,-a)
 return (atan2(dy,sqrt(1.+dx*dx)),-atan2(dx,1.))
def roll(x,y,a):
 def h(i,j):return G.sample(*at(x,y,a,i,j))
 s=(h(1.395,0)-h(-1.395,0))/2.79
 t=(h(0,.82)-h(0,-.82))/1.64
 return (atan2(t,sqrt(1.+s*s)),-atan2(s,1.))
def grade():
 parked.clear()
 G.PARK=np.zeros_like(G.mask)
 blocks=[sh.Polygon(rect(x,y,w+.88,d+.88,a))for c,x,y,z,w,d,h,a in colliders if h>1.]
 blocks+=[sh.Polygon(q).buffer(2.41)for _,q,_,_ in G.LAKES]
 offset=len(blocks)
 blocks+=[r['shape'].buffer(.4)for r in G.roads]
 occ=sh.STRtree(blocks)
 used=[]
 for title,name,u,v,s,count in locations:
  j,road=next((j,r)for j,r in enumerate(G.roads)if r['name']==name)
  main=sh.LineString(road['p'])
  # Stable cross section normal, independent of the left/right travel direction.
  spine=sh.LineString(road['p']+(road['w']/2+depth*.5)*s*road['normal'])
  center=spine.project(sh.Point(*pos(u,v)))
  def row(t):
   def loc(dist):return np.array(spine.interpolate(max(0.,dist)).coords[0])
   pt=loc(t);dir=loc(t+.59)-loc(t-.59);n=s*dir[::-1]*[-1,1]/np.linalg.norm(dir)
   return np.array([pt-(depth*.5+.047)*n,pt+(depth*.5)*n])
  cache={}
  def sample(k):
   if k in cache:return cache[k]
   t=center+(k-count*.5)*pitch
   if t<1.8 or t+pitch>spine.length-1.8:return None
   A=row(t);B=row(t+pitch)
   if np.linalg.norm(B-A,axis=1).min()<2.357:return None
   poly=sh.Polygon([*A,*B[::-1]])
   if not poly.is_valid or poly.area<13:return None
   for ii in occ.query(poly,predicate='intersects'):
    if ii!=offset+j:return None
   if any(poly.intersects(q)for q in used):return None
   z=G.sample(*np.vstack([A,B]).T)
   # Keep steep embankments unpaved.
   if np.abs(z[[1,3]]-z[[0,2]]).max()>.85 or abs(z[0]-z[2])>.259:return None
   cache[k]=[A,B,poly]
   return cache[k]
  # Translate a complete row, never an isolated vehicle.
  score=[]
  for start in range(-5,6):
   rows=[k for k in range(start,start+count)if sample(k)!=None]
   score.append((len(rows)-abs(start)*.18,rows))
  keys=max(score)[1]
  keys=[k for k in keys if k+1 in keys or k-1 in keys]
  if not keys:continue
  data=[]
  for k in keys:
   A,B,p=cache[k]
   used.append(p);data.append((k,A,B))
   G.paint(G.PARK,p.buffer(.84).exterior.coords)
   G.protect(list(p.buffer(1.39).exterior.coords))
   G.morepoints.extend([np.linspace(A[i],B[i],4)for i in (0,1)])
   G.morepoints.append(np.linspace(A.mean(0),B.mean(0),4))
   # Keep the edge flush with the street and blend into the earth at the back.
   mid=p.centroid;X,Y,ix=G.cell(mid.x,mid.y,7.,7.)
   dx=(B[0]+B[1]-A[0]-A[1])*.5;dx/=np.linalg.norm(dx)
   dy=s*dx[::-1]*[-1,1]
   X-=mid.x;Y-=mid.y;tx=X*dx[0]+Y*dx[1];ty=X*dy[0]+Y*dy[1]+depth*.5
   delta=G.grid[ix]
   h0,h1=G.sample(*np.array([A[0],B[0]]).T)
   grade=np.clip((G.sample(*np.array([A[1],B[1]]).T).mean()-(h0+h1)*.5)/depth,-.026,.026)
   target=(h0+h1)*.5+(h1-h0)*tx/pitch+grade*ty
   wt=ease((ty-.46)/1.42)*ease((depth+2.22-ty)/2.17)*ease((pitch/2+1.47-abs(tx))/1.54)
   wt[(G.roadmask[ix]!=0)|(G.wmask[ix]!=0)]=0
   delta+=wt*(target-delta)
  parked.append((title,j,s,data))
 log('roadside bays',sum(len(k[3])for k in parked),len(parked),'rows')
def roadside(k,x,y,h,a,sc,group):
 # Eliminate off-road placements on water polygons, including when a bridge
 # ends just short of a shifted design shoreline.
 for i,j in ((0,0),(2.16,.923),(2.16,-.923),(-2.16,.923),(-2.16,-.923)):
  X,Y=at(x,y,a,i*sc,j*sc)
  ix=round(Y)+G.size,round(X)+G.size
  if min(ix)<0 or max(ix)>2*G.size:return
  if G.wmask[ix]:return
 instance(k,x,y,G.sample(x,y)+h,sc,a,group,tilt=roll(x,y,a))
def build():
 rng=random.Random(8012)
 for title,j,s,items in parked:
  road=G.roads[j];h=road.get('dh',.094)
  keys=[k for k,A,B in items]
  R={};D={}
  for k,A,B in items:R[k]=A;R[k+1]=B
  for k,r in R.items():
   z=G.sample(*r.T)+h+.001
   z[1]=z[0]+np.clip(z[1]-z[0],-.182,.182)
   D[k]=np.column_stack((r,z))
  with Mesh(title+' · 停车带','site/停车区') as m:
   for k,A,B in items:
    a=D[k];b=D[k+1]
    def p(u,v,dh=0.):
     m0=a+u*(b-a)
     return tuple((1-v)*m0[0]+v*m0[1]+[0,0,dh])
    def area(mat,l,r,v0,v1,h=0.):
     pts=[p(l,v0,h),p(r,v0,h),p(r,v1,h),p(l,v1,h)]
     m.face(mat,*(pts if s>0 else pts[::-1]))
    area('Road',0,1,0,1)
    for col in [0,1]:
     if col==1 and k+1 in keys:continue
     t=col*.969+.0155
     area('Line',t-.014,t+.014,.036,.969,.005)
    area('Line',.001,.999,.948,.963,.005)
    sides=[((1,1),(0,1)),((0,0),(1,0))]
    if k-1 not in keys:sides.append(((0,1),(0,0)))
    if k+1 not in keys:sides.append(((1,0),(1,1)))
    for p0,p1 in sides:
     vs=[p(*p0),p(*p0,-.82),p(*p1,-.82),p(*p1)]
     m.face('StoneBorder',*(vs if s>0 else vs[::-1]))
    for u in (.219,.781):
     x,y,z=p(u,.866)
     tangent=np.subtract(p(1,.866),p(0,.866));angle=degrees(atan2(tangent[1],tangent[0]))
     m.box(x,y,z-.032,.481,.174,.134,'Tyre',angle)
     m.box(x,y,z+.102,.216,.139,.0046,'LineYellow',angle)
    if rng.random()<.697:
     key='car'+str(rng.randrange(5))
     sc=rng.uniform(.943,1.012);x,y,z=p(rng.uniform(.468,.532),rng.uniform(.46,.489))
     # Shared gradient from four corner elevations of the bay.
     vv=np.vstack([a,b]);sx,sy,_=np.linalg.solve(np.c_[vv[:,:2],np.ones(4)].T@np.c_[vv[:,:2],np.ones(4)],np.c_[vv[:,:2],np.ones(4)].T@vv[:,2])
     n=np.subtract(p(.5,1),p(.5,0));a0=degrees(atan2(n[1],n[0]))+rng.choice([0.,180.])+rng.uniform(-1.44,1.44)
     instance(key,x,y,z,sc,a0,'street/泊车',tilt=tiltXY(sx,sy,a0))
