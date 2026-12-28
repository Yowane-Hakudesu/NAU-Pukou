"""润园食堂与旧校名石间的通路，参考第 20 张照片。"""
from geom import *
from terrain import G
from runyuan import bollard
rng=random.Random(9415)
U=rng.uniform
center=1015.39,731.704
A=26.22
Z=2.087
t=(*pos(*center),Z,A)
def world(x,y):return at(*t[:2],A,x,y)
def h(x,y):return np.minimum(.784,x*.039-y*.0046)
def grade():
 # A shallow ramp bridges the height difference between the road and canteen.
 X,Y,k=G.cell(*world(2,0),34,31)
 u=(X-t[0])*cos(radians(A))+(Y-t[1])*sin(radians(A))
 v=-(X-t[0])*sin(radians(A))+(Y-t[1])*cos(radians(A))
 d=np.hypot(np.maximum(0.,np.abs(u-2.4)-16.8),np.maximum(0.,np.abs(v)-7.421))
 f=np.clip((5.7-d)/5.6,0.,1.);f=f*f*(3-2*f)
 G.grid[k]+=f*(Z+h(u,v)-.114-G.grid[k])
 G.clear(*world(1.91,0),34.44,16.68,A)
 for i in [-7.43,-2.,0.,2.,7.43]:
  G.morepoints.append(np.array([world(x,i) for x in np.linspace(-14.,19.,16)]))
def shuttle():
 with Mesh('campusvan','proto',bevel=.014) as m:
  m.box(0,0,.255,4.811,1.551,.313,'CarWhite')
  m.box(-.063,0,.433,4.48,1.6,.121,'Zinc')
  m.box(-1.944,0,.461,.895,1.593,.526,'CarWhite')
  m.box(1.998,0,.444,.793,1.578,.574,'CarWhite')
  m.box(-.179,0,.531,3.241,1.478,.068,'Tarmac')
  m.box(-.209,0,2.073,4.394,1.69,.12,'Snow')
  m.box(-.222,0,2.154,4.036,1.513,.091,'CarWhite')
  m.box(2.414,0,.479,.043,.781,.187,'BlueSign')
  m.box(2.431,0,.351,.085,1.598,.121,'Tyre')
  for s in (-1,1):
   for x in [-1.631,1.627]:
    m.rod((x,.593*s,.319),(x,.855*s,.319),.32,'Tyre',20,caps=True)
    m.rod((x,.796*s,.319),(x,.864*s,.319),.19,'Alu',18,caps=True)
    m.rod((x,.823*s,.319),(x,.875*s,.319),.079,'Zinc',12,caps=True)
   m.box(2.391,.541*s,.724,.071,.378,.123,'Headlight')
   m.box(-2.383,.599*s,.771,.064,.271,.117,'CarRed')
   m.box(-.33,.821*s,.514,3.341,.056,.059,'BusBlue')
   for i,x in enumerate([-2.222,-1.088,-.024,1.046,2.164]):
    m.beam((x,s*.767,.589),(x-.011 if i!=4 else 1.787,.764*s,2.078),.061,.067,'Railing')
    if i==4:continue
    x1=x+.052;x2=x+1.012
    m.box(x+.529,.792*s,.579,.966,.041,.336,'CarWhite')
    y=.771*s
    m.face('ClearStudy',(x1,y,.895),(x2,y,.895),(x2 if i!=3 else 1.763,y,2.05),(x1,y,2.05))
    m.box(x+.523,y,.884,1.02,.047,.064,'Zinc')
    m.box(x+.839,y*1.055,.821,.184,.024,.037,'Steel')
   m.box(1.976,s*.897,1.249,.128,.064,.238,'Black')
   m.rod((1.94,s*.766,1.206),(1.971,s*.892,1.207),.026,'Steel',6)
  m.face('GlazeAtrium',(2.189,-.745,.984),(2.189,.745,.984),(1.787,.751,2.075),(1.787,-.751,2.075))
  m.face('GlazeAtrium',(-2.222,.745,.897),(-2.222,-.745,.897),(-2.222,-.751,2.075),(-2.222,.751,2.075))
  for i in range(4):
   x=1.361-i*1.037
   m.box(x,.0,.623,.35,1.41,.219,'SeatTan')
   m.box(x,.0,.842,.47,1.427,.089,'Coffee')
   m.box(x-.192,.0,.918,.084,1.351,.482,'SeatTan')
   for s in (-1,1):
    m.rod((x-.212,s*.647,1.177),(x-.212,s*.647,1.521),.019,'Steel',6)
   m.rod((x-.211,-.652,1.51),(x-.211,.652,1.51),.021,'Nickel',6)
  for x,y in [(1.39,.388),(-.67,-.293)]:
   m.orb(x,y,1.24,.143,.207,.353,'Jeans',14,9)
   m.orb(x+.051,y,1.697,.117,.102,.146,'Skin',16,10)
   m.orb(x+.012,y,1.738,.121,.114,.132,'Hair',14,8)
