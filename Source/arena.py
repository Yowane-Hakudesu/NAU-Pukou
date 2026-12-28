"""体育健身中心 · S-12 室内局部模型。米制，原点在球场中心。
Independent interior based on submitted views 9 and 11 and published empty-hall photographs.
Seat numbers, banner sequence, stage furniture and structure are an interpretation.
"""
from geom import *
from architecture import plate
from random import Random
rng=Random(3921)
U=rng.uniform
groups.clear()
groups.update({'wall':'01  馆体及吸声墙板','tier':'02  固定看台与伸缩座椅','space':'03  屋盖网架和风口','hoop':'04  比赛 · 球场模式','event':'05  开学季 · 典礼模式','light':'06  馆内灯光','cam':'07  机位','proxy':'08  碰撞参考','proto':'09  可复用原型','score':'10  屏幕与分区标识'})
def tr(a):return (0,0,0,a)
def seat(key,ma):
 # Thin shell based on a longitudinal seat and back profile swept across a curved seat pan.
 # Mesh faces share their vertices. The rear lip changes from a shallow arc to a continuous rim.
 profile=[(-.208,.374,.172),(-.221,.395,.196),(-.218,.419,.209),(-.192,.433,.215),(-.113,.428,.216),(.039,.402,.218),(.101,.408,.219),(.129,.423,.219),(.142,.461,.215),(.16,.545,.222),(.197,.622,.226),(.206,.657,.216),(.203,.677,.196),(.211,.687,.179),(.223,.685,.17),(.239,.674,.19),(.245,.65,.216),(.237,.616,.227),(.20,.538,.224),(.183,.437,.222),(.151,.402,.228),(.085,.374,.221),(-.124,.392,.213),(-.177,.368,.19)]
 N=10;L=len(profile)
 with Mesh(key,'proto',smooth=True) as m:
  for s in evenly(-1,1,N):
   for y,z,w in profile:
    t=max(0,min(1,(z-.416)/.21))
    m.v.append((s*w,y-(.006+.047*t)*s*s+.032*(y<-.18)*s**4,z+.021*s*s*(1.-t)-.02*t*s**4))
  for j in range(N):
   for i in range(L):
    k=(i+1)%L
    m.idx(ma,j*L+i,(j+1)*L+i,(j+1)*L+k,j*L+k)
  for j in (0,N):
   p=np.ascontiguousarray([v[1:] for v in m.v[j*L:(j+1)*L]],dtype='d')
   for face in ear.triangulate_float64(p,np.array([L],'uint32')).astype('i').reshape(-1,3):
    m.idx(ma,*[j*L+int(t) for t in (face if j else face[::-1])])
  m.box(0,.021,.319,.328,.225,.05,'SeatMount')
  m.box(0,.039,.03,.117,.098,.311,'SeatMount')
  m.box(0,.04,.001,.237,.231,.033,'Scissor')
  m.box(0,.139,.563,.059,.012,.025,'ChairCream')
def folding(key,ma,black):
 with Mesh(key,'proto',bevel=.005) as m:
  c='GymBlack' if black else 'Nickel'
  for s in [-1,1]:
   x=s*.201
   m.rod((x,-.173,.014),(x,.161,.427),.015,c,7)
   m.rod((x,.18,.017),(x,-.096,.409),.016,c,7)
   m.rod((x,-.136,.342),(x,.18,.89),.015,c,7)
   m.pillar(x,.176,.0,.023,.045,'Tyre',8)
   m.pillar(x,-.164,.0,.023,.043,'Tyre',8)
  m.rod((-.204,.096,.142),(.204,.096,.142),.014,c)
  m.box(0,-.023,.412,.416,.354,.053,ma)
  m.beam((0,.095,.664),(0,.179,.861),.418,.048,ma)
  m.rod((-.194,.177,.867),(.194,.177,.867),.023,ma,8)
def rail(m,p,q,level,h=1.06,glazed=False):
 x,y=p;dx=q[0]-x;dy=q[1]-y;L=hypot(dx,dy)
 if L<.1:return
 count=max(1,round(L/1.24))
 m.rod((x,y,level+h),(q[0],q[1],level+h),.032,'Silver',9,caps=True)
 for t in evenly(0,1,count):
  x0=x+t*dx;y0=y+t*dy
  m.box(x0,y0,level,.052,.052,h,'Nickel')
  m.box(x0,y0,level,.096,.096,.079,'Steel')
 for z in ([.115,h-.104] if glazed else [.14,.372,.601,.821]):
  m.rod((x,y,level+z),(*q,level+z),.014,'Nickel',6)
 if glazed:
  m.beam((x,y,level+h*.491),(q[0],q[1],level+h*.491),.018,h-.217,'ClearStudy')
