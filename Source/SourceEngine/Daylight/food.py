"""Runyuan dining hall. West-front arc, open two-storey entry, red stair and
three connected serving floors in the continuous campus map."""
from kit import *
from city import world
from stairwell import flight,gang,Fold
from amenities import tree
from repeat import instantiate
from raised import relief
import terrain2
SITE=V(*world().a.objects[118]['frame'][:3])
ANGLE=A-90.
C=3.57;CY=-7.73;RADIUS=20.0
FRONT=CY-RADIUS
LEFT=-25.52;RIGHT=26.091;BACK=28.873
H=4.583;HALF=H/2.
AR=42.5;AL=14.55
def pnt(a,r=RADIUS,z=0,c=C,y=CY):return V(c+r*sin(radians(a)),y-r*cos(radians(a)),z)
XL,YW,_=pnt(-AR);XR=pnt(AR)[0]
WEST=-15.821
FL=pnt(-AL)[0];FR=pnt(AL)[0];DOOR=pnt(AL)[1]
AA=np.r_[np.linspace(-AR,-AL,10),np.linspace(AL,AR,10)]
ARC=np.array([pnt(k)[:2] for k in AA])
SHAPE=sh.Polygon([*ARC,(RIGHT,YW),(RIGHT,BACK),(LEFT,BACK),(LEFT,-5.771),(WEST,-5.771),(WEST,YW)])
RIM=sh.Polygon([(XL,-35.54),(XR,-35.54),(XR,YW+.08),*ARC[::-1],(XL,YW+.08)]).buffer(0)
BACKSTAIR=Fold(21.011,19.383,4.54,14,.313,H)
R1=13.613
CY1=-4.381
C1=5.31
# End of the upper red flight. The walking surface is flush with the balcony.
SX=-6.71;SY=-20.699;TREAD=.304
N=14;RUN=N*TREAD;SX1=SX+1.715+RUN;SY1=SY+RUN+1.643
CA=-math.degrees(math.asin((C1-SX1)/R1))
CB=58.
FAN=np.array([pnt(a,R1,0,C1,CY1)[:2]for a in np.linspace(CA,CB,24)])
VOID=sh.Polygon([(-9.172,-34.41),(18.946,-34.41),(18.946,FAN[-1,1]),*FAN[::-1],(SX1,SY1+1.704),(-9.172,SY1+1.704)]).buffer(0)
TERRACE=SHAPE.difference(sh.box(-10.25,-33,17.38,-11.881))
def add_facing(g,a,b,z,d,h,k,solid=True,lux=1):
 x,y=(a+b)*.5
 return g.box(x,y,z,np.linalg.norm(a-b)+.003,d,h,k,degrees(math.atan2(*(b-a)[::-1])),solid,lux)
def sign_band(g,a,b,z,txt,h,r=RADIUS,c=C,y=CY,mat='ScriptGold',edge='Bronze',face='ink',thick=.06):
 for i,t in enumerate(txt):
  theta=a+(i+.5)*(b-a)/len(txt)
  relief(g,pnt(theta,r,z,c,y),t,min(h*1.11,r*radians(b-a)*.88/len(txt)),h,theta,mat,edge,face,d=thick,eps=1.93,lux=1.04)
