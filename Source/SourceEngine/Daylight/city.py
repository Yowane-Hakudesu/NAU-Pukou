"""Rigid building frames, shared by visible meshes and VPhysics."""
from studio2 import *
import legacy,terrain2,northline,siteplans,cafesite,jxsite,fieldlane,bankplan
@lru_cache(None)
def world():return World()
# Every replacement has an independent, walkable mesh.
EXCLUDE={16,17,18,19,24,25,28,29,37,42,43,95,143,118,151,164,165,166,367,502,513,514,515}
SIGN_SKIP={0,1,2,7,8,10,11,23,24,64,65,66,67,68,70,71,74}
HOST={3:20,5:21,9:26,12:30,14:31,15:32,16:32,17:35,18:99,19:101,20:102,21:102,22:103,61:122,62:124,63:134,64:143,65:143,66:143,67:143,69:147,71:165}
for i in range(25,31):HOST[i]=119
for i in range(31,61):HOST[i]=121
@lru_cache(None)
def basis(i):
 a=world().a
 if i==120:i=121
 if i in [148,149]:i=147
 p=np.array(a.objects[i]['frame'][:3])
 # Slightly compress only the height of non-playable large background blocks.
 J=nominal(p[:2],32.)@ROT.T
 z=31.6 if i in range(20,116) and i not in [26,27,28,29,30,35,101,102,103] else M
 J[0,1]=J[1,0]=0.
 J=J.clip(0.,31.)
 J[0,0]=max(19.5,J[0,0]);J[1,1]=max(19.5,J[1,1])
 if i in [22,23,30]:p=V(89,154,2.5);J=np.eye(2)*25.8;z=31.6
 if i in [24,25,28,29]:p=V(204,6,1.4);J=np.eye(2)*25.5;z=31.6
 if i in [145,147]:p=V(180,335,1.15);J=np.eye(2)*25.1
 if i in [150,151]:p=V(429,148,3.05);J=np.eye(2)*25.
 if i==16:p=V(0,0,0);J=np.eye(2)*M
 if i==101:J=np.eye(2)*25.
 if i==125:z=30.5
 if i in [133,134,135,136,137,138,139]:z=31.8
 if i in [42,43,44,45,46,47,48,49,50,51,95,96,97,98,99,100]:
  J=np.eye(2)*23.6
 v=np.eye(3);v[:2,:2]=J;v[2,2]=z
 offset=siteplans.RISE0*M if i in [31,121] else 0.
 base=xyz(p)+V(0,0,offset)
 if i==130:base+=V(-1.17,8.137,0.)@rot(A+30.)*M
 if i==36:base+=V(-2.439,.0,.0)@rot(A+30.)*M
 return p,base,v@rot(A)
def frontedge(x):
 # Pull back just the cantilever on the north end of the Zhonghe plaza.
 # Use identical clipping for visual and physical vertices.
 match=((abs(x[...,0]-277.751)<.027)&(abs(x[...,1]-55.216)<.027)&(x[...,2]<8.899))
 if match.any():
  x=x.copy();x[...,0][match]=305.081
 return x
def frame(i,x):
 if i==31:x=frontedge(x)
 if 16<=i<=165 or i in [375,376,377,378,425,426,466,474,475,476,477,497,498,499,500]:
  if i in [378,426,475,476,477,498,500]:i={378:377,426:425,475:474,476:474,477:474,498:497,500:499}[i]
  p,q,J=basis(i)
  return (x-p)@J+q
 # Keep the platform, accessories and sign attached around a common local origin.
 if i in [371,372,518,519,520,521,522,523,524,525,526,527,528,533]:
  v=np.array([172.,-167.4,0])
  return (x-v)*[30,30,M]@rot(A)+xyz(v)
 if i in [530,532] or (i==374 and np.all(x[...,2]>.5)):
  v=np.array([300.73,-294.23,0])*np.sqrt(.5)
  return (x-v)*M@rot(A)+xyz(v)
 if i==374:
  v=np.array([300.73,-294.23,0])*np.sqrt(.5)
  x=np.asarray(x)
  wt=np.clip((304.3-(x[...,0]-x[...,1])*.70710678119)/2.7,0,1)
  return ((x-v)*M@rot(A)+xyz(v))*wt[...,None]+xyz(x)*(1-wt[...,None])
 return xyz(x)
def sign_map(g,t):
 if g!=7:return frame(HOST.get(g,-1),t)
 Y=t.mean(1)[:,1];out=np.empty_like(t)
 for i,a,b in [(24,21,128),(29,-15,21),(25,-100,-15)]:
  keep=(Y>=a)&(Y<b);out[keep]=frame(i,t[keep])
 assert np.all((Y>=-100)&(Y<128))
 return out
def in_removed_area(q):
 X,Y=q[...,0],q[...,1]
 return bankplan.clear(X,Y)|fieldlane.clear(X,Y)|jxsite.removed(X,Y)|cafesite.removed(X,Y)|northline.ry_clear(X,Y)|siteplans.removed(X,Y)|northline.clear(X,Y)|((abs(X-41.4)<37.2)&(abs(Y-439.87)<34))|((abs(X-124.49)<47.4)&(abs(Y+505.66)<78.))|((X>244.12)&(X<301.7)&(abs(Y-54.)<10.94))
