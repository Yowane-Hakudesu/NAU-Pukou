"""Current Runyuan street frontage. Two sheltered stairways in one straight
route, with a level intermediate landing connecting the second floor."""
from kit import *
from stairwell import flight
from amenities import tree
import terrain2
H=4.583
ATTACH=-22.47554673620248
XX=20.317
WIDTH=2.659
SOUTH=XX+WIDTH*.5
NORTH=XX-WIDTH*.5
YEND=ATTACH-1.91
RISE=28
D=.274
Y2=YEND-D*RISE
Y1=Y2-2.743
START=Y1-D*RISE
LOW=-.316
def spans():return [(START,Y1,LOW,H),(Y2,YEND,H,H*2)]
def wallspan(g,a,b,z,h,t,mat,solid='metal'):
 x,y=(np.asarray(a)+b)*.5
 g.box(x,y,z,np.linalg.norm(np.subtract(a,b)),t,h,mat,degrees(atan2(b[1]-a[1],b[0]-a[0])),solid)
def glassrun(g,y1,y2,z1,z2,side=0,cap=True):
 # Heat-formed panes follow the full slope. Use locally separate hulls for
 # outside skin, steel toe guards, and both handrails, leaving the path open.
 h=3.217
 a=V(XX,y1,z1);b=V(XX,y2,z2)
 n=max(1,int(round((y2-y1)/1.323)))
 for s in [-1,1]:
  if side and side!=s:continue
  q=a+V(s*WIDTH*.5,0,0);r=b+V(s*WIDTH*.5,0,0)
  lift=V(0,0,1.)
  g.beam(q-lift*.127,r-lift*.127,.129,.627,'Nickel','metal',lux=1.183)
  g.beam(q+lift*.096,r+lift*.096,.135,.127,'Steel','metal')
  for p in [.816,1.18,1.805,h-.088]:
   g.beam(q+lift*p,r+lift*p,.069,.06,'Silver'if p>1 else 'Steel','metal')
  g.beam(q+V(-.134*s,0,1.113),r+V(-.134*s,0,1.113),.064,.077,'RoomDark','metal')
  g.beam(q+lift*h,r+lift*h,.257,.131,'Silver','metal')
  for i in range(n+1):
   o=q+(r-q)*i/n
   g.box(*o,.102,.087,h-.067,'Nickel',solid='metal')
  v=[q+.106*lift,r+.106*lift,r+lift*(h-.026),q+lift*(h-.026)]
  g.exact(T4(v),UV4,'cg_window')
  g.hull(prism3(v,.052),'glass')
 if cap:
  for i in range(n+1):
   o=a+(b-a)*i/n+V(0,0,h-.074)
   g.box(*o,WIDTH+.175,.083,.087,'Zinc',solid='metal')
  off=V(WIDTH*.516,0,0);hi=V(0,0,h+.068)
  v=[a-off+hi,a+off+hi,b+off+hi,b-off+hi]
  g.exact(T4(v),UV4,'cg_roof')
  g.hull(prism3(v,.067),'glass')