def arcwall(g):
 # Columns, sills, window panels, bronze mullions and stone parapet.
 for i,(a,b) in enumerate(zip(AA,AA[1:])):
  if a<0 and b>0:continue
  for z,d,h,key in [(-.36,.28,.471,'Granite'),(3.858,.327,.55,'Portal'),(7.877,.385,1.936,'Academy'),(9.813,.506,.129,'Lime')]:
   add_facing(g,ARC[i],ARC[i+1],z,d,h,key)
  t=.5*(a+b)
  mid=(ARC[i]+ARC[i+1])*.5
  for z,h in [(.096,3.768),(4.411,3.473)]:
   g.pane(*mid,z,np.linalg.norm(ARC[i+1]-ARC[i])+.04,h,t)
  for z in [.284,2.868,3.84,4.51,5.418,7.01,7.644]:
   add_facing(g,ARC[i],ARC[i+1],z,.097,.046,'Steel',False)
 for j,a in enumerate(AA):
  g.box(*pnt(a,RADIUS,.071),.051,.124,7.874,'Steel',a,'metal')
 for s in [-1.,1.]:
  x=C+5.571*s; y=DOOR+.302
  g.pole(x,y,.005,.514,7.95,'Lime',22)
  g.pole(x,y,0,.559,.143,'Granite',22)
  for z in [1.724,4.89,6.881]:g.pole(x,y,z,.518,.021,'Edge',22,False)
  g.pole(x,y,7.768,.542,.149,'Lime',20)
 g.arc(C,CY,RADIUS,7.877,.385,1.936,-90-AL,-90+AL,'Academy',12)
 g.arc(C,CY,RADIUS,9.813,.506,.129,-90-AL,-90+AL,'Lime',12)
 g.arc(C,CY,RADIUS,9.951,.063,.046,-90-AR,-90+AR,'Silver',33,False)
 for a in np.linspace(-AR,AR,28):g.pole(*pnt(a,RADIUS,9.951),.014,.293,'Nickel',6,False)
 g.arc(C,CY,RADIUS,10.226,.036,.024,-90-AR,-90+AR,'Silver',33,'metal')
 sign_band(g,-16.77,16.77,8.818,'润园餐厅',1.107,RADIUS+.206,mat='ScriptGold',edge='Bronze',thick=.099)
 # Main entrance is recessed slightly between piers. Double-height glazing.
 for x in np.linspace(FL,FR,13):g.box(x,DOOR,4.169,.061,.153,3.837,'Zinc',solid='metal')
 for z in [4.289,5.449,6.894,7.778]:g.box(C,DOOR,z,FR-FL,.129,.063,'Zinc',solid='metal')
 g.pane(C,DOOR,4.189,FR-FL,3.774,0)
 g.box(C,DOOR,3.614,FR-FL,.286,.692,'Refec')
 for i in (-1.,1.):
  g.door(C+i*1.368,DOOR,.0,2.507,2.751,0,'Steel',1.)
  g.pane(C+i*3.851,DOOR,0,2.315,2.822)
  for j in [2.697,3.807,4.945]:g.box(C+i*j,DOOR,0,.083,.155,2.832,'Steel',solid='metal')
  for z in [.079,.951,2.687]:g.box(C+i*3.861,DOOR,z,2.394,.115,.07,'Steel',solid=False)
 g.box(C,DOOR,.011,.138,.194,3.634,'Steel',solid='metal')
 g.box(C,DOOR,2.802,FR-FL,.193,.097,'Steel',solid='metal')
 g.pane(C,DOOR,2.875,FR-FL,.754)
 for j in range(9):g.box(FL+.15+1.216*j,DOOR,2.883,.074,.141,.825,'Steel',solid='metal')
 for j in range(13):
  x=C+(j-6)*1.212
  g.box(x,DOOR-.956,4.212,.118,3.362,.204,'Steel',solid='metal')
  g.box(x,DOOR-.927,4.421,.157,3.461,.063,'Nickel',solid=False)
  if j%4==0:
   g.rod([x,DOOR-2.333,4.479],[x,DOOR+.217,6.075],.023,'Nickel',8,'metal')
 g.box(C,DOOR-1.013,4.488,14.659,3.316,.053,'GlazeAtrium',solid='glass')
 # Curved outside steps with level threshold under open leaves.
 for j in range(3):
  r=RADIUS+(2-j)*.388+.638
  front=np.array([pnt(a,r)[:2] for a in np.linspace(-AR,AR,26)])
  pg=sh.Polygon([*front,(XR+.436,YW+.39),(XL-.436,YW+.39)])
  slab=pg.difference(SHAPE.buffer(-.016))
  g.poly(slab,-.642,.641-.133*(2-j),'Portal','stairs')
  g.arc(C,CY,r-.046,-.018-.133*(2-j),.085,.018,-90-AR,-90+AR,'Edge',29,False)
