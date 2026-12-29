"""Windowed Jingxiu lecture rooms based on the user's photo at 10:06.
The seats are fixed, ganged into banks, with a short rise between tiers.
The last two steps return to ground before the rear fire door."""
from kit import *
from repeat import instantiate
W=5.731
PITCH=12.806
L=PITCH*.5
YDOOR=5.175
H=4.16

# North rooms are grouped by the capacity listed by the Academic Office.
# Half-desks are included at the ends of banks where a row has an odd count.
def layout(n):
 large=n in (170,174)
 rows=11 if large else (9 if n==88 else 10)
 pitch=.765 if large else .832
 back=-4.089
 if large:groups=[(-4.177,4),(0.,8),(4.177,4)]
 else:groups=[(-4.235,4),(0.,4),(3.662,2)]
 excess=rows*(16 if large else 10)-n
 assert 0<=excess<=8
 for i in range(rows):
  y=back+(rows-1-i)*pitch;z=.079*(i//3)
  for j,(c,count) in enumerate(groups):
   w=.482 if large else .54
   for k in range(count//2):
    if j==2 and i<excess//2 and k==count//2-1:continue
    yield i,j,k,c+(2*k+1-count*.5)*w,y,z,2*w-.004
def row(i):return -4.089+(10-i)*.765
def zrow(i):return .079*(i//3)
def tier(g):
 # A shallow stepped central floor. A level return at both doors spares
 # NPCs a sloping threshold. Keep every vertical change under 7 HU.
 a=-L;b=L
 for y,h in [(-5.502,0.),(-5.248,.079),(-4.993,.158),(-2.811,.237),(-.443,.158),(1.817,.079),(L,0.)]:
  g.box(0,(a+y)*.5,-.205,2*W-.023,y-a,.205+h,'Terrazzo',solid='slab')
  a=y
def partition(g,extra=False):
 for s in (-1.,1.):
  y=(L-.055)*s
  if extra and s>0:
   gap=1.626
   # Ground-floor studio opens onto the west plaza below the bridge.
   for e in [-1.,1.]:
    g.box(e*(W+gap)*.5,y,0,W-gap,.11,H-.204,'IvoryGable',solid='wall')
   g.door(0,y,0,3.064,2.68,180,'RoomDark',1.,True)
   g.pane(0,y,2.781,3.26,.81)
   g.box(0,y,3.569,3.256,.173,.394,'IvoryGable')
   g.box(0,y,2.643,3.271,.172,.171,'Steel')
   g.box(0,y,2.796,.078,.147,.774,'Steel',solid=False)
   continue
  g.box(0,y,0,2*W,.11,H-.204,'BeigeWood',solid='wall')
  g.box(0,(L-.142)*s,0,2*W-.111,.067,.123,'FloorSkirt',solid=False)
  g.box(0,(L-.148)*s,3.584,2*W-.111,.079,.072,'BeigeWood',solid=False)
  for i,x in enumerate(np.linspace(-5.621,5.621,163)):
   # Dark joint in the full-height oak acoustic panels.
   w=.0091 if i%4 else .0142
   ys=(L-.1185)*s
   v=[[x-w*.5,ys,.121],[x+w*.5,ys,.121],[x+w*.5,ys,3.581],[x-w*.5,ys,3.581]]
   g.face(v[::int(s)],'ClassGroove',False,.817)
 # Both casements look through the building, including the courtyard side.
 for s,start,end in [(-1.,-6.14,6.14),(1.,-3.883,3.883)]:
  x=s*(W-.122)
  for z,h,key in [(0,.903,'DeskIvory'),(3.211,.744,'DeskIvory')]:
   g.box(x,0,z,.245,end-start,h,key)
  g.pane(x+.029*s,0,.903,end-start,2.308,90.*s,'glass','cg_window' if s<0 else 'cg_inner')
  for z in (.876,1.486,2.866,3.168):
   g.box(x,0,z,.279,end-start,.067,'RoomDark',solid=False)
  n=8 if s<0 else 5
  for i in range(n+1):
   y=start+i*(end-start)/n
   g.box(x,y,.914,.235,.078 if i%2 else .094,2.293,'RoomDark',solid=False)
  g.box(x-s*.031,0,.84,.343,end-start,.043,'Portal',solid=False)
  g.box(x-s*.116,0,0,.047,end-start,.091,'FloorSkirt',solid=False)
  for y in (start,end):
   g.box(x,y+math.copysign(.146,y),0,.285,.292,3.946,'DeskIvory')
  g.box(x-s*.333,0,3.41,.089,end-start+.166,.076,'Nickel',solid=False)
  pos=[-5.933,-3.044,.218,3.191,5.879] if s<0 else [-3.625,-.62,3.644]
  for j,y in enumerate(pos):
   extent=.317 if j%2 else .502
   u=np.linspace(-.5,.5,17);freq=4.841
   # Gathered drapes, wider pleats towards the sill and visible hems.
   def curtain(z,t):
    return np.stack([x-s*(.315+.08*np.sin(u*freq*2*pi+t)+.019*t),y+u*(extent+.071*t),u*0+z],1)
   layers=[curtain(z,t)for z,t in [(3.469,0),(1.677,.64),(.722,1.13)]]
   for upper,lower in zip(layers,layers[1:]):
    for k in range(len(u)-1):
     v=[lower[k],lower[k+1],upper[k+1],upper[k]]
     g.face(v,'ClassCurtain',False,1.09)
     g.face(v[::-1],'ClassCurtain')
   g.box(x-s*.301,y,.731,.14,extent+.04,2.69,None,solid='cloth')
 # Open doors with a transparent upper slit. Both swing onto the gallery.
 for s in [-1,1]:
  x=W-.115;y=YDOOR*s
  g.box(x,s*6.196,0,.258,.258,3.951,'DeskIvory')
  g.box(x,s*4.143,0,.256,.208,3.951,'DeskIvory')
  g.box(x,y,2.466,.252,1.778,1.481,'DeskIvory')
  g.door(x,y,0,1.644,2.429,90,'RoomDark',1.,False)
  g.box(x-.127,y,2.58,.077,.511,.235,'ExitLight',solid='metal')
  g.sign((x-.178,y,2.691),'安全出口',.43,.11,-90,'Snow')
def ceiling(g):
 # Use a continuous white soffit behind all ceiling seams, so a line can
 # never reveal the upper storey's floor or the skyline from below.
 g.box(0,0,3.575,2*W-.147,2*L-.194,.371,'CeilingPanel',solid='frame',lux=.819)
 for y in np.arange(-5.998,6.081,.606):g.box(0,y,3.559,11.185,.011,.016,'Portal',solid=False,lux=1.126)
 for x in np.arange(-5.415,5.46,.602):g.box(x,0,3.558,.011,12.36,.014,'Portal',solid=False,lux=1.126)
 for y in [-5.012,-2.68,-.196,2.11,4.661]:
  for x in [-3.872,-1.736,1.642,3.804]:
   g.box(x,y,3.511,.384,1.224,.044,'Alu',solid=False)
   for s in [-1,1]:g.box(x+.086*s,y,3.491,.113,1.167,.023,'BrightStrip',solid=False)
 for y in [-3.983,.623]:
  g.box(0,y,3.458,.927,.959,.118,'DeskIvory',solid='metal')
  g.box(0,y,3.446,.748,.767,.015,'ShadowVent',solid=False)
  g.box(0,y,3.437,.603,.622,.012,'DeskIvory',solid=False)
 for x,y in [(-.911,-4.833),(.226,-1.343),(-.911,1.766),(4.61,5.596),(-4.794,5.59)]:
  g.pole(x,y,3.49,.074,.087,'DeskWhite',10,False)
  g.pole(x,y,3.426,.039,.068,'GymBlack',9,False,.068)
 g.pole(0,2.581,3.221,.043,.32,'GymBlack',9,False)
 g.box(0,2.581,3.164,.41,.282,.15,'GymBlack',solid='metal')
 g.rod([.112,2.706,3.24],[.112,2.747,3.24],.052,'RoomBlue',12,False)
def platform(g,w):
 # At the front wall there are two pairs of sliding chalkboards. The
 # rails have distinct depths. No emissive white screen hides this one.
 Y=6.139
 g.box(0,Y+.046,.847,4.526,.167,2.428,'BoardRail',solid='metal')
 for s in [-1.,1.]:
  x=s*1.115
  for k in [0,1]:
   z=.941+1.107*k
   g.box(x,Y-.061-k*.025,z,2.181,.079,1.092,'Chalk',solid=False,lux=1.22 if k else 1.044)
   g.box(x,Y-.116-k*.025,z,2.182,.036,.019,'Silver',solid=False)
  g.box(s*2.235,Y-.036,.883,.043,.241,2.374,'Alu',solid=False)
  g.box(x,Y-.139,3.102,2.183,.082,.069,'Alu',solid=False)
  g.box(x,Y-.211,3.169,2.163,.066,.066,'BrightStrip',solid=False)
 g.box(0,Y-.138,.918,.041,.057,2.271,'Alu',solid=False)
 g.box(0,Y-.12,.844,4.548,.362,.067,'Silver',solid='metal')
 g.box(-1.653,Y-.223,.909,.216,.138,.063,'BeigeWood',solid='wood')
 for i in range(3):g.box(-1.439+.107*i,Y-.242,.909,.084,.023,.022,'DeskWhite',solid=False)
 # Multimedia lectern from the original room, moved to the centreline.
 t,k,u=w.tris(w.a.objects[3],False)
 g.add(t+[1.115,1.466,0],k)
 for q in [(-1.078,3.621,.005,1.873,.842,1.006),(-.878,3.621,1.005,.82,.21,.415),(-1.729,3.747,1.013,.197,.45,.49),(-.445,4.001,1.014,.116,.221,.37)]:
  g.box(*(np.array(q[:3])+[1.115,1.466,0]),*q[3:],None,solid='desk')
 # Hung analogue clock and phone pockets. Render the black minute scale
 # and hands directly, so small numerals won't shimmer from the back.
 X=-2.799;Z=2.987
 for r,l,k in [(.249,.151,'RoomBlue'),(.226,.169,'DeskWhite')]:
  g.rod([X,Y+.067,Z],[X,Y-l+.07,Z],r,k,32,k=='RoomBlue')
 for i in range(12):
  u=V(sin(i*pi/6),0,cos(i*pi/6));o=V(X,Y-.112,Z)
  g.beam(o+u*.163,o+u*.195,.012,.014,'Shroud',False)
 for t,r in [(10+6/60,.122),(1.2,.176)]:
  o=V(X,Y-.117,Z)
  g.beam(o,o+V(r*sin(t*pi/6),.0001,r*cos(t*pi/6)),.017,.017,'Shroud',False)
 for i in range(2):
  x=-4.103+.916*i
  g.box(x,Y+.008,.987,.873,.113,1.083,'RoomDark',solid='cloth')
  g.sign([x,Y-.069,2.147],['手机存放','课堂专用'][i],.439,.102,0,'BlueSign')
  for m in range(6):
   g.box(x,Y-.067,1.009+m*.174,.873,.059,.117,'Ink',solid=False)
   for n in range(5):g.sign([x-.348+.174*n,Y-.104,1.069+m*.174],str(i*30+(5-m)*5+n+1).zfill(2),.069,.044,0,'GoldLetter',font='latin')
  for n in range(4):g.box(x-.263+n*.175,Y-.102,.997,.009,.008,1.041,'RoomBlue',solid=False)
 for x in [-4.422,4.414]:
  g.box(x,Y+.023,2.664,.347,.247,.534,'Nickel',solid='metal')
  g.box(x,Y-.114,2.698,.312,.031,.451,'WallFelt',solid=False)
 g.box(3.116,Y+.067,1.093,1.163,.067,.697,'ClassGroove',solid='wood')
 for j in range(4):
  x=2.762+j*.241
  g.box(x,Y+.021,1.231-j*.036,.211,.034,.324,'DeskWhite',solid=False)
  for i in range(5):g.box(x,Y-.001,1.271+i*.044-j*.036,.156,.011,.006,'DeskIvory',solid=False)
 g.box(4.129,Y+.076,1.127,.479,.077,.648,'BlueSign',solid='metal')
 g.sign([4.129,Y+.028,1.599],'教室守则',.362,.078,0,'Snow')
def desks(g,n):
 seats=0
 for i,j,k,x,y,z,width in layout(n):
   seats+=2
   # Tiers are common to all capacities. Seat shoes and the tabletop
   # supports follow the actual stepped surface under their centres.
   z=rise(y)
   g.box(x,y,z+.736,width,.349,.047,'DeskWhite',solid='desk',lux=1.044)
   g.box(x,y+.068,z+.46,width-.076,.057,.251,'Nickel',solid='metal')
   g.box(x,y,z+.609,width-.103,.315,.044,'RoomGrey',solid=False)
   for s in [-1,1]:
    u=x+s*(width*.357)
    g.box(u,y,z,.114,.311,.049,'Steel',solid=False)
    g.box(u,y,z+.009,.076,.125,.731,'Nickel',solid='metal')
    xc=x+s*(width*.249)
    yc=y-.393;dz=rise(yc)
    g.box(xc,yc,dz+.422,width*.461,.312,.049,'DeskIvory',solid='seat')
    sy=yc-.171
    pts=boxpts(xc,sy,dz+.479,width*.451,.048,.363)
    pts[:,1]-=(pts[:,2]-dz-.479)*.127
    g.block(pts,'Nickel',solid='seat',lux=1.124)
    g.box(xc,sy-.044,dz+.837,width*.443,.052,.018,'ClassGroove',solid=False,lux=.92+((i+j)%4)*.063)
    g.beam([u,y,z+.326],[u,sy+.009,dz+.574],.045,.05,'Steel',solid='metal')
    g.pole(x+s*(width*.441),y+.127,z+.782,.012,.003,'RoomDark',6,False)
 assert seats==n
def rise(y):
 return (0. if y>1.817 else .079 if y>-.443 else .158 if y>-2.811 else .237 if y>-4.993 else .158 if y>-5.248 else .079 if y>-5.502 else 0.)
def english(g):
 # A blue paperback and red ballpoint on one back-row desktop.
 x=-3.474;y=-4.11;z=rise(y)+.786
 a=-9.
 def at(i=0,j=0,h=0):return V(x,y,z)+V(i,j,h)@rot(a)
 for h,t,w,d,k in [(0,.004,.221,.287,'BlueSign'),(.003,.019,.216,.282,'Page'),(.022,.004,.221,.287,'BlueSign')]:
  g.box(*at(0,0,h),w,d,t,k,a,False,lux=1.221)
 g.box(*at(),.221,.287,.026,None,a,'wood')
 g.box(*at(-.086,0,.026),.009,.276,.002,'CourtBlue',a,False)
 g.box(*at(-.006,-.065,.027),.149,.002,.003,'ColdWhite',a,False)
 def word(u,v,w,h,s,style='bold'):
  key=g.letters.add(s,'Snow',None,style,89)
  g.stickers.append((T4([at(u+i*w*.5,v+j*h*.5,.029)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]),key))
 word(0,.078,.152,.024,'新视野大学英语')
 word(-.01,.105,.125,.013,'COLLEGE ENGLISH','latin')
 word(.047,-.017,.056,.065,'2','serif')
 g.rod(at(-.046,-.083,.04),at(-.019,.055,.04),.005,'Silver',9,False)
 g.rod(at(-.029,.013,.04),at(-.016,.074,.04),.007,'EventRed',9,False)
 g.rod(at(-.046,-.083,.04),at(-.049,-.104,.04),.005,'RoomDark',7,False,.0009)
def deploy(p,rooms,hero):
 spots=[q for n,sites in rooms.items() for q in sites]
 g=Geo('jn_bay');a=Geo('jn_lec');b=Geo('jn_book')
 tier(g);partition(g);ceiling(g);platform(a,art('classroom'));english(b)
 for j in range(4):
  g.floorlight('n2_jx_room'+str(j),zrow(j*3),(-W,-L,W,L),'terrazzo',512,512,9,1.074,'Terrazzo')
 g.occluders.append(np.concatenate([t for t,k,u in a.chunks]))
 # Individual seat layouts have subtly different contact patterns.
 # Only bake the common desk zone, without a ghost seat in the aisle.
 f=Geo('jn_desk_common')
 for y in [-3.647,-2.213,-.826,.664,2.132]:
  f.box(0,y,rise(y)+.71,1.74,.39,.09,'DeskWhite')
 g.occluders.append(np.concatenate([t for t,k,u in f.chunks]))
 instantiate(g,p,spots,ao=8)
 instantiate(a,p,spots,ao=8,fade=2062)
 instantiate(b,p,[hero],ao=7,fade=936)
 for n,sites in rooms.items():
  f=Geo('jn_desk'+str(n))
  desks(f,n)
  instantiate(f,p,sites,ao=6,fade=1738)
 print('Jingxiu multimedia rooms',len(spots),'seats',sum(n*len(v) for n,v in rooms.items()))
