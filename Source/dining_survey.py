"""Public dining courts observed in the supplied photographs. Local axes are ENU.
Shop depth, furniture and temporary displays are plausible set dressing.
"""
from geom import *
from architecture import plate,plane
from runyuan import bollard,trench
rng=random.Random(61312);U=rng.uniform
def kit():
 with Mesh('foodtable','proto') as m:
  m.box(0,0,.712,1.325,.659,.053,'PearlFloor')
  for s in (-1,1):
   m.box(.492*s,.0,.042,.081,.438,.686,'Silver')
   m.box(.492*s,.0,.019,.523,.47,.051,'Steel')
   for t in (-1,1):
    x=.334*s;y=.532*t
    m.box(x,y,.43,.422,.357,.061,'Birch')
    for dx in (-.149,.149):
     m.box(x+dx,y,.017,.031,.267,.409,'Nickel')
     m.rod((x+dx,y+.108*t,.367),(x+dx,y+t*.214,.789),.016,'Silver',6)
    m.box(x,y+.196*t,.632,.427,.047,.189,'Birch')
 with Mesh('bambooSpray','proto') as m:
  for j in range(16):
   x=U(-.8,.83);y=U(-.84,.84);h=U(2.46,6.765)
   dx=U(-.85,.85);dy=U(-.81,.81)
   def fr(t):return x+dx*t*t,y+dy*t*t,-.117+t*h
   for i in range(18):
    p=fr(i/18);q=fr((i+1)/18)
    m.rod(p,q,.023-i*.0007,'Leaf2' if j%3 else 'Bamboo',7,.021-i*.0007)
    m.pillar(*p,.027-i*.0007,.023,'Leaf16',6)
    if i<6:continue
    a=137.35*i+j*27.71;l=U(.525,1.134)
    e=(*pol(l,a,*p[:2]),p[2]+U(.21,.72))
    m.rod(p,e,.009,'Leaf6',5,.0021)
    for k in range(19):
     t=U(.211,1.)
     q=tuple((1-t)*b+t*c for b,c in zip(p,e))
     v=a+U(-105,105);b=U(.116,.393)
     mid=(*pol(b*.55,v,*q[:2]),q[2]+U(-.06,.081));end=(*pol(b,v,*q[:2]),q[2]-U(.083,.286))
     w=U(.008,.024)
     m.face('Leaf'+str(rng.choice([6,0,1,2,3,8,7,16,25,26,27])),q,(*pol(w,v+90,*mid[:2]),mid[2]-.013),end,(*pol(w,v-90,*mid[:2]),mid[2]+.013))
def people(m,pts):
 for j,(x,y,z,a) in enumerate(pts):
  instance('walker'+str([2,7,9,3,11,6,4,0,5,1,10,8][j%12]),x,y,z,U(.938,1.043),a,'street/餐厅 · 行人',m.frame)