def bed(m,x,y,span,j):
 # Brick dwarf walls with light coping, low plinths and broad end piers.
 Z0=h(x,y)
 m.box(x,y,Z0-.281,span,2.659,.692,'Grass')
 for k in range(2):
  a=0 if not k else 90
  W=span if not k else 2.89
  for s in [-1,1]:
   X,Y=at(x,y,a,0,s*(1.362 if not k else span*.5))
   m.box(X,Y,Z0-.206,W,.194,.599,'StoneBorder',a)
   for row in range(7):
    n=round(W/.314)
    step=W/n
    for i in range(n):
     p=at(X,Y,a,(i+.5+.49*(row%2))*step-W*.5,0)
     m.box(*p,Z0-.155+.081*row,step-.007,.211,.074,rng.choice(['BrickGrey','BrickCool','BrickGrey','BrickDark']),a)
   for i in range(round(W/.617)):
    d=W/round(W/.617)
    m.box(*at(X,Y,a,(i+.5)*d-W*.5,0),Z0+.401,d-.004,.289,.061,'MusicStone',a)
 for s in [-1,1]:
  for e in [-1,1]:
   X=x+s*(span*.5-.018);Y=y+e*1.365
   m.box(X,Y,Z0-.224,.441,.441,.843,'BrickGrey')
   for n in range(8):
    m.box(X,Y,Z0-.094+n*.092,.454,.454,.086,'BrickCool' if n%2==0 else 'BrickGrey')
   m.box(X,Y,Z0+.626,.514,.503,.067,'Granite')
 for n in range(63):
  X=x+U(-.44,.44)*span;Y=y+U(-1.21,1.21)
  instance('shortgrass',X,Y,Z0+.395,U(.63,1.41),U(0,360),'plants/润园树池',t)
 for k,dx in enumerate([-.24,.25]):
  X=x+span*dx
  if k==0 or j==0:
   size=U(9.13,11.98)
   instance('crown'+str((j+k)%3),X,.064,Z0+.381,(size*1.088,size*1.076,size),U(0,360),'plants/润园树池',t)
  else:instance('topiary',X,.01,Z0+.368,(1.493,1.483,1.19),U(0,360),'plants/润园树池',t)
  for k2 in range(4):
   x1=X+U(-.91,.92);y1=U(-.721,.63)
   instance('shrubC',x1,y1,Z0+.39,U(.633,1.017),U(0,360),'plants/润园树池',t)
 blocker('F-01 curb',x,y,Z0-.252,span+.28,2.831,.728,parent=t)
