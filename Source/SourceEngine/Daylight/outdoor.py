"""Exterior collision uses the final render coordinates, including curves and articulated bridges."""
from parts import *
from map_support import bridge_paths
from street import post
def include(i,f,k,q):
 if i in EXCLUDE or i in (427,467,378,475,476,518,519,520,521,522,523,524,525,526,527,528,530,532):return False
 if 155<=i<163 and k=='Jade':return False
 if f=='face':return False
 if i==125 and k in ['WaterStill','Granite','Silver']and np.linalg.norm(q.mean(0)[:2]-[-221.231142,476.138169])<6.25:return False
 if i in [145,150]:
  if f=='pipe' and k in ['Line','Silver','Snow']:return False
  if i==150 and k in ['Steel','Silver','ColdLamp']:return False
  if k in ['Track','Concrete','Dirt','CourtRed','Pitch0','Pitch1','PetalCrimson']:return False
  if k=='GlassDark' or (i==145 and abs(q[:,0].mean()-179.29)<8.5 and q[:,1].mean()>410.):return False
  if np.ptp(q[:,2])<.21 and q[:,2].max()< (1.3 if i==145 else 3.2):return False
 if i==373 and not (k in ['TreePaint','Lime'] or (k=='Granite' and q[:,2].max()>-.078)):return False
 if i==502 and k in ['Seal','Road','Tarmac','Flag','Portal']:return False
 if i==368 and k=='Paver' and np.ptp(q[:,2])<.02:return False
 if i==372 and k in ['Sand','Edge']:return False
 if i in [372,373,374]and k in ['StoneBorder','Edge']and np.ptp(q[:,2])<.098:return False
 if i<166 and k in ['RoomBlue','RoomWarm','RoomPale','RoomDark','RoomGrey','Screen','Alu','Curtain'] and f=='block' and min(dims(q))<.12:return False
 if i==374 and k in ['Flag','PetalGold']:return False
 if i in range(155,164) and k=='Concrete':return False
 if f=='block':
  D=np.sort(dims(q));w,d,h=D
  if w<.008:return False
  if i==147 and k in ['Zinc','Steel','Alu'] and w<.045:return h>1.21
  if i in [145,150] and k in ['Snow','Line','LineYellow']:return h>.73 and w>.032
  if i in range(155,164) and k=='Jade':return h>1.45 and w>.04
  if i in [119,120,121,101,102,103,126,147,148,149,151,368,370,372,374,375,376,424,425,426,466,472,477,497,499,502,511,512]:
   return (w>=.043 and d>=.075 and h>.46)or (d>.31 and w>=.03 and h>.26)or (d>.16 and h>1.8) or (h>.84 and w>=.041 and q[:,2].max()-q[:,2].min()>.46)
  if i==428:return h>.9 and w>.041
  # Ignore small trim, spandrels and glazing bars already backed by a wall.
  if h<.43:return False
  if k in ['GlassDark','Skyglass','Gate','Railing']and d>.8 and w>.016:return True
  if k in ['Cap','Lime','Edge','Zinc','Sand','Deyi']and w<.133 and d<.4:return False
  if w<.048 and (d<.5 or h<1.35):return False
  if d>.327 and w>.09 and h>.59:return True
  if d>1.15 and h>1.47 and w>=.038:return True
  if w>.123 and h>1.22:return True
  if w>.065 and h>.93 and q[:,2].max()-q[:,2].min()>.76 and d>.12:return True
  return False
 if f=='pipe':
  r=np.linalg.norm(q[::2].mean(0)-q[0])
  if i in [145,150,147,428] and r<.026:return False
  return r>=.024 and max(np.ptp(q,0))>.52
 if f=='post':
  r=np.linalg.norm(q[:len(q)//2].mean(0)-q[0]);h=np.ptp(q[:,2])
  if i in [145,150,155,156,157,158,159,160,161,162,163,374]:return (h>.35 and r>=.025)or h>.64
  return r>.034 and (h>.397 or (r>.265 and h>.07))
 if f=='prism':return np.ptp(q[:,2])>.036 and min(np.ptp(q,0)[:2])>.21
 if f=='arch':return np.ptp(q[:,2])>.07 and np.linalg.norm(q[0]-q[3])>.079
 if f=='other':
  if i in [377,474,533]:return True
  d=np.sort(np.ptp(q,0))
  return d[0]>.047 and d[1]>.206 and d[2]>.3 and (len(q)<16 or k in ['Boulder','StoneBorder','RoofFelt','Cap','Bronze','RockWhite'])
 return False
def bridge(w,group):
 for code,P in bridge_paths(w).items():
  wd=2.668 if code=='W-04'else 2.558
  for a,b in zip(P,P[1:]):
   d=b-a;l=np.linalg.norm(d[:2])
   D=d[:2]/l;N=np.array([-D[1],D[0]])
   e=.021;p=a-e*d/l;q=b+e*d/l
   v=np.r_[N,0]
   def slab(j,k,z,t):
    s=np.array([p+v*j,q+v*j,q+v*k,p+v*k])
    group.append(xyz(np.vstack([s+[0,0,z],s+[0,0,t]])))
   slab(-wd*.5,wd*.5,-.408,0.)
   for sign in (-1,1):
    mid=(wd*.5-.139)*sign
    slab(mid-.068,mid+.068,-.075,1.03)
 # Vertical end piers for both bridges, without a box over the navigable span.
 for i in [427,467]:
  for f,k,q in pieces(w.a,i):
   if f=='post' and np.ptp(q[:,2])>.5 or f=='block' and min(dims(q))>.135 and np.ptp(q[:,2])>1.1:
    for s in convex_shapes(f,k,q):group.append(xyz(s))
def platform(w,surface,rails):
 v=w.a.objects[521]['frame']
 def emit(q,arr):arr.append(frame(521,q@rot(v[3])+v[:3]))
 emit(boxpts(0.,-185.905,1.099,31.40,17.547,.177),surface)
 for x,y,ww,d in [(0,-177.448,31.27,.125),(-15.53,-185.91,.125,17.027),(15.53,-185.91,.125,17.027)]:
  for h in [1.57,1.83,2.108,2.35]:emit(boxpts(x,y,h,ww,d,.074),rails)
  for k in np.linspace(-.492,.492,1+math.ceil(max(ww,d)/1.4)):
   emit(boxpts(x+ww*k if ww>1 else x,y+d*k if d>1 else y,1.277,.091,.091,1.121),rails)
 for i in [523,526]:
  o=w.a.objects[i];P=w.a.mesh(o)[0];m=P.min(0);d=P.max(0)
  emit(boxpts(*(m[:2]+d[:2])*.5,m[2],*(d-m)),surface)
  P=w.a.mesh(w.a.objects[i+1])[0]
  # A tight set of slices around each raised letter also leaves its counter open.
  for j in range(4):
   lo=P[:,2].min();step=np.ptp(P[:,2])/4;z=lo+j*step
   pts=P[(P[:,2]>=z-.014)&(P[:,2]<=z+step+.014)]
   # Extruded strokes are sampled at the bounding edges and from the faces.
   if len(pts)<3:continue
   pp=w.tris(w.a.objects[i+1],False)[0]
   pp=(pp-np.asarray(v[:3]))@rot(-v[3])
   spans=[]
   for tri in pp[(pp[:,:,2].max(1)>z+.001)&(pp[:,:,2].min(1)<z+step-.001)]:
    spans.append([float(min(tri[:,0])),float(max(tri[:,0]))])
   runs=[]
   for a,b in sorted(spans):
    if runs and a<runs[-1][1]+.051:runs[-1][1]=max(runs[-1][1],b)
    else:runs.append([a,b])
   for a,b in runs:
    if b-a>.02:emit(boxpts((a+b)*.5,(m[1]+d[1])*.5-.012,z,b-a,.172,step),surface)
def border(w,volume):
 for k,a,pts in w.scene['instances']:
  if not k.startswith('context'):continue
  T,_,_=w.base(k)
  lo=T.min((0,1));hi=T.max((0,1))
  base=boxpts(*((lo[:2]+hi[:2])*.5),lo[2],*(hi-lo))
  for p in pts:
   if w.around(p):volume.append(xyz(w.transform(base,p)))
def solve():
 w=world();ar=w.a
 groups=defaultdict(list);stats={};n=0
 for i,o in enumerate(ar.objects):
  if i<16 or i in EXCLUDE or o['group'].split('/')[0]in ['back','proto','future','plants','proxy']or o['name'][:3].isdigit()or (165<i<368):continue
  if i in range(409,423) or i in range(518,533):continue
  src='build' if i<145 or i==165 else 'field' if i<=164 else 'gate' if i in range(371,380) or i==533 else 'path'
  grp=groups[src];len0=len(grp)
  for f,k,q in pieces(ar,i):
   if not include(i,f,k,q):continue
   for raw in convex_shapes(f,k,q):
    if i==370 and k=='Deck' and len(q)==60:continue
    s=frame(i,raw)
    if i==370 and k=='Deck':s[s[:,2]>1.*M,2]=1.174*M
    if min(np.ptp(s,axis=0))<.41 or np.linalg.svd(s-s.mean(0),compute_uv=False)[-1]<.438:continue
    grp.append(s)
  stats[i]=[o['name'],len(grp)-len0]
  if i%30==0:print(years(),i,{k:len(v)for k,v in groups.items()},flush=True)
 bridge(w,groups['walk'])
 platform(w,groups['timber'],groups['metal'])
 border(w,groups['edge'])
 writejs(TMP/'out_stats.json',stats)
 print('stats',sorted(stats.items(),key=lambda v:-v[1][1])[:10])
 with open(TMP/'outbound.bin','wb')as f:pickle.dump(groups,f,protocol=4)
 return groups
if __name__=='__main__':
 groups=solve()if '--cached'not in sys.argv else pickle.loads((TMP/'outbound.bin').read_bytes())
 if '--stats' not in sys.argv:
  p=Pack('shell')
  for n,q in groups.items():p.collisions(q,n,{'metal':'metal','timber':'wood'}.get(n,'concrete'),step=3320 if n!='build'else 2550)
  p.save()