def public_stairs(g):
 for y0,y1,z0,z1 in spans():
  flight(g,(XX,y0,z0),WIDTH,RISE,D,(z1-z0)/RISE,0,'ServiceGrey','Silver','Steel',None)
  glassrun(g,y0,y1,z0,z1)
 for a,b,z,s in [(Y1,Y2,H,-1),(YEND,ATTACH,H*2,0),(START-1.797,START,LOW,0)]:
  g.box(XX,(a+b)/2,z-.331,WIDTH,b-a,.331,'Nickel',solid='stairs')
  glassrun(g,a,b,z,z,s)
 g.box(XX,START-1.842,-.486,WIDTH,.12,.171,'Granite',solid='stairs')
 g.box(XX,START-1.863,LOW+2.94,WIDTH+.299,.193,.34,'Steel',solid='metal')
 g.sign([XX,START-1.978,LOW+3.111],'二楼   三楼    ↑',1.711,.189,0,'Snow',size=55)
 # An entry framed in glazing. The strip at the top of the stair returns
 # into the dining room on the third storey.
 g.box(XX,ATTACH,H*2+2.92,WIDTH+.382,.267,H-2.92,'Academy')
 for s in [-1.,1.]:
  g.box(XX+s*(WIDTH/2-.052),ATTACH,H*2,.112,.237,2.946,'RoomGrey',solid='metal')
 for y,z in [(Y1+.189,H),(Y2-.166,H),(YEND+.125,H*2)]:
  for s in [-1.,1.]:
   g.box(XX+s*(WIDTH*.5-.111),y,-.567,.181,.178,z+.351,'Steel',solid='metal')
   g.box(XX+s*(WIDTH*.5-.111),y,-.62,.365,.356,.449,'Portal',solid='base')
  g.box(XX,y,z-.532,WIDTH+.121,.273,.296,'Nickel',solid='metal')
 # Posts for a shop-level display panel below the solid landing.
 y=(Y2+Y1)*.5
 g.box(XX-1.078,y+1.786,-.617,.521,5.184,2.963,'BlueSign',solid='metal')
 g.box(XX-1.362,y+1.786,.06,.081,4.76,1.909,'LineBlue',solid=False)
 g.sign((XX-1.423,y+1.836,1.685),'校园餐饮   服务指南',3.267,.293,-90,'Snow',font='regular')
 for j,name in enumerate(['一楼   早餐供应','二楼   风味窗口','三楼   特色餐饮']):
  yy=y+3.267-j*1.467
  g.box(XX-1.441,yy,.192,.066,1.337,1.103,'Porcelain',solid=False)
  g.sign((XX-1.489,yy,.911),name,1.19,.158,-90,'RoomDark',font='regular',size=39)
  for k,d in enumerate([1.,.79,.91]):g.box(XX-1.482,yy,.381+k*.126,.011,d,.042,'ServiceGrey',solid=False)
def glazing(g,x,y,z,w,h,angle):
 t=lambda a,b,c:V(x,y,z)+V(a,b,c)@rot(angle)
 g.pane(x,y,z,w,h,angle,mat='cg_window')
 for u in np.linspace(-w*.5,w*.5,max(3,round(w/1.101)+1)):
  g.box(*t(u,0,0),.059,.131,h,'Steel',angle,'metal')
 for v in [0,h*.286,h*.771,h-.047]:
  g.box(*t(0,0,v),w,.15,.052,'Zinc',angle,'metal')
