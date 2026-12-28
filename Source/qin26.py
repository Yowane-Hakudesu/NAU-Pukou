"""Qinyuan south additions. Procurement design alternatives from 2026.
Q13 and Q14 share the three-person pair-plus-single. Q10 uses 4480 mm units.
See the source table in the project notes. Rooms are spaced for separate loading.
"""
from geom import *
M='QinTube';W='QinWhite';A='QinAsh';B='MossSeat'
def hardware(m,x,y,h,hat=True):
 m.box(x,y-.007,h,.024,.012,.157,B)
 m.box(x,y-.014,h+.009,.009,.003,.141,'GrassDry')
 if hat:
  m.box(x,y-.006,h+.186,.044,.023,.082,B)
  m.rod((x,y-.016,h+.213),(x,y-.021,h+.213),.012,'ChromeKey',12,caps=True)
def threeLocker(q,tr):
 with Mesh('三人间 · 分体衣柜','Q13/衣柜',tr,.0024)as m:
  m.box(0,0,.0,1.19,.54,.087,W)
  for z in [.087,.444,1.628,2.232]:m.box(0,0,z,1.2,.6,.018,A)
  m.box(0,.289,.104,1.2,.018,2.125,A)
  for x in [-.59,-.198,.198,.59]:m.box(x,0,.099,.018,.565,2.139,A)
  for j,x in enumerate([-.398,0,.398]):
   if j!=0:
    m.box(x,-.29,.09,.392,.018,1.538,W)
    hardware(m,x+(.112 if j==1 else -.112),-.303,.548)
    m.box(x,-.29,1.634,.392,.018,.613,W)
    hardware(m,x+(.112 if j==1 else -.112),-.303,1.772,False)
   else:
    m.rod((x-.174,-.021,1.518),(x+.174,-.021,1.518),.012,'Alu',12)
    for i in range(3):
     q.soft(m,x,.015,1.658+.104*i,.341,.429,.094,['OatLinen','WashedLinen','Headcase'][i],2,i)
    for i in range(4):
     xx=x+.071*(i-1.5)
     m.rod((xx,-.017,1.488),(xx,.002,1.54),.005,'Steel')
     for t in (-1,1):m.rod((xx,-.017,1.488),(xx,.184*t,1.393),.018,'BeigeWood')
     q.soft(m,xx,0,.725,.078,.439,.708,['Felt','Cloth','Headcase','RoseLinen'][i],1,6+i)
 blocker('Q13_large_locker',0,0,0,1.2,.6,2.25,parent=tr)
def chair(q):
 with Mesh('QChair26','proto',bevel=.0024)as m:
  for s in (-1,1):
   for v in (-1,1):
    q.sock(m,.197*s,.193*v)
    m.rod((.197*s,.193*v,.012),(.156*s,.146*v,.429),.015,B,12)
   q.tube(m,[(.153*s,.143,.423),(.153*s,-.146,.423),(.177*s,-.181,.53),(.173*s,-.205,.688)],.013,B)
  q.rounded(m,0,0,.42,.453,.428,.031,.062,'MossPale')
  m.box(0,-.168,.413,.377,.03,.019,B)
  for i in range(11):
   z=.528+.027*i;y=-.164-i*.0036
   w=.196+.019*sin(i*pi/12)
   if i in (8,9):
    for j in (-1,1):m.box((w+.061)*.5*j,y,z,w-.061,.024,.0273,'MossPale')
   else:m.box(0,y,z,w*2,.024,.0273,'MossPale')
  for i in range(12):
   x=(i-5.5)*.026
   m.box(x,-.181,.556,.0026,.003,.083,'MossSeat')
   m.box(x,-.191,.639,.0026,.003,.073,'MossSeat')