def threshold(m,x,y,z,w,h,label_text='',glass=False,group='tier'):
 # A dark door, metal kickplates, illuminated exit panel and small overhead sector sign
 m.box(x,y,z,w+.117,.171,h+.082,'GymBlack')
 for i in (-1,1):
  xx=x+i*w*.25
  m.box(xx,y-.103,z+.031,w*.5-.028,.052,h-.081,'GlassDark' if glass else 'GymOak')
  m.box(xx,y-.133,z+.036,w*.5-.036,.009,.14,'Nickel')
  m.box(xx+i*.051,y-.14,z+h*.465,.257,.017,.859,'GymBlack')
  m.box(x+i*.111,y-.155,z+.94,.029,.023,.411,'Silver')
 m.box(x,y-.053,z+h+.18,.41,.126,.141,'Banner8')
 m.box(x,y-.132,z+h+.232,.312,.017,.035,'ExitLight')
 if label_text:
  m.box(x,y-.06,z+h+.656,w+.21,.148,.612,'FasciaRed')
  label(label_text,x,y-.158,z+h+.941,.419,'CourtWhite',parent=m.frame,group=group)
def allseats(k,n,L,R,Y,Z,a=0,group='tier'):
 'Fill a span without cutting across an aisle.'
 for i in range(n):
  x=L+(R-L)*(i+.5)/n
  instance(k,x,Y,Z,1.,0,group,parent=tr(a))
def longbank(a):
 f=tr(a)
 # Folding deck, central tunnel and two access alleys.
 with Mesh('长边 · 低区活动看台 '+str(a),'tier',f) as m:
  m.box(0,17.42,3.042,41.61,1.997,.344,'BowlSteps')
  for t in (-1,1):
   m.box(t*10.97,17.44,-.115,19.69,2.21,3.19,'TierEnd')
   m.box(t*2.07,17.763,.0,.224,3.87,3.119,'GymOak')
   m.box(t*11.414,16.279,.058,18.396,.219,3.24,'Scissor')
  threshold(m,0,19.46,0,3.94,2.431,'',glass=True)
  for i in range(8):
   front=10.834+.7045*i
   Z=.27+i*.385
   for t in (-1,1):
    W=17.373;X=t*(1.624+W/2)
    m.box(X,front+.35,0,W,.71,Z-.074,'Scissor')
    m.box(X,front+.35,Z-.075,W,.719,.077,'BowlSteps')
    m.box(X,front+.004,Z-.111,W,.031,.104,'Silver')
    for off in [-1,1]:
     xx=X+off*4.66
     allseats('LowerRed',15,xx-3.931,xx+3.931,front+.416,Z+.003,a)
    for j in [0,1]:m.box(X,front+.173+j*.352,-.04,1.389,.356,Z-.386+.193*(j+1)+.048,'BowlSteps')
    for sign in [-1,1]:
     xx=X+sign*(W/2-.04)
     m.rod((xx,front+.017,Z+.02),(xx,front+.017,Z+.984),.026,'Nickel')
     for zz in (.18,.57,.98):m.rod((xx,front+.015,Z+zz),(xx,front+.72,Z+zz+.385),.025,'Nickel')
  for l,r in [(-20.633,-17.73),(-16.1,-7.82),(-5.237,5.237),(7.82,16.11),(17.73,20.633)]:rail(m,(l,16.557),(r,16.557),3.391,1.031,True)
  for s in (-1,1):blocker('S12-L',s*10.31,13.785,-.064,17.37,5.91,.45,parent=f)
 with Mesh('长边 · 分区主看台 '+str(a),'tier',f) as m:
  # Aisles at +/-6.392 and +/-18.677. Upper vomitories have stone reveals, rails and lintels.
  spans=[(-20.738,-19.364),(-17.981,-7.08),(-5.692,5.692),(7.08,17.981),(19.364,20.738)]
  aisle=(-18.673,-6.386,6.386,18.673)
  for i in range(15):
   y=18.424+.713*i;Z=3.812+.431*i
   for x in aisle:
    isdoor=(abs(x)<9 and 6<=i<=10) or (abs(x)>9 and 0<=i<=4)
    if isdoor:
     first=6 if abs(x)<9 else 0
     if i==first:
      z1=Z-.431
      m.box(x,y+1.842,z1-.271,1.94,3.819,.27,'BowlSteps')
      for t in (-1,1):
       m.box(x+t*.935,y+1.878,z1,.311,3.818,2.575,'TierEnd')
       rail(m,(x+t*.926,y+.02),(x+t*.926,y+3.585),z1+2.571,.959)
      threshold(m,x,y+3.486,z1,1.687,2.059,'')
      m.box(x,y+3.056,z1+2.288,1.837,1.12,.282,'TierEnd')
    else:
     for k in range(3):
      m.box(x,y+.12+k*.23764,Z-.569,1.412,.243,.2835+.1436667*k,'BowlSteps')
      m.box(x,y+.009+k*.23764,Z-.300+.1436667*k,1.381,.034,.024,'GymOak')
     if i%3==1:m.box(x+.441,y-.016,Z-.371,.171,.038,.032,'ExitLight')
   for l,r in spans:
    m.box((l+r)/2,y+.357,0,r-l,.714,Z-.111,'TierEnd')
    m.box((l+r)/2,y+.354,Z-.121,r-l,.721,.121,'BowlSteps')
    m.box((l+r)/2,y+.006,Z-.119,r-l,.053,.107,'Silver')
    left=l+(.532 if (6<=i<=10 and abs(l)<8 or i<5 and abs(l)>16) else .051)
    right=r-(.532 if (6<=i<=10 and abs(r)<8 or i<5 and abs(r)>16) else .051)
    n=int((right-left)/.514)
    if n:allseats('BowlRed' if abs(l+r)<33 else 'BowlPurple',n,left,right,y+.432,Z+.006,a)
  m.box(0,29.75,.03,41.466,1.986,9.812,'TierEnd')
  m.box(0,29.753,9.814,41.51,1.987,.057,'BowlSteps')
  for x in (-18.673,-6.386,6.386,18.673):
   threshold(m,x,30.681,9.87,2.064,2.667,'',glass=True)
  for t in (-1,1):
   rail(m,(t*19.14,29.1),(t*20.75,29.1),9.886)
   blocker('S12-U',t*10.36,24.63,-.114,20.75,12.891,3.922,parent=f)