def wing(g,w):
 # Changes to the west wall retain an actual access on the mid landing.
 from food import RIGHT,XR,XL,WEST,YW,TRIGHT
 assert abs(YW-ATTACH)<.003
 for j in range(3):
  z=j*H
  if j==0:
   g.box((XR+RIGHT)*.5,YW,-.67,RIGHT-XR,.279,.67,'Portal')
  left=XR if j<2 else TRIGHT
  if j<2:
   g.box((left+SOUTH)*.5,YW,z,SOUTH-left,.314,H,'Lime')
  else:
   g.box((left+NORTH)*.5,YW,z,NORTH-left,.312,H,'Lime')
  # Extend the wing to a glass tower on its outer corner.
  a=SOUTH+.19;b=RIGHT
  u=(a+b)*.5
  if j==0:
   g.box(u,Y1+.068,-.749,b-a,.264,3.984,'GlazeAtrium',solid='glass')
   for xx in np.linspace(a,b,5):g.box(xx,Y1-.041,-.556,.061,.117,3.807,'Steel',solid='metal')
   g.box(u,Y1+.044,3.237,b-a,.278,H-3.237,'IvoryGable')
  else:
   w(g,(a,Y1),(b,Y1),z,high=True)
  w(g,(b,Y1),(b,ATTACH),z,high=True)
  if j==1:
   # Full-width side access from the common landing.
   g.box(a,(Y2+Y1)*.5,z+2.79,.312,Y2-Y1,H-2.789,'Lime')
   g.box(a-.096,(Y2+Y1)*.5,z+2.661,.128,Y2-Y1,.147,'Steel',solid='frame')
   g.sign((a-.18,(Y2+Y1)*.5,z+2.746),'二层入口',1.121,.128,-90,'Snow',size=45)
   g.box(a,Y1+.047,z,.247,.123,2.79,'Steel',solid='frame')
   w(g,(a,ATTACH),(a,Y2),z,high=True,cornice=False)
  else:
   # On the bottom storey the foyer is also connected from inside.
   w(g,(a,ATTACH),(a,Y1),z,high=bool(j),cornice=False)
  # Continuous slabs are level with both the stair and the main floors.
  g.box((SOUTH+RIGHT)*.5,(ATTACH+Y1)*.5,z-(.691 if j==0 else .252),RIGHT-SOUTH,ATTACH-Y1,.691 if j==0 else .252,'Terrazzo')
  g.box((SOUTH+RIGHT)*.5,(ATTACH+Y1)*.5,z+H-.326,1.346,.346,.081,'WhiteLED',solid=False)
  g.box(RIGHT-.364,ATTACH-.178,z,.649,.341,H,'Academy')
  g.box(a-.094,ATTACH+.017,z,.281,.414,H,'Lime')
 g.box((SOUTH+RIGHT)*.5,(ATTACH+Y1)*.5,H*3-.214,RIGHT-SOUTH+.721,ATTACH-Y1+.917,.389,'IvoryRoof')
 # Corner in concrete with a dark louvred head and over-sailing roof.
 xt=RIGHT-1.097;yt=Y1-1.411
 g.box(xt,yt,-.787,2.901,2.884,3.639,'Academy')
 for s in [-1.,1.]:
  for d in [-1.,1.]:g.box(xt+s*1.361,yt+d*1.336,2.773,.341,.331,H*3-1.814,'Lime')
 for s in [-1.,1.]:
  glazing(g,xt+s*1.372,yt,2.781,2.426,10.167,90 if s>0 else -90)
  glazing(g,xt,yt+s*1.388,2.781,2.498,10.167,180 if s>0 else 0)
 for j in range(1,3):
  g.box(xt,yt,j*H-.319,2.777,2.714,.312,'Silver')
  g.rail((xt-1.269,yt-1.219,j*H),(xt+1.287,yt-1.219,j*H),k='Silver')
 g.box(xt,yt,12.937,3.037,3.036,1.637,'IvoryGable')
 for i in range(12):
  z=14.571+i*.211
  for s in [-1.,1.]:
   g.box(xt+s*1.369,yt,z,.116,2.913,.079,'Zinc',solid='metal')
   g.box(xt,yt+1.376*s,z,2.899,.107,.078,'Zinc',solid='metal')
 for s in [-1.,1.]:
  for v in [-1.,1.]:g.box(xt+1.363*s,yt+1.368*v,14.56,.111,.129,2.592,'Steel',solid='metal')
 g.box(xt,yt,17.141,3.382,3.346,.143,'IvoryGable')
 # Rise on the north side, signboards and vertically glazed strip.
 x=(XL+WEST)/2
 g.box(x,YW,-.528,XL-WEST,.366,H*3+.701,'Academy')
 g.box(x-.174,YW-.173,1.141,1.991,.072,10.742,'GlassDark',solid='glass')
 for i in range(5):g.box(x-.174+(i-2)*.491,YW-.227,1.141,.027,.061,10.745,'Steel',solid=False)
 for i in range(5):g.box(x-.174,YW-.223,1.141+i*2.68,2.109,.047,.053,'Steel',solid=False)
 g.box(x,YW-1.068,3*H-.073,XL-WEST+.358,2.446,.297,'IvoryGable')
 g.box(x,YW-.149,11.916,XL-WEST,.393,.246,'Edge')