def pod(q,tr,code,s,k):
 # +u toward ladder (or centre step module). Plant and books are repeatable props.
 stair=code=='Q10';h=1.85 if stair else 1.803;H=2.25 if stair else 2.16;hf=2.9 if stair else 2.8
 with Mesh(code+' · 组合床 '+str(k+1),code+'/公寓床',tr,.0021) as m:
  def box(x,y,z,w,d,t,c):m.box(s*x,y,z,w,d,t,c)
  for i in (-1,1):
   x=.965*i
   for y in (-.415,.415):
    box(x,y,.008,.069,.069,h-.067,M)
    box(x,y,0,.069,.069,.018,'Sock')
    m.pillar(x,y,h-.084,.0178,H-h+.079,M,12)
    m.pillar(x,y,H-.012,.0095,hf-H+.012,M,10)
    m.pillar(x,y,H-.012,.012,.059,'Silver',10)
   m.rod((x,-.415,hf-.011),(x,.415,hf-.011),.0097,M,10)
   if i*s<0:box(-.965,0,h,.03,.812,H-h-.018,M)
   m.rod((x,-.416,H-.016),(x,.416,H-.016),.014,M,12)
  for y in (-.415,.415):
   m.rod((-.965,y,hf-.011),(.965,y,hf-.011),.0097,M,10)
   m.rod((-.965,y,H-.016),(.965,y,H-.016),.014,M,10)
   m.box(0,y,h-.101,1.959,.048,.101,M)
  for i in range(22):m.box((i-10.5)*.0845,0,h-.018,.078,.823,.018,A)
  for i in range(4):m.box((i-1.5)*.49,0,h-.058,.038,.832,.04,M)
  box(0,.417,h,1.901,.019,.228,W)
  if stair:
   box(0,-.427,h-.023,1.98,.028,.407,W)
   box(-.342,-.443,h+.063,.529,.011,.237,B)
   for i in (-1,1):
    x=(-.342+.261*i)*s
    m.rod((x,-.442,h+.182),(x,-.45,h+.182),.118,B,24,caps=True)
   x=-.282*s
   m.rod((x,-.446,h+.182),(x,-.459,h+.182),.094,'Snow',22,caps=True)
   box(-.365,-.45,h+.087,.179,.007,.19,'Snow')
   for i in range(3):box(.579+.085*i,-.446,h+.071,.038,.009,.208,B)
  else:
   for i in (-1,1):
    box(-.346+.322*i,-.419,h+.023,.552,.019,.168,B)
   for i in (-1,0,1):box(-.346+.62*i,-.418,h,.026,.026,H-h-.006,M)
   q.ladder(m,False,s,h)
   for i in range(6):
    level=h-.09-(5-i)*.283
    box(.688,-.673+.169*level/h,level-.002,.374,.118,.003,B)
  instance('QSleep'+str((k+1)%4),0,0,h,a=0 if s==1 else 180,group=code+'/卧具',parent=tr)
  # Desk, white closet, slot handles, under-desk drawer, shelf cable race.
  for j in (-1,1):box(-.599+j*.323,0,.013,.018,.743,h-.112,A)
  box(-.603,0,0,.631,.709,.062,W)
  box(-.588,-.384,.048,.625,.018,h-.155,W)
  box(-.826,-.386,.047,.008,.024,h-.156,A)
  hardware(m,-.358*s,-.398,.717)
  for z in [.092,.37,.642,.913,1.191,1.46]:box(-.869,-.411,z,.128,.063,.012,A)
  box(.327,.326,.469,1.199,.018,h-.593,A)
  box(.927,.009,.016,.023,.672,h-.121,A)
  box(.325,.005,.724,1.215,.675,.026,A)
  box(.325,.044,1.296,1.215,.277,.021,A)
  box(.733,.185,1.307,.017,.294,h-1.424,A)
  box(.203,.314,1.318,.915,.021,h-1.423,'MossPale')
  box(.716,0,0,.367,.619,.728,W)
  box(.716,-.316,.056,.361,.018,.464,W)
  box(.716,-.316,.524,.361,.018,.194,W)
  box(.716,-.327,.611,.092,.014,.028,B)
  hardware(m,.598*s,-.329,.289,False)
  box(.149,.082,h-.121,1.548,.476,.019,A)
  box(.217,.021,1.287,.405,.023,.008,'DeskLum')
  instance('QChair26',.149*s,-.432,0,sz=(1.057,1.234,.988) if stair else (1.,.971,1.),a=k*1.277-2,group=code+'/书桌',parent=tr)
  if k%2==0:
   instance('QComputer',.165*s,-.092,.75,a=0,group=code+'/书桌',parent=tr)
  else:
   for j in range(3):m.box(.161*s,.023,.75+j*.017,.243,.152,.016,'Book'+str(j+k),j*4.7)
  instance('QPot',.679*s,.067,.75,sz=.823,a=-9,group=code+'/书桌',parent=tr)
  x=.311*s
  q.shelve(m,x-.172,x+.145,.156,1.317,.129)
  # Articulated study lamp
  x=-.126*s
  m.pillar(x,-.094,.75,.084,.019,W,16)
  q.tube(m,[(x,-.094,.769),(x-.066*s,-.084,1.065),(x+.041*s,-.133,1.194)],.008,'Nickel')
  m.rod((x+.041*s,-.133,1.194),(x+.106*s,-.136,1.133),.038,W,16,r2=.069,caps=True)
  m.orb(x+.106*s,-.136,1.133,.034,.036,.034,'DeskLum',12,6)
 blocker(code+'_deskbed',0,0,0,2.,.9,H,parent=tr)
 if not stair:blocker(code+'_ladder',.688*s,-.596,0,.448,.27,1.92,parent=tr)