WIN0=-5.771
GAP=-11.881
TLEFT=-10.25;TRIGHT=17.38
EXITX=11.831
def wall(g,start,end,z,door=None,high=False,solidwall=False,cornice=True):
 # Endpoints wind counterclockwise. The outer face is -Y in a bay's frame.
 a=np.array(start);b=np.array(end);d=np.linalg.norm(b-a);v=(b-a)/d
 ang=degrees(atan2(v[1],v[0]))
 def at(x,y=0,h=0):return V(*(a+x*v+y*np.array([-v[1],v[0]])),z+h)
 def box(x,y,b,w,t,h,k='Academy',solid=True):g.box(*at(x,y,b),w,t,h,k,ang,solid)
 def run(lo,hi):
  if hi-lo<.01:return
  if solidwall or hi-lo<2.32:
   box((lo+hi)*.5,0,0,hi-lo,.318,H,'Academy')
   return
  m=max(1,round((hi-lo)/4.71)); pitch=(hi-lo)/m
  for j in range(m):
   u=lo+(j+.5)*pitch
   h=.543 if high else .928
   b=H-.757 if high else H-1.033
   w=pitch-(.432 if high else 1.086)
   box(u,0,0,pitch,.303,h,'Portal' if z==0 else 'Academy')
   box(u,0,b,pitch,.312,H-b,'Lime' if high else 'Academy')
   g.pane(*at(u,.013,h),w,b-h,ang)
   for s in [-1,1]:box(u+s*(w+pitch)*.25,0,h,(pitch-w)/2,.303,b-h)
   for t in [-.50,-.171,.171,.50]:box(u+t*w,0,h,.058,.148,b-h,'Steel',False)
   for t in [h+.038,b-.617,b-.04]:box(u,-.003,t-.024,w,.149,.051,'Steel',False)
   box(u,-.086,h-.096,w+.201,.28,.096,'Edge','frame')
 if door is None:run(0,d)
 else:
  run(0,door-1.502);run(door+1.502,d)
  g.door(*at(door),2.787,2.89,ang,'Steel')
  box(door,0,2.986,3.005,.314,H-2.986)
  box(door,.221,2.522,.946,.087,.341,'ExitLight','metal')
  g.sign(at(door,.271,2.693),'安全出口',.793,.222,ang+180,'Snow',font='bold')
  box(door,-.84,3.438,4.43,2.627,.163,'Zinc','metal')
  for s in [-1,1]:g.rod(at(door+s*1.833,-2.,3.57),at(door+s*1.833,0,4.332),.024,'Nickel',8,'metal')
  g.steps(*at(door,-1.111,-.399),3.61,.37,.133,3,ang,'Portal')
  box(door,-.15,-.495,3.68,.319,.489,'Granite')
 if z==0:box(d*.5,.024,-.818,d,.319,.818,'Granite')
 if high and cornice:
  box(d*.5,-.141,H-.32,d+.04,.493,.15,'Edge')
  box(d*.5,-.258,H-.061,d+.27,.776,.212,'Lime')
