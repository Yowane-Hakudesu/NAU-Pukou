"""Outer envelope, glazed entrances, transverse hall and training rooms."""
from gym import *
from raised import relief
W=37.517;D=57.814
EN=GY-ENTRY;WN=GY+ENTRY
TRX=27.726;TC=32.494
def boxline(g,a,b,z,d,h,k,solid=True):
 a=np.asarray(a);b=np.asarray(b)
 g.box(*((a+b)*.5),z,np.linalg.norm(b-a),d,h,k,degrees(math.atan2(*(b-a)[::-1])),solid)
def shellwall(g,A,B,door,high=10.282,main=False,mark=''):
 a=V(*A,0.);b=V(*B,0.)
 yaw=degrees(math.atan2(*(b-a)[[1,0]]))
 extent=np.linalg.norm(b-a);axis=rot(yaw)
 def P(x,y,z):return a+V(x,y,z)@axis
 def box(x,y,z,w,d,h,k='Deyi',s=True,l=1.):g.box(*P(x,y,z),w,d,h,k,yaw,s,l)
 def glass(x,y,z,w,h,k='cg_window'):g.pane(*P(x,y,z),w,h,yaw,'glass',k)
 def bays(s,e):
  w=e-s;n=max(1,round(w/5.48));dx=w/n
  for j in range(n):
   x=s+(j+.5)*dx
   for z,h,r,k in [(-.85,1.468,.512,'Granite'),(.62,.303,.341,'Deyi'),(3.591,1.511,.454,'Academy'),(8.229,high-8.225,.521,'Deyi')]:
    box(x,0,z,dx,r,h,k)
   for z,h in [(.921,2.674),(5.101,3.137)]:
    glass(x,0,z,dx,h)
    for t in [0,1,2,3]:
     box(x+dx*(-.5+t/4.),-.036,z,.077,.14,h,'Steel',False)
    for r in [z+.103,z+h-.698,z+h-.076]:box(x,-.052,r,dx,.146,.055,'Steel',False)
   box(x-dx*.5,0,.49,.572,.678,high-.49,'Academy','arch')
   box(x-dx*.5,-.371,.632,.256,.113,high-.781,'Portal','frame')
   for z in [3.627,4.814,8.211]:
    box(x,-.247,z,dx+.052,.296,.148,'Silver','metal')
   # Flush acoustic spandrels inside, narrow metal brise-soleil on the exterior.
   for z in [4.363,4.558,8.94,9.19]:box(x,-.314,z,dx,.202,.073,'RafterDark',False)
   if j%3==1:
    for t in [.31,.44,.57,.7,.83]:
     box(x+(t-.49)*dx,-.414,5.112,.068,.411,3.112,'Zinc','metal')
  box(e,0,.62,.414,.572,high-.62,'Deyi')
 u=door
 rl=8.76 if main else 6.49
 bays(0,u-rl);bays(u+rl,extent)
 # Broad, high glass entrances with two unobstructed openings.
 for s in [-1,1]:
  x=u+s*1.646
  g.door(*P(x,.0,.0),2.898,3.044,yaw,'Steel')
  box(x,0,3.151,3.293,.267,.256,'Steel')
  for p in [3.248,rl]:
   box(u+s*p,0,-.02,.263,.454,high+.02,'Deyi')
  cx=u+s*(rl+3.27)*.5;d=rl-3.259
  glass(cx,0,.007,d,3.347)
  for t in range(1,4):box(cx+(t/4.-.5)*d,0,0,.079,.191,3.331,'Steel','metal')
  for z in [0.,.974,2.736,3.182]:box(cx,-.023,z,d,.162,.082,'Steel','metal')
  box(cx,0,-.474,d,.284,.472,'Granite')
  box(u+s*(rl-.29),-.978,-.05,.634,1.411,high+.371,'Portal')
  box(u+s*(rl-.29),-1.71,.11,.347,.079,high-.086,'Deyi')
  for z in [1.22,1.713,2.206]:box(u+s*(rl-.29),-1.761,z,.347,.033,.051,'Zinc',False)
 glass(u,0,3.28,2*rl,high-3.27)
 for x in np.linspace(u-rl+.15,u+rl-.15,17):
  box(x,0,3.291,.089,.184,high-3.288,'Steel','metal')
 for z in [3.254,4.943,6.608,8.221,9.914]:box(u,-.04,z,2*rl,.254,.094,'Steel','metal')
 box(u,-.041,9.936,2*rl,.528,high-9.936,'Deyi')
 for j in range(-7,8):box(u+j*(rl-.37)/7.,-1.634,4.163,.156,3.636,.231,'Zinc','metal')
 box(u,-1.481,4.402,2*rl+.516,3.736,.115,'GlazeAtrium','glass')
 box(u,-3.392,4.094,2*rl+.709,.179,.447,'RafterDark','metal')
 box(u,-3.477,4.509,2*rl+.818,.237,.112,'Silver','metal')
 for dx in [-.61,0,.61]:
  g.rod(P(u+dx*rl,-3.261,4.66),P(u+dx*rl,-.039,7.895),.035,'Silver',9,'metal')
 if main:
  box(u,-.238,6.411,rl*1.556,.363,2.393,'Deyi')
  relief(g,P(u,-.431,7.742),'体育健身中心',10.84,1.211,yaw,'ScriptGold','Bronze',d=.081,eps=2.52)
  g.sign(P(u,-.448,6.852),'N A N J I N G    A U D I T    U N I V E R S I T Y',8.177,.337,yaw,'Bronze',font='latin')
 else:
  box(u,-.228,5.477,rl*.94,.378,1.407,'RoomBlue')
  g.sign(P(u,-.427,6.18),mark,4.153,.714,yaw,'Snow')
 # The last landing continues beneath the open door leaves.
 box(u,-1.105,-.463,2*rl+.666,2.263,.462,'Portal','stairs')
 g.steps(*P(u,-3.022,-.301),2*rl+.668,.394,.15,2,yaw,'Portal',sides=True)
 for s in [-1.,1.]:
  for off in [4.063,rl-.674]:
   g.rail(P(u+s*off,-3.026,-.171),P(u+s*off,-2.163,.034),.93,'Steel',1)
   g.rail(P(u+s*off,-2.163,.034),P(u+s*off,-1.234,.034),.93,'Steel',1)
 for dist in [-4.916,4.916]:
  # Signposts just inside the lobby.
  box(u+dist,.293,1.046,1.903,.087,1.072,'RoomBlue','metal')
  g.sign(P(u+dist,.36,1.756),'体育健身中心',1.636,.299,yaw+180,'Snow')
  g.sign(P(u+dist,.36,1.409),mark,1.236,.208,yaw+180,'Gilt')
