"""Shen Ka, the terrace by the lake. A small open counter, outdoor seating,
folded parasols, round enamel sign and ribbed New Year lanterns."""
from kit import *
from jxplan import *
from repeat import instantiate
def lantern(g,x,y,z):
 g.pole(x,y,z+.219,.013,.379,'GoldLetter',7,'metal')
 rng=np.linspace(-pi*.5,pi*.5,10)
 n=24
 for z1,z2 in zip(rng,rng[1:]):
  g.pole(x,y,z+sin(z1)*.284,.378*max(.246,cos(z1)),(sin(z2)-sin(z1))*.284,'EventRed',n,False,.378*max(.246,cos(z2)),1.234)
 # Seam cords and twin gilt caps.
 for i in range(12):
  t=i*pi/6
  def at(a):
   return V(x+.38*cos(t)*max(.246,cos(a)),y+.38*sin(t)*max(.246,cos(a)),z+.284*sin(a))
  for a,b in zip(rng[1:-2],rng[2:-1]):g.beam(at(a),at(b),.007,.009,'ClothRed',False)
 for s in [-1.,1.]:g.pole(x,y,z+s*.273-.041,.113,.077,'GoldLetter',12,False)
 g.pole(x,y,z-.491,.081,.191,'GoldLetter',9,False,.059)
 for i in range(7):
  a=pi*i/3.5
  g.pole(x+.066*cos(a),y+.066*sin(a),z-.517,.013,.151,'MutedGold',6,False)
 t=np.arange(10)*pi*.2
 cap=np.stack([x+.355*np.cos(t),y+.355*np.sin(t),np.full(10,z)],-1)
 g.hull(np.vstack([cap,[x,y,z+.314],[x,y,z-.455]]),'cloth')
def medallion(g,x,y,z):
 g.box(x+.727,y,z+.396,1.732,.064,.052,'Steel',solid='metal')
 g.box(x,y,z+.301,.061,.057,.122,'Steel',solid=False)
 g.rod([x,y+.042,z],[x,y-.041,z],.354,'RoomDark',30,'metal')
 for s in [-1,1]:
  g.rod([x,y+s*.039,z],[x,y+s*.053,z],.333,'Snow',32,False)
  az=180 if s>0 else 0
  def P(a,b):return V(x-s*a,y+s*.065,z+b)
  g.sign(P(0,-.084),'审 咖',.273,.096,az,'Claret',font='bold')
  g.sign(P(0,-.185),'SHEN  KA',.273,.041,az,'RoomDark',font='latin')
  pts=[(-.142,.158),(.116,.158),(.116,.113),(.096,.062),(.06,.033),(-.086,.033),(-.131,.075),(-.142,.158)]
  pts+=[(-.048,.159),(-.12,.105),(-.023,.042),(.112,.156),(.149,.148),(.178,.119),(.165,.09),(.119,.084)]
  for p,q in zip(pts,pts[1:]):g.beam(P(*p),P(*q),.016,.014,'Claret',False)
  g.beam(P(-.167,.012),P(.144,.012),.013,.011,'Claret',False)
  for i in [-1,1]:g.beam(P(i*.046,.178),P(i*.046+.016,.243),.013,.011,'Claret',False)
