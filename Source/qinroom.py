"""Qinyuan | student room designs based on the May 2025 procurement brief.
The south scheme uses the annotated drawing 4220 x 3330. North dimensions are
fitted to the unscaled layout using the 2000 x 900 bed frame as reference.
Furniture is local, +Y is north; insets are in metres. No real room numbers.
"""
from geom import *
rng=random.Random(1343)
groups.clear()
groups.update({'S':'01  南侧 · 四人上下铺','N1':'02  北侧 · 三人间','N2':'03  北侧 · 四人间','Q13':'04  13、14 栋 · 南侧三人间','Q10':'05  10 栋 · 四人间','ceil':'06  吊顶与顶灯','view':'07  窗外示意','light':'08  日光与室内灯','cam':'09  户型与机位','proxy':'10  碰撞预览','proto':'11  家具原型'})
SPECS=[('S',0.,3.33,4.22,2.83),('N1',35.,5.68,2.90,2.77),('N2',70.,5.68,2.90,2.77)]
TM='QinMetal';WH='QinWhite';V='QinAsh';TT='QinTube'
def tube(m,path,r=.012,mat=TM,n=10):
 for p,q in zip(path,path[1:]):m.rod(p,q,r,mat,n,caps=True)
 for p in path[1:-1]:m.orb(*p,r,r,r,mat,n=n,t=5)
def sock(m,x,y):
 for z,r,h,c in [(0,.019,.011,'Sock'),(.011,.016,.012,TT)]:m.pillar(x,y,z,r,h,c,12)
def rounded(m,x,y,z,w,d,h,r,c):
 outline=[]
 for k,(i,j) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for a in evenly(k*pi*.5,(k+1)*pi*.5,7):
   outline.append((x+i*(w/2-r)+r*cos(a),y+j*(d/2-r)+r*sin(a)))
 m.prism(outline,z,h,c,base=True)