def hip(g,x,y,rx,ry,z,d,h,top,key='Arena'):
 # Four pitched sheets meet at folded, raised seams. Each sheet has its own
 # physical prism. The under-roof remains clear of a player's head.
 for i in range(4):
  a=i*90;u,v=(rx,ry) if i%2==0 else(ry,rx)
  def P(s,t,h):return V(x,y,z)+V(s,t,h)@rot(a)
  q=np.array([P(-u,-v,0),P(u,-v,0),P(u-d,-v+d,h),P(-u+d,-v+d,h)])
  g.face(q,key,'metal',1.268)
  g.beam(q[0],q[3],.277,.139,'Silver','metal')
  g.beam(q[0],q[1],.209,.139,'Silver','metal')
  for j in np.arange(-u+.932,u-.32,1.417):
   g.beam(P(j,-v,.026),P(j*(1-d/u),-v+d,h+.026),.042,.048,'Steel' if h>4 else 'Silver',False)
 g.box(x,y,z+h-.091,(rx-d)*2+.05,(ry-d)*2+.05,.091,top,solid='metal')
def pavilion(g):
 # Glazed link with the planted-paving walkway around both volumes.
 shellwall(g,(-W,-D),(W,-D),GX+W,main=True,mark='南门')
 shellwall(g,(W,-D),(W,D),EN+D,main=True,mark='东门')
 shellwall(g,(W,D),(-W,D),W-GX,mark='北门')
 shellwall(g,(-W,D),(-W,-D),D-WN,mark='西门')
 base=sh.box(-W,-D,W,D)
 cut=sh.box(GX0+.073,GY0+.13,GX1-.073,GY1-.13).union(sh.box(AX0+.21,AY0+.143,AX1-.21,AY1-.143))
 floor=base.difference(cut)
 g.poly(floor,-.772,.772,'PearlFloor','slab')
 g.floorlight('n2_gym_hall',0,(-37.91,-58.012,37.91,58.012),'terrazzo',2048,2048,5.2,1.132,'PearlFloor')
 g.poly(base.buffer(.534,join_style=2).difference(cut),9.857,.259,'Lime','slab',1.25)
 g.poly(base.buffer(.636,join_style=2).difference(cut),10.116,.208,'RoofZinc','slab')
 g.poly(base.buffer(.413,join_style=2).difference(base.buffer(-.221,join_style=2)),10.313,.574,'Deyi','slab')
 g.poly(base.buffer(.522,join_style=2).difference(base.buffer(-.277,join_style=2)),10.89,.109,'Silver','slab')
 # Major and secondary halls, pale ceramic trim and deep shade at the joints.
 for x,y,rx,ry,top in [(GX,GY,27.7,31.611,23.17),(GX,AY,26.463,17.172,16.937)]:
  for j in range(4):
   u,v=(rx,ry)if j%2==0 else (ry,rx)
   a=j*90
   def P(b,t,h):return V(x,y,0)+V(b,t,h)@rot(a)
   def box(b,t,h,w,d,z,k,s=True):g.box(*P(b,t,h),w,d,z,k,a,s)
   for z,d,l,k in [(10.23,.37,1.565,'Academy'),(11.741,.497,.237,'Lime'),(top-3.89,.321,3.67,'Deyi'),(top-.42,.78,.65,'Lime')]:
    box(0,-v,z,2*u+.342,d,l,k)
   H=top-15.872
   # Exterior glazing sits in front of a deep transom. Diffuser clerestories
   # line up with the upper light slots in the competition bowl.
   box(0,-v,11.966,2*u,.131,H+.038,'ArenaWin','glass')
   for c in np.linspace(-u+.197,u-.197,round(u*1.26)):
    box(c,-v-.12,11.919,.111,.262,H+.078,'Silver','metal')
   for c in np.linspace(-u+.263,u-.263,round(u/2.36)):
    box(c,-v-.223,10.302,.632,.654,top-10.573,'Deyi','arch')
   for z in [top-3.924,top-3.391,top-.922]:
    box(0,-v-.185,z,2*u+.51,.497,.095,'Zinc','metal')
  g.box(x,y,top-.254,rx*2+.975,ry*2+.975,.465,'IvoryRoof')
 hip(g,GX,GY,28.553,32.583,23.358,5.503,1.061,'RoofZinc','IvoryRoof')
 hip(g,GX,GY,23.158,27.142,24.419,23.06,4.672,'RoofZinc','RoofZinc')
 hip(g,GX,AY,27.018,17.583,17.195,5.34,1.588,'RoofZinc','IvoryRoof')
 # South roof: two long banks of dark panels, ventilation fans and walking strip.
 for i in range(15):
  for j in range(3):
   x=GX-18.683+2.618*i;y=AY-9.483+j*2.827
   g.box(x,y,18.783,2.453,2.532,.149,'RafterDark',solid='metal')
   g.box(x,y,18.936,2.377,2.456,.042,'GlassDark',solid='glass')
   for k in [-1,0,1]:g.box(x+k*.626,y,18.982,.018,2.453,.013,'Silver',solid=False)
   g.box(x,y,18.984,2.403,.02,.015,'Silver',solid=False)
  if i%3==0:
   g.box(x,AY+6.778,18.71,3.264,3.823,1.476,'Silver',solid='metal')
   for r in [1.028,.851,.711,.537]:g.arc(x,AY+6.778,r,20.174,.094,.078,0,360,'Steel',16,False)
   for k in [-1,1]:g.box(x,AY+6.778+k*1.916,19.145,2.741,.07,.754,'Steel',solid=False)
 # Mechanical strakes on the east wing, maintenance doors at each end.
 for y in np.arange(-48.,54.5,10.873):
  for x in [27.105,32.844]:
   g.box(x,y,10.312,2.918,6.694,.289,'Steel',solid='metal')
   g.box(x,y,10.585,2.771,6.549,.119,'GlazeAtrium',solid='glass')
   for t in [-2.51,-1.26,0,1.26,2.51]:g.box(x,y+t,10.667,2.876,.065,.095,'Alu',solid='metal')