INSET=2.42
def cafe(g):
 # Recess the west shopfront into the first bay. Keep the east corridor
 # threshold and the four floors above at their original coordinates.
 center=INSET/2
 half=W-center
 g.box(center,0,-.358,2*half-.021,2*L,.358,'Terrazzo')
 g.box(0,0,3.583,2*W-.013,2*L,H-.205-3.583,'BeigeWood')
 for k in range(15):g.box(0,(k-7)*.831,3.462,11.341,.059,.128,'Wood',solid=False)
 # Covered forecourt. Its joint with the road is a single low doorstep.
 porch=-W+center
 g.box(porch,0,-.331,INSET-.011,2*L-.316,.262,'Granite',solid='base')
 for k in [-1,1]:
  g.box(porch,k*(L-.136),-.131,INSET,.133,3.64,'Portal',solid='base')
  for t in range(6):
   g.box(porch,k*(L-.064),.405+.509*t,INSET-.024,.017,.019,'Slate',solid=False)
 g.box(porch,0,3.317,INSET,2*L-.22,.149,'Steel',solid='base')
 g.floorlight('n2_jx_entry',-.069,(-W,-L,-W+INSET,L),'paving',256,1024,11,1.068,'Granite')
 for s in (-1.,1.):
  g.box(center,s*(L-.077),0,2*half,.154,H-.203,'Academy')
  g.box(center,s*(L-.167),0,2*half-.116,.061,.147,'Slate',solid=False)
  x=center+s*(half-.163)
  az=90*s
  def O(u,v,h):return V(x,0,0)+V(u,v,h)@rot(az)
  for q in [-1.,1.]:
   g.box(*O(q*6.101,0,0),.604,.472,H-.205,'Portal',az)
   g.pane(*O(q*3.616,0,.123),4.487,2.641,az,'glass','cg_window')
   g.box(*O(q*3.646,-.081,.987),4.397,.035,.071,'Portal',az,False)
   g.box(*O(q*3.616,.02,0),4.433,.198,.131,'Steel',az)
   for a in [1.427,2.958,4.41,5.833]:g.box(*O(q*a,0,.099),.072,.125,2.593,'RoomDark',az,False)
   g.box(*O(q*3.612,.006,2.681),4.497,.164,.104,'Steel',az,False)
  g.door(x,0,0,2.664,2.652,az,'Steel',(-1. if s>0 else 1.),True)
  g.pane(x,0,2.79,11.903,.629,az,'glass','cg_inner')
  for i in range(-4,5):g.box(*O(i*1.433,.012,2.786),.067,.154,.688,'RoomDark',az,False)
  g.box(x,0,3.36,.364,11.891,H-3.552,'IvoryGable')
 # Full-sized machines, stools, cups and lights. Shorten only the joinery.
 for x in np.arange(-3.935,3.966,.217):g.box(center+x,L-.191,1.18,.131,.056,2.319,'Wood',solid=False)
 g.box(center,L-.23,1.675,5.266,.117,1.355,'RoomDark',solid='wood')
 g.sign((center,L-.309,2.625),'审 咖',1.109,.386,0,'DeskWhite',font='kai')
 for j,a in enumerate(['美式咖啡','拿铁','澳白','冰茶']):
  x=center+(j-1.5)*1.186
  g.sign((x,L-.307,2.162),a,.623,.135,0,'DeskWhite')
  g.box(x,L-.299,1.946,.947,.022,.025,'MutedGold',solid=False)
 for x in [center-3.431,center+3.431]:
  for j in range(3):
   g.box(x,L-.388,1.214+j*.462,1.343,.356,.05,'BeigeWood',solid='wood')
   for k in range(5):
    g.pole(x+(k-2)*.242,L-.402,1.268+j*.462,.079,.163+j*.023,'DeskWhite' if k%2 else'Coffee',8,'wood',.084)
 g.box(center,3.858,.001,6.006,.864,.992,'WoodSide',solid='wood')
 g.box(center,3.847,.989,6.213,1.071,.112,'PearlFloor',solid='wood')
 for x in np.linspace(-2.939,2.94,50):g.box(center+x,3.401,.108,.036,.058,.786,'BeigeWood',solid=False)
 x=center-1.644
 g.box(x,3.854,1.102,2.258,.773,.096,'Zinc',solid='metal')
 for t in [1.432,1.719]:g.box(x,3.859,t,2.259,.753,.042,'Silver',solid='metal')
 g.box(x,3.846,1.198,2.261,.746,.523,'GlassClear',solid='glass')
 for t in [1.194,1.474]:
  for j in range(6):g.pole(x-.881+j*.352,3.858,t,.119,.126,'MutedGold'if j%2 else'Coffee',9,False,.093)
 g.box(center+.538,3.867,1.099,.854,.41,.581,'Steel',solid='metal')
 g.box(center+.538,3.573,1.193,.793,.199,.374,'RoomDark',solid=False)
 for x in [.312,.688]:g.pole(x+center,3.538,1.202,.074,.169,'Snow',9,'wood',.089)
 g.box(center+2.273,3.811,1.097,.419,.282,.376,'RoomGrey',solid='metal')
 g.box(center+2.273,3.645,1.132,.373,.064,.276,'RoomDark',solid=False)
 for x in [-2.573,-1.282,0,1.282,2.573]:
  g.pole(center+x,3.446,2.64,.014,.891,'Steel',7,False)
  g.pole(center+x,3.446,2.419,.216,.246,'Bronze',12,'metal',.048)
  g.pole(center+x,3.446,2.413,.19,.011,'BrightStrip',12,False)
 g.box(center,-5.861,0,7.983,.601,.417,'WoodSide',solid='wood')
 g.box(center,-5.861,.418,8.11,.636,.127,'MintLinen',solid='seat')
 g.box(center,-6.189,.449,8.111,.157,.721,'MintLinen',solid='seat')
 for j in range(5):
  x=center+(j-2)*1.554
  g.box(x,-4.917,.742,1.089,.789,.072,'Maple',solid='wood')
  g.pole(x,-4.917,0,.071,.747,'Steel',8,'metal')
  g.pole(x,-4.917,0,.241,.053,'RoomDark',10,'metal')
  g.box(x,-4.167,0,.418,.418,.433,'WoodSide',solid='seat')
  g.box(x,-4.167,.429,.491,.464,.063,'MintLinen',solid='seat')
 g.sign((center,-6.20,2.519),'审 咖',1.418,.528,180,'Claret',font='kai')
 g.floorlight('n2_jx_cafe',0,(-W+INSET,-L,W,L),'pine',1024,1024,14,1.12,'Terrazzo')
 g.light(center,.61,3.064,191,(255,223,173),475)
