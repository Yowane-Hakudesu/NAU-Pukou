"""南区研修庭院。轴线、天井和主屋顶参考公开影像，入口构造依据补拍图 3。
The north-facing entrance is assigned to the double court by roof pattern;
the assignment, heights and flights are working hypotheses, not construction data.
"""
from architecture import *
from terrain import G

def grade():
 # Courtyard sits on a level shelf at the foot of the monumental stair.
 G.patch(*pos(1023,1634.6),69.1,29.3,0,6.262,5.53)
 G.patch(*pos(1023,1654.1),48.1,11.,0,6.372,2.88)
 G.clear(*pos(1022,1635.),73.36,48.)
 G.clear(*pos(1025,1557.),34.,25.12)
 for v in [1619,1624,1634,1640,1649,1656,1659,1661,1664]:
  G.morepoints.append(np.asarray([pos(x,v) for x in range(987,1058,3)]))

def glass_gable(m,x,y,z,w,h,n):
 # Deep jambs and the continuous dark mullion grid behind the canopy
 m.box(x,y,z,w,.51,h,'GlassDark')
 C=w/n
 for j in range(n):
  for k,(lo,hi) in enumerate([(0,3.24),(3.24,4.468),(4.468,h)]):
   X=x+(j-(n-1)/2)*C
   plate(m,X,y-.279,z+lo,C-.055,hi-lo-.037,'RoomBlue' if k==1 and j%4 else 'Glass')
 for j in range(n+1):m.box(x+C*(j-n/2),y-.303,z,.076,.104,h,'Alu')
 for r in (.13,2.83,3.18,4.45,h-.119):m.box(x,y-.3,z+r,w,.124,.095,'Alu')
 for i in [-1,1]:
  m.box(x+5.77*i,y-.607,z,.22,.757,3.884,'Steel')
  m.box(x+5.764*i,y-1.003,z,.259,.039,3.926,'Nickel')
  for j in [-1,1]:
   m.box(x+i*1.184+j*2.36,y-.62,z,.11,.27,2.79,'Steel')
   for q in [-1,1]:
    X=x+i*1.184+j*2.36+q*.132
    m.rod((X,y-.873,z+.81),(X,y-.873,z+1.77),.019,'Silver')
    for z1 in [.831,1.74]:m.rod((X,y-.876,z+z1),(X,y-.663,z+z1),.02,'Silver')
 m.box(x,y-.635,z+3.737,11.73,.781,.266,'Steel')
 m.box(x,y-1.034,z+3.762,11.786,.041,.203,'Nickel')
 m.box(x,y-.72,z+2.727,11.591,.11,.16,'Steel')
def ramp_side(m,x,y,z,run,w,h):
 # Stepped masonry balustrade, with four mitred caps and a thin dark drip course
 for k in range(2):
  y0=y-k*(run+1.477)
  za=z-k*h
  m.beam((x,y0,za+.42),(x,y0-run,za-h+.42),w,1.27,'Portal')
  m.beam((x,y0,za+.841),(x,y0-run,za-h+.841),w+.055,.074,'StoneBorder')
  m.beam((x,y0,za+1.034),(x,y0-run,za-h+1.034),w+.097,.186,'Deyi')
  for j in range(12):
   m.box(x,y0-(j+.5)*run/12,-.07,w-.02,run/12+.02,za-h*(j+1)/12+.54,'Portal')
  m.box(x,y0-run-.728,-.063,w,1.499,za-h+.974,'Portal')
  m.box(x,y0-run-.737,za-h+.872,w+.04,1.527,.081,'StoneBorder')
  m.box(x,y0-run-.738,za-h+.949,w+.109,1.523,.181,'Deyi')
 m.box(x,y+.693,-.06,w,1.476,z+1.,'Portal')
 m.box(x,y+.698,z+.93,w+.08,1.47,.195,'Deyi')