def shortbank(a):
 f=tr(a)
 with Mesh('端部 · 上层红椅与转角紫椅 '+str(a),'tier',f) as m:
  m.box(0,23.49,-.18,31.421,5.463,3.561,'TierEnd')
  m.box(0,20.743,.32,31.445,.095,2.941,'GymOak')
  for i in range(6):
   Y=20.786+.752*i
   Z=3.524+.326*i
   m.box(0,Y+.377,3.312,31.45,.761,Z-3.311,'BowlSteps')
   for l,r,n in [(-15.63,-9.776,11),(-8.264,8.264,31),(9.776,15.63,11)]:
    allseats('LowerRed',n,l,r,Y+.41,Z+.004,a)
   for x in (-9.02,9.02):
    m.box(x,Y+.174,Z-.308,1.29,.373,.162,'Concrete')
    m.box(x,Y+.353,Z-.049,1.231,.038,.052,'GymOak')
  rail(m,(-15.697,20.778),(15.697,20.778),3.508,.958,True)
  m.box(0,25.913,4.897,31.46,1.23,.258,'BowlSteps')
  for t in [-1,1]:
   # Purple corner bleachers of increasing lengths
   for j in range(9):
    Y=20.86+.671*j; H=3.761+.494*j
    L=4.935+.567*j
    m.box(t*(18.466+L/2),Y+.331,.08,L,.681,H-.079,'BowlSteps')
    if t<0:allseats('BowlPurple',int(L/.525),-18.463-L,-18.463,Y+.404,H+.005,a)
    else:allseats('BowlPurple',int(L/.525),18.463,18.463+L,Y+.404,H+.005,a)
    m.box(t*18.381,Y+.336,H-3.037,.17,.681,3.46,'TierEnd')
    m.rod((t*18.38,Y,H+.954),(t*18.38,Y+.671,H+1.448),.028,'Silver')
    m.box(t*18.38,Y+.164,H+.267,.047,.056,.811,'Silver')
   m.box(t*23.921,27.85,0,10.982,2.228,8.071,'TierEnd')
   m.box(t*17.26,24.34,3.,2.468,8.11,.464,'BowlSteps')
   m.box(t*17.268,25.73,0,2.69,.42,3.041,'GymOak')
   threshold(m,t*17.27,25.461,0,2.286,2.43,'',glass=True)
   rail(m,(t*15.74,20.596),(t*18.427,20.596),3.47,1.05,True)
  blocker('S12-E',0,23.384,-.061,31.75,5.415,3.442,parent=f)
 with Mesh('端部 · 折叠状态 '+str(a),'tier',f) as m:
  for i in range(8):
   z=.34+.357*i
   m.box(0,20.079,z-.25,30.163,.919,.289,'Shroud')
   m.box(0,19.613,z,30.173,.089,.057,'Nickel')
   m.box(0,19.643,z-.213,30.142,.151,.188,'ClaretSeat')
   for x in evenly(-14.9,14.9,54):m.box(x,19.557,z-.221,.022,.114,.228,'SeatMount')
  m.box(0,20.045,2.94,30.149,.913,.285,'Shroud')
  blocker('S12-F',0,20.081,0,30.166,.911,3.218,parent=f)


