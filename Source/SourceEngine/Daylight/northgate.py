"""Pedestrian north entrance and the walk to the parcel arcade and Runyuan.
All gate dimensions are local player metres. Outside edges in survey ENU."""
from northline import *
from kit import *
from raised import relief
import terrain2
from city import frame
def stone(g,x):
 g.box(x,0,-.066,.706,.711,3.202,'Deyi')
 g.box(x,0,3.136,.956,.945,.133,'Deyi')
 g.box(x,0,3.269,.793,.787,.198,'Deyi')
 g.box(x,0,3.106,.78,.799,.031,'RafterDark',solid=False)
 for z in (.646,1.401,2.143,2.826):
  g.box(x,0,z,.713,.718,.009,'Granite',solid=False)
 g.box(x,0,3.468,.392,.392,.039,'Steel',solid=False)
 g.box(x,0,3.507,.317,.317,.228,'PaperLamp',solid=False,lux=.931)
 g.box(x,0,3.735,.46,.46,.048,'Steel',solid=False)
 g.box(x,0,3.783,.348,.348,.024,'Black',solid=False)
 for i in (-1,1):
  for j in (-1,1):g.box(x+.16*i,.16*j,3.492,.023,.023,.265,'Steel',solid=False)
  for l in (3.535,3.656):
   g.box(x,.167*i,l,.301,.014,.012,'Steel',solid=False)
   for j in (-1,1):g.box(x+.089*j,.167*i,l-.035,.01,.014,.035,'Steel',solid=False)
 g.box(x,0,3.467,.396,.396,.336,None,solid='metal')
 if x>0:relief(g,(x,.357,1.54),'南京审计大学',.394,2.775,180,'BlueSign','Steel','ink',True,.036,1.44,1.02)
def lattice(g,a,b,y,top=2.68,spear=False):
 # Sliding leaf and the two stationary iron spans have different ornaments.
 x=(a+b)/2;W=b-a
 def strip(u,z,w,h,d=.045,key='Black'):g.box(u,y,z,w,d,h,key,solid=False)
 for z in [.065,.314,top-.381,top-.055]:strip(x,z,W,.055,.067)
 for t in [a+.031,x,b-.031]:strip(t,.067,.064,top-.069,.074)
 n=round(W/.22)
 for j in range(1,n):
  t=a+W*j/n
  strip(t,.316,.027,top-.639,.029)
  for z in [.079,top-.222]:strip(t,z,.029,.208,.03)
  if spear:
   strip(t,top-.021,.024,.1,.021)
   g.pole(t,y,top+.067,.043,.123,'Black',5,False,.001)
 for j in range(n):
  t=a+W*(j+.5)/n
  for z in [.183,top-.294]:
   for u in [-1,1]:
    strip(t+.083*u,z-.04,.018,.094,.038)
    strip(t,z+u*.041,.172,.019,.038)
 # Rail solids match frame and closely spaced bar grid. The open slot stays free.
 g.box(x,y,.06,W,.074,top-.06,None,solid='metal')
 if not spear:
  for t in (a+.211,b-.211):g.rod((t,y-.065,.061),(t,y+.065,.061),.063,'Tyre',8,False)
def booth(g):
 x=4.575;y=-2.24
 g.box(x,y,-.103,3.21,3.743,.943,'Steel')
 g.box(x,y,2.47,3.34,3.844,.388,'Steel')
 for z in [.116,.238,.361,.483,.605,.727,2.55,2.691,2.83]:
  g.box(x,y,z,3.373 if z>2 else 3.249,3.891 if z>2 else 3.782,.054,'Black',solid=False)
 for u,v,w,bars,a in [(0,-1.841,3.166,4,0),(0,1.844,3.166,4,180),(-1.578,0,3.716,4,-90),(1.578,0,3.716,4,90)]:
  def at(t,s,h):return V(x+u,y+v,h)+V(t,s,0)@rot(a)
  for j in range(bars+1):
   g.box(*at(-w/2+w*j/bars,0,.82),.077,.089,1.668,'Black',a,False)
  for z,h in [(.822,.069),(2.17,.066),(2.408,.074)]:g.box(*at(0,0,z),w,.103,h,'Steel',a,False)
  g.pane(*at(0,0,.863),w,1.551,a,mat='cg_window')
 g.box(x,y,2.442,.941,.334,.033,'WhiteLED',solid=False)
 g.box(3.916,y,.771,1.331,3.33,.087,'BeigeWood')
 g.box(3.877,-2.098,.861,.071,.516,.384,'DeskCharcoal')
 g.box(3.853,-2.098,.857,.262,.058,.113,'Black',solid=False)
 g.box(4.764,-2.147,0,.59,.49,.508,'DeskCharcoal')
 g.box(5.033,-2.147,.471,.072,.49,.593,'Black')
 g.rod([3.12,-.423,2.36],[3.12,-.223,2.36],.092,'BrakeLens',10,'metal')