def build():
 shuttle()
 with Mesh('润园餐厅前 · 香樟树池与排水沟','site/润园',t,.0046) as m:
  # Conform each layer, including the slots of the channel, to the plaza slope.
  def tile(x1,x2,y1,y2,z,mat):
   m.face(mat,*[(x,y,h(x,y)+z) for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]])
  for s in (-1,1):
   tile(-15.981,17.61,min(s*2.6,s*7.612),max(s*2.6,s*7.612),.005,'Road')
   for i in range(42):
    a=-15.332+i*.765
    tile(a,a+.761,s*2.836-.214,s*2.836+.214,.013,'Concrete')
    for k in range(8):
     x=a+.047+.094*k
     tile(x-.0165,x+.0165,s*2.836-.149,s*2.836+.149,.015,'Seal')
   for i,x in enumerate([-10.136,-8.722,-6.094,-4.119,-2.291,-1.502,.748,2.672,4.34,6.129,8.42,9.133]):
    y=s*2.038
    bollard(m,x,y,h(x,y)+.006,.219 if i%3 else .231,180 if s>0 else 0)
  tile(-15.96,17.61,-2.63,2.63,.004,'Tarmac')
  for i in range(10):
   y=1.37*i-6.15
   bollard(m,-12.611,y,h(-12.611,y)+.016,.22,-90)
  for i,x in enumerate([-6.579,-.187,6.317]):bed(m,x,0,5.69,i)
  for s in [-1,1]:
   for k in range(2):
    X=k*3.58+19.401
    for j in range(8):
     x=X-1.79+.449*j
     y=7.52*s
     tile(x-.01,x+.457,min(0,y),max(0,y),.009,'Paver')
  # Map case and two-bin station beside the open court.
  x=-10.113;y=-3.213;z=h(x,y)
  m.box(x,y,z+.577,.23,2.841,1.852,'BlueSign')
  m.box(x+.128,y,z+.681,.033,2.596,1.647,'ChairCream')
  for j in range(9):
   m.box(x+.149,y+U(-1.11,1.07),z+U(.78,2.031),.01,U(.16,.314),U(.094,.246),'PaleGreen' if j%2 else 'Edge')
  for s in (-1,1):m.box(x,y+s*1.26,z-.217,.169,.173,1.279,'Steel')
  m.box(x,y+1.729,z+.276,.247,.663,2.593,'BlueSign')
  m.box(x+.13,y+1.732,z+.439,.037,.5,2.379,'Lime')
  label('润园',x+.169,y+1.716,z+2.067,.42,'Ink',90,True,t,True,'street')
  instance('bin',x,y-2.253,h(x,y-2.253),1.,90,'street/润园',t)
  for i,x in enumerate([-10.935,-8.499,-2.927,4.676]):
   y=U(-4.381,-3.197)
   instance('walker'+str((i+3)%8),x,y,h(x,y)+.008,U(.964,1.053),90+i*34,'street/人物',t)
  for x in [-10.19,6.16]:
   y=7.748
   instance('streetpole',x,y,h(x,y)-.093,.92,-90,'street/润园',t)
   lamp('路灯',x,y-1.29,h(x,y)+6.848,106.,(.951,.957,1.),.319,parent=t)
   instance('crown2',x-3.181,y+2.082,h(x,y)-.148,10.12,19,'plants/润园树池',t)
  # Edge stones protect the drop onto the lawn. Continue the verge into the intersection.
  for i in range(23):
   x=-15.85+(i+.5)*1.454
   m.beam((x-.724,7.668,h(x-.724,7.668)-.105),(x+.724,7.668,h(x+.724,7.668)-.105),.148,.376,'Edge' if i%7 else 'StoneBorder')
   for k in [0,1,2]:
    X,Y=world(x+U(-.61,.61),8.03+U(.08,.41))
    instance('shortgrass',X,Y,G.sample(X,Y)-.041,U(.782,1.16),U(0,360),'plants/润园树池')
   if not i%2 and i>1:
    X,Y=world(x,9.137)
    instance('shrubB',X,Y,G.sample(X,Y)-.064,(1.934,1.638,1.468),U(0,360),'plants/润园树池')
  x,y=-18.59,-.04
  X,Y=world(x,y)
  instance('campusvan',X,Y,G.sample(X,Y)+.126,1.,A-87.36,'street/润园')