def walls():
 with Mesh('围护 · 比赛地面与场边','wall') as m:
  m.box(0,0,-.315,53.21,61.66,.249,'Concrete')
  m.box(0,0,-.073,53.037,61.03,.073,'SportOak')
  for s in (-1,1):m.box(s*19.556,0,.0007,.112,39.31,.006,'CourtSeal')
 for a in (0,180):
  f=tr(a)
  with Mesh('长边 · 高窗和侧墙 '+str(a),'wall',f) as m:
   # Broad clerestory and curtains. The windows actually admit sky light.
   m.box(0,30.933,-.02,53.77,.407,13.121,'GymOak')
   m.box(0,30.919,18.37,53.76,.421,4.351,'Acoustic')
   m.box(0,30.707,12.76,53.36,.168,.345,'Baffle')
   m.box(0,30.706,18.222,53.359,.18,.191,'Baffle')
   m.box(0,31.409,13.015,53.861,.061,5.41,'ArenaWin' if a==0 else 'Drape')
   m.box(0,30.922,13.071,53.77,.104,5.31,'ClearStudy')
   for x in evenly(-26.433,26.433,45):
    m.box(x,30.773,13.,.108,.239,5.37,'Steel')
    m.box(x,30.621,13.08,.053,.093,5.19,'Silver')
   for y in (14.321,17.225):m.box(0,30.737,y,53.32,.117,.088,'Alu')
   for i in range(10):
    X=(i-4.5)*5.291
    if i in (0,9) or a==180:
     m.box(X,30.478,10.16,3.231,.226,9.143,'Acoustic')
    else:m.box(X,30.489,10.121,.52,.393,8.61,'Acoustic')
    m.box(X,30.219,18.426,5.29,.146,.166,'RafterDark')
    for s in (-1,1):
     for j in range(8):
      m.box(X+s*(1.55+j*.129),30.263+.047*cos(j*2.95),13.047,.145,.097,5.307,'Drape')
   for x in (-18.673,-6.386,6.386,18.673):
    # one opening left clear for a portal through the acoustic baffles
    m.box(x,30.067,9.871,2.58,.216,3.17,'GymOak')
    threshold(m,x,29.871,9.899,2.146,2.41,'',True,'wall')
   for s in [-1,1]:
    m.box(23.512*s,30.443,7.909,5.511,.161,4.99,'GymOak')
    threshold(m,23.396*s,30.237,8.062,2.438,2.512,'',True,'wall')
   for x in evenly(-24,24,8):
    for z in (18.732,):
     m.box(x,30.406,z,1.109,.213,.411,'GymBlack')
     for t in (0,.089,.168,.247,.326):m.box(x,30.266,z+.041+t,1.147,.063,.024,'Nickel')
   for i in (-1,1):
    lamp('高窗 · 漫射',i*9.338,29.884,15.971,1283 if a==0 else 320,(.837,.92,1),.171,(0,-1.,-.533),8.1,f)
  blocker('S12-SW',0,30.9,0,53.267,.29,20.,parent=f)
 for a in (-90,90):
  f=tr(a)
  with Mesh('端墙 · 木饰面、风口和控制室 '+str(a),'wall',f) as m:
   m.box(0,26.816,-.02,61.88,.594,9.014,'GymOak')
   m.box(0,26.857,8.971,61.88,.671,13.838,'Acoustic')
   for x in evenly(-30.65,30.65,94):m.box(x,26.498,5.137,.012,.044,3.843,'CourtSeal')
   for x in evenly(-30.77,30.77,33):m.box(x,26.48,8.972,.027,.093,12.581,'GymBlack')
   for z in (9,16.642,20.103):m.box(0,26.48,z,61.727,.066,.063,'Baffle')
   for v in evenly(-28.13,28.13,18):
    m.rod((v,26.442,15.714),(v,26.178,15.714),.266,'RockWhite',18,.239,True)
    m.rod((v,26.176,15.714),(v,26.124,15.714),.162,'Baffle',17,.161,True)
    m.rod((v,26.121,15.714),(v,26.082,15.714),.091,'Screen',14,.085,True)
   for s in [-1,1]:
    X=12.561*s
    m.box(X,26.377,11.908,3.84,.162,2.001,'GymBlack')
    for i in [-1,0,1]:
     plate(m,X+1.213*i,26.216,11.972,1.19,1.849,'RoomDark')
    m.box(X*.77,26.338,9.513,4.761,.147,.63,'RockWhite')
    m.box(X*.77,26.226,9.572,4.646,.092,.489,'GymBlack')
    for z in evenly(9.58,10.04,11):m.box(X*.77,26.159,z,4.619,.037,.026,'Nickel')
    m.box(s*17.147,26.377,8.93,3.186,.158,2.321,'GymOak')
    threshold(m,s*17.147,26.083,8.018,2.617,2.549,'',False,'wall')
   m.box(0,26.367,5.056,6.162,.782,3.275,'GymBlack')
   threshold(m,0,25.872,5.122,5.243,2.598,'',True,'wall')
   for i,x in enumerate((-12.49,-6.2,6.2,12.49)):
    letter=('DEFG' if a==-90 else 'HIJK')[i]
    threshold(m,x,26.355,5.159,1.19,2.353,letter+' 区',True,'wall')
   for x in (-22.83,22.83):
    m.box(x,26.187,10.24,6.425,.52,5.7,'Acoustic')
    m.box(x,25.888,9.883,5.362,.104,2.943,'GymOak')
    threshold(m,x,25.742,8.86,2.173,2.36,'',False,'wall')
   m.box(0,26.11,8.162,11.291,.823,6.57,'Baffle')
   m.box(0,25.634,8.312,10.936,.169,6.241,'GymBlack')
   for s in (-1,1):
    m.box(4.676*s,25.496,7.829,.421,.39,.281,'RockWhite')
    m.rod((4.673*s,25.299,7.941),(4.673*s,25.168,7.895),.066,'Steel')
  blocker('S12-EW',0,26.76,0,61.69,.49,20.,parent=f)
  with Mesh('比赛 · 计时屏 '+str(a),'hoop',f) as m:
   m.box(0,25.481,8.393,10.785,.069,6.071,'GymBlack')
   label('南 京 审 计 大 学',0,25.414,13.376,.659,'WhiteLED',parent=f,group='hoop')
   for s in (-1,1):
    label('主 队' if s<0 else '客 队',3.484*s,25.416,12.01,.669,'CourtWhite',parent=f,group='hoop')
    label('00',3.485*s,25.414,10.529,1.78,'ExitLight' if s>0 else 'RedLED',parent=f,group='hoop')
   label('10:00',0,25.419,11.113,1.131,'WhiteLED',parent=f,group='hoop')
   label('第 1 节',0,25.422,9.466,.649,'WhiteLED',parent=f,group='hoop')
  with Mesh('典礼 · 双侧大屏 '+str(a),'event',f) as m:
   m.box(0,25.499,8.381,10.799,.081,6.083,'RedLED')
   label('南京审计大学',-2.411,25.409,13.431,.64,'WhiteLED',parent=f,group='event',script=True)
   label('南审之歌',0,25.414,11.842,1.169,'WhiteLED',parent=f,group='event')
   label('开  学  典  礼',0,25.412,10.472,.53,'WhiteLED',parent=f,group='event')
   for s in [-1,1]:m.box(3.321*s,25.443,10.441,2.393,.021,.041,'WhiteLED')
   label('诚信   求是   笃学   致公',0,25.41,9.213,.441,'WhiteLED',parent=f,group='event')
