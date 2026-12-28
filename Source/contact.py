"""Visual contact pass. Works on the final TIN and the horizontal faces
actually emitted for roads, pavements and stairs. Designed terraces, water
plants, roofs and galleries have separate vertical datums. All lengths in m.
"""
from nau_io import Archive,Height
from geom import *
from terrain import G
import shapely as sh
class Decks:
 def __init__(self,a):
  floor={'Road','Paver','Concrete','RoadGrey','Tarmac','Edge','StoneBorder','Granite','MusicStone','OldGranite','Deck','Portal','Cap','Soil','Grass','GrassDry','Lime','Clover','InkMarble','BrickGrey','BrickDark','Earth','Loam','Pitch0','Pitch1','Track','Bench'}
  triangles=[];zone=[]
  for o in a.objects:
   grp=o['group'].split('/')[0]
   if grp in ('proto','future','proxy','plants') or o['name']=='浦口校区 · 整地地表':continue
   if grp=='back' and not o['name'][:3].isdigit():continue
   mats=np.array([k in floor for k in o['mats']])
   if not np.any(mats):continue
   v,n,I,m,uv=a.mesh(o)
   v=a.coords(o,v).astype('d')
   first=np.cumsum(n,dtype=np.int64)-n
   for arity in (3,4):
    ls=np.flatnonzero((n==arity)&mats[m])
    if not len(ls):continue
    t=v[I[first[ls,None]+np.arange(arity)]]
    if arity==4:t=np.concatenate([t[:,[0,1,2]],t[:,[0,2,3]]],axis=0)
    normal=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    up=(np.abs(normal[:,2])>.004)&(np.abs(normal[:,2])>np.linalg.norm(normal[:,:2],axis=1)*1.9)
    t=t[up]
    if not len(t):continue
    triangles.append(t)
    k=2 if '停车区' in o['group'] else 1 if o['name'][:3].isdigit() else 0
    zone.extend([k]*len(t))
  self.tri=np.concatenate(triangles)
  self.zone=np.array(zone,'b')
  self.q=sh.STRtree(sh.box(*self.tri[:,:,:2].min(axis=1).T,*self.tri[:,:,:2].max(axis=1).T))
 def hits(self,P):
  ids,tris=self.q.query(sh.points(P))
  T=self.tri[tris]
  x,y,z=T[:,0].T
  a,b,d=(T[:,1]-T[:,0]).T
  c,e,g=(T[:,2]-T[:,0]).T
  U,V=P[ids].T
  den=a*e-b*c
  u=((U-x)*e-(V-y)*c)/den
  v=((V-y)*a-(U-x)*b)/den
  valid=(u>=-.000001)&(v>=-.000001)&(u+v<=1.000001)
  return ids[valid],(z+u*d+v*g)[valid],self.zone[tris[valid]]
 def near(self,P,Z,fallback,zone=-1,up=.26,down=.59):
  ids,h,k=self.hits(P)
  ok=(h<Z[ids]+up)&(h>Z[ids]-down)
  if zone!=-1:ok&=(k==zone)
  out=np.full(len(P),-np.inf)
  np.maximum.at(out,ids[ok],h[ok])
  return np.where(np.isfinite(out),out,fallback)
def cars(decks,groups):
 report=[]
 for (key,g),points in groups.items():
  if not key.startswith('car') or not points:continue
  i=int(key[3:]);wheelbase=[1.382,1.392,1.445,1.278,1.484][i]
  axle=[.938,.917,.956,.893,.936][i]-.127
  # Start with a planar fit, refine the centres after applying the body tilt.
  points=np.asarray(points)
  x,y,z,sx,sy,sz,q,rx,ry=points.copy().T
  X=np.array([[-1],[-1],[1],[1]])*wheelbase*sx
  Y=np.array([[-1],[1],[-1],[1]])*axle*sy
  for step in range(2):
   dx=X*np.cos(ry)+Y*np.sin(rx)*np.sin(ry);dy=Y*np.cos(rx)
   px=x+dx*np.cos(q)-dy*np.sin(q)
   py=y+dx*np.sin(q)+dy*np.cos(q)
   xyz=z-X*np.sin(ry)+Y*np.sin(rx)*np.cos(ry)
   P=np.stack([px,py],axis=-1).reshape(-1,2)
   hits=decks.near(P,xyz.ravel(),xyz.ravel(),2 if g=='street/泊车'else 1,up=.095,down=.136).reshape(X.shape)
   avg=hits.mean(axis=0)
   ry=-np.arcsin(np.clip(np.mean((hits-avg)/X,axis=0),-.277,.277))
   rx=np.arcsin(np.clip(np.mean((hits-avg)/Y,axis=0)/np.cos(ry),-.156,.156))
   z=avg
  gap=z-X*np.sin(ry)+Y*np.sin(rx)*np.cos(ry)-hits
  # Suppress hovering tyres on twisted or irregular paving.
  z-=np.maximum(0.,gap.max(axis=0)-.0057)
  points[:,2]=z;points[:,7]=rx;points[:,8]=ry
  groups[key,g]=points.tolist()
  report+=list(gap.max(axis=0))
 if report:log('wheel sets',len(report),'max pre-load deviation',round(float(np.max(report)),4))
