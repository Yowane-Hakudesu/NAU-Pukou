"""Competition and assembly seating, using the seat layout in arena.nau.
Rows are instanced. Seat, back and support stay physically distinct."""
from kit import *
from repeat import instantiate
from stairwell import gang
def chairs(w,i):
 o=w.a.objects[i]
 a=np.array(w.ids[o['name']],float)
 # The centre walk on the temporary seating has to clear a diagonal player hull.
 if i==3:
  a[:,1]+=np.sign(a[:,1])*.322
  a[:,6]=pi/2
  a[:,0]=np.repeat(a[:,0].reshape(-1,34).mean(1),34)-.844
  a[:,1]=np.tile(np.mean(a[:,1].reshape(-1,34),0),30)
 return a
def strips(w,i):
 # Factor the same segment of a row even across quarter rotations.
 bins=defaultdict(list)
 for p in chairs(w,i):
  a=round(degrees(p[6]))
  x,y,z=p[:3]@rot(-a)
  bins[(a,round(y,4),round(z,4))].append(x)
 assemblies=defaultdict(list)
 for (a,y,z),xx in bins.items():
  xx=np.sort(xx)
  for row in np.split(xx,np.flatnonzero(np.diff(xx)>1.091)+1):
   n=len(row)
   parts=math.ceil(n/(10 if i>=3 else 16))
   for vals in np.array_split(row,parts):
    key=tuple((vals-vals.mean()).round(4))
    assemblies[key].append((V(vals.mean(),y,z)@rot(a),a))
 return assemblies
def tub(q,x,key):
 # Rolled front edge and kick in the rear moulding; profile follows the source seat.
 sec=[(-.223,.414,.182),(-.185,.396,.217),(-.053,.384,.227),(.106,.389,.225),(.16,.43,.223),(.191,.618,.217),(.213,.678,.193)]
 geom=[]
 for j,(y,z,h) in enumerate(sec):
  d=.022 if j<4 else .012
  b=.0 if j<4 else .038
  geom.append([[x-h,y,z+.015],[x+h,y,z+.015],[x+h,y+b,z-d],[x-h,y+b,z-d]])
 v=np.array(geom)
 tris=[]
 for j in range(len(v)-1):
  for t in range(4):
   k=(t+1)%4
   tris.extend(T4([v[j,t],v[j,k],v[j+1,k],v[j+1,t]]))
 tris.extend(T4(v[0,::-1]));tris.extend(T4(v[-1]))
 q.add(np.array(tris),key,1.049)
 q.box(x,.03,.005,.125,.134,.359,'SeatMount',solid='metal')
 q.box(x,.04,.003,.221,.19,.036,'Scissor',solid=False)
 q.box(x,.014,.311,.313,.211,.056,'SeatMount',solid=False)
 q.box(x,.154,.56,.073,.019,.041,'ChairCream',solid=False)
 q.box(x,-.032,.36,.444,.374,.057,None,solid='chair')
 q.beam([x,.155,.397],[x,.224,.675],.425,.053,None,'chair')
def folding(q,x,kind):
 mat='Nickel' if kind==3 else 'GymBlack'
 col='ChairCream' if kind==3 else 'DaisBlue'
 q.box(x,-.031,.412,.409,.343,.044,col,solid='chair')
 q.box(x,.176,.642,.389,.044,.233,col,solid='chair')
 for s in [-1,1]:
  u=x+s*.196
  q.beam([u,-.173,.008],[u,.156,.421],.026,.031,mat,'metal')
  q.beam([u,.172,.008],[u,-.119,.427],.026,.031,mat,'metal')
  q.beam([u,-.119,.423],[u,.181,.887],.026,.033,mat,'metal')
 q.box(x,.182,.864,.401,.032,.032,mat,solid='metal')