def soft(m,x,y,z,w,d,h,c,kind=0,seed=0):
 # Rounded cotton shells, overstitched edges and a few diagonal creases.
 a=len(m.v);n=60 if kind==0 else 48;t=18
 def C(v,b):return math.copysign(abs(v)**b,v)
 b=[.12,.46,.26][kind]
 for j in range(t+1):
  v=-pi*.5+(j+.00015)*pi/(t+.0003)
  for i in range(n):
   u=2*pi*i/n
   X=C(cos(u),b)*C(cos(v),b);Y=C(sin(u),b)*C(cos(v),b);Z=C(sin(v),b+.078)
   ripple=sin(6.13*X+4.7*Y+seed)*sin(11.61*Y-4*X+seed)+.4*cos(19*X+seed)*cos(23*Y+X)
   if kind==2:Z+=.177*ripple+.078*cos(21*X+3*Y)
   if kind==1:Z+=.086*ripple+.117*cos(6.3*Y-X)*cos(5.4*X)
   if kind==0:Z+=.018*ripple
   m.v.append((x+X*w/2,y+Y*d/2,z+h*(1+Z)*.5))
 for j in range(t):
  for i in range(n):
   p=a+j*n+i;q=a+j*n+(i+1)%n
   m.idx(c,p,q,q+n,p+n)
 for idx,k in [(a,-1),(a+t*n,1)]:
  for i in range(1,n-1):m.idx(c,idx,idx+i+(k<0),idx+i+(k>0))
 if kind:
  for i in range(n):
   p=m.v[a+t//2*n+i];q=m.v[a+t//2*n+(i+1)%n]
   m.rod(p,q,.0017,'Headcase' if kind==1 else c,5)
def furniture():
 with Mesh('QChair','proto',bevel=.0025)as m:
  for s in [-1,1]:
   for b in [-1,1]:
    x=.188*s;y=.212*b
    sock(m,x,y)
    m.rod((x,y,.016),(.17*s,.145*b,.423),.0126,TT,12)
   tube(m,[(.17*s,.159,.417),(.17*s,-.145,.417),(.17*s,-.177,.46),(.17*s,-.201,.734)],.012,TT)
  for y in (-.12,.064):m.rod((-.171,y,.417),(.171,y,.417),.013,TM,12)
  rounded(m,0,.019,.423,.445,.447,.025,.038,'SeatG')
  # Back of chair, split flexible ribs, ventilation slots, hardware.
  for i in range(6):
   y=-.181-.008*i;z=.54+.0465*i
   for x,w in [(-.172,.075),(.172,.075),(0,.048)] if i<5 else [(0,.415)]:
    m.box(x,y,z,w,.024,.0469,'SeatG')
   if i<5:
    for d in (-1,1):m.box(.078*d,y,z,.115,.0247,.034,'SeatG')
  for x in (-.171,.171):
   for z in (.575,.746):m.rod((x,-.237,z),(x,-.19,z),.0072,'ChromeKey',10,caps=True)
 with Mesh('QComputer','proto',bevel=.0018)as m:
  rounded(m,0,0,0,.325,.213,.014,.012,'Alu')
  m.box(0,.103,.01,.325,.01,.207,'Black')
  m.box(0,.097,.023,.31,.001,.184,'Display')
  m.box(0,.095,.052,.248,.001,.125,'Ink')
  m.box(-.059,.094,.063,.119,.001,.106,'Paper')
  m.box(.071,.094,.062,.115,.001,.11,'Mint')
  for i in range(7):m.box(-.067,.093,.076+i*.013,.046+.05*abs(sin(i+.6)),.001,.00275,'Felt')
  for i in range(14):
   for j in range(5):m.box((i-6.5)*.0208,-.01+j*.019,.014,.0186,.016,.003,'RoofDark')
  m.box(0,-.063,.014,.092,.06,.001,'Silver')
 with Mesh('QLuggage','proto',bevel=.005) as m:
  for x in (-.151,.151):
   for y in (-.226,.226):m.orb(x,y,.024,.021,.026,.024,'Steel')
  for z in (.041,.175):
   rounded(m,0,0,z,.366,.566,.119,.047,'Cloth')
  rounded(m,0,0,.16,.37,.57,.015,.047,'Black')
  for x in evenly(-.116,.116,5):m.box(x,0,.291,.016,.416,.009,'Steel')
  for x in (-.091,.091):m.box(x,-.297,.104,.027,.043,.044,'Black')
  m.box(0,-.315,.119,.181,.019,.016,'Black')
 with Mesh('QPot','proto',smooth=True)as m:
  m.pillar(0,0,0,.044,.099,'Porcelain',24,r2=.063)
  m.pillar(0,0,.098,.052,.004,'Soil',24)
  for i in range(23):
   ang=2.399*i;r=.112*(1.-i/25);h=.07+.13*i/22
   w=.024+rng.random()*.013
   def p(k,j):return (*rot(r*(.14+.96*k),w*j*sin(k*3.09),degrees(ang)),.102+h*(1.56*k-.56*k*k)-abs(j)*.013*sin(k*pi))
   for j in (-1,0):
    for a in range(5):m.face('Leaf'+str(1+i%5),p(a*.2,j),p((a+1)*.2,j),p((a+1)*.2,j+1),p(a*.2,j+1))
 for k in range(4):
  with Mesh('QSleep'+str(k),'proto',smooth=True)as m:
   c=['WashedLinen','OatLinen','MintLinen','RoseLinen'][k]
   soft(m,0,0,.001,1.854,.826,.076,'Headcase',0,k)
   soft(m,-.694,.014,.083,.363,.635,.117,'Headcase',1,k)
   soft(m,.181,.017,.076,1.474,.798,.068,c,2,k)
   soft(m,-.426,.018,.135,.227,.802,.05,'Headcase',2,k+.528)
def shelve(m,x1,x2,y,z,depth=.16):
 x=x1+.012
 while x<x2-.05:
  w=rng.uniform(.017,.048);d=rng.uniform(depth*.79,depth*1.19);h=rng.uniform(.161,.254);t=.002
  col='Book'+str(rng.randrange(13))
  m.box(x+w/2,y,z,w-.002,d,h,'Page')
  for u in [x,x+w-.002]:m.box(u,y,z,t,d+.007,h+.004,col)
  m.box(x+w/2,y-d*.5-.003,z,w-.002,.007,h+.004,col)
  for a in [.027,h-.033]:m.box(x+w/2,y-d*.5-.007,z+a,w-.007,.001,.005,'ScriptGold' if rng.random()<.25 else 'Page')
  x+=w+.002
def knob(m,x,y,z,s=1):
 m.box(x,y-.003,z,.035,.009,.168,'Nickel')
 m.box(x,y-.009,z+.035,.021,.005,.13,'Steel')
 m.box(x+.012*s,y-.012,z+.032,.006,.009,.136,'Alu')
 m.rod((x,y-.011,z+.02),(x,y-.017,z+.02),.011,'ChromeKey',10,caps=True)
 m.box(x,y-.018,z+.017,.003,.003,.008,'Black')
def closet(code,tr):
 with Mesh('南 · 四联衣柜',code+'/衣柜',tr,.003)as m:
  for z in [.068,2.382]:m.box(0,0,z,2.18,.55,.018,V)
  m.box(0,.265,.086,2.16,.018,2.296,V)
  m.box(0,0,0,2.15,.503,.068,V)
  for j in range(5):m.box((j-2)*.5405,0,.086,.018,.512,2.296,V)
  for j in range(4):
   x=(j-1.5)*.5405
   for h in [.268,.481,.763,1.932]:m.box(x,0,h,.5225,.511,.018,V)
   m.rod((x-.261,-.002,1.818),(x+.261,-.002,1.818),.013,'Silver',16)
   if j==1:
    for i in range(4):
     yy=.019*i
     soft(m,x,0,.785+.075*i,.383,.387,.074,('WashedLinen','Headcase','OatLinen','MintLinen')[i],2,i)
    for a in (-1,1):m.box(x+.109*a,0,.09,.146,.261,.137,'Sienna' if a>0 else 'Cloth')
    m.box(x,.025,1.954,.367,.407,.286,'BrownBox')
    m.box(x,-.18,2.012,.179,.004,.062,'Paper')
   else:
    m.box(x,-.266,.073,.536,.018,2.318,WH)
    knob(m,x+.214*(1 if j%2==0 else -1),-.275,1.064)
 blocker('Q_S_closet',0,0,0,2.18,.55,2.4,parent=tr)
def desk(code,tr,w,k):
 with Mesh('南 · 双人书桌 '+str(round(w*1000)),code+'/书桌',tr,.0022)as m:
  for i in (-1,1):
   x=(w*.5-.009)*i
   m.box(x,.124,.015,.018,.3,2.035,V)
   m.box(x,-.109,.015,.018,.168,.71,V)
   for y in (-.15,.194):m.box(x,y,0,.019,.064,.015,'Steel')
  m.box(0,.265,.412,w-.036,.018,1.618,V)
  rounded(m,0,0,.725,w,.55,.025,.08,V)
  for z in [1.324,1.658,2.032]:m.box(0,.123,z,w-.036,.298,.018,V)
  for i in (-1,1):
   m.box(w*.122*i,.122,1.338,.018,.298,.692,V)
   instance('QComputer',w*.236*i,-.097,.75,a=0,group=code+'/书桌',parent=tr)
   instance('QChair',w*.207*i,-.139 if (i>0) != bool(k) else -.197,0,a=(-.8 if k else .8)*i,group=code+'/书桌',parent=tr)
   if (k and i==1) or (not k and i==-1):
    shelve(m,w*.249*i-.126,w*.249*i+.126,.08,1.342)
   else:instance('QPot',w*.248*i,.09,1.342,a=k*19,group=code+'/书桌',parent=tr)
  for i in (-1,1):
   if rng.random()<.86:shelve(m,w*.276*i-.107,w*.276*i+.107,.107,1.676,.134)
  for j in range(4):m.box(.014*sin(3*j),.087,1.342+j*.03,.165,.226,.029,'Book'+str(2*k+j),j*2.5)
  m.box(0,.086,1.693,.18,.036,.17,'Nickel')
  m.box(0,.061,1.706,.147,.022,.146,'Paper')
  m.box(0,.048,1.73,.131,.006,.095,'Mint' if k else 'Clay')
 blocker('Q_S_table',0,0,0,w,.55,2.05,parent=tr)

def ladder(m,end,s,h):
 # Profiled 380 x 120 steps with raised ribs and three light-catching dots.
 def xyz(x,y,z):return (s*(1.002-y),x,z) if end else (s*.688+x,y-.45,z)
 def box(x,y,z,w,d,t,ma):m.box(*xyz(x,y,z),d if end else w,w if end else d,t,ma)
 for j in (-1,1):
  x=.206*j
  tube(m,[xyz(x,-.183,.014),xyz(x,-.009,h-.082),xyz(x,.006,h+.184)],.016,TT)
  for z in (.064,h-.344):
   p=xyz(x,-.183+.174*(z/h),z)
   m.rod(p,xyz(x,.004,z),.01,TT,10)
  m.pillar(*xyz(x,-.183,0),.018,.033,'Sock')
 for i in range(6):
  z=h-.09-(5-i)*.283
  y=-.223+.169*z/h
  box(0,y,z-.028,.41,.126,.026,TT)
  box(0,y,z-.042,.401,.03,.014,'Nickel')
  for u in (-.044,-.021,.002,.024,.046):box(0,y+u,z-.002,.354,.003,.002,'Screen')
  for x in (-.154,0,.154):box(x,y-.064,z-.02,.017,.003,.008,'Mint')
def bed(code,tr,s=1,end=False,k=0):
 loft=code!='S';hz=1.803 if loft else 1.744;H=2.16 if loft else 2.1;hf=2.76 if loft else 2.8
 # Standard units remain reusable furniture objects.
 with Mesh(code+' · 床架 '+str(k),code+'/公寓床',tr,.0022)as m:
  for x in (-.965,.965):
   for y in (-.415,.415):
    m.box(x,y,0,.07,.07,.018,'Sock')
    m.box(x,y,.018,.07,.07,H-.018,TM)
    m.pillar(x,y,H,.0095,hf-H,TT,12)
    m.pillar(x,y,H,.013,.062,'Nickel',10)
    for z in (.395,hz-.064,H-.062):m.rod((x,y-.034,z),(x,y-.037,z),.006,'Nickel',8,caps=True)
   m.rod((x,-.415,hf-.0095),(x,.415,hf-.0095),.0095,TT,10)
   if not end or x*s<0:
    m.box(x,0,hz,.018,.739,.241,V)
    for z in [H-.173,H-.026]:m.box(x,0,z,.025,.761,.025,TT)
   else:
    for y in (-.325,.325):m.box(x,y,hz,.025,.117,.326,TT)
   if not loft:
    m.box(x,0,.372,.03,.78,.071,TM)
    for y in evenly(-.315,.315,6):m.rod((x,y,.443),(x,y,.7),.0085,TM,10)
    m.rod((x,-.38,.7),(x,.38,.7),.015,TM,12)
  for y in (-.415,.415):m.rod((-.965,y,hf-.0095),(.965,y,hf-.0095),.0095,TT,12)
  for j,h in enumerate([hz] if loft else [hz,.464]):
   for y in (-.422,.422):m.box(0,y,h-.106,1.86,.04,.106,TM)
   for x in (-.844,-.286,.286,.844):m.box(x,0,h-.059,.03,.811,.041,TM)
   for i in range(22):m.box((i-10.5)*.0845,0,h-.018,.078,.813,.018,V)
   instance('QSleep'+str((k*2+j if not loft else k)%4),0,0,h,a=0 if s==1 else 180,group=code+'/卧具',parent=tr)
  length=1.86 if end else 1.328
  a=-.93;b=a+length
  for i in range(4):
   x=s*(a+(b-a)*i/3)
   m.box(x,-.421,hz,.025,.025,H-hz-.013,TT)
  for z in [hz+.003,H-.026]:m.box(s*(a+b)/2,-.421,z,length,.025,.025,TT)
  for i in range(3):
   x=s*(a+(b-a)*(i+.5)/3)
   m.box(x,-.421,hz+.025,length/3-.026,.018,.221,V)
   m.box(x,-.411,hz+.123,length/3-.037,.002,.008,'LabelRed')
  m.box(0,.421,hz,1.858,.018,.254,V)
  m.box(0,.421,H-.026,1.858,.025,.025,TT)
  ladder(m,end,s,hz)
  if not loft:
   for i in (-1,1):instance('QLuggage',i*.528,-.065,0,a=-3*i,group=code+'/卧具',parent=tr)
  else:
   # End-ladder units have the cupboard next to the ladder. Front-ladder
   # mirrors each flank of the entrance; desk stays on the open side.
   side=s if end else -s
   x0=.506*side;dx=-side*.426
   for j in (-1,1):m.box(x0+.406*j,.014,.058,.018,.724,1.626,V)
   m.box(x0,.365,.058,.799,.018,1.599,V)
   for z in [.04,1.657]:m.box(x0,.014,z,.822,.718,.024,V)
   for j in (-1,1):m.box(x0+.193*j,0,.002,.33,.654,.054,TM)
   for j in (-1,1):m.box(x0+j*.202,-.356,.057,.399,.018,1.6,WH if j*side<0 else V)
   knob(m,x0-side*.043,-.365,.886,-side)
   m.box(dx,.31,.412,.989,.018,1.264,V)
   m.box(dx-side*.485,.009,.012,.021,.642,1.633,V)
   m.box(dx-side*.485,-.044,0,.034,.509,.019,TM)
   m.box(dx,.003,.729,.981,.64,.025,V)
   m.box(dx,.142,1.349,.971,.322,.019,V)
   m.box(dx+.054,.144,1.368,.018,.319,.294,V)
   m.box(dx,.139,1.655,.982,.314,.025,V)
   m.box(dx,.046,1.341,.511,.024,.008,'DeskLum')
   instance('QComputer',dx,-.066,.754,a=0,group=code+'/书桌',parent=tr)
   if k!=3:instance('QPot',dx+.234*side,.044,.754,a=23,group=code+'/书桌',parent=tr)
   shelve(m,dx-.348,dx-.023,.086,1.368)
   instance('QChair',dx+.007,-.413-.011*k,0,a=1.37*side,group=code+'/书桌',parent=tr)
 blocker('Q_'+code+'_bed',0,0,0,2.,.9,H,parent=tr)
 blocker('Q_'+code+'_ladder',1.14*s if end else .69*s,0 if end else -.57,0,.28 if end else .46,.46 if end else .24,hz+.2,parent=tr)
def door(m,xc,y,d=1):
 # Inward swinging door in closed position. Handle toward the circulation zone.
 for i in [-1,1]:m.box(xc+.434*i,y,.0,.047,.174,2.154,'QinWhite')
 m.box(xc,y,2.109,.842,.172,.046,'QinWhite')
 m.box(xc,y,.008,.824,.062,2.099,'WallSpur')
 for x in [-.336,.336]:m.box(xc+x,y-.033,.266,.012,.008,1.592,WH)
 for z in [.266,1.006,1.846]:m.box(xc,y-.033,z,.682,.008,.012,WH)
 x=xc-.329*d
 m.box(x,y-.036,.894,.067,.015,.214,'Silver')
 m.rod((x,y-.042,.976),(x,y-.104,.976),.024,'Steel',16,caps=True)
 m.rod((x,y-.103,.976),(x+d*.137,y-.103,.976),.011,'Nickel',16,caps=True)
 for z in (.33,1,1.761):m.pillar(xc+.404*d,y-.033,z,.009,.119,'Nickel')
 m.box(xc-.532*d,y-.088,1.229,.083,.013,.089,WH)
 m.box(xc-.532*d,y-.096,1.24,.06,.011,.065,'LightWall')
def balcony(m,W,D,H):
 y=-D
 m.box(0,y-.063,2.38,2*W,.131,H-2.38,'DeskWall')
 for z in [0,2.304]:m.box(0,y-.064,z,2*W,.119,.072,'Black')
 for j in range(4):
  w=2*W/4;x=w*(j-1.5);dy=y-.038-.042*(j%2)
  for u in [x-w*.5+.021,x+w*.5-.021]:m.box(u,dy,.05,.042,.044,2.269,'Black')
  m.box(x,dy,.076,w-.043,.005,2.225,'ClearStudy')
  if j in [1,2]:m.box(x+(.35 if j==1 else -.35),dy+.032,.989,.018,.047,.214,'Nickel')
 m.box(0,y-.754,-.153,2*W,1.511,.119,'PearlFloor')
 with Mesh('阳台顶板','ceil',m.frame) as top:top.box(0,y-.754,H-.042,2*W,1.511,.143,'DeskWall')
 m.box(0,y-1.431,-.038,2*W,.15,.447,'LightWall')
 for i in (-1,1):m.box(i*(W+.053),y-.75,-.037,.113,1.491,H+.018,'LightWall')
 for z in [.435,.989,1.119]:m.box(0,y-1.431,z,2*W,.039,.034,'Steel')
 for i,x in enumerate(evenly(-W,W,25)):m.pillar(x,y-1.432,.403,.016 if i%5==0 else .009,.722,'Steel',10)
 for y0 in [y-.49,y-1.063]:
  m.rod((-1.149,y0,2.334),(1.148,y0,2.334),.016,'Silver',16)
  for i in (-1,1):m.pillar(1.06*i,y0,2.334,.009,H-2.37,'Nickel')
def sill(m,W,D,H):
 width=.877
 for i in [-1,1]:
  m.box(i*(width+W)/2,D+.072,0,W-width,.144,H,'DeskWall')
  m.beam((width*i,D+.05,.666),(.681*i,D+.502,.666),.054,.056,'FloorLight')
  m.beam((width*i,D+.05,2.436),(.681*i,D+.502,2.436),.054,.079,'FloorLight')
  m.beam((width*i,D+.05,1.486),(.681*i,D+.502,1.486),.013,1.606,'ClearStudy')
  for x,y in [(i*width,D+.05),(.681*i,D+.502)]:m.box(x,y,.639,.044,.053,1.79,WH)
 p=[(-width,D+.03),(width,D+.03),(.699,D+.524),(-.699,D+.524)]
 m.prism(p,.0,.642,'DeskWall',base=True)
 m.prism(p,.642,.037,'PearlFloor',base=True)
 m.prism(p,2.436,H-2.436,'DeskWall',base=True)
 for z in [.674,1.183,2.376]:m.box(0,D+.503,z,1.403,.072,.062,WH)
 for x in (-.246,.246):m.box(x,D+.505,1.213,.043,.072,1.188,WH)
 m.box(0,D+.509,.698,1.369,.006,1.707,'ClearStudy')
def wall(code,tr,w,d,H):
 W=w/2;D=d/2;S=code in ('S','Q13');DOOR=1.105 if S else -.213
 with Mesh(code+' · 入口与侧墙',code+'/边界',tr,.0016)as m:
  m.box(0,0,-.155,w+.226,d+.198,.155,'PearlFloor' if S else 'QinFloor')
  for i in [-1,1]:
   x=i*(W+.067);m.box(x,0,0,.134,d+.244,H,'DeskWall')
   m.box(i*(W-.004),0,.003,.008,d,.079,'FloorSkirt')
   blocker(code+'_side',x,0,0,.134,d+.244,H,parent=tr)
  if S:
   balcony(m,W,D,H)
  else:
   sill(m,W,D,H)
  y=(D+.067)*(1 if S else -1)
  for a,b in [(-W,DOOR-.44),(DOOR+.44,W)]:
   m.box(.5*(a+b),y,0,b-a,.134,H,'DeskWall')
   m.box(.5*(a+b),y-.072*(1 if S else -1),0,b-a,.01,.079,'FloorSkirt')
   blocker(code+'_end',.5*(a+b),y,0,b-a,.134,H,parent=tr)
  m.box(DOOR,y,2.14,.884,.134,H-2.14,'DeskWall')
  if S:door(m,DOOR,y)
  else:
   with Mesh(code+' · 门',code+'/边界',frame(None,DOOR,y,0,180,tr),.0021)as z:door(z,0,0,-1)
  blocker(code+'_door',DOOR,y,0,.815,.065,2.11,parent=tr)
  blocker(code+'_win',0,-y,0,w,.087,2.306,parent=tr)
 with Mesh(code+' · 顶板','ceil',tr,.002)as m:
  m.box(0,0,H,w+.23,d+.271,.128,'DeskWall')
  for x,y in ([(0,0)] if S else [(-1.12,0),(1.12,0)]):
   m.pillar(x,y,H-.037,.226,.037,'Snow',46)
   m.pillar(x,y,H-.047,.207,.015,'CeilingPanel',46)
   lamp(code+' · 顶灯',x,y,H-.063,37.11 if S else 26.34,(1.,.925,.796),.181,(0,0,-1),.541,tr)
 if S:
  lamp('S · 阳台反光',0,-D+.072,1.687,28.88,(.919,.961,1),.29,(0,1,-.356),1.78,tr)
 else:lamp(code+' · 飘窗日光',0,D-.014,1.711,38.36,(.831,.915,1.),.21,(0,-1,-.36),1.438,tr)

def outside():
 from grove import tree
 for i,cs in enumerate([[1,2,7,8,9,16],[0,1,3,10,16]]):tree('QOutside'+str(i),cs,.92,3)
 with Mesh('示意庭院','view')as m:
  m.box(70,0,-6.5,198.,112.,.321,'Grass')
  for xt,yt,facing in [(0,-24,1),(35,24,-1),(70,24,-1),(105,-24,1),(140,24,-1)]:
   for k in range(19):
    x=xt+rng.uniform(-14,14);y=yt*.61+rng.uniform(-5,4)
    instance('QOutside'+str(k%2),x,y,-6.31,rng.uniform(6.5,12.5),a=k*133,group='view')
   m.box(xt,yt,-6.183,31.81,3,16.38,'College')
   m.roof(xt,yt,10.19,32.,3.34,1.06,'RedTile')
   for j in range(5):
    z=-6.183+3.12*j
    m.box(xt,yt+facing*1.86,z,31.95,.97,.142,'Cap')
    m.box(xt,yt+facing*2.29,z+.134,31.94,.104,.91,'IvoryGable')
    for i in range(-4,5):
     x=xt+i*3.48
     m.box(x,yt+facing*1.53,z+.142,2.441,.092,2.391,'Glass')
     for q in (-1,0,1):m.box(x+.817*q,yt+facing*1.591,z+.143,.079,.03,2.373,'Black')
     m.box(x-1.729,yt+facing*1.83,z+.135,.183,.981,3.,'LightWall')
def main():
 start('qinroom.nau')
 furniture()
 for code,x,w,d,h in SPECS:
  tr=(x,0,0,0)
  manifest.append(dict(code=code,label=groups[code],x=x,y=0,z=0,width=w,depth=d,height=h,levels=1,group=code,angle=0,evidence='B' if code=='S' else 'C',note='家具采购图尺寸，非竣工' if code=='S' else '家具尺寸结合平面图比例拟合'))
  wall(code,tr,w,d,h)
  if code=='S':
   for j,i in enumerate([-1,1]):bed(code,(i*1.207,-1.11,0,-90*i),-i,False,j)
   closet(code,(-1.382,.98,0,90))
   desk(code,(.01,1.828,0,0),1.15,0)
   desk(code,(1.382,.49,0,-90),1.2,1)
  else:
   for j in (0,1):
    for p,i in enumerate((-1,1)):
     if j==1 and i<0 and code=='N1':continue
     X=x+i*1.832+(.166 if j==0 and i<0 else 0)
     bed(code,(X, .992 if j else -.992,0,0 if j else 180),-i if j else i,j==1,2*j+p)
 import qin26
 qin26.build(sys.modules[__name__])
 for (key,branch),ps in instances.items():
  if not key.startswith('QChair'):continue
  for x,y,z,sx,sy,sz,a in ps:blocker(branch.split('/')[0]+'_chair',x,y,z,.447*sx,.483*sy,.821*sz,degrees(a))
 outside()
 done('qinroom_index.json')
if __name__=='__main__':main()
