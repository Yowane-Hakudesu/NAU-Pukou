"""Original, unbranded street vehicles for the campus. Metre units.
Beltline, wheel openings, tyres and glazing are shaped with separate profiles.
The front of every vehicle lies along the local +X axis.
"""
from geom import *
from scipy.interpolate import PchipInterpolator as curve

def band(m,rows,material,reverse=False,loop=False):
 ids=[]
 for row in rows:
  index=len(m.v)
  m.v.extend(row);ids.append(list(range(index,len(m.v))))
 for i,(a,b) in enumerate(zip(ids,ids[1:])):
  for j in range(len(a)-(0 if loop else 1)):
   k=(j+1)%len(a)
   ma=material if isinstance(material,str) else material(i,j)
   face=(a[j],b[j],b[k],a[k])
   m.idx(ma,*face[::-1] if reverse else face)
def path(m,points,r,ma,n=6):
 for p,q in zip(points,points[1:]):m.rod(p,q,r,ma,n,caps=False)
def blend(a,b,t):return (1-t)*a+t*b
def profile(keys):
 p=curve(*np.array(keys,float).T)
 return lambda x:float(p(x))
def wheel(m,x,s,axle,r,nstyle):
 # Tyre shoulders, bead seat and an inset cast rim.
 z=r-.003
 def ring(radius,y,n=30,turn=0):
  return [(x+radius*cos(2*pi*i/n+turn),s*(axle+y),z+radius*sin(2*pi*i/n+turn)) for i in range(n)]
 def revolved(rows,ma):
  band(m,[ring(rad*r,d) for rad,d in rows],ma,reverse=s<0,loop=True)
 loops=[(.646,-.096),(.742,-.111),(.853,-.115),(.912,-.11),(.969,-.095),(.996,-.072),(1.,-.039),(.992,-.037),(.992,-.03),(1.,-.029),(1.,.029),(.992,.031),(.992,.038),(1.,.04),(.996,.073),(.976,.093),(.946,.103),(.865,.115),(.741,.117),(.678,.113),(.646,.106),(.648,-.096)]
 revolved(loops,'Tyre')
 revolved([(.659,.094),(.7,.106),(.698,.117),(.666,.121),(.624,.111),(.612,.092),(.598,-.074),(.643,-.098)],'WheelAlloy')
 revolved([(.835,.114),(.842,.118),(.853,.116)],'Sidewall')
 revolved([(.892,.113),(.898,.115),(.907,.112)],'Sidewall')
 def disc(y,y1,radius,mater,n=22):
  m.rod((x,s*(axle+y),z),(x,s*(axle+y1),z),r*radius,mater,n,caps=True)
 disc(-.097,.059,.586,'Steel')
 disc(.057,.071,.555,'Disc')
 disc(.071,.081,.276,'Zinc')
 disc(.08,.108,.232,'WheelAlloy')
 n=[5,10,6,8,5][nstyle]
 def pt(d,az,y):
  a=radians(az)
  return (x+d*r*cos(a),s*(axle+y),z+d*r*sin(a))
 for k in range(n):
  a=k*360/n+14
  for j in ([-1,1] if nstyle in [0,4,2] else [1]):
   q=5*j if nstyle in [0,2,4] else 0
   row=[]
   for d,y,half,ang in [(.173,.11,8,a+q*.3),(.371,.094,5.85,a+q),(.588,.106,3.49,a+q*1.65+3.1),(.646,.107,3.2,a+q*1.79+4.2)]:
    row.append([pt(d,ang-half,y-.022),pt(d,ang-half,y),pt(d,ang+half,y),pt(d,ang+half,y-.022)])
   band(m,row,lambda ii,jj:'WheelAlloy' if jj==1 else 'Disc',reverse=s<0)
 for k in range(5):m.rod(pt(.155,72*k,.106),pt(.155,72*k,.116),.0085,'Zinc',6,caps=True)
 disc(.106,.119,.094,'Steel',12)
 disc(.119,.122,.066,'WheelAlloy',12)

