"""South computer labs, open reading spaces and the two pairs of PE rooms."""
from jclass import W,L,H,partition,ceiling,platform
from kit import *
from repeat import instantiate
def floor(g):
 g.box(0,0,-.205,2*W-.023,2*L,.205,'Terrazzo',solid='slab')
def labs(n):
 # The smaller seminar labs use distributed work surfaces with ample
 # space for instruction. Capacity includes student terminals only.
 small=n<90
 cols=6 if small else 12
 rows=math.ceil(n/cols)
 pitch=1.178 if small else .851
 # Keep the instructor station free. Any terminals beyond the first
 # nine banks sit in short banks flanking the lectern, not in the egress.
 if not small and rows==10:
  extra=n-108
  for s in [-1,1]:
   count=(extra+(s>0))//2
   if count:yield s*3.939,3.594,.643,count
  n-=extra;rows-=1
 a=2.743 if rows>=9 else 2.906
 if rows<5:a=1.811
 fringe=cols*rows-n
 for i in range(rows):
  y=a-i*pitch
  count=cols-fringe if i==0 else cols
  numbers=[0,0,0]
  for j in range(count):numbers[[1,0,2][j%3]]+=1
  for j,c in enumerate(numbers):
   if not c:continue
   mw=.81 if small else .643
   x=(-3.939,0.,3.939)[j]
   yield x,y,mw,c
def computer(g,x,y,w,num):
 W=w*num-.011
 def b(u,v,z,d,t,h,k,solid=False,l=1.):g.box(x+u,y+v,z,d,t,h,k,solid=solid,lux=l)
 b(0,0,.728,W,.467,.053,'DeskIvory','desk',1.162)
 b(0,.214,.214,W-.065,.042,.521,'RoomPale','metal')
 for s in [-1,1]:
  b(s*(W*.5-.081),0,0,.071,.432,.731,'Nickel','metal')
  b(s*(W*.5-.075),0,.011,.117,.46,.066,'RoomDark')
 for i in range(num):
  u=(i-.5*(num-1))*w
  # Fixed monitor, metal support and an individual keyboard tray.
  b(u,.144,.873,.502,.048,.305,'Shroud','metal')
  b(u,.137,.785,.077,.075,.126,'Steel')
  b(u,.133,.779,.203,.12,.017,'RoomGrey')
  b(u,.115,.896,.464,.013,.255,'Ink',False,1.196)
  b(u,.106,1.123,.466,.009,.017,'ColdWhite')
  b(u,-.089,.783,.331,.143,.023,'RoomDark')
  b(u+.224,-.078,.782,.056,.091,.033,'Shroud')
  # Chair seat, rear and paired skids. The back follows the slight rake.
  b(u,-.413,.43,.43,.352,.041,'RoomBlue','seat')
  b(u,-.591,.489,.413,.04,.334,'RoomPale','seat')
  b(u,-.589,.808,.416,.057,.045,'Steel')
  for s in [-1.,1.]:
   b(u+s*.165,-.414,0,.032,.315,.444,'Nickel','metal')
def labpc(p,places):
 g=Geo('jn_labs')
 floor(g);partition(g);ceiling(g)
 # Desk and lecture surfaces for the instructor station.
 platform(g,art('classroom'))
 g.floorlight('n2_jx_lab',0,(-W,-L,W,L),'terrazzo',512,512,9,1.18,'Terrazzo')
 instantiate(g,p,[spot for sites in places.values()for spot in sites],ao=7)
 for n,spots in places.items():
  f=Geo('jn_pc'+str(n))
  assert sum(v[3] for v in labs(n))==n
  for v in labs(n):computer(f,*v)
  instantiate(f,p,spots,ao=5,fade=1576)
