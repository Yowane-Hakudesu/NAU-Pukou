"""教学空间样间。对照用户图 12 的材质、座椅和投影墙，具体楼层及门牌未确定。"""
from geom import *
from random import Random
from architecture import plate
rng=Random(141226);U=rng.uniform
groups.clear()
groups.update({'wall':'01  房间、门窗和吊顶','lect':'02  讲台、推拉黑板和讲台设备','furn':'03  双人桌、分体椅','notes':'04  课间用品','light':'05  照明','cam':'06  座位与机位','proxy':'07  碰撞预览','proto':'08  原型'})
def pipe(m,pts,r=.011,ma='PaintedTube'):
 for p,q in zip(pts,pts[1:]):
  m.rod(p,q,r,ma,9,caps=True)
def tabletop():
 with Mesh('PupilDesk','proto',bevel=.0022) as m:
  # Plywood desktop, vinyl edge, two welded steel baskets
  m.box(0,0,.733,1.223,.437,.026,'DeskIvory')
  m.box(0,0,.758,1.224,.439,.003,'DeskWhite')
  for s in [-1,1]:
   m.box(s*.559,.001,.678,.05,.39,.061,'PaintedTube')
   m.box(s*.562,-.013,.031,.042,.058,.676,'PaintedTube')
   m.box(s*.547,-.098,.045,.026,.039,.666,'PaintedTube')
   m.box(s*.562,.005,.013,.055,.486,.036,'PaintedTube')
   m.box(s*.571,-.014,.23,.017,.055,.337,'PaintedTube')
   for t in (-1,1):
    m.box(s*.561,.233*t,.0,.059,.065,.051,'Tyre')
    m.rod((s*.578,t*.032,.683),(s*.587,t*.032,.683),.0061,'Silver',8,caps=True)
   # Outside and inside U shaped drawer supports with rounded tube bends
   for x in [s*.511,s*.02]:
    pts=[(x,-.188,.738),(x,-.188,.596)]
    pts.extend((x,-.133+.055*cos(a),.596+.055*sin(a))for a in np.linspace(pi,1.5*pi,9)[1:])
    pts.extend((x,.121+.055*cos(a),.596+.055*sin(a))for a in np.linspace(-pi/2,0,9))
    pts.append((x,.176,.719))
    pipe(m,pts,.01156)
   for y in evenly(-.109,.11,5):
    pipe(m,[(s*.025,y,.549),(s*.512,y,.549)],.0068)
   for z in [.574,.631,.689]:
    pipe(m,[(s*.019,.158,z),(s*.514,.158,z)],.0067)
   m.box(s*.261,.031,.71,.548,.088,.023,'PaintedTube')
  m.box(0,.142,.295,1.097,.041,.064,'PaintedTube')
  m.box(0,.061,.685,1.097,.037,.059,'PaintedTube')