def partition(g,y,h,title,num):
 x=TRX
 # Fully divided rooms with a glazed lobby wall, two open door leaves,
 # low fixed fan lights and silk screen signs.
 for s in [-1,1]:
  Y=y+s*h*.5
  g.box((TRX+W)*.5,Y,0,W-TRX,.211,9.851,'Academy')
  g.box((TRX+W)*.5,Y-s*.159,0,W-TRX,.157,.985,'GymOak')
  g.box((TRX+W)*.5,Y-s*.173,.964,W-TRX,.196,.122,'Zinc')
  c=y-2.487 if title=='羽毛球馆' else y
  span=abs(Y-c)-1.421;u=c+s*(1.421+span*.5)
  g.box(x,u,0,.248,span,.654,'Portal')
  g.pane(x,u,.647,span,3.214,-90)
  n=max(2,round(span/1.77))
  for i in range(n+1):
   g.box(x,c+s*(1.421+span*i/n),.623,.155,.068,3.258,'Steel',solid='metal')
  for z in [1.041,3.057,3.774]:g.box(x,u,z,.196,span,.057,'Steel',solid='metal')
  g.box(x,y+s*h*.5,0,.519,.411,9.852,'Deyi')
  for q in [-2.956,0,2.956]:
   g.box(TC+q,y+s*h*.287,8.859,.277,h*.282,.123,'WhiteLED',solid='metal')
 g.door(x,c,0,2.616,2.729,-90,'Steel')
 g.box(x,c,2.835,.204,2.926,1.046,'SeatViolet')
 g.box(x,y,3.813,.335,h,6.073,'Deyi')
 g.sign([x-.117,c,3.34],title,1.774,.454,-90,'Snow')
 g.sign([x-.12,c,2.984],num,1.996,.118,-90,'Snow',font='latin')
 for j in range(-2,3):
  g.box(x-.191,y+j*1.853,4.146,.206,.19,5.719,'RafterDark')
 g.box(x-.618,c-1.873,2.527,1.106,.158,1.404,'SeatViolet',solid='metal')
 g.sign([x-.618,c-1.965,3.241],title,.297,1.146,0,'Snow',vertical=True)
 g.sign([x-.618,c-1.775,3.241],title,.297,1.146,180,'Snow',vertical=True)