def stairs(q,tr):
 with Mesh('10 栋 · 柜梯','Q10/公寓床',tr,.0032)as m:
  for j in range(5):
   d=.786-.151*j;z=.313*j
   m.box(0,.392-d*.5,z,.466,d,.303,W)
   m.box(0,.381-d,z+.016,.433,.028,.284,W)
   m.box(0,.362-d,z+.227,.124,.011,.042,B)
   m.box(0,.381-d*.5,z+.303,.474,d+.024,.011,B)
   for k in range(3):m.box(0,.382-d+.02*k,z+.313,.387,.003,.002,'MossPale')
  m.box(0,.414,0,.472,.029,1.746,A)
 blocker('Q10_steps',0,0,0,.48,.809,1.568,parent=tr)
def q13(q,x=105.):
 code='Q13';tr=(x,0,0,0)
 manifest.append(dict(code=code,label='沁园 13、14 栋南侧 · 三人间',x=x,y=0,z=0,width=3.33,depth=4.22,height=2.83,levels=1,group=code,angle=0,evidence='B',note='2026 年 5 月采购方案，非竣工图。'))
 q.wall(code,tr,3.33,4.22,2.83)
 for k,i in enumerate([-1,1]):pod(q,(x-1.207,i,0,90),code,-i,k)
 pod(q,(x+1.207,-1.105,0,-90),code,1,2)
 threeLocker(q,(x+1.358,.497,0,-90))