def line_array():
 # Curved hanging line-array enclosures with front grilles and dual rigging points.
 with Mesh('ArrayPA','proto') as m:
  for i in range(6):
   a=.068*i;y=.35*sin(a)*i;z=1.542-i*.264
   m.beam((-.537,y,z),(.537,y,z),.71,.26,'GymBlack')
   m.box(0,y-.366,z-.107,.968,.038,.214,'Shroud')
   for t in (-1,1):
    m.box(t*.543,y,z-.092,.037,.519,.191,'Shroud')
    m.box(t*.544,y-.243,z-.058,.063,.089,.063,'Silver')
  for t in (-1,1):m.box(t*.431,0,1.645,.055,.207,.09,'Alu')
def fixtures():
 line_array()
 with Mesh('网架 · 上下弦、斜腹杆和托板','space') as m:
  m.box(0,0,21.646,55.31,63.012,.66,'RafterDark')
  m.box(0,0,21.49,54.349,62.836,.227,'StoneBorder')
  # Wide I beams, braces and perimeter rods
  for a,L,D,N in [(0,51,61.406,10),(90,61.28,53.527,12)]:
   for i in range(N+1):
    x=L*(i/N-.5)
    for z in (18.968,21.137):
     m.box(*rot(x,0,a),z-.174,.072,D,.349,'Rafter',a)
     for dz in (-.192,.164):m.box(*rot(x,0,a),z+dz,.238,D,.036,'RafterLight',a)
    J=24 if a==0 else 20
    for j in range(J):
     y0=(j/J-.5)*D;y1=y0+D/J
     m.beam((*rot(x,y0,a),18.976 if j%2==0 else 21.142),(*rot(x,y1,a),21.142 if j%2==0 else 18.976),.128,.131,'Rafter')
     if not j%2:m.box(*rot(x,y0,a),18.911,.12,.121,2.19,'RafterLight',a)
  for x in evenly(-25.5,25.5,10):
   for y in evenly(-30.642,30.642,12):
    m.box(x,y,18.751,.43,.419,.07,'Rafter')
    for s in (-1,1):
     for t in (-1,1):m.pillar(x+s*.152,y+t*.156,18.722,.025,.041,'Steel',6)
  for x in evenly(-26,26,28):m.box(x,0,21.268,.089,61.913,.232,'RafterDark')
 with Mesh('检修走道 · 围护、网板和吊杆','space') as m:
  for a,d,split in [(0,54.87,10.171),(90,61.15,15.251)]:
   for t in (-1,1):
    y=split*t
    for j in [-1,1]:
     for k in (.0,.501,1.045):
      m.rod((*rot(-d/2,y+.48*j,a),19.38+k),(*rot(d/2,y+.48*j,a),19.38+k),.027 if k else .045,'RafterDark')
     for x in evenly(-d/2,d/2,44):m.box(*rot(x,y+.48*j,a),19.361,.036,.032,1.085,'RafterDark',a)
    for j in evenly(-.39,.39,9):m.box(*rot(0,y+j,a),19.336,d,.072,.058,'RafterDark',a)
  for x in evenly(-22.17,22.17,6):
   for y in (-23.24,0,22.79):
    m.rod((x,y,19.19),(x,y,21.531),.029,'Steel')
 with Mesh('顶灯、线阵与悬挂支架','space') as m:
  for x in evenly(-20.443,20.443,4):
   for y in evenly(-23.433,23.433,5):
    m.box(x,y,18.517,1.094,.711,.155,'Silver')
    m.box(x,y,18.48,.949,.611,.041,'ArenaLED')
    for q in (-1,1):m.box(x+q*.441,y,18.62,.052,.052,.823,'Alu')
    lamp('球馆 · 金卤灯',x,y,18.324,474,(1.,.962,.91),.54,(-.021*x,-.026*y,-1),1.011)
  for t in [-1,1]:
   for x in (-10.17,10.17):
    y=t*10.21
    instance('ArrayPA',x,y,16.57,1.,0 if t>0 else 180,'space')
    for s in (-1,1):
     m.rod((x+s*.426,y,18.251),(x+s*.266,y,18.994),.011,'Steel')
   for x in (-20.34,0,20.34):
    for y in [-15.31,15.31]:
     m.rod((x+.1*t,y,18.67),(x+.116*t,y,18.917),.029,'GymBlack')
     m.rod((x+.1*t,y,18.694),(x+.186*t,y-.17,18.283),.12,'Steel',9,.184)
     m.rod((x+.186*t,y-.17,18.283),(x+.186*t,y-.182,18.272),.149,'ArenaLED',10,caps=True)
  for x in (-15,0,15):
   lamp('看台 · 南上照',x,-18.,14.6,379,(1.,.911,.754),1.,(0,-.24,1.),5.1)
   lamp('看台 · 北上照',x,18.,14.6,379,(1.,.911,.754),1.,(0,.24,1.),5.1)