def store(m,p,a,w,title,brand,level=0,extra=''):
 # Shop fronts with recessed counters, grilles, lightboxes and menu arrays.
 x,y,z=p
 def xy(u,v=0):return at(x,y,a,u,v)
 def bx(u,v,h,b,d,l,c):m.box(*xy(u,v),z+h,b,d,l,c,a)
 bx(0,.13,0,w,.297,3.643,'Interior')
 bx(0,-.167,2.235,w-.126,.411,1.047,brand)
 bx(0,-.386,3.229,w-.054,.075,.063,'Edge')
 bx(0,-.386,2.173,w-.041,.091,.082,'Steel')
 for s in (-1,1):bx(s*(w/2-.12),-.15,.0,.171,.36,3.52,'Cap')
 size=min(.608,.832*w/max(3.41,len(title)))
 label(title,*xy(0,-.412),z+(2.842 if extra else 2.734),size,'ShopGlow',a,parent=m.frame,group='food/店面与内庭',stretch=.962)
 if extra:label(extra,*xy(0,-.413),z+2.407,.252,'GlowSign',a,parent=m.frame,group='food/店面与内庭')
 bx(-.471,-.509,.06,w-1.42,.729,.893,brand)
 bx(-.471,-.522,.909,w-1.374,.81,.071,'Cap')
 for j in range(6):
  u=(j-2.5)*(w-.5)/6
  bx(u,-.076,1.596,(w-.591)/6,.034,.446,'MenuIvory' if j%3 else 'LabelRed')
  for k in range(4):
   bx(u,-.136,1.648+k*.084,(w-.62)*U(.041,.119),.021,.026,'Ink' if j%3 else 'PaleGreen')
  if j in (0,2,4):
   for k in (-1,1):m.pillar(*xy(u+.106*k,-.63),z+.981,.047,.178,'Paper',9,.067)
   bx(u,-.488,2.057,.32,.286,.075,'DeskLum')
 for h in (1.221,1.571,2.13):bx(-.42,-.272,h,w-1.752,.036,.051,'Steel')
 for u in (0.,.24*(w-1.27),-.24*(w-1.27)):bx(u-.362,-.276,.95,.041,.046,1.161,'Silver')
 if level==0:
  bx(w/2-1.183,-.976,.025,.594,.062,1.315,'Alu')
  bx(w/2-1.183,-1.012,.138,.533,.018,1.16,'MenuIvory')
  for j in range(3):bx(w/2-1.183,-1.046,.221+j*.348,.438,.017,.238,brand)
def guard(m,x,y,z,w,a):
 def bx(u,v,h,ww,d,t,c):m.box(*at(x,y,a,u,v),z+h,ww,d,t,c,a)
 bx(0,0,-.353,w,.242,.979,'Lime')
 bx(0,0,.627,w+.045,.296,.061,'Cap')
 for h in (.739,1.031):bx(0,0,h,w,.069,.044,'Silver')
 for u in evenly(-w/2+.087,w/2-.087,max(1,round(w/1.462))):bx(u,0,.656,.043,.054,.392,'Steel')