def vehicle(m,i,ma):
 suv=i in [0,2]
 hatch=i==3
 wheel_r=[.35,.327,.357,.309,.344][i]
 base=[1.382,1.392,1.445,1.278,1.484][i]
 end=[2.275,2.297,2.372,2.089,2.403][i]
 W=[.938,.917,.956,.893,.936][i]
 top=[1.672,1.439,1.713,1.481,1.499][i]
 gap=wheel_r+.056
 arch_z=wheel_r+.022
 sill=.201 if suv else .151
 y_axle=W-.127
 rear=-base+.018;front=base+.024
 axles=(rear,front)
 # Plan shoulder, belt line and the roll into the bonnet.
 width=profile([(-1,.674),(-.982,.83),(-.942,.94),(-.885,.983),(-.69,1),(-.49,.985),(0,.976),(.54,1.0),(.71,.993),(.861,.953),(.952,.822),(.985,.697),(1.,.457)])
 belt=profile([(-1.,.797),(-.927,.933),(-.756,.946),(-.46,.941),(-.084,.889),(.42,.873),(.58,.869),(.81,.802),(.932,.716),(1.,.565)])
 def arch(x):return min(abs(x-a) for a in axles)
 def w(x):return width(x/end)*W
 def b(x):return belt(x/end)+(.076 if suv else 0.)
 def low(x):
  # Circular cutout continued down as a slightly flared tangent.
  d=arch(x)
  return (arch_z+sqrt(max(0.,gap**2-d**2))) if d<gap-.0001 else (sill+.058*(abs(x)/end)**3)
 xs=np.r_[np.linspace(-end,end,29),np.array([-.997,-.991,-.98,-.963,-.92,.92,.948,.969,.981,.991,.997])*end]
 for a in axles:
  xs=np.r_[xs,[a+gap*cos(t) for t in np.linspace(0,pi,21)],a-gap-.033,a+gap+.033]
 xs=np.unique(np.round(xs,5))
 for s in [-1,1]:
  rows=[]
  for x in xs:
   X=w(x);L=low(x);z=b(x);gap0=z-L
   pts=[(.93,L),(.963,L+.017),(.99,L+.093*gap0),(.995,L+.19*gap0),(.981,L+.41*gap0),(.992,z-.205*gap0),(1.0,z-.102*gap0),(.987,z-.069*gap0),(.972,z-.016*gap0),(.948,z)]
   rows.append([(x,s*X*c,h) for c,h in pts])
  band(m,rows,lambda k,j:'Tyre' if j==0 and suv else ma,reverse=s>0)
  # A single, continuous upper body, gently crowned in the centre.
  rows=[]
  for x in xs:
   brightness=.068+.012*cos(2.43*x)
   rows.append([(x,s*w(x)*.948*t,b(x)+brightness*(1.-t*t)) for t in np.linspace(0,1,8)])
  band(m,rows,ma,reverse=s<0)
  for a in axles:
   shape=[[ (a+rad*cos(j),s*offset,arch_z+rad*sin(j)) for rad,offset in [(gap+.033,W*.982),(gap+.013,W+.001),(gap,W+.005),(gap,W-.046),(gap,W-.204)] ] for j in np.linspace(0,pi,23)]
   band(m,shape,lambda i,j:('WheelArch' if suv else ma) if j<2 else 'Tyre',reverse=s<0)
   # Dark wheel wells behind the tyres.
   m.rod((a,s*(W-.287),arch_z),(a,s*(W-.209),arch_z),gap+.008,'Tyre',22,caps=True)
   wheel(m,a,s,y_axle,wheel_r,i)
  # Rocker crease and the shut lines. Wing and doors share the same crease.
  start=rear+gap+.056;stop=front-gap-.057
  m.beam((start,s*(W*.928),sill+.023),(stop,s*(W*.929),sill+.013),.087,.072,'WheelArch' if suv else ma)
  path(m,[(x,s*w(x)*.976,sill+.116)for x in np.linspace(start,stop,9)],.009,'Nickel',7)
  for a in (start-.273,-.193,stop-.086):
   points=[]
   for t in np.linspace(0,1,10):
    x=a+(.284 if a<start else -.029)*(1.-t)**2
    zl=max(low(x),sill+.094)
    l=blend(zl,b(x)-.003,t)
    points.append((x,s*(w(x)*(.988+.008*cos(pi*3.44*t))+.003),l))
   path(m,points,.0057,'WheelArch',5)
  for x in [-.829,.047]:
   m.orb(x,s*w(x)*.999,b(x)-.098,.098,.023,.021,'WheelArch',12,5)
   m.orb(x-.009,s*w(x)*1.014,b(x)-.095,.082,.019,.012,ma if hatch else 'Nickel',12,5)
  # Sill reinforcement follows the base of the side glazing.
  path(m,[(x,s*w(x)*.969,b(x)+.002) for x in np.linspace(-end*.75,end*.455,22)],.011,'Nickel',6)
 m.box(0,0,sill-.013,2*end-.426,1.248,.187,'WheelArch')
 for e in [-1,1]:
  x=e*end;H=b(x);W0=w(x)
  columns=np.linspace(-1.,1.,15)
  rows=[]
  for t in columns:
   upper=H+(.068+.012*cos(2.43*x))*(1-t*t)
   delta=(.025+.023*abs(t))
   rows.append([(x,.93*W0*t,sill+.034),(x,.988*W0*t,sill+.083),
    (x+.005*e,.994*W0*t,H-.108),(x+.003*e,.97*W0*t,upper-delta),
    (x,.948*W0*t,upper)])
  band(m,rows,ma,reverse=e<0)
  for j in (-1,1):
   m.face(ma,(x,W0*.96*j,sill+.037),(x,W0*j,H-.032),(x,.948*W0*j,H))
  # Cabin built around two swept screens with a cambered roof.
 screenF=1.021+(.084 if hatch else .012)
 screenB=-end*(.92 if suv or hatch else .785)
 frontTop=.36 if suv else (.384 if hatch else .214)
 rearTop=-end*(.814 if suv else (.781 if hatch else .538))
 def cab(u,t):
  x0=blend(screenB,rearTop,t)+.068*sin(pi*t)
  x1=blend(screenF,frontTop,t)+.028*sin(pi*t)
  x=blend(x0,x1,u)
  wide=blend(.962*w(x),W*(.781 if suv else .747),t)+.027*sin(pi*t)-.012*(2*u-1)**4
  upper=top-.048-.061*(2*u-1)**2+.025*sin(pi*u)
  h=blend(b(x)-.018,upper,t)+.037*sin(pi*t)
  return x,wide,h
 for side in (-1,1):
  def sidepoint(u,t,off=.0):
   x,width,z=cab(u,t)
   return x,side*(width+off),z
  rearquarter=.179 if suv else .127
  split=.547 if suv or hatch else .478
  us=np.unique(np.r_[np.linspace(0.,1.,12),.028,.085,rearquarter,rearquarter+.024,split-.021,split+.021,.963])
  ts=np.array([0,.04,.097,.137,.257,.462,.719,.823,.884,.941,.963,1.])
  def glass(j,k):
   u=.5*(us[j]+us[j+1]);t=.5*(ts[k]+ts[k+1])
   if u<.028 or u>.963 or t<.04 or t>.941:return ma
   if t<.097 or t>.884 or abs(u-split)<.0211 or rearquarter<u<rearquarter+.024:return 'Seal'
   if u<rearquarter and t>.752 and not suv:return ma
   if u<.085 and not (suv or hatch):return ma
   return 'CarGlass'
  band(m,[[sidepoint(u,t) for t in ts]for u in us],glass,reverse=side>0)
  path(m,[sidepoint(u,.071,.007)for u in us],.011,'WheelAlloy')
  path(m,[sidepoint(u,.932,.007)for u in us],.008,'WheelAlloy' if not hatch else 'Seal')
  for u in [0,1]:path(m,[sidepoint(u,t,.001)for t in ts],.018,ma)
  # Fin-shaped mirror neck, colour-matched cap, edge strip and mirror glass.
  x=screenF-.166;z=b(x)+.126
  m.rod((x-.014,side*.809,z-.049),(x+.057,side*1.,z),.026,'WheelArch',8,.047)
  m.orb(x,side*1.001,z,.101,.139,.067,'Tyre',14,7)
  m.orb(x+.013,side*1.004,z+.021,.097,.141,.052,ma,14,7)
  m.orb(x-.079,side*1.019,z,.023,.108,.045,'WheelAlloy',10,5)
  m.orb(x+.072,side*1.065,z,.037,.067,.007,'Railing',9,5)
  if suv:
   path(m,[(blend(rearTop+.16,frontTop-.221,t),side*.627,top+.016+.034*sin(pi*t)) for t in np.linspace(0,1,11)],.026,'WheelAlloy')
   for x in [rearTop+.18,frontTop-.257]:m.box(x,side*.631,top-.1,.116,.069,.126,'Steel')
  # Five-point door edge, narrowing above the handle.
  path(m,[sidepoint(split,t,.009)for t in [.081,.119,.45,.764,.927]],.006,'Black')
 for e in [-1,1]:
  # Bending each windscreen outward leaves correct reflections on the A-post.
  def windshield(q,t,delta=.0):
   u=1. if e>0 else 0.
   x,width,z=cab(u,t)
   v=1-q*q
   x+=e*((.117-.061*t)*v+.041*sin(pi*t)+delta)
   z+=(.104-.039*t)*v+delta
   return (x,q*width,z)
  T=np.array([0.,.042,.102,.187,.32,.493,.62,.764,.913,.956,1.])
  Q=np.r_[-1.,-.961,-.918,np.linspace(-.841,.841,13),.918,.961,1.]
  def screen(j,k):
   if j in [0,len(Q)-2] or k in [0,len(T)-2]:return ma
   if j in [1,len(Q)-3] or k in [1,len(T)-3]:return 'Seal'
   return 'CarScreen' if e==1 else 'CarGlass'
  band(m,[[windshield(q,t) for t in T]for q in Q],screen,reverse=e<0)
  for q in [-.997,.997]:
   path(m,[windshield(q,t,.003) for t in T],.026,ma,8)
  for t in [0.,1.]:path(m,[windshield(q,t,.004)for q in Q],.017,ma,8)
  for x in ([-.87,-.04] if e>0 else [-.29]):
   path(m,[windshield(x+.683*p,.112+.034*cos(p*2.47),.013)for p in np.linspace(0,1.,7)],.008,'Seal')
  if e<0 and (suv or hatch):
   band(m,[[(-.137+rearTop-.056*(1-q*q),q*.661,top-.095+.074*(1-q*q)),(rearTop+.077-.056*(1-q*q),q*.661,top-.126+.078*(1-q*q))]for q in np.linspace(-1.,1.,17)],ma,reverse=True)
  # Shallow intake, small number plate with no real registration number.
  xx=e*end;z=.457 if e>0 else .531
  h=.107 if suv else .047
  samples=np.linspace(.716,1.,114)
  wr=np.array([width(t*e) for t in samples])
  def fas(y,d,extra=0):
   # Project onto the curved shoulder at the given lateral distance.
   x0=end*np.interp(abs(y)/(W*.967),wr[::-1],samples[::-1])
   return (e*(x0+extra),y,d)
  # Undertray lower lip, with air scoops on either side.
  X=np.linspace(-.718,.718,30)
  band(m,[[fas(y,z0,.026) for z0 in [sill+.053,sill+.078,sill+.091]] for y in X],'WheelArch',reverse=e<0)
  if e==1:
   band(m,[[fas(y,zz,.023) for zz in [sill+.087+.14*y*y,.435+h*.5,.551+h*.49]]for y in np.linspace(-.523,.523,24)],'Grille',reverse=False)
   for j in range(7):
    dz=sill+.121+.0319*j
    path(m,[fas(y,dz+.042*y*y,.029) for y in np.linspace(-.514,.514,13)],.007,'Zinc' if j not in (0,6) else 'WheelAlloy',5)
   for s in [-1,1]:
    band(m,[[fas(s*u,.295+h+t+.084*(u-.56),.025)for t in [-.039,.066]] for u in np.linspace(.593,.778,9)],'Grille',reverse=s<0)
    path(m,[fas(s*y,.324+h+.076*(y-.56),.032)for y in np.linspace(.623,.745,7)],.011,'Nickel',7)
  m.box(e*(end+.038),0,z-.061,.021,.462,.143,'Steel')
  m.box(e*(end+.054),0,z-.056,.013,.446,.134,'BlueSign' if i not in (1,4) else 'EVPlate')
  # Fictional campus permit. No identifying marks from a real vehicle.
  panel=['23','71','15','89','37'][i]
  glyph={'N':[(0,3),(0,0),(2,3),(2,0)],'A':[(0,3),(1,0),(2,3),(1.57,1.96),(.44,1.96)],'U':[(0,0),(0,2.67),(.4,3),(1.6,3),(2,2.67),(2,0)],'2':[(0,0),(2,0),(2,1.3),(0,1.7),(0,3),(2,3)],'3':[(0,0),(2,0),(2,1.5),(.5,1.5),(2,1.5),(2,3),(0,3)],'7':[(0,0),(2,0),(.33,3)],'1':[(.21,.51),(1,0),(1,3)],'5':[(2,0),(0,0),(0,1.5),(2,1.5),(2,3),(0,3)],'8':[(2,1.5),(0,1.5),(0,0),(2,0),(2,3),(0,3),(0,1.5)],'9':[(2,1.5),(0,1.5),(0,0),(2,0),(2,3),(0,3)]}
  for j,k in enumerate('NAU'+panel):
   path(m,[(e*(end+.062),e*((j-2.06)*.063+(a-1)*.021+(.01 if j>2 else 0)),z+.0467-d*.025)for a,d in glyph[k]],.0048,'LightWall',5)
  m.orb(e*(end+.063),e*.036,z+.009,.004,.006,.006,'LightWall',7,4)
  if e==1:
   m.orb(end+.037,0,.544+h*.6,.012,.061,.026,'WheelAlloy',16,7)
   m.orb(end+.041,0,.544+h*.6,.012,.052,.019,'WheelArch',16,7)
   m.orb(end+.047,0,.544+h*.6,.013,.015,.014,'WheelAlloy',12,5)
  if e<0:
   path(m,[fas(y,.694+.041*y*y,.039)for y in np.linspace(-.731,.731,24)],.017,'BrakeLens' if i in (1,2) else 'WheelAlloy',7)
   for s in [-1,1]:
    m.box(-end-.006,s*.458,sill+.099,.081,.219,.104,'WheelArch')
    m.rod((-end,s*.454,sill+.157),(-end-.063,s*.454,sill+.157),.041,'Steel',9,caps=True)
    m.rod((-end-.063,s*.454,sill+.157),(-end-.065,s*.454,sill+.157),.032,'Grille',9,caps=True)
  for s in [-1,1]:
   def lampL(q,t,k):
    y=blend(.382 if e==1 else .277,.817,q)*s
    z0=(.534+h*.49+.09*q**1.85) if e==1 else .703+.034*q
    return fas(y,z0+t*(.078+.081*sin(pi*q)),k)
   Q=np.linspace(0,1,21)
   band(m,[[lampL(q,t,.026)for t in [-.496,-.361,.243,.41,.498]]for q in Q],lambda j,k:'Nickel' if k in [0,3] else ('DarkLens' if e==1 else 'BrakeLens'),reverse=s*e<0)
   path(m,[lampL(q,.242,.041) for q in Q],.012,'Headlight' if e==1 else 'RedLEDCar',7)
   path(m,[lampL(q,-.257,.039) for q in Q[4:19]],.008,'WheelAlloy' if e==1 else 'RedLEDCar',6)
   for g in [.23,.46,.64]:
    p=lampL(g,-.038,.045)
    m.orb(*p,.014,.027,.031,'Headlight' if e==1 else 'BrakeLens',12,6)
 # Roof crown connects the upper edges of the windscreen and rear glass.
 def roof(u,q):
  x,width,z=cab(u,1.)
  return (x+(2*u-1)*.056*(1.-q*q),q*width,z+.065*(1.-q*q))
 band(m,[[roof(u,q)for q in np.linspace(-1.,1.,15)]for u in np.linspace(0.,1.,18)],ma)
 m.orb(rearTop+.323,0,top+.036,.104,.032,.051,ma,12,7)

def cars():
 for i,ma in enumerate(['CarWhite','CarSilver','CarBlack','CarRed','CarGold']):
  with Mesh('car'+str(i),'proto')as m:
   vehicle(m,i,ma)