def settle():
 import geom
 from scipy.spatial import cKDTree
 H=Height()
 A=Archive.__new__(Archive);A.file=geom.file;A.objects=geom.objects
 deck=Decks(A)
 cars(deck,instances)
 # West stair forecourt at Weiyu. Avoid duplicate rows at the service entrance.
 def forecourt(x,y,*_):
  u,v=rot(x-385.62,y-3.44,-7.)
  return -65.62<u<-39.0 and -21.14<v<-6.42
 for (k,g),items in instances.items():
  if g in ('plants/行道树','street/路灯'):
   items[:]=[i for i in items if not forecourt(*i)]
 geom.lights[:]=[L for L in geom.lights if L['name']!='路灯' or not forecourt(*L['p'])]
 fields={'plants/位育楼','plants/山林','plants/行道树','plants/林缘灌木','plants/校园成片林','plants/环湖乔木','plants/门区林带','plants/情人坡草坪','plants/竞慧湖岸','plants/门前池畔','back/山林简模'}
 aquatic=('rush','reed','lotus','flower','salvia')
 fixed=0;props=0;trees=0
 for (key,g),pts in list(instances.items()):
  if not pts:continue
  root=(g in fields) and not key.startswith(aquatic)
  terrestrial=(g=='plants' or g in ['plants/白帆','plants/润园前坡','plants/润园驿站','plants/廉园莲池','plants/山谷音乐台','plants/亲水花园','plants/半霞池','plants/竞秀湖畔']) and not key.startswith(aquatic)
  upright=(g in ['street/路灯','street/垃圾桶','street/座椅','street/单车','street/人物','street/林荫步道','back/外围交通','street/环馆步道','street/餐厅 · 行人','street/落叶']) and not key.startswith(('car','lampBanner'))
  if not(root or terrestrial or upright):continue
  p=np.array(pts,'d')
  XY=p[:,:2];Z=p[:,2].copy()
  ht=H(XY)
  near=G.sample(*XY.T)
  inside=np.isfinite(ht)
  if root or terrestrial:
   # A plant may have a planned soil or raised planter above the local bare terrain.
   k=inside if root else (inside&(np.abs(Z-near)<.485))
   if root:delta=np.clip(Z-near,-.116,.011)
   else:delta=np.clip(Z-near,-.119,.015)
   if key in ['meadow','shortgrass']:delta=np.clip(delta,-.034,.002)
   if key.startswith('litter'):delta[:]=.0004
   p[k,2]=ht[k]+delta[k]
   trees+=int(k.sum())
  elif upright:
   ground=deck.near(XY,Z,ht,up=.365,down=.81)
   if key.startswith('walker'):
    # Raised floors and some landings have their own meshes.
    plaza=(XY[:,0]>-233)&(XY[:,0]<-207)&(XY[:,1]>-24)&(XY[:,1]<-4)
    if plaza.any():
     ground[plaza]=deck.near(XY[plaza],ht[plaza],ht[plaza],up=.32,down=.25)
    k=inside&(ground>=ht-.063)&((abs(ground-Z)<.38)|plaza)
    p[k,2]=np.maximum(ground[k],ht[k])-.002
   elif key.startswith('litter'):
    p[inside,2]=np.maximum(ground[inside],ht[inside])+.001
   elif key=='bike':
    k=inside&(abs(ground-Z)<.51)
    p[k,2]=np.maximum(ground[k],ht[k])-.0052*p[k,5]
   else:
    k=inside&(abs(ground-Z)<.46)
    p[k,2]=np.maximum(ground[k],ht[k])+.002
    k=inside&(abs(Z-near)<.032)&(np.abs(ht-Z)>.11)
    p[k,2]=ht[k]+.003
   props+=int(np.sum(np.abs(p[:,2]-Z)>.019))
  fixed+=int(np.sum(np.abs(p[:,2]-Z)>.05))
  instances[(key,g)]=p.tolist()
 log('contact queries',trees,'street corrections',props,'over 5cm',fixed)