def casing(g):
 for j in range(3):
  z=j*H;top=j==2
  for a,b in [((RIGHT,YW),(RIGHT,BACK)),((RIGHT,BACK),(LEFT,BACK)),((LEFT,BACK),(LEFT,WIN0)),((LEFT,WIN0),(WEST,WIN0)),((WEST,WIN0),(WEST,YW))]:
   rear=a[1]==BACK and b[1]==BACK
   door=RIGHT-EXITX if rear and j==0 else None
   wall(g,a,b,z,door=door,high=top,solidwall=rear or a[0]==b[0]==LEFT)
  if top:
   L=[(TLEFT,YW),(TLEFT,GAP),(TRIGHT,GAP),(TRIGHT,YW)]
   for a,b in zip(L,L[1:]):wall(g,a,b,z,high=True)
  shape=SHAPE if j==0 else SHAPE.difference(VOID).difference(BACKSTAIR.hole())if j==1 else TERRACE.difference(BACKSTAIR.hole())
  g.poly(shape.buffer(0),z-(.687 if not j else .244),.687 if not j else .244,'PearlFloor','slab',1.2)
  g.floorlight('n2_food'+str(j),z,(-26.,-28.1,26.6,29.),'dining',2048,2048,8,1.132,'PearlFloor')
  BACKSTAIR.add(g,j,3,'Terrazzo','Steel','Portal','Granite')
 # Terrace above the curved entrance with its own stone cap.
 over=SHAPE.difference(TERRACE)
 g.poly(over,2*H-.313,.306,'Lime','arch',1.32)
 g.poly(over,2*H-.007,.118,'RoofZinc','arch')
 # Raised rim on the high roof and equipment on the north part seen in the aerial.
 cap=TERRACE.buffer(.418,join_style=2)
 g.poly(cap,3*H-.241,.318,'Lime','arch',1.44)
 g.poly(cap,3*H+.077,.071,'RoofDark','arch')
 g.poly(TERRACE.buffer(.392,join_style=2).difference(TERRACE.buffer(-.062,join_style=2)),3*H+.148,.386,'Academy','arch')
 g.poly(TERRACE.buffer(.461,join_style=2).difference(TERRACE.buffer(-.103,join_style=2)),3*H+.534,.118,'Silver','metal')
 for i in range(5):
  for j in range(2):
   x=LEFT+3.085+3.47*j;y=4.9+4.216*i;z=3*H+.145
   g.box(x,y,z,2.48,2.948,1.234,'Zinc',solid='metal')
   g.box(x,y,z+1.225,2.576,3.04,.085,'Nickel',solid='metal')
   g.pole(x,y,z+1.307,.921,.093,'Steel',16,'metal')
   for r in [.371,.693,.903]:g.arc(x,y,r,z+1.403,.026,.027,0,360,'Silver',14,False)
   for w in [-.69,-.46,-.23,0,.23,.46,.69]:g.box(x+w,y,z+1.419,.032,1.803,.024,'Steel',solid=False)
   for s in [1,-1]:
    for h in np.arange(.197,1.054,.128):g.box(x+1.243*s,y,z+h,.04,2.705,.067,'Steel',solid=False)
 for j in range(7):
  y=23.347-3.92*j
  g.box(5.814,y,H*3+.143,31.51,.061,.081,'Nickel',solid='metal')