def racket(g):
 partition(g,20.,18.83,'羽毛球馆','B A D M I N T O N')
 partition(g,-11.,16.677,'乒乓球馆','T A B L E   T E N N I S')
 partition(g,-37.89,17.081,'健身房','F I T N E S S')
 # Use an independent floor texture for the lines on the badminton mat.
 q=Geo('',yaw=0)
 q.box(0,0,.004,8.627,17.651,.027,'CourtGreen',solid=False)
 q.floorlight('n2_badminton',.031,(-4.321,-8.857,4.321,8.857),'badminton',1024,2048,3,1.12,'CourtGreen')
 tri,uv,mat=q.bake(ao=5)
 g.exact(tri+[TC,20.,0],uv,mat)
 g.box(TC,20.,.001,8.627,17.651,.03,None,solid='stairs')
 for s in [-1,1]:
  x=TC+s*3.091
  g.box(x+.347*s,20.,.032,.825,.387,.226,'GymBlack',solid='metal')
  g.pole(x,20.,.035,.039,1.567,'DaisBlue',10,'metal')
  g.box(x+.247*s,20.,.262,.383,.293,.198,'CourtBlue',solid='metal')
  g.beam([x+.386*s,20.,.322],[x,20.,1.177],.037,.061,'Silver','metal')
 g.box(TC,20.,1.559,6.182,.044,.052,'CourtWhite',solid='metal')
 # Fine net intersections share a collision sheet, preserving the gap below.
 g.box(TC,20.,.851,6.153,.033,.711,None,solid='net')
 for x in np.linspace(TC-3.05,TC+3.05,93):g.box(x,20.,.851,.006,.007,.718,'GymBlack',solid=False)
 for z in np.linspace(.85,1.536,13):g.box(TC,20.,z,6.15,.007,.006,'GymBlack',solid=False)
 # Three tables and wheeled, braced stands. The back of each has a short counter.
 for j,y in enumerate([-16.045,-11.,-5.955]):
  x=TC+.354
  g.box(x,y,.718,2.74,1.525,.042,'CourtBlue',solid='wood',lux=1.187)
  for s in [-1.,1.]:
   g.box(x,y+s*.747,.759,2.74,.024,.004,'CourtWhite',solid=False)
   g.box(x+1.358*s,y,.76,.024,1.524,.004,'CourtWhite',solid=False)
   g.box(x+.797*s,y,.161,.056,1.226,.091,'Steel',solid='metal')
   for t in (-1.,1.):
    X=x+s*.797;Y=y+.569*t
    g.pole(X,Y,.073,.047,.661,'GymBlack',7,'metal')
    g.beam([X,Y,.232],[X-s*.603,Y,.694],.047,.044,'Silver','metal')
    g.rod([X,Y-.033,.082],[X,Y+.033,.082],.082,'Tyre',8,'metal')
    g.box(x+s*.686,y+t*.691,.613,1.302,.069,.112,'DaisBlue',solid='metal')
   g.pole(x,y+s*.827,.673,.016,.244,'GymBlack',7,'metal')
  g.box(x,y,.76,2.74,.008,.004,'CourtWhite',solid=False)
  g.box(x,y,.764,.026,1.668,.152,'SeatBlue',solid='net')
  g.box(x,y,.897,.027,1.668,.017,'CourtWhite',solid=False)
  g.pole(x+.948,y-.414,.761,.087,.018,'ClothRed',10,'wood')
  g.box(x+1.071,y-.414,.762,.172,.033,.019,'GymOak',solid='wood')
  g.pole(x+.427,y+.21,.761,.021,.039,'CourtWhite',9,'wood')
  g.box(36.441,y,0,.388,1.733,.517,'RoomBlue',solid='desk')
  g.sign([36.229,y,.26],'%02d'%(j+1),.446,.326,-90,'Snow',font='latin')