def entrance(f):
 # The origin lies at the lobby, level of the paved court. Local -Y faces the approach.
 H=3.39;Y=-4.23;A=3.617;run=2*A+1.477
 with Mesh('干教院 · 入口、台阶和绿篱','admin',f,code='A-12') as m:
  m.box(0,-1.916,-.11,26.812,4.734,H+.094,'Portal')
  m.box(0,-2.073,H-.123,25.491,4.299,.127,'Paver')
  for k in range(2):
   za=H-k*H*.5
   y=Y-(A+1.477)*k
   for j in range(11):
    d=A/11;X=y-(j+.5)*d;top=za-(j+1)*H/22
    m.box(0,X,-.19,20.722,d+.009,top+.188,'MusicStone')
    m.box(0,X,top-.051,20.724,d+.012,.051,'Paver')
    for off in [.023,.046,.069]:
     m.box(0,X-d/2+off,top+.001,20.716,.009,.003,'StoneBorder')
    for side in (-1,1):
     if j in [0,9]:m.box(side*8.317,X-d/2-.006,top-.103,.34,.011,.082,'ParcelBlue')
   if k==0:m.box(0,y-A-.739,-.16,20.82,1.499,za-H/2+.158,'Paver')
  for s in [-1,1]:
   for x,width in [(5.329,.433),(10.372,.473),(13.018,.564)]:
    ramp_side(m,x*s,Y,H,A,width,H/2)
    blocker('A-12',x*s,-8.37,0,width,11.52,1.02,parent=f)
   # Clipped sloping hedge and group of three taller shrubs
   for k in range(28):
    t=(k+.5)/28;y=Y-t*run;zz=H*(1.-t)
    m.box(11.709*s,y,-.19,2.39,run/28+.062,zz+.55,'Earth')
    instance('topiary',11.698*s,y,zz+.171,(1.229,.593,.561),0,group='plants/干教院',parent=f)
   m.box(11.749*s,Y-run-.644,-.147,2.86,1.411,.895,'Portal')
   m.box(11.749*s,Y-run-.677,.71,2.975,1.486,.132,'Deyi')
   m.box(16.723*s,-6.185,-.122,6.991,10.781,.561,'Portal')
   m.box(16.723*s,-6.185,.441,6.734,10.583,.036,'Clover')
   for j,(a,b,c) in enumerate([(15.458,-9.564,3.83),(18.353,-8.87,4.19),(15.296,-4.78,3.513),(18.416,-4.7,3.19)]):
    instance('tree_B' if j%2 else 'garden',a*s,b,.417,(5.05,5.17,c+.39),parent=f,group='plants/干教院')
   for j in range(3):
    instance('topiary',s*(14.861+j*2.12),-9.711,.419,(1.85,1.711,1.42),0,parent=f,group='plants/干教院')
   for j in range(6):
    instance('topiary',s*(22.12+j*2.62),-1.32,.13,(1.716,1.422,1.177),0,parent=f,group='plants/干教院')
  m.box(0,-25.48,-.565,57.77,26.212,.564,'Paver')
  m.box(0,-6.911,-.56,66.7,11.922,.551,'Paver')
  for i in range(7):
   for s in (-1,1):
    m.box(0,-14.637-3.836*i+s*.091,.0007,55.142,.061,.005,'StoneBorder')
  for s in [-1,1]:
   for x0 in [8.5,21.68]:
    m.box(s*x0,-25.509,.006,.118,26.026,.006,'Portal')
   for j in range(3):
    X=24.767*s;yy=-17.548-7.225*j
    m.box(X,yy,-.119,4.63,5.655,.4,'Council')
    m.box(X,yy,.269,4.43,5.481,.021,'Clover')
    instance('tree_B',X,yy,.064,8.+j*.97,group='plants/干教院',parent=f)
    for k in [1,-1]:instance('topiary',X+k*1.12,yy-1.783,.171,(1.16,1.117,.671),0,group='plants/干教院',parent=f)
  glass_gable(m,0,0,H,18.756,6.463,16)
  m.box(0,-.079,9.835,19.39,.689,3.327,'Council')
  label('审计干部教育学院',0,-.489,11.292,1.637,'Ink',parent=f,group='admin',script=True,stretch=1.046)
  for s in [-1,1]:
   m.box(11.07*s,-1.642,.271,3.611,5.321,16.011,'Council')
   m.box(11.78*s,-4.302,.23,.14,.079,15.912,'StoneBorder')
   m.box(11.87*s,-4.411,.246,1.277,.261,15.949,'Deyi')
   m.box(12.561*s,-2.956,.063,1.163,3.072,16.135,'Deyi')
   blocker('A-12',11.03*s,-1.616,0,3.615,5.29,16.11,parent=f)
   m.box(8.669*s,-.457,H,.81,.132,2.284,'InkMarble')
   instance('shrubC',8.042*s,-1.01,H-.08,1.36,group='plants/干教院',parent=f)
   for j in range(2):
    m.box(11.094*s,-4.349-j*.021,5.866+j*.027,.939-j*.072,.055,.697-j*.059,'Golden' if not j else 'MutedGold')
   for z in [.671,2.1,3.12]:
    m.box(11.567*s,-4.349,4.691+z*.54,.044,.073,.044,'Nickel')
  # White coffer ribs, individual laminated panes, rain staining and the projecting drip moulding
  Z=13.341
  for x in evenly(-12.814,12.814,16):
   m.box(x,-5.433,Z,.224,11.29,.68,'Lime')
   m.box(x,-5.433,Z+.687,.11,11.293,.104,'Steel')
  for y in evenly(-10.97,.108,7):
   m.box(0,y,Z+.025,25.811,.217,.659,'Lime')
   m.box(0,y,Z+.699,25.826,.108,.096,'Steel')
  for x in evenly(-12.014,12.014,15):
   for j in range(7):
    y=-10.18+1.58257*j
    outside=abs(x)>11.57 or j in [0,6]
    m.box(x,y,Z+(.156 if outside else .787),1.594,1.581,.067,'Cap' if outside else 'ClearStudy')
  for s in [-1,1]:
   for off,d,ht,ma in [(0,.21,.67,'Lime'),(-.113,.27,.106,'Cap'),(-.222,.195,.066,'Edge')]:
    if s>0:m.box(0,-11.112,Z+off,26.132,d,ht,ma)
    m.box(s*12.991,-5.427,Z+off,d,11.333,ht,ma)
  for i in (-8,-4,0,4,8):
   m.pillar(i,-4.641,Z-.11,.132,.192,'Zinc',12)
   m.pillar(i,-4.641,Z-.137,.095,.048,'Ceiling',12)
   if i%8==0:lamp('干教院 · 雨篷',i,-4.648,Z-.17,191,(1,.791,.557),.707,(0,0,-1),2.44,f)
  m.box(0,-.3,13.11,20.,.415,3.446,'Deyi')
  m.box(0,-4.388,16.327,26.423,.317,.26,'Lime')
  m.box(0,-2.126,16.452,26.67,4.84,.216,'Cap')