def chair(k):
 with Mesh('PupilChair'+str(k),'proto',bevel=.0015) as m:
  for s in (-1,1):
   x=s*.181
   m.box(x,-.011,.013,.037,.429,.032,'PaintedTube')
   for t in (-1,1):
    m.box(x,t*.195-.009,.0,.046,.063,.039,'Tyre')
   m.box(x,.02,.035,.034,.042,.391,'PaintedTube')
   m.box(x,.005,.396,.041,.351,.024,'PaintedTube')
   m.beam((x,-.088,.039),(x,-.134,.4),.026,.035,'PaintedTube')
   m.beam((x,-.141,.384),(x,-.216,.762),.032,.031,'PaintedTube')
   m.box(x,-.215,.747,.029,.029,.041,'PaintedTube')
  for y in [-.113,.094]:
   m.box(0,y,.384,.37,.033,.032,'PaintedTube')
  m.box(0,.032,.126,.36,.028,.035,'PaintedTube')
  # Bent plywood seat, with a separate light laminate skin and fastener heads.
  N=35
  def curve(isback,u,v):
   x=u*.201
   if isback:
    return (x,-.192-.031*v+.037*u*u,.63+.194*v-.011*abs(u)**7)
   return (x,.37*v-.16,.442+.012*u*u-.019*sin(v*pi)-.011*max(0,(v-.91)/.09))
  for isback in [False,True]:
   for i in range(N):
    for j in range(9):
     def p(a,b):
      return curve(isback,(i+a)*2/N-1.,(j+b)/9.)
     def underneath(a):return (a[0],a[1]-.014,a[2]) if isback else (a[0],a[1],a[2]-.014)
     pts=[p(0,0),p(1,0),p(1,1),p(0,1)]
     low=[underneath(o)for o in pts]
     ma='DeskIvory'
     reversed_winding=isback
     m.face(ma,*(pts[::-1] if reversed_winding else pts))
     m.face(ma,*(low if reversed_winding else low[::-1]))
     for cond,I,J in [(i==0,3,0),(i==N-1,1,2),(j==0,0,1),(j==8,2,3)]:
      if cond:m.face('Maple',pts[I],pts[J],low[J],low[I])
    if isback and k and 5*k<=i<min(N,9+7*k):
     # Flaked-off rear laminate, with an uneven edge on selected rows only.
     def chip(a,v):
      u=(a*2/N)-1
      X,Y,Z=curve(True,u,v)
      return (X,Y-.01444,Z)
     low=lambda t: .994-(.018+.038*k)*max(.11,sin((t-k*5.)*pi/(9+2*k)))*(.662+.18*cos(2.17*t)+.11*sin(2.497*t)+.177*sin(.8333*t))
     m.face('ChipPly',chip(i,.995),chip(i+1,.995),chip(i+1,low(i+1)),chip(i,low(i)))
  for s in (-1,1):
   for z in [.667,.736]:
    y=-.186-.157*(z-.624)
    m.rod((s*.177,y,z),(s*.177,y+.023,z),.0065,'Silver',11,caps=True)
   for y in [-.089,.113]:m.pillar(s*.153,y,.437,.0055,.008,'Nickel',9)
def things():
 with Mesh('PaperBottle','proto') as m:
  m.pillar(0,0,0,.034,.165,'ClearStudy',20,.032)
  m.pillar(0,0,.016,.031,.104,'GlazeAtrium',20)
  m.pillar(0,0,.059,.035,.044,'DeskWhite',18)
  m.pillar(0,0,.094,.0355,.011,'Banner2',18)
  m.pillar(0,0,.165,.032,.024,'ClearStudy',18,.014)
  m.pillar(0,0,.187,.015,.023,'Seat',18)
  for z in [.014,.024,.034,.121,.132,.145]:m.pillar(0,0,z,.0346,.003,'ClearStudy',16)
 for k,ma in enumerate(['DaisBlue','WarmEnd','ClothRed','PetalPearl','Drape']):
  with Mesh('Notebook'+str(k),'proto',bevel=.0009) as m:
   m.box(0,0,.001,.20,.262,.003,ma)
   m.box(0,.002,.004,.196,.255,.014,'RockWhite')
   m.box(0,0,.018,.201,.263,.002,ma)
   m.box(-.096,0,.0,.008,.261,.02,ma)
   m.box(-.034,.05,.021,.079,.038,.0008,'RockWhite')
   for j in range(3):m.box(-.034,.041+j*.009,.022,.065,.0015,.00054,'Steel')
  with Mesh('Pencil'+str(k),'proto') as m:
   m.rod((0,-.075,.006),(0,.055,.006),.0056,ma,9,caps=True)
   m.rod((0,.055,.006),(0,.074,.006),.0051,'Silver',9,.0006)
   m.rod((0,-.073,.006),(0,-.026,.006),.0063,'Steel',9)
   m.box(.003,-.051,.009,.004,.039,.005,'Silver')
 with Mesh('LectureBackpack','proto',smooth=True) as m:
  m.orb(0,0,.187,.149,.112,.188,'Jeans',27,21)
  m.orb(0,-.054,.157,.121,.107,.129,'DaisBlue',19,12)
  for t in (-1,1):
   m.rod((t*.061,.071,.329),(t*.091,.144,.067),.016,'Jeans',7)
   pipe(m,[(t*.116*sin(a),-.066,.137+.175*cos(a))for a in np.linspace(0,2.14,18)],.004,'Scissor')
  pipe(m,[(.058*cos(a),0,.37+.038*sin(a))for a in np.linspace(0,pi,13)],.0082,'GymBlack')
  m.box(0,-.162,.169,.064,.0043,.031,'GymOak')