def fitness(g):
 y=-37.89
 g.box(TC,y,.004,8.822,16.288,.039,'Rubber' if 'Rubber'in MATS else 'RafterDark',solid='slab')
 for j in range(4):
  # Treadmills facing the full height windows.
  x=34.723;Y=y+(j-1.52)*2.133
  g.box(x,Y,.094,2.171,.914,.267,'ServiceGrey',solid='metal')
  g.box(x-.094,Y,.36,1.811,.695,.046,'Tyre',solid='metal')
  g.box(x+.841,Y,.374,.42,.917,.17,'Steel',solid='metal')
  for s in [-1,1]:
   g.beam([x+.68,Y+s*.42,.25],[x+.774,Y+s*.42,1.41],.057,.061,'RafterDark','metal')
   g.beam([x+.706,Y+s*.42,1.309],[x-.121,Y+s*.42,1.172],.068,.043,'GymBlack','metal')
  g.box(x+.721,Y,1.267,.17,.961,.29,'Steel',solid='metal')
  g.box(x+.624,Y,1.331,.031,.657,.189,'GymBlack',solid=False)
  g.sign([x+.599,Y,1.431],'0.0   00:00',.552,.098,-90,'ExitLight',font='latin')
 for Y in [y-5.32,y+4.617]:
  x=30.947
  for k in range(2):
   z=.574+k*.376
   g.box(x,Y,z,.63,3.074,.085,'Steel',solid='metal')
   for off in [-1.25,-.754,-.252,.252,.754,1.25]:
    for s in [-1,1]:g.rod([x+s*.16,Y+off,z+.19],[x+s*.236,Y+off,z+.19],.119,'Tyre',8,'metal')
    g.rod([x-.204,Y+off,z+.19],[x+.204,Y+off,z+.19],.023,'Silver',8,'metal')
  for d in [-1.39,1.39]:g.box(x,Y+d,.047,.137,.151,.968,'Steel',solid='metal')
  g.box(x+1.194,Y,.536,.493,1.528,.122,'Claret',solid='wood')
  for d in [-.627,.627]:g.box(x+1.194,Y+d,.045,.113,.177,.511,'Silver',solid='metal')