TABLES=[(-23.313,7.114,1),(-23.969,11.229,0),(-23.487,20.876,1),(-24.017,24.472,1),(-23.913,29.365,0)]
def chair(g):
 # Split loop at the front, curved back and open tubular legs.
 g.box(0,0,.406,.466,.466,.061,'Steel',solid='metal')
 for s in [-1,1]:
  for t in [-1,1]:
   g.rod([.259*s,.258*t,-.011],[.187*s,.183*t,.422],.021,'RoomDark',6,'metal')
 def p(a,h):return V(.281*sin(a),-.248*cos(a),h)
 wall=np.linspace(-2.,2.,13)
 for a,b in zip(wall,wall[1:]):
  z0=.784+.106*cos(a);z1=.784+.106*cos(b)
  g.rod(p(a,z0),p(b,z1),.019,'RoomDark',6,False)
  if abs(a+b)<2.989:
   v=[p(a,.562),p(b,.562),p(b,z1),p(a,z0)]
   g.face(v,'Steel',False,.79)
   g.face(v[::-1],'Steel')
   if abs(a)<1.05:
    g.beam(p(a,.468),p(a,z0),.011,.012,'RoomDark',False)
 for a,b in zip(wall[::3],wall[3::3]):g.beam(p(a,.532),p(b,.532),.053,.283,None,'metal')
 for a in [-2.,2.]:g.rod(p(a,.658),p(.78*a,.389),.017,'RoomDark',6,'metal')