def reader(g,x):
 y=-1.098
 g.box(x,y,0,.367,1.449,.187,'Nickel',solid=False)
 g.box(x,y,.813,.365,1.446,.159,'Silver',solid=False)
 g.box(x,y,.97,.335,1.241,.053,'ChromeKey',solid=False)
 for s in (-1.,1.):
  g.box(x,y+.614*s,.185,.332,.175,.644,'Silver',solid=False)
  g.box(x,y+.686*s,.157,.339,.055,.697,'Railing',solid=False)
  g.box(x,y+.535*s,1.016,.153,.132,.012,'Steel',solid=False)
  g.box(x,y+.535*s,1.028,.1,.007,.005,'ExitLight',solid=False)
 g.box(x,y,.168,.096,1.052,.677,'DarkLens',solid=False)
 g.box(x,y,.01,.354,1.437,1.012,None,solid='metal')
 g.pole(x,y+.147,1.019,.033,.237,'Silver',10,False)
 g.box(x,y+.147,1.172,.188,.109,.294,'Silver',solid=False)
 g.box(x,y+.147,1.027,.175,.123,.434,None,solid='metal')
 for s in (1.,-1.):
  g.box(x,y+.204*s+.147-.147*s,1.188,.174,.013,.253,'Steel',solid=False)
  g.box(x,y+.211*s+.147-.147*s,1.234,.144,.009,.169,'BlueSign',solid=False)
  g.box(x,y+.218*s+.147-.147*s,1.253,.103,.007,.014,'WhiteLED',solid=False)
  g.box(x,y+.218*s+.147-.147*s,1.195,.083,.008,.008,'ExitLight',solid=False)
 # The wings are folded into each stainless steel housing to receive pedestrians.
 for s in (-1,1):
  u=x+.167*s
  for z in [.257,.772]:g.rod([u,y-.416,z],[u,y+.435,z],.018,'Silver',7,False)
  g.pole(u,y-.416,.259,.018,.515,'Silver',7,False)
  g.box(u,y-.316,.259,.017,.169,.522,'Alu',solid=False)
def lights(g,x,y,z):
 g.pole(x,y,z-.16,.09,.375,'Steel',10,'metal')
 g.pole(x,y,z+.187,.049,2.867,'Black',10,'metal',.038)
 g.pole(x,y,z+3.054,.082,.352,'PaperLamp',10,False,.226,.961)
 g.pole(x,y,z+3.398,.265,.041,'Steel',10,'metal',.191)
 g.pole(x,y,z+3.43,.195,.036,'Black',10,False,.074)
 for j in range(4):
  a=j*pi*.5;dx=sin(a);dy=cos(a)
  g.rod([x+.084*dx,y+.084*dy,z+3.05],[x+.226*dx,y+.226*dy,z+3.40],.015,'Black',6,False)
 g.pole(x,y,z+3.054,.174,.343,None,8,'metal')