def build():
 with site('A-11','研修中轴 · 北庭','admin',1023.4,1504.1,9.14,49.3,84.3,23.801,0,'3–5','C','院落与台阶方向来自公开影像，楼名待核。') as m:
  pad(m,48,85,'Paver',3.49)
  for s in (-1,1):
   hall(m,1.45+9.04*s,27.41,25.617,7.798,3,4.06,'civic','Deyi','hip',90,ends=False)
   hall(m,-2.+15.58*s,-23.42,36.54,8.017,4,4.11,'civic','Deyi','hip',90,ends=False)
  hall(m,1.45,37.66,23.54,8.735,3,4.064,'school','Council','hip')
  hall(m,-2.12,5.33,35.41,17.485,5,4.16,'civic','Council','steep')
  hall(m,-2.12,-38.729,35.559,8.333,4,4.052,'civic','Deyi','hip')
  m.box(-2.85,-18.96,.031,24.73,32.616,.061,'MusicStone')
  m.box(-2.85,-18.96,13.621,24.773,32.616,.152,'GlazeAtrium')
  for u in evenly(-14.98,9.411,7):m.box(u,-18.96,13.749,.144,32.608,.252,'Silver')
  for v in evenly(-34.119,-3.71,9):m.box(-2.85,v,13.749,24.77,.145,.261,'Silver')
  m.box(-2.821,-19.01,13.452,24.74,32.539,.228,'Cap')
  portico(m,.53,-42.82,12.641,8.734,'',wide=False)
  for s in (-1,1):stair_tower(m,18.13*s-1.361,5.29,6.16,10.701,19.21,mat='Deyi',crest=False)
  for i in range(17):
   m.box(4.19,-45.85-i*.665,-2.66,13.445,.699,2.673-.108*i,'MusicStone')
  for s in [-1,1]:
   m.beam((4.19+s*6.631,-45.52,.61),(4.19+s*6.631,-56.835,-1.138),.411,1.756,'Deyi')
   m.beam((4.19+s*6.631,-45.52,1.52),(4.19+s*6.631,-56.835,-.228),.54,.167,'Cap')
 with site('A-12','审计干部教育学院 · 双庭','admin',1019.2,1689.2,8.07,108.15,61.87,24.6,0,'4–5','B','北入口造型按补拍图 3 和影像双庭雨棚拟合。朝向、门厅在组团内的归属与标高需核实。') as m:
  m.box(0,-5.79,-.91,113.9,54.12,.858,'StoneBorder')
  m.box(0,-5.9,-.059,113.891,54.3,.088,'Paver')
  hall(m,-4.81,-.907,38.61,36.632,5,4.07,'civic','Deyi','steep')
  for s in [-1,1]:
   X=-32.39 if s<0 else 32.09
   hall(m,49.284*s,-.236,44.566,9.415,4,3.951,'civic','Deyi','hip',90,ends=False)
   for t in [-1,1]:
    a=180 if t>0 else 0
    w=38.49
    hall(m,X,17.31*t-.34,w,9.11,4,3.943,'glass','Council','hip',a,ends=False)
    for i in range(14):
     x=X+(i-6.5)*2.847
     m.box(x,22.106*t-.34,.14,.572,.934,15.593,'Deyi')
     m.box(x,22.51*t-.34,4.29,.669,.364,11.35,'Council')
    for z1 in (4.249,8.146,12.11,15.938):
     m.box(X,22.121*t-.34,z1,w+.421,.884,.244,'Deyi')
   m.box(X,-.121,.04,24.8,24.273,.167,'Clover')
   for j in [-1,0,1]:
    m.box(X,-.311+j*6.37,.188,23.32,1.831,.101,'Concrete')
    instance('garden',X+s*(5.22+j*1.214),2.907+j*6.346,.201,7.87+j*.66,parent=m.frame)
   m.box(30.01*s,22.806,-1.998,48.47,4.073,2.021,'Paver')
  hall(m,3.52,-22.241,26.916,9.23,3,4.891,'civic','Deyi','flat')
  portico(m,3.52,-26.74,23.,11.61,'',wide=True)
  for x1 in evenly(-8.61,15.65,14):m.box(x1,-30.074,11.92,.135,7.14,.35,'Cap')
  m.box(3.52,-30.074,12.281,24.328,7.146,.119,'Skyglass')
  for y1 in evenly(-33.671,-26.491,5):m.box(3.52,y1,12.37,24.467,.147,.087,'Silver')
  x0=3.574;y0=26.7
  # Recessed block behind the entrance. No generic bay windows crossing the lettering.
  envelope(m,x0,20.571,-.317,25.916,11.128,15.224,'Deyi')
  entrance(frame(None,x0,y0,-1.637,180,m.frame))