def qin(m):
 from refectories import unit,extract,forecourt
 # An open east end framed by two stair enclosures. Stores recede under the gallery.
 m.box(0,0,-1.12,54.191,65.921,1.139,'Paver')
 m.box(30.781,0,-.693,13.24,48.51,.719,'Road')
 trench(m,25.922,0,.041,48.271,90,.237)
 for j in range(-8,9):m.box(28.05,j*2.765,.03,.129,1.416,.006,'Line')
 for j in range(-4,5):m.box(34.,j*5.53,.032,.121,2.227,.004,'LineYellow')
 # The western stock and kitchen buildings retain the original roof-based geometry.
 unit(m,-21.451,2.473,8.924,51.056,3,'flat',step=4.207,blank=[90])
 unit(m,-8.461,-.734,17.352,36.041,3,'flat',step=4.473,blank=[90,0,180])
 for i in [-1,1]:
  unit(m,3.028 if i>0 else 3.314,i*22.461,26.585,16.215,step=4.337,shade='Council',blank=[0 if i>0 else 180])
  unit(m,19.499,18.941*i,8.63,19.734,3,'flat',step=4.322,blank=[270,0 if i>0 else 180])
  m.box(7.623,i*12.268,-.034,15.486,6.398,13.742,'Refec')
  blocker('F-03 side',7.623,i*12.268,0.,15.486,6.394,13.661,parent=m.frame)
  m.box(20.432,i*8.776,.011,6.445,1.112,13.576,'Canvas')
  m.pillar(23.684,i*8.966,.021,.738,13.61,'Lime',26)
  for j in range(3):
   z=.974+3.922*j
   m.box(20.645,8.192*i,z,5.764,.045,1.171,'RoomDark')
   m.box(20.645,8.113*i,z+.364,5.764,.063,.057,'Steel')
   for k in range(6):m.box(18.139+k,8.098*i,z,.05,.042,.423,'Alu')
   m.box(24.069,10.221*i,z,.043,.842,2.342,'Frost')
  blocker('F-03 pier',20.433,i*8.762,0,6.461,1.129,13.67,parent=m.frame)
 m.box(12.901,0,.012,24.84,16.405,.073,'PearlFloor')
 # Central void approx 13 x 13 m under a raised glazed clerestory.
 for j in range(4):
  z=.058+3.839*j
  if j:
   m.box(2.006,0,z-.306,4.256,18.265,.303,'Lime')
   guard(m,4.157,0,z,14.146,90)
   for side in (-1,1):
    m.box(10.097,side*8.07,z-.306,12.132,2.201,.303,'Lime')
    guard(m,10.129,side*6.988,z,12.143,0 if side>0 else 180)
   for x in (.897,2.352,3.366):
    for y in (-5.,.03,5.14):m.box(x,y,z-.357,.61,.628,.062,'Ceiling')
  if j<3:
   for side in (-1,1):
    for x in (4.3,9.634,14.81):m.box(x,side*7.229,z,.331,.371,3.741,'Lime')
   for y in (-6.893,-2.292,2.292,6.893):
    m.box(3.518,y,z,.329,.331,3.64,'Lime')
    m.box(3.518,y,z+3.264,.394,.41,.397,'Cap')
   for y in (-4.661,0.,4.661):
    m.box(2.186,y,z+3.206,4.714,.228,.417,'Cap')
   for y in (-5.191,0,5.191):
    lamp('沁园 · 中庭檐灯',2.913,y,z+3.076,67,(1.,.854,.572),.37,(-.031,0,-1.),1.42,m.frame)
   for side in (-1,1):
    for x in (6.482,11.481,14.384):
     m.box(x,side*8.,z+3.466,.961,.546,.099,'DeskLum')
 # Upper bridge visible in the photograph and a second clerestory along the back.
 m.box(19.662,0,10.936,8.741,16.696,.702,'Lime')
 for y in (-6.9,-2.279,2.279,6.9):m.box(19.622,y,10.451,8.702,.344,.624,'Lime')
 guard(m,23.937,0,11.646,16.522,90)
 for y in evenly(-7.694,7.694,10):
  m.box(23.851,y,12.174,.156,.182,1.592,'Canvas')
  m.beam((24.043,y-.69,12.35),(24.043,y+.69,13.475),.089,.093,'Canvas')
  m.beam((24.043,y+.69,12.35),(24.043,y-.69,13.475),.089,.093,'Canvas')
 m.box(20.031,0,13.619,8.245,17.47,.293,'Lime')
 m.box(1.641,0,11.521,3.63,18.476,2.628,'Cap')
 for y in (-5.61,0.,5.61):
  m.box(3.484,y,11.521,.081,1.82,1.874,'RoomGrey')
 for i in (-1,1):m.box(9.602,8.062*i,11.532,12.34,2.02,2.288,'Lime')
 for i in range(7):
  x=3.54+i*2.039
  for s in (-1,1):
   m.beam((x,s*7.309,14.114),(x,0.,15.49),.122,.122,'Canvas')
   m.beam((x,s*7.199,13.805),(x,0.,13.805),.077,.072,'Alu')
   for j in range(5):m.beam((x,s*(j*1.437),13.78),(x,s*(j+.72)*1.437,15.41-(j+.72)*.27),.061,.051,'Alu')
   if i<6:
    p=[(x,0.,15.526),(x+2.042,0.,15.526),(x+2.042,s*7.29,14.173),(x,s*7.29,14.173)]
    m.face('ClearStudy',*(p if s>0 else p[::-1]))
 for y in (0.,1.8,3.63,5.411,7.29,-1.8,-3.63,-5.411,-7.29):m.box(9.78,y,15.47-.183*abs(y),12.561,.067,.13,'Alu')
 for yy in [-15.247,14.182]:extract(m,-9.363,yy,14.4,4)
 for j in range(2):
  m.box(-10.98,4.112-j*8.367,14.342,4.902,4.631,1.35,'ServiceGrey')
  m.box(-10.98,4.112-j*8.367,15.673,5.144,4.99,.198,'Lime')
 for j,(title,mat) in enumerate([('茶饮','Jade'),('简餐','Black'),('咖啡','Jade'),('烤肉饭','Coffee')]):
  store(m,(.409,(j-1.5)*4.371,.079),90,4.266,title,mat,extra='')
 for s in [-1,1]:
  for i in range(3):
   for j in range(3):
    if s>0:text=['自选餐','砂锅','面点','手工水饺','轻食','热炒','兰州牛肉面','小碗菜','面食'][i*3+j]
    else:text=['果饮','清粥','烘焙','套餐','米饭','小炒','盖浇饭','面条','风味餐'][i*3+j]
    store(m,(2.791+j*5.171,s*9.019,.085+3.839*i),0 if s>0 else 180,5.013,text,['Jade','Coffee','Claret','Ink','Black','MutedGold'][(i+j+s)%6],i)
 for j in (1,2):
  name='塔斯汀' if j==1 else '伊韵香  兰州牛肉面'
  store(m,(.429,5.881,.085+3.838*j),90,5.19,name,'BurgerRed' if j==1 else 'Jade',j,'中国汉堡' if j==1 else '')
  for y in (-5.32,-1.09,1.6):
   m.box(.262,y,.117+j*3.839,.03,2.56,2.434,'Frost')
   for q in range(3):m.box(.31,y+1.202*(q-1),.129+3.839*j,.073,.073,2.421,'Alu')
 for j in range(5):instance('bike',-26.881,20.685-j*1.363,.084,.996,177-j*4,'street/单车',m.frame)
 for x,y in [(-18.994,-26.973),(-10.366,28.724)]:forecourt(m,x,y,.743,'crown1')
 people(m,[(16.05,-4.6,.089,97),(4.36,1.52,.087,69),(3.03,5.86,.086,87),(12.11,6.91,.082,182),(14.17,-5.441,.081,217),(20.1,2.641,.071,101),(6.817,7.671,3.899,133),(3.0,-1.471,7.777,-33)])
 m.box(23.982,-12.24,6.561,.252,2.372,6.437,'Lime')
 label('沁园餐厅',24.134,-12.24,9.654,1.13,'GoldLetter',90,True,m.frame,True,'food')
 # Removable welcome-week scenery.
 with Mesh('沁园 · 迎新合影墙','food/季节布置',m.frame,code=m.code) as n:
  n.box(11.492,-.614,.077,.393,6.735,3.191,'LabelRed')
  n.box(11.708,-.614,.123,.057,6.216,2.978,'BurgerRed')
  n.box(11.746,-.614,.53,.061,4.621,1.599,'Claret')
  for y in (-3.954,2.717):n.box(11.52,y,.077,1.138,.524,2.407,'BurgerRed')
  for i in range(9):
   y=(i-4)*.572-.614
   n.beam((11.801,y,.614),(11.801,-.614+(y+.614)*.22,1.456),.013,.014,'Sand')
  label('你好，新同学',11.793,.301,2.638,.592,'Porcelain',90,False,m.frame,True,'food/季节布置')
  label('南京审计大学',11.794,-2.264,2.727,.201,'Porcelain',90,False,m.frame,True,'food/季节布置')
  label('开学季',11.831,-.68,1.575,.508,'ScriptGold',90,False,m.frame,True,'food/季节布置')
  n.box(4.256,-.421,3.644,.218,3.414,1.661,'Black')
  n.box(4.382,-.421,3.727,.05,3.242,1.507,'Display')
  label('欢迎来到南审',4.428,-.421,4.462,.371,'GlowSign',90,False,m.frame,True,'food/季节布置')
  blocker('F-03 seasonal',11.48,-.617,.079,.536,6.826,3.293,parent=m.frame)