def seats():
 tabletop()
 for k in range(3):chair(k)
 things()
 for j in range(7):
  Y=2.352-j*.992
  for i,X in enumerate([-2.911,-1.014,1.014,2.911]):
   instance('PupilDesk',X,Y,.003,1.,0,'furn')
   blocker('CLS-Desk',X,Y,.0,1.219,.47,.758)
   for s in (-1,1):
    x=X+s*.304
    d=U(.361,.45)
    idx=rng.choice([0,1,0,2,0])
    if j==4 and i==2:idx=2
    instance('PupilChair'+str(idx),x+U(-.018,.013),Y-d,.004,1.,U(-4.,3.),'furn')
    if U(0,1)>.61 and j<5:
     instance('Notebook'+str(rng.randrange(5)),x-.051,Y,.764,1.,U(-11.,12.),'notes')
     instance('Pencil'+str(rng.randrange(5)),x+.088,Y-.066,.767,1.,U(4.,17.),'notes')
    if U(0,1)>.915 and j<5:instance('PaperBottle',x+.142,Y+.126,.766,U(.942,1.121),0,'notes')
    if U(0,1)>.866 and j<5:instance('LectureBackpack',x,Y-d+.031,.433,1.,U(-20,23),'notes')


def lectern():
 with Mesh('推拉板、投影幕、粉笔槽','lect',bevel=.0021) as m:
  m.box(0.,4.929,.933,4.427,.197,2.38,'BoardRail')
  m.box(0.,4.819,.977,4.34,.045,2.27,'DeskWhite')
  for x in [-2.148,.0,2.148]:
   m.box(x,4.774,.979,.079,.086,2.303,'Silver')
   m.box(x,4.727,.935,.014,.023,2.383,'BoardRail')
  for j,(x,z) in enumerate([(-1.063,1.002),(-1.063,2.119),(1.072,1.689),(1.072,1.428)]):
   y=4.754 if j!=2 else 4.807
   m.box(x,y,z,2.104,.036,1.11,'BoardRail')
   m.box(x,y-.019,z+.023,2.067,.013,1.064,'Chalk')
   m.box(x,y-.023,z,.0+2.093,.026,.028,'Silver')
   m.box(x,y-.021,z+1.078,2.102,.026,.027,'Nickel')
   m.box(x-.014,y-.037,z+.021,.213,.016,.017,'BoardRail')
  for s in [-1,1]:
   for i in range(13):
    z=1.171+i*.144
    m.box(.045*s,4.721,z,.012,.023,.029,'Alu')
  m.box(0,4.68,.953,4.491,.165,.063,'BoardRail')
  m.box(0,4.614,1.015,4.481,.029,.024,'Nickel')
  for i in (1.524,1.021,-1.38):
   m.box(i,4.681,1.028,.176,.084,.038,'Banner8')
   m.box(i,4.68,1.063,.177,.084,.021,'Tyre')
  for i in range(7):m.rod((-.113+i*.123,4.654,1.033),(-.046+i*.123,4.672,1.033),.0076,'CourtWhite' if i%2 else 'WarmEnd',9,caps=True)
  m.box(1.183,4.589,3.276,2.714,.159,.132,'DeskWhite')
  m.rod((-.086,4.62,3.267),(2.349,4.62,3.267),.036,'Nickel',12)
  m.box(1.117,4.612,3.224,2.413,.018,.057,'RockWhite')
 with Mesh('讲台及多媒体设备','lect',bevel=.0032) as m:
  x=-1.078;y=3.747
  m.box(x,y,.01,1.822,.733,.916,'Cap')
  m.box(x,y,.919,1.874,.778,.049,'ChairCream')
  m.box(x,y,.969,1.85,.766,.028,'DeskWhite')
  m.box(x,y-.356,.111,1.734,.033,.792,'DeskIvory')
  m.box(x,y-.397,.183,1.64,.035,.624,'BeigeWood')
  m.box(x,y+.019,1.019,1.847,.099,.088,'Silver')
  m.box(x+.183,y-.063,1.004,.412,.249,.033,'GymBlack')
  m.box(x+.173,y-.084,1.038,.065,.1,.116,'Steel')
  m.beam((x-.184,y-.129,1.239),(x+.62,y-.129,1.239),.124,.334,'GymBlack')
  m.box(x+.204,y-.198,1.143,.681,.037,.141,'Scissor')
  m.box(x+.201,y-.211,1.184,.127,.023,.049,'Nickel')
  for j in range(15):m.box(x-.101+j*.0423,y-.226,1.263,.026,.01,.031,'Shroud')
  # Control console, visualizer and a gooseneck microphone
  m.box(x-.638,y-.109,1.01,.424,.518,.041,'DeskWhite')
  m.box(x-.658,y+.077,1.054,.035,.049,.421,'Silver')
  m.box(x-.655,y-.042,1.467,.069,.312,.044,'Screen')
  m.pillar(x-.637,y-.163,1.407,.055,.067,'Steel',14)
  m.pillar(x+.652,y+.23,1.0,.046,.052,'Shroud',12)
  pipe(m,[(x+.652,y+.23,1.049),(x+.652,y+.234,1.283),(x+.591,y+.267,1.364),(x+.542,y+.333,1.38)],.008,'Silver')
  m.rod((x+.542,y+.321,1.381),(x+.493,y+.387,1.391),.021,'GymBlack',10)
  blocker('CLS-Podium',x,y,.0,1.87,.79,1.25)
 with Mesh('正面 · 10 点 02 分、手机收纳格和音箱','lect') as m:
  for s in (-1,1):
   m.box(s*3.714,4.875,2.764,.258,.249,.456,'DeskWhite')
   m.box(s*3.714,4.75,2.787,.236,.013,.396,'Screen')
   for j in range(35):m.box(s*3.714,4.739,2.794+j*.011,.221,.016,.0042,'BoxPale')
   m.box(s*3.714,4.739,2.796,.046,.016,.025,'Steel')
  m.box(-2.741,4.932,2.971,.551,.148,.235,'Steel')
  m.box(-2.741,4.854,2.986,.524,.031,.205,'Shroud')
  segment={'1':'bc','0':'abcdef','2':'abdeg'}
  digits='1002'
  for i in range(4):
   cx=-2.741+(i-1.5)*.113+(1 if i>=2 else -1)*.015
   for k,dx,dz in [('a',0,.071),('b',.039,.036),('c',.039,-.036),('d',0,-.071),('e',-.039,-.036),('f',-.039,.036),('g',0,0)]:
    if k not in segment[digits[i]]:continue
    w,h=(.012,.065) if dx else (.065,.012)
    m.box(cx+dx,4.834,3.088+dz-h/2,w,.006,h,'RedLED')
  for z in [3.051,3.112]:m.box(-2.741,4.827,z,.018,.007,.017,'RedLED')
  m.box(-2.977,4.969,1.125,1.414,.098,1.059,'BinBlue')
  for i in range(10):
   for j in range(6):
    x=-3.594+i*.137;z=1.149+j*.1711
    m.box(x,4.878,z,.129,.063,.127,'DaisBlue')
    m.box(x,4.836,z+.104,.121,.037,.027,'Banner7')
    m.box(x,4.824,z+.031,.051,.021,.039,'DeskIvory')
  for x in (-3.282,-2.598):
   m.box(x,4.963,2.204,.416,.096,.144,'DeskWhite')
   m.box(x,4.908,2.224,.362,.016,.043,'BinBlue')
  m.box(3.098,4.947,1.129,1.297,.061,1.018,'DeskWhite')
  m.box(3.098,4.892,1.149,1.236,.063,.981,'WallFelt')
  for j in [-1,0,1]:
   x=3.113+j*.32;z=1.412+j*.07
   m.box(x,4.849,z,.241,.031,.297,'DeskWhite')
   for k in range(8):m.box(x,4.83,z+.251-k*.027,.18,.009,.011,'Steel' if k else 'Seat')
  m.box(-3.952,4.932,2.741,.097,.243,.13,'BoxPale')
  m.orb(-3.952,4.764,2.662,.084,.078,.057,'DeskWhite',14,9)
  m.rod((-3.952,4.731,2.639),(-3.937,4.681,2.614),.021,'Shroud',10,caps=True)