def streetface(g):
 from food import C,CY,RADIUS,AR,YW,AA,pnt,sign_band,XR,XL,WEST,DOOR,wall
 wing(g,wall)
 public_stairs(g)
 # The east end of the curved bay has the vertical timber screen behind
 # the two cut-out signs. It conceals the mullions but does not cross the doors.
 a0=25.33
 for a in np.linspace(a0,AR,44):
  g.box(*pnt(a,RADIUS+.239,.113),.095,.225,9.602,'WoodSide',a,'wood',lux=1.378)
 for z in [.571,4.281,7.626,9.497]:g.arc(C,CY,RADIUS+.341,z,.054,.069,-90+a0,-90+AR,'Edge',10,False)
 for x in np.arange(XR+.081,NORTH-.091,.154):
  g.box(x,YW-.255,.124,.096,.206,9.575,'WoodSide',solid='wood',lux=1.378)
 g.box((XR+NORTH)*.5,YW-.139,9.789,NORTH-XR+.036,.542,.147,'IvoryGable')
 for z in [.537,4.295,7.607]:g.box((XR+NORTH)*.5,YW-.364,z,NORTH-XR,.051,.057,'Edge',solid=False)
 sign_band(g,30.27,42.17,8.828,'学生餐厅',.663,RADIUS+.371,C,CY,'Snow','Steel','bold',.048)
 a=27.719
 g.box(*pnt(a,RADIUS+.362,8.389),1.261,.118,.954,'Porcelain',a,'frame')
 for d,txt,k in [(-.131,'M','BlueSign'),(.367,'S','ClothRed')]:
  g.sign(pnt(a,RADIUS+.441,8.906)+V(d,0,0)@rot(a),txt,.699 if d<0 else .407,.531,a,k,font='latin',size=78)
 g.sign(pnt(a,RADIUS+.443,8.608),'梅花餐饮',.944,.16,a,'BlueSign',font='regular',size=59)
 a=34.504
 # A red-and-white quick service emblem. The sign has an independent shell.
 g.box(*pnt(a,RADIUS+.453,3.202),1.922,.369,2.346,'RoomDark',a,'metal')
 g.box(*pnt(a,RADIUS+.668,3.311),1.762,.113,2.137,'Snow',a,'metal')
 for u in [-.663,.663]:
  g.box(*(pnt(a,RADIUS+.743,3.377)+V(u,0,0)@rot(a)),.312,.07,2.009,'ClothRed',a,False)
 g.sign(pnt(a,RADIUS+.805,4.667),'快',.762,.714,a,'Claret',font='ink',size=92)
 g.sign(pnt(a,RADIUS+.805,3.871),'餐',.762,.714,a,'Claret',font='ink',size=92)
 # Ground-floor menus, a low wayfinding band and columns in front of the glazing.
 for j,(a,title,k)in enumerate([(17.02,'热汤面','Claret'),(20.04,'盖浇饭','Clover'),(23.03,'鲜蔬','LineBlue'),(25.959,'早餐','ClothRed')]):
  g.box(*pnt(a,RADIUS+.52,.063),.903,.084,1.777,'Silver',a,'metal')
  g.box(*pnt(a,RADIUS+.586,.119),.796,.063,1.651,k,a,False)
  g.sign(pnt(a,RADIUS+.634,1.424),title,.669,.198,a,'Snow',font='ink',size=64)
  g.sign(pnt(a,RADIUS+.635,.345),'润园餐厅',.614,.108,a,'Snow',font='regular',size=43)
  v=V(0,-1,0)@rot(a)
  center=pnt(a,RADIUS+.64,.857)
  g.rod(center,center+v*.051,.309,'Porcelain',16,False)
  g.rod(center+v*.051,center+v*.056,.21,'LobbyGold'if j!=2 else 'Clover',16,False)
 for s in [-1.,1.]:
  g.box(C+s*1.368,DOOR-.188,3.103,2.382,.073,.471,'RoomDark',solid='frame')
  g.sign((C+s*1.368,DOOR-.245,3.327),'欢迎光临' if s<0 else '入    口',1.523,.229,0,'ColdWhite',font='regular')
 # A service duct run along the end seen through the trees from the stream.
 for j,(x,y) in enumerate([(-26.076,-1.891),(-26.119,.25),(-26.119,2.546)]):
  g.box(x,y,-.658,1.041,1.173,14.872,'Nickel',solid='metal')
  for z in np.arange(1.,13.7,1.475):g.box(x,y,z,1.076,1.218,.049,'Zinc',solid=False)
  g.box(x+2.548,y,13.914,5.963,1.249,.911,'Silver',solid='metal')
  for u in [x+.28,x+1.523,x+2.79,x+4.973]:
   g.box(u,y,13.881,.099,1.303,1.005,'Nickel',solid=False)