def stairhall(g):
 # Twinned marble skirt, pale string and stainless nosings bordering the carpet.
 flight(g,(SX,SY,0),3.43,N,TREAD,HALF/N,0,'Claret','Lime','Silver',None)
 g.box(SX,SY1,HALF-.279,3.43,3.286,.279,'Claret',solid='stairs')
 flight(g,(SX+1.715,SY1,HALF),3.286,N,TREAD,HALF/N,-90,'Claret','Lime','Silver',None)
 X=SX+1.715;Q=SY+RUN
 for a,b in [((SX-1.68,SY,.061),(SX-1.68,Q,HALF+.061)),((X-.034,SY,.061),(X-.034,Q,HALF+.061)),((SX-1.68,Q,HALF+.061),(SX-1.68,Q+3.24,HALF+.061)),((SX-1.68,Q+3.24,HALF+.061),(X,Q+3.24,HALF+.061)),
             ((X,Q+.036,HALF+.061),(SX1,Q+.036,H+.061)),((X,Q+3.245,HALF+.061),(SX1,Q+3.245,H+.061))]:
  gang(g,a,b,1.015,'Nickel','Bronze',True)
 for i,ch in enumerate('梅花餐饮'):
  g.sign([SX,SY+(.81+3*i)*TREAD-.009,(1.5+3*i)*HALF/N],ch,.587,.154,0,'MenuIvory',font='ink')
 # White soffit turning out from the mezzanine under its continuous glass handrail.
 g.arc(C1,CY1,R1,H-.969,.241,.987,CA-90,CB-90,'Lime',23,'arch',1.371)
 for i,(a,b) in enumerate(zip(FAN,FAN[1:])):gang(g,[*a,H],[*b,H],1.052,'Nickel','Bronze',True)
 for a,b in [[FAN[-1],np.array([18.946,FAN[-1,1]])],[np.array([18.946,FAN[-1,1]]),np.array([18.946,YW+.097])],[np.array([-9.17,YW+.214]),np.array([-9.17,SY1+1.704])],[np.array([-9.17,SY1+1.704]),np.array([SX1,SY1+1.704])]]:
  gang(g,[*a,H],[*b,H],1.052,'Nickel','Bronze',True)
  add_facing(g,a,b,H-.643,.164,.65,'Lime',True,1.251)
 sign_band(g,-15.65,17.69,H-.474,'南京味亨餐饮',.625,R1+.132,C1,CY1,'Orange','Gilt','bold',.057)
 sign_band(g,-20.934,-16.544,H-.663,'味亨餐饮',.118,R1+.135,C1,CY1,'Orange','Orange','bold',.035)
 for a,z,r in [(-19.79,H-.396,.199),(-18.256,H-.396,.178),(-18.988,H-.267,.189)]:
  p=pnt(a,R1+.134,z,C1,CY1)
  g.rod(p,p+V(0,-.068,0)@rot(a),r,'Orange',16,False)
 # Dark planted wall in the upper landing above the return counter.
 g.box(-6.63,-12.226,HALF,5.48,.31,6.51,'Academy')
 g.box(-6.63,-12.412,HALF+.277,5.035,.137,5.731,'Moss',solid='frame')
 rng=np.random.default_rng(1377)
 for _ in range(164):
  x=-6.63+rng.uniform(-2.4,2.4);h=HALF+rng.uniform(.381,5.893)
  if 5.258<h<6.955:continue
  a=rng.uniform(0,np.pi);r=rng.uniform(.067,.193);v=V(x,-12.498,h);u=V(cos(a),0,sin(a))*r;w=V(-sin(a),-.063,cos(a))*(.61*r)
  g.face([v-u,v-w,v+u,v+w],'Leaf'+str(rng.integers(1,11)))
 g.sign([-6.631,-12.523,5.641],'梅花餐饮欢迎您',4.216,.498,0,'Snow')
 g.sign([-6.631,-12.54,6.456],'梅',.666,.689,0,'Gilt',font='ink')
 # Lozenge lighting pool, contrasting metal/plaster column plinths.
 for x in [1.34,10.698]:
  y=-15.72
  g.pole(x,y,.0,.425,H-.212,'Lime',24,True,lux=1.347)
  g.pole(x,y,.01,.457,1.461,'Portal',24)
  g.pole(x,y,0,.471,.167,'Bronze',24)
  g.pole(x,y,1.451,.464,.04,'Gilt',24,False)
  g.pole(x,y,H-.391,.446,.169,'Lime',24)
 for x,y,z,r in [(C1,-13.03,H-.43,1.883),(-3.71,-16.153,H*2-1.21,1.457),(C+2.354,-20.791,H*2-.441,1.566)]:
  g.arc(x,y,r,z,.099,.125,0,360,'Silver',35,'metal')
  g.pole(x,y,z+.053,r-.034,.079,'CeilingPanel',32,'metal')
  for t in np.arange(0,2*pi,pi*.5):g.pole(x+(r-.075)*cos(t),y+(r-.075)*sin(t),z+.108,.019,(H if z<H else H*2)-z-.301,'Zinc',6,'metal')
 for rad,segment in [(R1-1.15,(CA-5,CB-2)),(R1-3.714,(CA-12,CB+11)),(19.45,(-37,37))]:
  z=H-.301 if rad<=R1 else H*2-.368
  x,y=(C1,CY1)if rad<=R1 else(C,CY)
  lo,hi=segment
  g.arc(x,y,rad,z,.061,.049,lo-90,hi-90,'GlowSign',28,False)
  for a in np.linspace(lo,hi,16):
   v=pnt(a,rad+.363,z-.044,x,y)
   g.pole(*v,.095,.094,'Nickel',9,False)
   g.pole(*(v-[0,0,.008]),.078,.038,'WhiteLED',9,False)