def q10(q,x=140.):
 code='Q10';tr=(x,0,0,0);W=1.585;D=3.15;H=2.93
 manifest.append(dict(code=code,label='沁园 10 栋 · 中走梯四人间',x=x,y=0,z=0,width=W*2,depth=D*2,height=H,levels=1,group=code,angle=0,evidence='B',note='2026 年 6 月采购方案，阳台、卫生间及吊顶细部为推测。'))
 with Mesh('10 栋 · 开间 3170','Q10/边界',tr,.0023)as m:
  m.box(0,.579,-.171,W*2+.244,7.721,.171,'PearlFloor')
  for s in (-1,1):
   m.box((W+.064)*s,.575,0,.128,7.706,H,'DeskWall')
   m.box((W-.006)*s,.58,0,.012,7.624,.078,'FloorSkirt')
   blocker('Q10_wall',s*(W+.064),.56,0,.128,7.648,H,parent=tr)
  for s in (-1,1):m.box(s*(W+.44)*.5,-D-.063,0,W-.44,.126,H,'DeskWall')
  m.box(0,-D-.063,2.128,.88,.126,H-2.128,'DeskWall')
  blocker('Q10_entry',0,-D-.063,0,2*W,.126,H,parent=tr)
  with Mesh('10 栋 · 入户门','Q10/边界',(x,-D-.063,0,180),.003)as j:q.door(j,0,0)
  # Window, washroom and balcony
  m.box(.969,D+.064,0,1.231,.128,H,'DeskWall')
  m.box(-.889,D+.064,0,1.391,.128,.779,'DeskWall')
  m.box(-.889,D+.064,2.482,1.391,.128,H-2.482,'DeskWall')
  m.box(-.889,D+.064,.779,1.391,.032,1.703,'ClearStudy')
  for i in (-1,0,1):m.box(-.889+.679*i,D+.064,.779,.034,.086,1.707,'Zinc')
  for z in (.779,1.348,2.44):m.box(-.889,D+.064,z,1.383,.086,.045,'Zinc')
  m.box(.052,D+.064,2.294,.613,.128,H-2.294,'DeskWall')
  for i in [-1,1]:m.box(.082+i*.282,D+.076,0,.041,.056,2.306,'Zinc')
  m.box(.082,D+.075,.046,.518,.011,2.248,'ClearStudy')
  for z in (0,.749,2.242):m.box(.082,D+.074,z,.532,.048,.057,'Zinc')
  m.box(-.616,4.368,.005,1.94,.133,.976,'LightWall')
  for z in (1.01,1.126):m.rod((-W,4.368,z),(.414,4.368,z),.018,'Nickel')
  for j in range(14):m.pillar(-W+j*.148,4.361,.965,.009,.171,'Nickel',8)
  m.box(.976,4.368,0,1.219,.133,H,'LightWall')
  m.box(.437,3.831,0,.115,1.074,H,'DeskWall')
  m.box(.369,3.826,.019,.048,.806,2.123,'LightWall')
  m.box(.341,3.832,.592,.018,.651,1.466,'Frost')
  m.box(.319,3.562,.936,.05,.181,.032,'Nickel')
  m.box(-1.323,3.807,.011,.461,1.018,.845,'QinWhite')
  m.box(-1.304,3.816,.851,.56,1.055,.056,'PearlFloor')
  m.orb(-1.301,3.874,.905,.21,.276,.046,'Silver',18,6)
  q.tube(m,[(-1.52,3.886,.909),(-1.52,3.886,1.143),(-1.39,3.886,1.143),(-1.39,3.886,1.106)],.015,'ChromeKey')
  blocker('Q10_balcony',0,D+.064,0,2*W,.129,H,parent=tr)
  # The 1200 x 600 mm workstation next to the shared balcony.
  m.box(-1.272,2.012,.73,.6,1.2,.025,A)
  for i in (-1,1):m.box(-1.252,2.012+i*.584,0,.569,.026,.73,A)
  m.box(-1.401,2.012,.756,.333,1.2,1.696,A)
  m.box(-1.233,2.012,.762,.006,1.132,.719,'WallSpur')
  for i in (-1,1):m.box(-1.219,2.012+i*.291,1.691,.028,.571,.751,A)
  m.box(-1.231,2.013,1.486,.013,1.155,.185,'ShelfSign')
  m.box(-1.214,2.012,1.669,.036,1.165,.02,A)
  m.box(-1.134,2.051,.755,.244,.307,.047,'Book4',7)
  instance('QPot',-1.136,1.601,.755,.872,a=0,group=code+'/书桌',parent=tr)
  blocker('Q10_desk',-1.272,2.012,0,.6,1.2,2.448,parent=tr)
 with Mesh('10 栋 · 双线型顶灯','ceil',tr,.003)as m:
  m.box(0,.577,H,2*W+.256,7.693,.132,'DeskWall')
  for y in (-1.422,1.131):
   m.box(0,y,H-.059,.993,.218,.059,'QinWhite')
   for s in (-1,1):m.box(0,y+s*.053,H-.075,.946,.052,.018,'CeilingPanel')
   lamp(code+' · 顶灯',0,y,H-.09,36.11,(1.,.941,.856),.155,(0,0,-1),.768,tr)
  lamp(code+' · 阳台散射',-.366,D-.016,1.676,30.84,(.882,.941,1.),.165,(0,-1,-.363),1.571,tr)
 for i,n in enumerate((-1,1)):
  yy=-.83
  for j,r in enumerate((-1,1)):
   pod(q,(x+n*1.127,yy+r*1.24,0,-90*n),code,r*n,i*2+j)
  stairs(q,(x+n*1.127,yy,0,-90*n))
def build(q):
 chair(q)
 q13(q)
 q10(q)