def stone(g,x,y,z):
 # Round granite bollard with a small, inset reflector strip on the crown.
 for r,t,k in [(.219,.052,'Granite'),(.19,.076,'ServiceGrey')]:
  g.pole(x,y,z,r,t,k,10,'base');z+=t
 n=10;theta=np.arange(n)*2*pi/n
 axis=np.c_[np.cos(theta),np.sin(theta),np.zeros(n)]
 a=V(x,y,z+.146)
 rings=[]
 for h in [-.779,-.531,-.113,.092,.527,.882,.99]:
  rings.append(a+V(0,0,.218*h)+axis*(.213*math.sqrt(1-h*h)))
 for j in range(len(rings)-1):
  m=rings[j];v=rings[j+1]
  q=np.stack([m,np.roll(m,-1,0),np.roll(v,-1,0),v],1)[:,[0,1,2,2,3,0]].reshape(-1,3,3)
  g.add(q,'Edge' if j==2 else 'ServiceGrey',lux=1.167)
 g.add(np.array([[a+V(0,0,.216),rings[-1][i],rings[-1][(i+1)%n]]for i in range(n)]),'Silver')
 g.hull(np.concatenate([m[::2] for m in rings[::2]]),'base')
def forecourt(g):
 # Shrubs and trees along the narrow northern edge keep the centre of
 # the door approach clear. The paired rows stop at the two foot lanes.
 for j,y in enumerate([-30.631,-37.917]):
  x=-9.264-(j*.127)
  g.box(x,y,-.54,3.541,4.232,.477,'BrickGrey',solid='base')
  g.box(x,y,-.067,3.676,4.366,.107,'Granite',solid='base')
  g.box(x,y,.036,3.237,3.947,.031,'Soil',solid=False)
  tree(g,x-.101,y,.063,10.81+1.469*j,'tree_A',32+58*j,.787)
  for t in [-1.,1.]:
   g.box(x+t*1.764,y,.034,.212,4.361,.047,'Edge',solid=False)
   g.box(x,y+2.115*t,.034,3.479,.181,.047,'Edge',solid=False)
  for m in range(4):
   g.box(x,y,-.469+m*.107,3.56,4.255,.016,'Granite',solid=False)
 for i in range(17):
  if 5<=i<=9:continue
  stone(g,-11.697,-25.898-i*1.077,-.398)
 for i in range(19):
  if i in (3,4) or 7<=i<=10 or 13<=i<=16:continue
  stone(g,24.788-i*1.384,-39.999 if i<3 else -42.355,-.399)
 from amenities import forest,trees
 trees()
 t,uv,m=forest.card_mesh('topiary',True)
 name=np.array([forest.NAMES[k].encode() for k in m])
 for j,x in enumerate([-.39,7.391,13.833]):
  y=-42.499
  q=V(x,y,-.408)
  g.exact(t*[.839,.797,.713]+q,uv,name)
  g.rod(q,q+V(0,0,.348),.472,'Leaf5',10,'wood',.607)
  g.hull(np.vstack([V(x,y,-.038)+np.c_[np.cos(theta),np.sin(theta),np.zeros(9)]*.706+[0,0,d]for d in [0.,.675]for theta in [np.arange(9)*2*pi/9]]),'wood')

 # Signage along the planted border instead of in the middle of the walk.
 x=-6.867;y=-41.972
 for j in [-1.,1.]:
  g.box(x+j*.493,y,-.481,.06,.146,1.314,'Steel',solid='metal')
  g.box(x+j*.493,y,-.425,.236,.385,.098,'Granite',solid='base')
 g.box(x,y,.296,1.612,.093,.798,'BlueSign',solid='metal')
 for j,(label,side) in enumerate([('润园餐厅    →',0),('润园书院    ←',1)]):
  g.sign((x,y-.062,.888-side*.372),label,1.319,.214,0,'Snow',font='bold',size=48)
  g.sign((x,y+.063,.888-side*.372),label.replace('→','◎').replace('←','→').replace('◎','←'),1.319,.214,180,'Snow',size=48)