STALLS=[
 [('牛肉面','红烧牛肉面   番茄鸡蛋面'),('锅  贴','牛肉锅贴   鲜肉馄饨'),('黄焖鸡','黄焖鸡米饭   黄焖排骨'),('水  饺','三鲜水饺   玉米水饺'),('特色小炒','青椒肉丝   宫保鸡丁'),('自选餐','一荤两素   两荤一素'),('煎  饼','杂粮煎饼   鸡蛋煎饼'),('饮  品','鲜榨果汁   桂花酸梅汤'),('烤鸭饭','南京烤鸭饭   脆皮鸡饭'),('淮南牛肉汤','牛肉粉丝汤   千张粉丝汤'),('砂锅面','什锦砂锅   菌菇砂锅'),('汤  包','鲜肉汤包   蟹黄汤包'),('粥  点','八宝粥   鲜肉小笼'),('麻辣烫','骨汤麻辣烫   番茄麻辣烫'),('轻  食','时蔬沙拉   鸡肉卷'),('面  包','牛角包   红豆吐司')],
 [('石锅拌饭','牛肉拌饭   蘑菇拌饭'),('酸菜鱼','酸菜鱼片   番茄鱼片'),('盖浇饭','鱼香肉丝   红烧狮子头'),('烧  腊','双拼饭   蜜汁叉烧'),('米  线','砂锅米线   酸辣粉'),('水煮鱼','水煮鱼片   水煮肉片'),('刀削面','肉臊刀削面   油泼刀削面'),('炒  饭','扬州炒饭   蛋炒饭'),('炖  汤','冬瓜排骨汤   菌菇鸡汤'),('馄  饨','荠菜馄饨   鲜肉馄饨'),('面  馆','雪菜肉丝面   小排面'),('瓦罐汤','香菇肉饼汤   莲藕排骨汤'),('麻  糕','豆沙麻糕   芝麻烧饼'),('拉  面','牛肉拉面   凉拌面'),('鲜  果','水果拼盘   水果捞'),('茶  饮','茉莉奶绿   柠檬红茶')],
 [('江南小炒','时蔬小炒   扬州干丝'),('红烧肉','红烧肉   梅菜扣肉'),('卤  味','盐水鸭   香卤鸭翅'),('面  点','青菜包   豆沙包'),('炒河粉','鲜蔬河粉   牛肉河粉'),('酱鸭饭','酱鸭饭   烤鸭饭'),('糖  水','桂花糖芋苗   酒酿元宵'),('咖  啡','美式咖啡   拿铁咖啡'),('汤  面','细面   手擀面'),('花  甲','花甲粉   金汤粉'),('冒  菜','麻辣冒菜   清汤冒菜'),('烤  鱼','蒜香烤鱼   香辣烤鱼'),('蒸  菜','粉蒸排骨   蒸水蛋'),('茶歇区','红茶   茉莉花茶'),('焗  饭','海鲜焗饭   鸡排焗饭'),('小  食','鸡米花   薯条')]]
# Interior serving bays. Names beyond the photographs are ambient game decoration.
def stall(g,o,a,ix,j):
 def at(x,y,h):return o+V(x,y,h)@rot(a)
 def box(x,y,z,w,d,h,k,solid=True,lux=1):return g.box(*at(x,y,z),w,d,h,k,a,solid,lux)
 def sign(x,y,z,s,w,h,k='Snow',font='bold'):g.sign(at(x,y,z),s,w,h,a,k,font=font,size=57)
 title,menu=STALLS[j][ix]
 decor=['Steel','Auburn','RoomBlue'][j]
 box(0,1.544,0,4.554,.238,H-.18,'Academy')
 box(0,.17,0,4.552,1.134,.967,'RafterLight','desk')
 box(0,-.431,.174,4.525,.068,.73,'Portal',False)
 box(0,-.431,0,4.551,.062,.127,'Bronze',False)
 box(0,.058,.944,4.56,1.393,.116,'Nickel','metal')
 box(0,.551,2.454,4.554,1.962,H-2.675,'Lime')
 box(0,-.492,2.997,4.534,.167,.722,decor,'metal',1.091)
 box(0,-.462,2.427,4.487,.146,.553,'CeilingPanel','metal',.928)
 box(0,-.578,2.395,4.537,.061,.031,'Silver',False)
 sign(0,-.597,3.357,title,min(3.314,len(title)*.424),.398)
 sign(1.804,-.598,3.546,'%02d'%(ix+1),.331,.223,'Gilt','latin')
 sign(0,-.545,2.711,menu,3.185,.218,'LabelRed')
 for s in [-1,1]:
  x=s*2.223
  box(x,-.322,1.06,.086,.1,1.395,'Steel','metal')
  box(x,-.075,1.06,.081,.603,1.273,'Nickel','metal')
  x=s*1.898
  g.rod(at(x,-.55,2.711),at(x,-.567,2.711),.198,'Orange' if s>0 else 'Gilt',10,False)
  g.rod(at(x,-.565,2.711),at(x,-.57,2.711),.141,'PetalCrimson'if j==0 else'Claret',10,False)
 g.pane(*at(0,-.329,1.469),4.394,.943,a,'glass','cg_inner')
 box(0,-.323,1.429,4.468,.115,.051,'Steel','metal')
 box(0,.951,1.792,4.414,.977,.079,'Steel','metal')
 box(0,.944,2.255,4.404,1.113,.064,'Nickel','metal')
 box(0,.37,2.314,4.221,.187,.052,'WhiteLED',False)
 for idx,x in enumerate([-1.723,-.843,.041,.923,1.8]):
  box(x,.066,1.061,.687,.527,.128,'Silver','metal')
  box(x,.066,1.182,.587,.435,.018,['CarGold','MossPale','ChickWing','RedTile','Clover','OatLinen'][(idx+ix)%6],False)
 box(1.133,-.642,1.058,.236,.193,.292,'Steel','metal')
 box(1.133,-.661,1.325,.456,.086,.293,'Steel','metal')
 box(1.133,-.715,1.372,.375,.017,.21,'CarScreen',False)
 for x in [-1.75,-1.033,-.526,1.41]:
  box(x,.977,1.892,.303,.381,.281,'BottleYellow'if ix%3 else'Porcelain','desk')