def waiting(g):
 for i in range(3):
  for j in range(2):
   x=(j-.5)*4.917;y=(i-1)*3.32
   g.box(x,y,.716,2.544,1.179,.077,'Maple',solid='wood')
   for s in [-1.,1.]:
    g.box(x+s*1.061,y,0,.077,1.056,.719,'DeskWhite',solid='metal')
    g.box(x,y+s*.881,.372,2.41,.371,.084,'BeigeWood',solid='seat')
    for sx in [-1.,1.]:g.box(x+sx*.919,y+s*.881,0,.089,.334,.374,'Zinc',solid='metal')
    for e in [-1,1]:
     g.box(x+e*.657,y+s*.296,.796,.254,.186,.021,'Page',yaw=e*s*12,solid=False)
   g.box(x,y,.796,2.438,.071,.317,'Nickel',solid='metal')
   g.box(x,y,1.119,2.39,.113,.047,'ColdWhite',solid=False)
   if i==0 and j==0:
    for k in range(4):g.box(x-1.018,y+.277,.799+k*.037,.194,.243,.036,'Book'+str(k*2),k*13,'wood')
 g.sign([0,6.255,2.41],'自 习 区',2.23,.604,0,'Ink',font='kai')
 g.sign([0,6.254,1.846],'STUDY    AREA',2.486,.185,0,'Ink',font='latin')
def paddles(g):
 for x in [-2.438,2.438]:
  for y in [-2.732,2.732]:
   g.box(x,y,.703,1.525,2.74,.057,'CourtBlue',solid='wood',lux=1.113)
   for s in [-1.,1.]:
    g.box(x+s*.742,y,.758,.028,2.735,.003,'Snow',solid=False)
    g.box(x,y+s*1.346,.759,1.497,.029,.003,'Snow',solid=False)
    g.box(x+s*.846,y,.717,.042,.048,.216,'Steel',solid='metal')
    for t in [-1.,1.]:
     g.box(x+.602*s,y+t*1.005,.011,.062,.068,.697,'Steel',solid='metal')
     g.box(x+.602*s,y+t*.928,.116,.064,.275,.058,'Zinc',solid=False)
     g.beam([x+.602*s,y+.957*t,.131],[x+.602*s,y+.103*t,.684],.047,.056,'RoomBlue',solid='metal')
   g.box(x,y,.759,.013,2.641,.003,'Snow',solid=False)
   g.box(x,y,.769,1.677,.013,.147,'RoomDark',solid='metal')
   g.box(x,y,.911,1.694,.022,.012,'Snow',solid=False)
   g.pole(x-.22,y-.914,.765,.077,.012,'EventRed',14,False)
   g.box(x-.232,y-1.027,.765,.037,.131,.015,'Maple',solid=False)
 g.sign([0,6.254,2.824],'乒 乓 房',2.366,.517,0,'Ink',font='kai')
def tumbling(g,front=False):
 for i in range(6):
  s=(-1 if i%2 else 1)
  x=(i//2-1)*2.143
  y=2.603*s
  g.box(x,y,.005,1.845,3.771,.094,'SeatBlue',solid='cloth')
  for e in [-1,1]:
   g.box(x+e*.854,y,.098,.055,3.637,.003,'Snow',solid=False)
   g.box(x,y+e*1.794,.099,1.755,.055,.003,'Snow',solid=False)
 for k in range(7):
  x=(k-3)*1.422
  side=-1 if front else 1
  g.box(x,side*6.233,.119,1.403,.091,2.303,'Zinc',solid='glass')
  g.box(x,side*6.181,.165,1.317,.036,2.212,'CarSilver',solid=False)
 for h in [1.071,.849]:
  g.rod([-5.197,side*5.968,h],[3.452,side*5.968,h],.031,'Maple',9,'wood')
 for x in np.linspace(-4.951,3.275,6):
  g.box(x,side*5.968,0,.049,.051,1.107,'Steel',solid='metal')
  g.box(x,side*5.968,0,.157,.345,.057,'Zinc',solid=False)
 g.sign([0,side*6.203,2.876],'体 操 房',2.366,.509,180 if front else 0,'Ink',font='kai')
def room(p,key,sites):
 g=Geo('jn_space_'+key.lower())
 floor(g);partition(g,key=='GS');ceiling(g)
 if key=='GS':tumbling(g,True)
 else:{'R':waiting,'T':paddles,'G':tumbling}[key](g)
 g.floorlight('n2_jx_'+g.tag,0,(-W,-L,W,L),'pine'if key!='R'else'terrazzo',512,512,11,1.12,'Terrazzo')
 instantiate(g,p,sites,ao=10)