def finishhall(g):
 # Direction signs face the direction of approach. The spine is left open between halls.
 for x in [-34.142,25.477]:
  for y in [EN,WN,AY+13.104,AY-13.104]:
   side=1 if x>0 else -1.
   X=(GX1 if side>0 else GX0) if y>0 else (AX1 if side>0 else AX0)
   name='篮球馆' if y>0 else '典礼厅'
   g.box(X+side*.061,y,3.125,.194,3.989,.718,'RoomBlue',solid='frame')
   g.sign([X+.172*side,y,3.488],name,1.776,.409,90*side,'Snow')
   for s in [-1.,1.]:
    g.box(X+.051*side,y+s*2.215,.021,.314,.421,4.312,'Deyi')
    g.box(X+.043*side,y+s*2.215,1.25,.466,.541,.072,'Zinc',solid='metal')
   if y<0:g.box(X-side*.193,y,-.26,.569,3.062,.26,'Portal',solid='slab')
  for y in np.arange(-52.381,53.,4.119):
   g.box(x,y,9.03,.234,2.55,.096,'WhiteLED',solid='metal')
  for j,y in enumerate([46.74,20.,-7.67,AY]):
   X=(GX1 if side>0 else GX0) if y>-11 else (AX1 if side>0 else AX0)
   g.box(X+side*.239,y,1.009,.256,5.597,1.45,'SeatViolet',solid='metal')
   g.sign([X+side*.384,y,1.975],['篮球馆','羽毛球馆','乒乓球馆','健身房'][j],2.575,.539,side*90,'Snow')
   g.sign([X+side*.384,y,1.373],['BASKETBALL','BADMINTON','TABLE TENNIS','FITNESS'][j],2.495,.221,side*90,'Snow',font='latin')
   if side<0:
    for k in [-1,0,1]:
     X2=X-.633;Y=y+k*1.757
     g.box(X2,Y,.448,.536,1.683,.079,'GymOak',solid='wood')
     for s in [-1.,1.]:g.box(X2,Y+s*.608,0,.466,.091,.45,'Steel',solid='metal')
 for y in [54.083,-16.224,-55.845]:
  for x in np.arange(-32.534,32.754,4.913):
   g.box(x,y,9.125,3.248,.207,.079,'WhiteLED',solid='metal')
 # One narrow double-sided overhead board, with different arrows on each side.
 for y in [GY0-2.24,54.477,-55.809]:
  for x in [-18.881,-4.558,12.493]:
   for s in [-2.489,2.489]:g.pole(x+s,y,4.479,.019,5.453,'Nickel',6,'metal')
   g.box(x,y,3.386,5.914,.167,1.097,'RoomBlue',solid='metal')
   for a,s in [(0,-1),(180,1)]:
    g.sign([x,y+s*.102,4.133],['←  西门  ·  篮球馆','东门  ·  篮球馆  →'][a==180] if y>-30 else ['←  典礼厅  →','←  典礼厅  →'][a==180],4.384,.344,a,'Snow')
    g.sign([x,y+s*.102,3.687],['训练区     →','←     训练区'][a==180],3.478,.238,a,'Gilt')
def outside(g,p):
 pavilion(g);finishhall(g);racket(g);fitness(g)
 from gymlobby import public
 public(g)
 g.pin('新体育馆·东门',[W+3.692,EN+1.646,-.219],180)
 g.pin('新体育馆·羽毛球馆',[TC,12.417,.103],90)
 g.finish(p,ao=9,step=1727)
def build():
 p=Pack('gymwing')
 g,b,e=context()
 outside(g,p)
 p.save()
if __name__=='__main__':build()