def populate(g,p,w,types):
 total=0
 for i in types:
  freq=strips(w,i)
  for j,(row,instances) in enumerate(freq.items()):
   tag='gym_ch%d_%02d'%(i,j)
   q=Geo(tag,yaw=0)
   for x in row:
    if i<3:tub(q,x,['SportsRed','VinylRed','SeatViolet'][i])
    else:folding(q,x,i)
   # No light leaks below the chairs while keeping all their empty spaces.
   spans=np.array_split(row,max(1,len(row)//8))
   feet=[]
   for span in spans:
    feet.append(boxpts(np.mean(span),.004,.384,np.ptp(span)+.427,.397,.064)[TRI])
   for v,a in instances:
    g.occluders.append(np.concatenate(feet)@rot(a)+v)
   poses=[(g.where(v),a+g.yaw) for v,a in instances]
   instantiate(q,p,poses,ao=7,fade=3510 if i<3 else 2710,limit=9550)
   total+=len(row)*len(poses)
  print('Seat groups',w.a.objects[i]['name'],len(freq),sum(len(e)for e in freq.values()),len(chairs(w,i)),flush=True)
 return total
# x along rows, y away from the court for a stand on the north side.
def longbank(g,a):
 def P(x,y,z):return V(x,y,z)@rot(a)
 def box(x,y,z,w,d,h,k='BowlSteps',solid='stairs',lux=1.):
  return g.box(*P(x,y,z),w,d,h,k,a,solid,lux)
 def piece(l,r,y,d,z,skin='TierEnd'):
  w=r-l;x=(l+r)*.5
  box(x,y+.5*d,0,w,d,z-.087,skin)
  box(x,y+.5*d,z-.088,w,d,.088)
  box(x,y+.007,z-.085,w,.027,.064,'Silver',False)
 # Service doors beneath the aisle and folded steel framing of the retractable tiers.
 small=[(-18.997,-11.025),(-9.598,-1.624),(1.624,9.598),(11.025,18.997)]
 for j in range(8):
  y=10.834+.7045*j; z=.27+j*.385
  for l,r in small:piece(l,r,y,.7045,z,'Scissor')
  for x in [-10.31,10.31]:
   for step in range(2):
    Z=z-(.135 if j==0 else .1925)*(1-step)
    Y=y+.35225*step
    box(x,Y+.176125,.0,1.428,.35225,Z)
    box(x,Y+.031,Z-.027,1.427,.059,.027,'Silver',False)
  for x in [-18.966,-1.662,1.662,18.966]:
   g.pole(*P(x,y+.091,z-.005),.023,.923,'Nickel',7,'metal')
   for h in [.44,.966]:
    g.rod(P(x,y,z+h-.077),P(x,y+.7045,z+h+.308),.022,'Nickel',7,'metal')
 # Continuous mid-tier gallery. New steps are cut into the tiers, never laid
 # across an uncut slab. Four portal tunnels remain open below its corners.
 for s in [-1,1]:
  box(s*10.57,17.48,.002,16.862,2.036,3.06,'TierEnd')
  box(s*2.071,17.448,0,.17,2.253,3.205,'GymOak')
  for x in [-10.31,10.31]:
   if x*s<0:continue
   box(x,16.545,2.845,1.428,.389,.302)
 # The clear passage along the mid deck is 1.79 m wide.
 box(0,17.53,3.071,41.52,1.789, .314)
 for l,r in [(-20.773,-11.054),(-9.568,9.568),(11.054,20.773)]:
  box((l+r)*.5,16.533,3.052,r-l,.206,.333)
  gang(g,P(l,16.591,3.387),P(r,16.591,3.387),.99,'Nickel','Silver',True)
 # Closed equipment store visible between the portable banks.
 box(0,18.265,.0,4.124,.252,3.151,'GymOak')
 for s in [-1,1]:
  box(.798*s,18.118,.006,1.538,.097,2.518,'Steel','metal')
  box(.798*s,18.057,.413,1.383,.029,1.934,'GlassDark',False)
  box(.103*s,18.001,.65,.039,.048,.74,'Nickel',False)
 box(0,18.076,2.69,1.682,.147,.33,'RoomBlue')
 g.sign(P(0,17.989,2.856),'器材室',1.037,.245,a,'Snow')
 aisle=(-18.673,-6.386,6.386,18.673)
 banks=[(-20.737,-19.37),(-17.973,-7.083),(-5.689,5.689),(7.083,17.973),(19.37,20.737)]
 for j in range(15):
  y=18.424+.713*j;z=3.812+.431*j
  for l,r in banks:piece(l,r,y,.713,z)
  for x in aisle:
   for step in [0,1]:
    Y=y+.3565*step
    Z=z-.2155*(1-step)
    box(x,Y+.17825,3.112,1.396,.3565,Z-3.112)
    box(x,Y+.019,Z-.049,1.385,.047,.043,'GymOak',False)
    if j%3==1 and step==0:box(x+.443,Y-.004,Z-.116,.143,.037,.048,'ExitLight',False)
 # Rear aisle below clerestories and lit handrails.
 box(0,29.852,0,41.53,1.466,9.846,'TierEnd')
 for s in [-1,1]:
  g.rail(P(20.739*s,29.132,9.846),P(20.739*s,30.53,9.846),1.084,'Silver')
def shortbank(g,a):
 def P(x,y,z):return V(x,y,z)@rot(a)
 def box(x,y,z,w,d,h,k='BowlSteps',solid='stairs',lux=1.):
  return g.box(*P(x,y,z),w,d,h,k,a,solid,lux)
 # End stands with the red movable bleachers folded underneath.
 box(0,23.613,-.089,31.453,5.813,3.402,'TierEnd')
 box(0,20.68,.164,31.472,.084,3.13,'GymOak')
 # Fold the two outermost sections tight against the supporting wall so
 # court access does not squeeze between two perpendicular banks of seats.
 for t,w,d,front in [(0.,17.152,.918,19.508),(-11.835,6.516,.231,20.416),(11.835,6.516,.231,20.416)]:
  for i in range(8):
   z=.34+.357*i
   box(t,front+.11+d*.5,z-.25,w,d,.289,'Shroud',False)
   box(t,front+.081,z,w+.014,.089,.057,'Nickel',False)
   box(t,front+.119,z-.213,w-.02,.151,.188,'ClaretSeat',False)
   for u in np.linspace(t-w*.49,t+w*.49,round(w/.863)):box(u,front+.055,z-.227,.039,.097,.232,'SeatMount',False)
  box(t,front+.084+.5*d,2.94,w-.026,d+.068,.285,'Shroud',False)
  box(t,front+.05+d*.5,.081,w+.019,d+.108,3.148,None,'metal')
 for i in range(6):
  y=20.786+.752*i;z=3.524+.326*i
  for l,r in [(-15.729,-9.749),(-8.291,8.291),(9.749,15.729)]:box((l+r)*.5,y+.376,3.307,r-l,.752,z-3.307)
  for x in [-9.02,9.02]:
   for j in range(2):
    Z=z-.163*(1-j)
    box(x,y+.188+.376*j,3.304,1.46,.376,Z-3.304)
 box(0,25.9,3.299,31.46,1.204,1.855)
 gang(g,P(-15.705,20.797,3.516),P(15.705,20.797,3.516),1.001,'Steel','Nickel',True)
 for s in [-1,1]:
  # Mezzanine and turnover under the violet wedge. There is room for a
  # standing player beneath it from either end of the main concourse.
  box(17.079*s,23.482,3.056,2.712,6.181,.33)
  box(16.611*s,25.769,3.379,1.768,1.348,1.766)
  for j in range(9):
   y=20.856+.669*j; z=3.761+.494*j; d=4.935+.567*j
   box((18.464+d*.5)*s,y+.334,.002,d,.669,z-.002)
   g.pole(*P(18.508*s,y+.039,z),.021,.947,'Silver',8,'metal')
   g.rod(P(18.508*s,y,z+.907),P(18.508*s,y+.669,z+1.401),.03,'Silver',8,'metal')
  box(s*24.185,27.568,0,11.34,1.893,8.065,'TierEnd')
  gang(g,P(15.777*s,20.53,3.409),P(18.421*s,20.53,3.409),.991,'Steel','Nickel',True)
  # Standing route onto the side seats, increasing in height toward the top.
  for j in range(10):
   y=21.584+.34*j
   box(s*16.605,y+.17,3.384,1.731,.34,.177*(j+1))
  gang(g,P(s*17.537,21.59,3.478),P(s*17.537,25.105,5.242),.938,'Steel','Silver',False)