def paths(g):
 # Modeled plinth with sufficient depth for the retaining wall on the upper side.
 g.box(.188,(T1+2.021)/2,-3.636,13.35,2.021-T1,3.636,'Portal')
 g.floorlight('n2_ngtop',0,(-6.55,T1-.02,6.94,2.13),'paving',1024,512,10,1.155,'Portal')
 g.box(.188,2.521,-.158,13.35,1.,.159,'Paver')
 g.box(.188,3.412,-.149,13.35,.782,.132,'Paver')
 for j in range(11):
  g.box(.188,2.258+.035*j,.0015,13.276,.012,.004,'Edge',solid=False)
 g.box(-.188,.168,.001,6.552,.043,.009,'Nickel',solid=False)
 for j,(a,r) in enumerate([(T1,0),(T2,-H*10)]):
  for i in range(10):
   # Upper flight has 10 risers, with the first just after the guard post.
   y=a-(i+.5)*D;z=r-(i+1)*H
   g.box(0,y,-3.926,5.55,D,z+3.926,'Portal',solid='stairs',lux=1.061)
   for gap in (-.054,-.094):
    g.box(0,y-D/2-gap,z+.0001,5.53,.016,.006,'Granite',solid=False)
  for side in [-1.,1.]:
   x=side*2.719
   g.rail(V(x,a,r-.025),V(x,a-D*10,r-10*H),1.011,'Silver',3)
   # Low side curbs at each flight, sloping fascia below handrails.
   a0=V(2.84*side,a,r+.024)
   g.beam(a0,a0+V(0,-D*10,-10*H),.244,.22,'Edge','stairs')
   L=[a0-[0,0,.112],a0+V(0,-D*10,-10*H-.112),V(a0[0],a-D*10,-3.943),V(a0[0],a,-3.943)]
   g.block(np.vstack([np.array(L)-[.102,0,0],np.array(L)+[.102,0,0]]),'Portal',solid='stairs')
   g.beam([2.719*side,a,r+.988],[2.719*side,a-D*10,r-10*H+.988],.092,.056,'ChromeKey','rail')
 t=(T1-D*10+T2)/2
 g.box(0,t,-3.929,5.549,1.877,3.929-10*H,'Portal',solid='stairs')
 for side in (-1,1):
  x=side*2.719
  g.rail([x,T2,-H*10],[x,T1-D*10,-H*10],1.012,'Silver')
  g.rail([x,T1,0],[x,-2.134,0],1.018,'Silver')
  g.box(side*2.836,t,-3.73,.223,1.876,3.73-10*H+.088,'Edge',solid='stairs')
  for i in range(2):
   if side>0:continue
   g.rail([-6.41,T1+.087,0],[-2.786,T1+.087,0],1.084,'Silver') if not i else g.rail([-6.4,T1,0],[-6.4,-.278,0],1.084,'Silver')
 g.box(0,END-.518,-3.884,5.98,1.036,.482,'Paver')
 g.box(0,END-.991,-3.404,5.96,.052,.013,'Steel',solid=False)
 for i in range(59):g.box((i-29)*.101,END-.99,-3.393,.012,.056,.003,'Silver',solid=False)
def approach(g,p):
 for side in [-1.,1.]:
  stone(g,side*3.283)
  g.box(side*6.38,0,-.947,5.493,.307,1.823,'Granite')
  g.box(side*6.38,0,.874,5.633,.373,.079,'Portal')
  lattice(g,*sorted([side*3.632,side*9.09]),0.,2.716,True)
 lattice(g,-6.712,-1.478,.216)
 booth(g)
 for x in [-1.041,.652,2.345]:reader(g,x)
 g.rail([2.51,-.56,0],[3.02,-.56,0],.992,'Silver')
 g.rail([-2.9,-.56,0],[-1.214,-.56,0],.992,'Silver')
 for x,y,z in [(2.92,T1+.304,0),(-2.939,T2+.963,-1.698),(3.287,END-.653,-3.42),(-3.32,END-1.6,-3.43)]:lights(g,x,y,z)
 for i,(y,kind) in enumerate(PARALLEL_BAYS):
  def mid(t):return xyz([lane(t)+PARK_D,t,0])
  q=mid(y)
  v=mid(y-3.9)-mid(y+3.9)
  yaw=degrees(math.atan2(v[1],v[0]))+180*(i%2)
  # Fit the four tyre contacts to the displaced slope. Rotation is in
  # Source pitch/roll convention, applied before the map's projected yaw.
  wheelbase={0:55.80,1:55.92,3:51.28,4:58.46}[kind]
  axes=np.array([[2.316+w*wheelbase,side*32.445,1.]for w in (-1,1)for side in (-1,1)])
  hits=[terrain2.ground(pt[:2])for pt in axes@rot(yaw)+q]
  dx,dy,h=np.linalg.lstsq(axes,hits,rcond=None)[0]
  q[2]=h+.075
  p.place('n2_prop_car%d_1000'%kind,q,yaw,-degrees(math.atan(dx)),degrees(math.atan(dy)),solid=True,src='文心路北段')
 for i,y in enumerate([872.2,862.2,851.2,836.,822.,806.2,789.43,771.6]):
  x=lane(y)-5.797;q=xyz([x,y,0]);q[2]=terrain2.ground(q[:2])-.30
  p.place('n2_prop_pathpole_1000',q,A-79,solid=True,src='文心路北段')
 g.pin('北门',V(-.19,2.474,0),-90)
from northwalk import grove,dorms
def make():
 p=Pack('north')
 g=Geo('sup_gate',xyz(GATE),YAW)
 paths(g)
 approach(g,p)
 grove(g,p)
 dorms(p)
 g.finish(p,ao=20)
 p.save()
if __name__=='__main__':make()