def ceiling():
 H=3.52
 with Mesh('吊顶 · 矿棉板与嵌入灯盘','wall') as m:
  m.box(0,0,H+.028,8.9,10.71,.154,'BoardRail')
  for i in range(14):
   for j in range(17):
    x=(i-6.5)*.6;y=(j-8)*.6
    islight=i in (1,5,9,12) and j in (2,6,10,14)
    m.box(x,y,H,.589,.589,.033,'DeskIvory' if islight else 'DeskWhite')
    if islight:
     m.box(x,y,H-.009,.542,.541,.016,'CeilingPanel')
     lamp('嵌灯',x,y,H-.062,21.31,(1.,.954,.883),.151,(0,0,-1),.581)
  for s in [-1,1]:
   y=2.683*s
   m.box(.006,y,3.436,.881,.877,.137,'BoxPale')
   m.box(0.,y,3.413,.493,.498,.039,'ClassTrim')
   for i in range(16):
    m.box(.0,y-.229+i*.031,3.399,.467,.012,.018,'ClassGroove')
   for a in [0,90,180,270]:
    m.box(*at(0,y,a,0,.332),3.426,.616,.069,.015,'GymBlack',a)
    m.box(*at(0,y,a,0,.335),3.419,.617,.029,.014,'FloorSkirt',a)
  x=.98;y=1.395
  m.box(x,y,3.476,.238,.188,.061,'DeskWhite')
  m.pillar(x,y,3.127,.039,.367,'Silver',15)
  m.box(x,y,3.088,.381,.232,.064,'Nickel')
  m.box(x,y,2.989,.432,.294,.131,'DeskWhite')
  m.box(x-.099,y-.099,2.974,.173,.119,.042,'Screen')
  m.rod((x+.102,y+.129,3.031),(x+.102,y+.17,3.031),.047,'Steel',16,caps=True)
  m.rod((x+.102,y+.171,3.031),(x+.102,y+.18,3.031),.039,'GlassDark',16,caps=True)
  for j in range(13):m.box(x-.18+j*.022,y-.149,3.013,.012,.011,.079,'ShadowVent')
  for t in [-1,1]:
   for u in (-.131,.131):m.pillar(x+u,y+t*.081,2.964,.013,.039,'Tyre',8)