def hoop(a):
 # Backboard is 1.80 × 1.05 m. Ring centre 1.575 m in from the end line.
 f=tr(a)
 with Mesh('移动篮球架 · '+str(a),'hoop',f) as m:
  m.box(0,17.064,.126,1.611,2.345,.721,'DaisBlue')
  m.box(0,17.069,.858,1.612,2.339,.051,'Banner2')
  m.box(0,15.819,.154,1.678,.223,1.959,'CourtBlue')
  m.box(0,15.791,.069,1.735,.267,.325,'DaisBlue')
  label('南 审',0,15.666,1.485,.472,'CourtWhite',parent=f,group='hoop')
  for s in (-1,1):
   for y in (16.161,17.765):
    m.rod((.717*s,y,.161),(.846*s,y,.161),.16,'Tyre',14,caps=True)
    m.rod((.849*s,y,.161),(.873*s,y,.161),.081,'Nickel',14,caps=True)
   x=.389*s
   m.beam((x,17.872,.887),(x,15.319,3.213),.144,.199,'RockWhite')
   m.beam((x,16.121,.87),(x,15.136,3.214),.119,.152,'RockWhite')
   m.rod((x,16.994,.943),(x,16.766,1.899),.084,'Silver',8)
   m.beam((x,16.12,3.192),(x,12.883,3.192),.141,.202,'RockWhite')
   m.beam((x,16.12,3.214),(0,13.38,3.19),.066,.089,'RockWhite')
   for z in [2.915,3.787]:m.beam((x,13.745,3.18),(x,12.856,z),.072,.072,'Silver')
   m.box(.911*s,12.824,2.863,.056,.089,1.077,'RockWhite')
   m.box(.294*s,12.77,3.036,.051,.015,.455,'RockWhite')
  # A single sheet, without a solid back surface, so the rim remains visible through it.
  plate(m,0,12.798,2.901,1.813,1.051,'ClearStudy')
  for z in [2.899,3.926]:m.box(0,12.815,z-.026,1.831,.077,.052,'RockWhite')
  for z in [3.047,3.468]:m.box(0,12.765,z-.023,.63,.016,.047,'RockWhite')
  m.box(0,12.751,3.003,.173,.11,.141,'Hoop')
  m.box(0,12.687,3.001,.149,.166,.062,'Hoop')
  # Hoop centreline top edge at 3.05 m. Twelve interlocking diamonds.
  m.arc(0,12.425,3.031,.225,.244,0,360,.019,'Hoop',48,close=False)
  for i in range(12):
   for j in range(4):
    for s in [-1,1]:
     angle=i*30+j*15
     p=pol(.235-.019*j,angle,0,12.425);q=pol(.216-.019*j,angle+15*s,0,12.425)
     m.rod((*p,3.031-.102*j),(*q,2.929-.102*j),.0039,'CourtWhite',4)
  m.box(0,13.15,3.384,.096,.096,1.163,'Steel')
  m.box(0,13.129,4.26,.809,.336,.632,'GymBlack')
  label('24',0,12.935,4.575,.48,'RedLED',parent=f,group='hoop')
  blocker('S12-B',0,16.893,0,1.736,2.703,2.072,parent=f)