def equipment(q,b):
 return (q-b)@rot(A)*M+xyz(b)
def hoopbase(item,side):
 x,y,z,sx,sy,sz,r,*_=item
 return np.array([x,y,z])+V(0,side*14.67*sy,0)@rot(degrees(r))
def hoops(t,T):
 from scipy.spatial import cKDTree
 bases=np.array([hoopbase(item,s)for k in ['hoops','hoops_blue']for item in world().ids[k]for s in [-1,1]])
 d,idx=cKDTree(bases[:,:2]).query(T[:,:,:2].mean(1))
 use=d<2.745
 t[use]=equipment(T[use],bases[idx[use],None])
 return t
def edit(r,T,N,U,J,G,B,pack):
 keep=J!=b'hidden'
 m=T.mean(1)
 if pack=='campus':
  keep&=~np.isin(G,sorted(EXCLUDE|{65535}))
  # Replaced the continuous, closed court cages with full-height nets
  # and open portals in courtgate.py, including the physical barriers.
  keep&=~((G>=155)&(G<163)&(B==KEYS.index('Jade')))
  keep&=~((G==155)&(B==KEYS.index('Concrete')))
  # Delete *both* the LED board and its steel frame and columns.
  keep&=~((G==145)&(np.abs(m[:,0]-179.29)<8.5)&(m[:,1]>410.))
  keep&=(G!=373)|np.isin(B,[KEYS.index(k)for k in ('TreePaint','Lime')])|((B==KEYS.index('Granite'))&(T[:,:,2].max(1)>-.078))
  # The activity centre has a planted stone island, not a water jet.
  keep&=~((G==125)&(np.hypot(m[:,0]+221.231142,m[:,1]-476.138169)<6.241)&np.isin(B,[KEYS.index(k)for k in ['WaterStill','Granite','Silver']]))
  for i,y0 in [(145,52.5),(150,40.5)]:
   ii=np.where(G==i)[0]
   if len(ii):
    loc=world().a.objects[i]['frame']
    rel=(m[ii]-loc[:3])@rot(-loc[3])
    oldnet=(abs(rel[:,0])<3.82)&(abs(abs(rel[:,1])-y0)<1.951)&(T[ii,:,2].max(1)>loc[2]+.096)
    if i==150:oldnet|=(abs(rel[:,0])>25.5)&np.isin(B[ii],[KEYS.index(k)for k in ['Steel','Silver','ColdLamp']])
    keep[ii[oldnet]]=False
  # Small gutter meshes were projected to the actual road layer.
  keep&=~((G==502)&np.isin(B,[KEYS.index(k)for k in ('Seal','Road','Tarmac')]))
 elif pack=='sign':
  keep&=~np.isin(G,sorted(SIGN_SKIP|{65535}))
 elif pack=='props':
  if 'cover' in r['source']:keep[:]=False
  if 'hoops'in r['source']:keep&=~((m[:,0]>153)&(m[:,0]<199)&(m[:,1]>419)&(m[:,1]<461.2))
 elif pack=='garden':keep&=~in_removed_area(m)
 T,N,U,J,G,B=[v[keep]for v in (T,N,U,J,G,B)]
 if not len(T):return None
 if pack in ['campus','sign']:
  t=np.empty_like(T)
  for i in np.unique(G):
   mask=G==i
   t[mask]=(frame if pack=='campus'else sign_map)(int(i),T[mask])
 elif pack=='props':
  host=147 if 'skySeat' in r['source'] else 119 if 'foodtable'in r['source'] else -1
  t=frame(host,T).astype('f')
  if any(k in r['source']for k in ['rail','bollard','life']):
   import jstreet
   t=jstreet.realign(t)
  if 'hoops' in r['source']:t=hoops(t,T)
 elif pack=='detail':
  host=497 if '晚归'in r['source']else 499
  t=frame(host,T).astype('f')
  if 'hoops' in r['source']:t=hoops(t,T)
 else:t=xyz(T).astype('f')
 N=N@rot(A).astype('f')
 ok=inside(t,R-16).all(1)
 if pack=='campus' and (G==370).any():
  import docklight
  J=docklight.bridge(t,N,U,J,G,B,ok)
 if not ok.any():return None
 return t[ok],N[ok],U[ok],J[ok]
def visual(key):
 pool=Pack(key)
 for r,data in legacy.yield_mesh(key):
  if r['model'].startswith('prop_'):continue
  items=edit(r,*data,key)
  if items is None:continue
  fade=round(r['fade']*25.6)
  if key=='sign':fade=6700
  if key=='props' and 'skySeat'in r['source']:fade=7000
  pool.addworld('n2_'+r['model'],*items,fade=fade,src=r['source'][:110])
 pool.save()
def sky():
 import horizon
 horizon.build()
if __name__=='__main__':
 for key in (sys.argv[1:] or ['campus','sign','detail','props','garden','wateredge','border','sky']):
  if key=='sky':sky()
  else:visual(key)