def details(g):
 for j in range(3):
  z=H*j
  for i in range(8):stall(g,V(-16.726+4.556*i,23.51,z),0,i,j)
  for i in range(6):stall(g,V(-20.659,-2.346+4.556*i,z),90,i+8,j)
  for i in range(2):stall(g,V(-12.259,-13.61+4.556*i,z),90,14+i,j)
  # A finished service enclosure behind the returns. Leave the way around it and the stairs open.
  for y,x,w in [(25.318,-2.579,40.126),(-4.737,-22.862,5.342),(-16.001,-13.881,3.893),(-6.556,-13.934,4.08)]:
   g.box(x,y,z,w,.148,H-.232,'Academy')
  for x,y,l in [(-19.019,21.464,4.32),(17.497,24.337,2.),(-20.432,22.969,1.201)]:
   g.box(x,y,z,.193,l,H-.197,'Academy')
  for x in [-12.48,-3.253,6.691,16.907]:
   for y in [-5.513,6.434,17.68]:
    g.pole(x,y,z,.376,H-.186,'Lime',16,True,lux=1.319)
    g.pole(x,y,z,.41,1.368,'Portal',16)
    g.pole(x,y,z,.425,.163,'Bronze',16)
    g.pole(x,y,z+1.368,.412,.041,'Gilt',16,False)
    if y>5 and x<16:
     g.box(x,y-.383,z+1.479,.468,.076,.678,'Claret',solid='frame')
     g.sign([x,y-.439,z+1.826],str(j+1)+'F',.352,.325,0,'Snow',font='latin')
  for i,x in enumerate(np.arange(-17.7,24.5,4.773)):
   for l,y in enumerate(np.arange(-9.183,22.37,4.172)):
    if x<-15 and y<-3 or x>18 and y>16:continue
    g.box(x,y,z+H-.309,2.742,.248,.053,'Silver',solid=False)
    g.box(x,y,z+H-.32,2.616,.198,.029,'WhiteLED',solid=False,lux=.973)
    if l%3==0 and i%3==1 and x<17:
     g.pole(x,y+.661,z+H-.981,.029,.788,'Steel',7,'metal')
     g.pole(x,y+.661,z+H-1.068,.169,.17,'Zinc',9,'metal')
     for w in [30,150,270]:
      g.box(*(V(x,y+.661,z+H-1.059)+V(.517,0,0)@rot(w)),.924,.151,.028,'Steel',w,'metal')
  for x,y in [(20.465,15.221),(-17.459,19.445)]:
   for a in [-.84,.84]:g.pole(x+a,y,z+H-.617,.021,.395,'Steel',6,'metal')
   g.box(x,y,z+H-1.097,2.541,.074,.502,'RoomBlue',solid='frame')
   g.sign([x,y-.057,z+H-.842],('楼梯  ↑   '+str(j+1)+'F' if x>0 else '用餐区    →'),2.127,.309,0,'Snow')
 # Accompany the main staircase with a warm-lit display kiosk.
 x=-3.607;y=-18.887
 g.box(x,y,.03,1.263,2.133,.862,'MenuIvory',solid='wood',lux=1.213)
 g.box(x,y,.876,1.446,2.211,.093,'Lime',solid='desk')
 for d in [-.839,.081,.841]:g.pole(x,y+d,.973,.383,.458,'Silver',12,'metal',.34)
 for a in [-.573,.573]:g.pole(x+a,y,1.017,.022,1.682,'Nickel',7,'metal')
 g.box(x,y,2.517,1.708,.345,1.046,'Bronze',solid='frame')
 g.box(x,y-.183,2.574,1.614,.057,.93,'GlowSign',solid=False)
 g.sign((x,y-.227,3.193),'早餐供应',1.285,.278,0,'LabelRed')
 g.sign((x,y-.227,2.821),'豆浆   包子   粥',1.242,.155,0,'Bronze')