def shell():
 with Mesh('地面与浅木条吸声墙','wall') as m:
  m.box(0,0,-.19,8.7,10.48,.19,'Terrazzo')
  for s in [-1,1]:
   m.box(0,5.169*s,-.14,8.625,.18,3.921,'BeigeWood')
   for i in range(268):
    x=(i-133.5)*.0319
    m.box(x,5.064*s,.087,.026,.032,3.478,'ClassTrim')
    m.box(x-.0148,5.076*s,.087,.004,.017,3.47,'ClassGroove')
   m.box(0,5.031*s,.0,8.516,.049,.117,'FloorSkirt')
   m.box(0,5.045*s,3.435,8.511,.071,.111,'BeigeWood')
   m.box(4.159*s,0,.0,.056,10.181,.111,'FloorSkirt')
   blocker('CLS-S',0,s*5.134,0,8.418,.159,3.57)
   blocker('CLS-W',4.261*s,0,0,.116,10.159,3.57)
  m.box(4.267,0,-.15,.154,10.485,3.916,'DeskIvory')
  for y in [-4.104,4.132]:
   m.box(4.137,y,.0,.148,1.468,2.474,'FloorSkirt')
   for t in [-1,1]:
    m.box(4.12,y+t*.346,.02,.156,.673,2.306,'DeskWhite')
    m.box(4.021,y+t*.336,1.232,.063,.426,.808,'GlassDark')
    m.box(3.973,y+t*.09,.981,.055,.058,.277,'Nickel')
    m.box(4.029,y+t*.346,.043,.051,.68,.104,'Silver')
   m.box(4.12,y,2.592,.196,.416,.122,'Banner8')
   m.box(4.00,y,2.623,.047,.261,.041,'ExitLight')
  m.box(-4.29,0,-.14,.167,10.373,1.069,'DeskIvory')
  m.box(-4.29,0,3.074,.179,10.373,.619,'DeskIvory')
  m.box(-4.19,0,.859,.277,10.32,.094,'DeskWhite')
  m.box(-4.433,0,.862,.043,10.298,2.3,'ArenaWin')
  for k in range(5):
   Y=2.032*(k-2)
   for t in (-1,1):
    if k==0 or t>0:m.box(-4.246,Y+t*1.016,.926,.178,.153,2.186,'DeskWhite')
   m.box(-4.241,Y,.941,.06,.066,2.168,'Nickel')
   m.box(-4.261,Y,2.417,.036,2.01,.059,'Nickel')
   m.box(-4.261,Y,.937,.02,1.96,2.157,'ClearStudy')
  # Closely folded curtains on the reference side. Upper folds are tied to the track.
  m.rod((-3.947,-5.021,3.412),(-3.947,5.014,3.412),.021,'Nickel')
  for k,(l,r) in enumerate([(-5.032,-3.602),(-2.145,-1.457),(-.441,.737),(1.739,2.229),(3.112,5.021)]):
   N=int((r-l)*92)
   def p(i,j):
    u=i/N;v=j/12
    return (-3.95+.058*sin(u*pi*round((r-l)*13)+k)+.027*cos(14*u+2.29*v)-.067*(1-v)*sin(5.4*v),(l+(r-l)*u)+.033*sin(9.14*u)*(1-v),.227+(3.403-.227)*v+.021*cos(30*u)*(1-v))
   for i in range(N):
    for j in range(12):m.face('ClassCurtain',p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1))
   for yy in evenly(l,r,max(3,int((r-l)/.132))):m.pillar(-3.937,yy,3.362,.019,.079,'Silver',7)
  for y in [-3.42,-.938,1.234,3.536]:lamp('窗侧 · 日光',-4.007,y,1.963,24.28,(.83,.89,1),.19,(1,0,-.221),1.422)
def main():
 start('classroom.nau')
 catalog('CLS-Sample','教室 · 无门牌样间','class',1023,1177,0,8.4,10.2,3.52,0,1,'C','按加拍第 12 张设计的通用教学场景。桌椅数量与整体平面为建议值，不对应具体房间。')
 shell();ceiling();lectern();seats()
 done('classroom_index.json')
if __name__=='__main__':main()