def game():
 with Mesh('比赛 · 28 m × 15 m 标线','hoop') as m:
  def mark(a,b,Z=.011,W=.05,ma='CourtWhite'):
   m.beam((*a,Z),(*b,Z),W,.004,ma)
  def arc(x,y,r,a=0,b=360,z=.011,w=.05,col='CourtWhite'):
   m.arc(x,y,z-.002,r-w*.5,r+w*.5,a,b,.004,col,max(11,round((b-a)/3)),close=False)
  for t in [-1,1]:
   mark((-14.05,7.525*t),(14.05,7.525*t))
   mark((14.025*t,-7.51),(14.025*t,7.51))
   x=t*(14.-5.775)
   mark((x,-2.439),(x,2.439))
   for s in [-1,1]:
    mark((14.0*t,s*2.427),(x,s*2.427))
    mark((14.0*t,6.575*s),(10.999*t,6.575*s))
    for i in (1.8,2.65,3.05,3.9,4.75):
     mark((t*(14-i),s*2.425),(t*(14-i),s*2.543))
   arc(x,0,1.775,90 if t>0 else -90,270 if t>0 else 90)
   for k in range(12):
    a=(90 if t<0 else -90)+k*15.
    arc(x,0,1.775,a+1.8,a+10.)
   # Three point circle, trimmed at both straight sections.
   arc(t*12.425,0,6.725,102.125 if t>0 else -77.875,257.875 if t>0 else 77.875)
   arc(t*12.425,0,1.275,90 if t>0 else -90,270 if t>0 else 90)
   for s in [-1,1]:
    mark((12.425*t,s*1.275),(12.8*t,s*1.275))
    mark((t*9.0,s*4.5),(-t*9.0,s*4.5),.006,.033,'CourtBlue') if t>0 else None
    mark((t*9.0,s*4.5),(t*9.0,0),.006,.033,'CourtBlue')
    mark((t*3.0,s*4.5),(t*3.0,0),.006,.033,'CourtBlue')
  mark((0,-7.66),(0,7.66))
  arc(0,0,1.775)
 for a in [90,-90]:hoop(a)
def cloth(m,x,y,z,w,h,ma,phase=0,depth=.07):
 # Subdivided textile with a weighted hem. Text lies on the shallowest part of the drape.
 n=28;l=14;base=len(m.v)
 for j in range(l+1):
  t=j/l
  for u in range(n+1):
   a=u/n
   m.v.append((x+w*(a-.5)+.021*cos(4.1*t+phase),y+depth*(.33*cos(19*a+phase+t*.7)+.55*cos(t*7.+phase))*(1-t),z+t*h-.026*math.sin(pi*a)*(1-t)))
 for j in range(l):
  for u in range(n):
   i=base+j*(n+1)+u
   m.idx(ma,i,i+1,i+n+2,i+n+1)
def flags():
 # College and school names are plain type. No extracted logos or portraits.
 for a,data in [(0,[('商学院',4),('经济学院',3),('法学院',4),('计算机学院',5),('文学院',6),('国际学院',3),('澄园书院',7),('润园书院',4),('沁园书院',8)]),(180,[('泽园书院',1),('会计学院',0),('审计学院',2),('金融学院',4),('统计与数据科学学院',6),('工程审计学院',2),('政府审计学院',0),('外国语学院',3)])]:
  f=tr(a)
  with Mesh('典礼 · 悬挂院旗 '+str(a),'event',f) as m:
   for j,(word,id) in enumerate(data):
    x=(j-(len(data)-1)/2)*3.579;y=20.047
    col='Banner'+str(id)
    cloth(m,x,y,12.45,1.854,6.321,col,j*.97)
    m.rod((x-1.,y,18.78),(x+1.,y,18.78),.031,'Steel')
    m.rod((x-.993,y,12.447),(x+.993,y,12.447),.026,'Shroud')
    for s in [-.79,.79]:m.rod((x+s,y,18.79),(x+s,y,19.363),.009,'Steel',5)
    color='CourtWhite' if id not in [5,6] else 'ClaretSeat'
    label(word,x,y-.122,15.173,min(.886,4.0/len(word)),color,vertical=True,parent=f,group='event')
    if a==180:label(word,x,y+.105,15.173,min(.886,4./len(word)),color,a=180,vertical=True,stretch=-1.,parent=f,group='event')
    # Circular piping and a stitched lozenge where the college emblems sit.
    for r in [.328,.409]:
     m.line([(x+r*cos(t),y-.114,18.059+r*sin(t))for t in np.linspace(0,2*pi,25)],.024,.022,color)
    m.line([(x+u,y-.126,18.059+v) for u,v in [(0,.204),(-.209,0),(0,-.206),(.209,0),(0,.204)]],.051,.036,color)
 for a in (90,):
  f=tr(a)
  # Vertical display, viewed correctly from the field. The reverse face naturally appears mirrored.
  with Mesh('典礼 · 馆旗位','event',f) as m:
   X=4.21;Y=12.556;z=11.414;H=5.718;W=H*2/3
   m.box(X,Y,z,W,.022,H,'Flag')
   def star(u,v,r,alpha):
    q=[]
    for i in range(10):
     t=alpha+i*pi/5;scale=(1. if i%2==0 else .381966)*H/30
     q.append((X+W/2-(v+r*cos(t)*scale*30/H)*W/20,Y-.017,z+H-(u+r*sin(t)*scale*30/H)*H/30))
    for i in range(10):
     m.face('PetalGold',(X+W/2-v*W/20,Y-.017,z+H-u*H/30),q[(i+1)%10],q[i])
     m.face('PetalGold',(X+W/2-v*W/20,Y+.017,z+H-u*H/30),*( (q[j][0],Y+.017,q[j][2]) for j in [i,(i+1)%10]))
   star(5,5,3,pi)
   for u,v in [(10,2),(12,4),(12,7),(10,9)]:star(u,v,1,atan2(5-u,5-v))
   m.rod((X-W/2-.163,Y,z+H),(X+W/2+.163,Y,z+H),.038,'Nickel')
   for x in [X-W/2,X+W/2]:m.rod((x,Y,z+H),(x,Y,18.922),.014,'Steel')