def seating(j):
 spots=[]
 for y in [-16.73,-13.386,-9.943,-6.45,-3.064,.288,3.635,7.073,10.447,13.852,17.236]:
  for x in [-15.448,-12.023,-8.613,-5.174,-1.811,1.551,6.839,10.241,13.633,17.021,20.387,23.794]:
   if x<-12.5 and y<-2.3:continue
   if y<-10.1 and x<12.:continue
   if y<.2 and x<-9.9:continue
   if y<-9.81 and -9.72<x<2.61:continue
   if y<-10.1 and j>0 and x<20.:continue
   if x>=17 and y>13.39:continue
   if x>17 and y>10 and j==0:continue
   if abs(y-7.073)<.05 or abs(y+6.45)<.05:continue
   if x>8.78 and y>16:continue
   if abs(x-1.55)<.13 and y<=3.68:continue
   if any(abs(x-p)<1.561 and abs(y-q)<1.562 for p in (-12.48,-3.253,6.691,16.907) for q in (-5.513,6.434,17.68)):continue
   if j==0 and x<18.2 and y<-13.8:continue
   if j==2 and x<-4.1 and y<4:continue
   if j==1 and x<3 and y<-.31:continue
   spots.append([x,y,H*j])
 return spots
def furniture(g,p):
 q=Geo('c2_table',yaw=0)
 q.box(0,0,.748,1.689,.872,.063,'DeskWhite',solid='desk',lux=1.215)
 q.box(0,0,.687,1.533,.736,.069,'Steel',solid='metal')
 for x in [-.604,.604]:
  q.box(x,0,.064,.094,.097,.647,'Steel',solid='metal')
  q.box(x,0,.002,.098,.732,.071,'Steel',solid='metal')
 for x in [-.428,.428]:
  for s in [-1,1]:
   y=s*.661
   q.box(x,y,.422,.437,.443,.05,'RedSeat',solid='chair',lux=1.225)
   q.box(x,y+s*.207,.527,.444,.049,.309,'RedSeat',solid='chair',lux=1.251)
   for a in [-.182,.182]:
    q.box(x+a,y+s*.19,.014,.035,.041,.701,'Claret',solid='metal')
    q.box(x+a,y-s*.171,.014,.035,.041,.422,'Claret',solid='metal')
    q.box(x+a,y,.009,.036,.416,.034,'Claret',solid='metal')
 spots=seating(0)+seating(1)+seating(2)
 for x,y,z in spots:
  for a,b,h,w,d,t in [[0,0,.681,1.683,.869,.125],[0,-.661,.382,1.318,.423,.089],[0,.661,.382,1.318,.423,.089]]:
   g.occluders.append(boxpts(x+a,y+b,z+h,w,d,t,0)[TRI])
 instantiate(q,p,[(g.where(v),g.yaw)for v in spots],ao=10,fade=2513)
 return spots
def build():
 p=Pack('food')
 g=Geo('c2_hall',xyz(SITE),ANGLE)
 from meihua import streetface,forecourt
 for f in [arcwall,casing,stairhall,details,streetface,forecourt]:f(g)
 spots=furniture(g,p)
 g.pin('润园餐厅·正门',[C+1.368,DOOR-2.918,-.371],90)
 g.pin('润园餐厅·一楼',[C,-21.3,.075],90)
 g.pin('润园餐厅·外梯',[20.317,-46.103,-.339],90)
 g.pin('润园餐厅·三楼',[4.119,1.283,2*H+.078],90)
 g.finish(p,ao=10,step=2698)
 print('Runyuan dining',len(spots),'tables',len(spots)*4,'seats')
 p.save()
if __name__=='__main__':build()