def terrace(g,p):
 chairs=[]
 for i,(x,y,shade) in enumerate(TABLES):
  zz=-.121
  g.box(x,y,zz+.732,1.238,1.247,.061,'RoomDark',solid='metal')
  g.box(x,y,zz+.79,1.213,1.222,.019,'Portal',solid='metal')
  for a in np.linspace(-.477,.477,5):g.box(x+a,y,zz+.809,.004,1.198,.002,'BeigeWood',solid=False)
  g.pole(x,y,zz-.037,.077,.788,'RoomDark',9,'metal')
  g.pole(x,y,zz-.036,.294,.128,'Steel',12,'metal',.243)
  for s in [-1.,1.]:
   for t in [-1.,1.]:
    v=x+t*.329;u=y+s*.93
    az=90.*(s+1.)+t*(i*3%7-3)
    chairs.append((g.where([v,u,zz]),az+g.yaw))
  if shade:
   g.pole(x,y,zz+.813,.027,2.07,'Nickel',9,'metal')
   g.pole(x,y,zz+1.155,.196,1.638,'Jade',12,'cloth',.046)
   g.pole(x,y,zz+1.794,.153,.096,'Mint',10,False)
   for a in np.linspace(0,pi*2,9)[:-1]:
    g.rod([x+.182*cos(a),y+.182*sin(a),zz+1.187],[x+.046*cos(a),y+.046*sin(a),zz+2.778],.011,'ShelfSign',5,False)
   g.pole(x,y,zz+2.766,.053,.103,'Steel',9,'metal')
 c=Geo('jn_wicker');chair(c)
 instantiate(c,p,chairs,ao=8,fade=1911)
 x0=AX-OUTER+INSET
 # Projecting entrance and signage. The hanging round sign faces the route
 # in the user's photos. High heads leave the terrace walkway unobstructed.
 g.box(x0-2.762,16.847,3.316,.714,13.273,.247,'Silver',solid='metal')
 g.box(x0-3.119,16.847,3.286,.105,13.306,.372,'ColdWhite',solid='metal')
 for y in [11.351,14.471,19.998,22.151]:
  g.box(x0-1.198,y,3.252,.553,.943,.071,'Nickel',solid=False)
  g.box(x0-1.197,y,3.236,.463,.846,.031,'BrightStrip',solid=False)
 for y in [11.194,14.188,19.832,22.58]:
  lantern(g,x0-2.574,y,2.732)
 medallion(g,x0-3.396,10.481,2.846)
 g.box(x0-.391,16.855,-.241,1.118,3.877,.239,'Portal')
 g.box(x0-.981,16.858,-.218,.088,3.875,.215,'Silver')
 for y in [14.772,18.944]:
  for i in range(4):
   x=x0-.371-i*.27
   g.box(x,y,-.14,.278,.081,2.213,'BlueSign',(-1)**i*16,'metal')
   for j in range(3):g.box(x,y+.095,.028+j*.552,.224,.016,.047,'DeskWhite',solid=False)
  g.box(x0-.815,y,-.141,1.293,.091,.094,'RoomBlue',solid='metal')
  if y<16.:
   # A display on the portable screen inside the threshold.
   g.box(x0-.794,y+.127,.167,1.033,.064,1.692,'RoomBlue',solid='metal')
   g.box(x0-.795,y+.166,.298,.917,.021,1.427,'Porcelain',solid=False)
   g.sign([x0-.795,y+.19,1.57],'审 咖',.506,.182,180,'BlueSign')
   for j,t in enumerate(['美式咖啡','拿铁咖啡','牛奶可可','冷萃茶']):
    g.sign([x0-.791,y+.193,1.227-.212*j],t,.584,.097,180,'RoomDark')
    g.box(x0-.792,y+.19,1.128-.212*j,.701,.018,.015,'BlueSign',solid=False)
 for y in [12.973,20.132]:
  g.box(x0-.767,y,-.151,.439,.393,.677,'BinBlue',solid='metal')
  g.box(x0-.767,y,.521,.472,.437,.078,'RoomDark',solid='metal')
  g.box(x0-.767,y,.591,.241,.194,.012,'Black',solid=False)
 # Freestanding red winter display, independent of the entrance.
 x=x0-.539;y=21.657
 for s in [-1.,1.]:
  g.box(x,y+s*1.122,-.077,.569,.276,.104,'Steel',solid='metal')
  g.box(x,y+s*1.122,.012,.041,.058,1.843,'RoomDark',solid='metal')
 g.box(x,y,.136,.067,2.221,1.578,'ClothRed',solid='metal')
 g.sign((x-.041,y,1.021),'审咖暖冬',1.862,.552,-90,'GoldLetter',font='ink')
 g.sign((x-.044,y,.425),'南 京 审 计 大 学',1.241,.121,-90,'DeskWhite')
 g.pin('竞秀北楼 · 审咖',[x0-2.177,16.879,0.],0)