def event():
 flags()
 with Mesh('典礼 · 临时铺地与红色舞台','event') as m:
  m.box(0,0,.002,38.32,21.49,.034,'CourtMat')
  m.box(14.36,0,.043,9.428,20.41,.656,'Shroud')
  m.box(14.36,0,.688,9.58,20.42,.128,'ClothRed')
  for j in range(49):
   y=(j-24)*.418
   m.box(9.616,y,.049,.091,.417,.746,'ClothRed')
  for s in (-1,1):
   for j in range(5):
    m.box(9.42-.329*j,9.182*s,.04,.334,1.411,.651-.131*j,'ClothRed')
   for y in (3.817,7.926):
    m.box(10.03,y*s,.811,.563,1.19,.274,'GymBlack')
    m.beam((9.845,y*s,.971),(10.183,y*s,1.279),1.21,.117,'Shroud')
   x=10.476;y=s*8.681
   m.box(x,y,.811,.776,1.565,.361,'GymBlack')
   for j in range(6):
    m.box(x,y,1.186+.316*j,.68,1.343,.306,'GymBlack')
    m.box(x-.366,y,1.211+.316*j,.05,1.271,.231,'Shroud')
   lamp('典礼 · 侧幕追光',4.,8.4*s,15.86,655,(1.,.866,.703),1.,(1,-.2*s,-1.6),1.91)
  m.box(11.41,7.29,.809,.559,.871,1.11,'GymOak')
  m.box(11.41,7.29,1.92,.742,1.13,.109,'Birch')
  m.box(11.095,7.29,1.2,.117,.641,.635,'MutedGold')
  for y in (7.12,7.42):
   m.rod((11.136,y,2.018),(11.686,y,2.302),.016,'DeskCharcoal')
   m.rod((11.635,y,2.279),(11.781,y,2.339),.041,'Shroud',9)
  for j in range(4):
   x=12.081+j*1.74
   m.box(x,0,.804,.749,13.542,.747,'ClothRed')
   m.box(x,0,1.52,.81,13.614,.064,'ClothRed')
   for i in range(13):
    y=(i-6)*1.044
    instance('VIP',x+.773,y,.82,1.,-90,'event')
    m.box(x-.182,y+.017,1.58,.101,.266,.146,'Placard')
    m.box(x+.024,y-.022,1.584,.286,.366,.008,'CourtWhite')
    m.pillar(x+.04,y+.32,1.582,.046,.149,'RockWhite')
    m.pillar(x+.04,y+.32,1.731,.049,.021,'RockWhite')
   for y in evenly(-6.69,6.69,56):
    m.box(x-.403,y,.813,.019,.094,.711,'ClaretSeat')
  for i in range(30):
   x=-17.77+.812*i+(i//10)*.527
   for j in (-1,1):
    for k in range(17):
     y=(.707+k*.538+(k//9)*.561)*j
     instance('Folding',x+U(-.018,.018),y+U(-.011,.011),.037,1.,90+U(-1.4,1.4),'event')
 for a in [0,180]:
  with Mesh('典礼 · 看台布幔 '+str(a),'event',tr(a)) as m:
   m.box(0,16.451,3.447,31.9,.027,.883,'ClothRed')
   label('诚信求是   笃学致公' if a else '南京审计大学    欢迎新同学',0,16.408,3.869,.573,'RockWhite',parent=m.frame,group='event')
def main():
 start('arena.nau')
 catalog('S-12i','体育健身中心 · 内场示意','sport',1023,1177,0,53.1,61.42,21.67,0,1,'B','按用户补充图 9 和 11、校方场馆照建模。场地以外的尺寸、设备和座席均为场景估算。')
 for k,c in [('BowlRed','SportsRed'),('LowerRed','VinylRed'),('BowlPurple','SeatViolet')]:seat(k,c)
 folding('Folding','ChairCream',False);folding('VIP','DaisBlue',True)
 for a in (0,180):longbank(a)
 for a in (-90,90):shortbank(a)
 walls();fixtures();game();event()
 write_json('placement.json',{'code':'S-12','local_to_master_xyz_m':[pos(1146,1676.6)[0]-11.48,pos(1146,1676.6)[1]+20.8,6.412],'direction_deg':0,'description':'单独加载。若合并，需在总图中隐藏主馆的实体占位。'})
 done('arena_index.json')
if __name__=='__main__':main()