def ze(m):
 from refectories import forecourt
 # The shallow glazed bay facing the south loop. Mullions follow each chord.
 cx=5.8;cy=5.62;r=37.416
 theta=evenly(-121.95,-58.48,10)
 for j in (0,1,2):
  z=.095+j*4.061
  m.arc(cx,cy,z-.212,r-6.514,r+.137,theta[0],theta[-1],.214,'Edge',60,top='PearlFloor' if j<2 else 'RoofFelt')
  if j<2:
   m.arc(cx,cy,z+3.716,r-6.591,r+.127,theta[0],theta[-1],.186,'Lime',60)
   m.arc(cx,cy,z-.085,r-.612,r,theta[0],theta[-1],.599 if j==0 else .39,'MusicStone' if not j else 'Zinc',60)
 for a in theta:
  x,y=pol(r,a,cx,cy)
  m.box(x,y,.012,.581,.502,8.77,'Refec',a+90)
  m.box(x,y,.011,.588,.532,.543,'MusicStone',a+90)
  m.box(x,y,.557,.613,.563,.123,'Edge',a+90)
  # Non-load-bearing columns are separately selectable in the collision sheet.
 for i,(a1,a2) in enumerate(zip(theta,theta[1:])):
  a=(a1+a2)*.5;ang=a+90
  x,y=pol(r*cos(radians((a1-a2)*.5))-.082,a,cx,cy)
  w=2*r*sin(radians((a2-a1)*.5))
  def xy(u,v):return at(x,y,ang,u,v)
  def bx(u,v,z,dx,dy,dz,ma):m.box(*xy(u,v),z,dx,dy,dz,ma,ang)
  bx(0,0,8.063,w,.391,1.235,'Academy')
  bx(0,0,9.297,w+.011,.471,.167,'Zinc')
  bx(0,.026,3.895,w-.404,.288,.493,'Zinc')
  blocker('F-02 glazing',x,y,.04,w,.432,8.938,ang,m.frame)
  for j in range(2):
   h=.092+4.061*j
   plate(m,x,y,h+.254,w-.36,3.541,'ClearStudy',ang)
   for u in evenly(-w*.439,w*.439,4):bx(u,-.069,h+.263,.064,.097,3.527,'Steel')
   for u in (-.836,0,.831):bx(u,-.09,h+2.43,.037,.089,1.312,'Steel')
   for z in (.571,2.484,3.033,3.749):bx(0,-.072,h+z,w-.41,.084,.061,'Steel')
   bx(0,.016,h+3.466,w-.397,.117,.242,'Zinc')
   if not j:
    bx(0,.029,.013,w,.137,.544,'MusicStone')
    bx(0,-.019,.533,w,.331,.108,'Portal')
   # Dark full-height metal sun screens are in front of the clear wall.
   for s in (-1,1):
    bx(s*.486,-.363,h+.333,.062,.119,3.309,'Nickel')
    for z in (.55,3.483):bx(s*.486,-.188,h+z,.052,.363,.065,'Zinc')
   for k in range(23):bx(0,-.365,h+.365+.146*k,.953,.119,.057,'Zinc' if k%3 else 'Nickel')
   for u in (-1.012,1.012):
    bx(u,1.529,h+3.556,1.416,.12,.078,'BrightStrip')
    bx(u,3.67,h+3.556,1.416,.12,.078,'BrightStrip')
   bx(0,1.409,h+3.644,w,.833,.079,'Canvas')
   if i not in (0,9):
    instance('foodtable',*xy(0,1.82),h+.009,1.,ang,'food/泽园临窗餐位',m.frame)
    for k in (-1,1):instance('foodtable',*xy(k*1.164,3.68),h+.009,1.,ang,'food/泽园临窗餐位',m.frame)
   bx(0,5.54,h,w+.199,.148,3.826,'Lime')
   for k in range(3):
    bx(-1.44+1.38*k,5.422,h+.959,.97,.071,1.432,['Birch','Jade','MenuIvory','Paper'][(j+i+k)%4])
   if i in (2,4,6,8):
    lamp('泽园 · 临窗餐位',*xy(.036,2.367),h+3.236,156,(1,.936,.69),.36,(0,0,-1.),2.09,m.frame)
  if i==6:
   bx(0,-.534,2.676,w-.517,.321,1.174,'Black')
   label('luckin coffee',*xy(0,-.721),3.48,.591,'ShopGlow',ang,False,m.frame,False,'food/店面与内庭',.84)
   label('瑞 幸 咖 啡',*xy(0,-.728),2.967,.343,'ShopGlow',ang,False,m.frame,False,'food/店面与内庭',1.116)
   bx(0,-.558,1.467,.872,.207,.921,'ParcelBlue')
   # Stylised blue sign with an original line drawing of a cup.
   bx(0,-.684,1.744,.493,.038,.316,'Canvas')
   bx(0,-.7,1.68,.663,.039,.052,'Canvas')
   for k in range(3):bx((k-1)*.154,-.683,2.129,.039,.041,.131,'Canvas')
  if i in (0,1):
   for u in (-.659,.679):
    bx(u,-.675,.097,1.224,.72,.811,'Cap')
    m.rod((*xy(u,-1.039),.527),(*xy(u,-1.082),.527),.337,'Steel',18,caps=True)
    for v in range(6):bx(u,-1.098,.283+v*.098,.583,.032,.022,'Nickel')
  if i in (7,8):
   bx(.0,-.454,2.664,w+.082,.671,1.323,'Coffee')
   bx(.0,-.808,2.704,w+.027,.051,.074,'MutedGold')
   if i==7:label('学生餐厅',*xy(0,-.817),3.34,.589,'ShopGlow',ang,False,m.frame,False,'food/店面与内庭')
   else:label('泽园',*xy(0,-.821),3.3,.607,'GlowSign',ang,False,m.frame,True,'food/店面与内庭')
   for s in (-1,1):
    bx(s*.654,-.592,.083,1.227,.034,2.551,'GlassClear')
    bx(s*.658,-.633,1.393,1.249,.054,.091,'Nickel')
    bx(s*.155,-.682,.905,.058,.055,.807,'Alu')
   bx(0,-.6,.06,2.63,.184,.049,'Concrete')
  if i==5:
   bx(0,-1.164,.081,2.132,.134,1.321,'PetalRose')
   label('本 周 菜 谱',*xy(0,-1.246),1.156,.196,'LabelRed',ang,parent=m.frame,group='food/店面与内庭')
   for j in range(3):
    for k in range(5):bx((j-1)*.653,-1.245,.262+.159*k,.455,.013,.052,'Claret' if k%2 else 'Jade')
 # Asphalt forecourt, pedestrian barriers and the bamboo patch.
 m.box(5.174,-35.154,-1.072,45.362,15.319,1.139,'Road')
 for k in range(16):
  x=-10.917+k*2.106
  bollard(m,x,-36.178,.069,.218,(-37+7*k)%99-43)
 for x in (1.53,8.322,12.33):
  m.pillar(x,-38.441,.068,.377,.011,'Nickel',28)
  m.pillar(x,-38.441,.079,.338,.006,'Seal',28)
  for j in range(5):m.box(x,-38.441+.096*(j-2),.085,.484,.027,.005,'Nickel',31)
 for k in range(5):
  instance('bambooSpray',-11.456+1.026*k,-39.81,.055,U(.857,1.172),U(0,360),'plants/泽园南竹丛',m.frame)
 for i in range(4):instance('bike',-13.93+i*.853,-33.811,.08,1.02,135,'street/单车',m.frame)
 people(m,[(7.77,-34.09,.069,-35),(13.6,-33.427,.07,84),(16.465,-35.274,.071,153),(18.391,-38.699,.073,21),(-7.36,-33.483,.071,146)])

