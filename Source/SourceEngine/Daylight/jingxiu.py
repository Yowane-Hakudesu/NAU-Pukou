"""Five-level Jingxiu teaching wings and the passage from the lakeside.
All this architecture exists in the campus BSP, with no indoor teleport."""
from kit import *
from jxplan import *
from stairwell import Fold
from repeat import instantiate
import jclass,jlabs,jaud,brew
ST=Fold(0,LEN*.5-.48,4.079,12,.306,H)
HALFVOID=(14.887,23.618)
def batch():
 rooms0=defaultdict(list);labs=defaultdict(list);aux=defaultdict(list)
 hero=None
 for w,f,j,n,num,u in rooms():
  loc=spot(u)
  if isinstance(n,int):
   if n>0:
    rooms0[num].append(loc)
    if w==1 and n==101:hero=loc
   else:labs[num].append(loc)
  else:aux['GS'if n=='G' and w<0 else n].append(loc)
 return rooms0,labs,aux,hero
def specials(p):
 classrooms,labs,aux,hero=batch()
 jclass.deploy(p,classrooms,hero)
 jlabs.labpc(p,labs)
 for key in ['G','GS','T','R']:jlabs.room(p,key,aux[key])
 g=unit(1,0,0,'jn_brew')
 brew.cafe(g);g.finish(p,ao=12,limit=8341)
 g=base('jn_street')
 g.anchor+=V(0.,OFFSET-10.451,0.)@(rot(A)*M)
 brew.terrace(g,p)
 g.finish(p,ao=11,fade=3450)
 jaud.instantiate_aud(p)
def doorway_labels(w,g):
 # Room signs face the aisle and identify both doors. All numbers follow
 # the public list. Wayfinding gives the in-game connection to the bridge.
 for i,numbers in enumerate(STUDY[w]):
  for j,n in enumerate(numbers):
   if not n:continue
   v,yaw=cell(j);v[2]=H*i
   if n=='C':
    y=v[1]
    g.box(-INNER+.076,y,2.826,.184,2.105,.482,'WoodSide',solid='metal')
    g.sign([-INNER+.192,y,3.077],'审 咖    SHEN  KA',1.493,.186,90.,'DeskWhite')
    continue
   def q(x,y,h):return v+V(x,y,h)@rot(yaw)
   code=number(w,n)
   for s in [-1.,1.]:
    y=YDOOR*s
    g.box(*q(W+.048,y,2.729),.076,.793,.358,'RoomBlue'if w>0 else'Claret',yaw,'metal')
    g.sign(q(W+.097,y,2.922),code,.601,.196,yaw+90,'Snow',font='latin'if isinstance(n,int)else'bold',size=48)
    if isinstance(n,int):
     ny=s*3.721
     g.box(*q(W+.058,ny,1.231),.068,.466,.762,'DeskWhite',yaw,'metal')
     g.box(*q(W+.097,ny,1.814),.017,.456,.168,'BlueSign',yaw,False)
     g.sign(q(W+.111,ny,1.913),('多媒体教室' if n>0 else '计算机房'),.386,.079,yaw+90,'Snow',size=33)
     g.sign(q(W+.108,ny,1.674),code,.312,.109,yaw+90,'Ink',font='latin',size=38)
     for d in range(5):g.box(*q(W+.101,ny,1.302+.072*d),.011,.364,.019,'Nickel',yaw,False)
   if isinstance(n,int):g.pin('竞秀'+('北楼'if w>0 else'南楼')+' · '+code,q(W+1.433,YDOOR,.062),180+yaw)
  z=i*H
  for s in [-1.,1.]:
   x=s*(INNER+L)*.5
   g.box(x,13.131,z+2.664,2.31,.102,.415,'Ink',solid='metal')
   for t in (-1.,1.):
    g.box(x+t*.872,13.131,z+3.076,.028,.027,.894,'Steel',solid=False)
    g.sign((x,13.131+.064*t,z+2.889),('竞秀北楼'if w>0 else'竞秀南楼')+'    '+str(i+1)+' F',1.917,.221,180 if t>0 else 0,'Snow',size=54)
def guard(g,x1,y1,x2,y2,z):
 g.rail([x1,y1,z],[x2,y2,z],1.12,'Silver')
 g.beam([x1,y1,z+.121],[x2,y2,z+.121],.131,.234,'Portal','base')
def gallery(g,w):
 whole=sh.box(-INNER,0.,INNER,LEN)
 sky=[sh.box(x,HALFVOID[0],x+3.503,HALFVOID[1])for x in (-6.239,2.736)]
 for f,row in enumerate(STUDY[w]):
  z=f*H
  slab=whole
  if row[6]:slab=slab.difference(sh.box(-L,-.02,L,2*W))
  if row[7]:slab=slab.difference(sh.box(-L,LEN-2*W,L,LEN+.02))
  # At ground level the garden remains level with the walking surface.
  if f:
   slab=slab.difference(ST.hole())
   for hollow in sky:
    slab=slab.difference(hollow)
    a,b,c,d=hollow.bounds
    for start,end in [((a,b),(a,d)),((c,b),(c,d)),((a,b),(c,b)),((a,d),(c,d))]:guard(g,*start,*end,z)
  g.poly(slab,z-.205,.205,'Terrazzo','slab',1.155)
  g.floorlight(g.tag+'_floor'+str(f),z,(-INNER-.03,-.031,INNER+.031,LEN+.031),'dorm',512,1024,6,1.337,'Terrazzo')
  ST.add(g,f,5,'Portal','Nickel','IvoryGable')
  if f:
   # On the outer faces of the wings, only the second annex bridge
   # and the east gallery at level two lead out.
   connected=(w==1 and f==2)
   for s in (-1.,1.):
    x0=L if row[7] else .006
    if not (connected and s<0):guard(g,s*x0,LEN-.124,s*INNER,LEN-.124,z)
    if f in [1,2,3]:continue
    x0=L if row[6] else .006
    guard(g,s*x0,.097,s*INNER,.097,z)
   # Top floor bridges terminate in a protected belvedere.
  for side in [-1.,1.]:
   x=side*7.934
   for j in range(8):
    y=2.16+4.821*j
    g.box(x,y,z+H-.333,.698,1.356,.077,'Nickel',solid=False)
    g.box(x,y,z+H-.358,.557,1.217,.031,'ColdWhite',solid=False,lux=.937)
   for j in range(4):
    y=1.377+11.763*j
    g.box(x,y,z+H-.403,3.077,.294,.205,'Portal',solid='base')
  for y in [13.181,25.173]:
   for x in [-3.246,0,3.246]:
    g.box(x,y,z+H-.298,1.247,.516,.074,'DeskWhite',solid=False)
    g.box(x,y,z+H-.313,1.077,.414,.029,'ColdWhite',solid=False)
  # Invisible overhead layer never crosses the open void.
  g.light(0.,13.811,z+3.31,127,(240,237,226),462)
  g.light(-7.416,28.079,z+3.248,78,(244,242,238),396)
 for x in (-6.252,6.252):
  for y in HALFVOID:
   g.box(x,y,-.36,.346,.383,5*H+.149,'Portal')
   for f in range(5):
    g.box(x,y,f*H,.384,.439,.227,'Granite',solid=False)
 for s in [-1.,1.]:
  for x,y in [(5.867,15.831),(5.867,22.704)]:
   g.box(s*x,y,0,.698,1.264,.527,'OldGranite',solid='base')
   g.box(s*x,y,.539,.602,1.162,.072,'Soil',solid=False)
   for i in range(8):
    a=i*pi*.25
    g.rod([s*x,y,.594],[s*x+.374*cos(a),y+.461*sin(a),.925+.246*sin(3*a)],.069,'Leaf'+str(i+4),5,False,.011)
 # Top edge flashing and frosted rooflight above the open stair.
 roof=sh.box(-OUTER-.419,-.423,OUTER+.419,LEN+.423).difference(sh.box(-6.352,13.209,6.352,25.158))
 g.poly(roof,5*H-.205,.309,'IvoryRoof','base')
 g.box(0,19.218,5*H-.021,12.767,12.083,.124,'GlazeAtrium',solid='glass')
 for x in np.linspace(-6.411,6.411,13):g.box(x,19.188,5*H+.028,.079,12.277,.167,'Zinc',solid='metal')
 for y in np.linspace(13.197,25.231,6):g.box(0,y,5*H+.039,12.961,.117,.157,'Silver',solid='metal')
 for s in [-1.,1.]:
  g.box(0,LEN*.5+s*LEN*.5,5*H+.096,2*OUTER,.189,.582,'IvoryGable')
  g.box(s*OUTER,LEN*.5,5*H+.095,.213,LEN,.588,'IvoryGable')
  g.box(s*OUTER,LEN*.5,5*H+.675,.275,LEN,.071,'Zinc',solid='metal')
  g.box(0,LEN*.5+s*LEN*.5,5*H+.675,2*OUTER,.273,.071,'Zinc',solid='metal')
def face(g,w):
 # Pale stone piers and set-back black aluminium casements run continuously
 # around the two five-floor courtyard wings.
 for s in [-1.,1.]:
  x=s*(OUTER+.146)
  # Leave a continuous paving joint across the inset coffee arcade.
  gap=PITCH if w==1 and s<0 else 0.
  g.box(x,(LEN+gap)*.5,-.652,.362,LEN-gap+.593,.659,'Granite')
  g.box(x,LEN*.5,5*H-.518,1.638,LEN+2.051,.469,'IvoryGable')
  g.box(x+s*.713,LEN*.5,5*H-.182,.273,LEN+2.093,.196,'Edge')
  for j in range(4):
   y=j*PITCH
   g.box(x,y,-.382,.743,.736,5*H-.078,'Portal')
   for k in range(1,17):
    g.box(x+s*.358,y,k*1.211,.047,.749,.028,'Slate',solid=False)
   g.box(x+s*.316,y,0,.126,.764,.219,'MusicStone',solid=False)
  # Intermediate pilasters sit inside a structural window jamb, never
  # across the glazed entrance in the first bay of the north cafe.
  for j in range(3):
   y=(j+.5)*PITCH
   iscoffee=w==1 and s<0 and j==0
   z0=H if iscoffee else -.44
   g.box(x+.037*s,y,z0,.518,.311,H*5-z0-.357,'IvoryGable')
   for f in range(5):
    if iscoffee and f==0:continue
    z=f*H
    for d in (-1,1):
     yy=y+d*PITCH*.25
     g.box(x,yy,z-.227,.45,PITCH*.5-.481,1.064,'Academy')
     g.box(x+s*.227,yy,z-.227,.046,PITCH*.5-.571,.108,'Granite',solid=False)
     g.box(x+s*.081,yy,z+.77,.709,PITCH*.5-.424,.133,'IvoryGable')
     g.box(x,yy,z+3.253,.493,PITCH*.5-.376,.682,'Portal')
     g.box(x+s*.011,yy,z+3.189,.592,PITCH*.5-.406,.119,'Edge')
  # Ends are articulated with vertical window bays and stone seams.
  for ei,end in enumerate([0.,LEN]):
   u=-1. if ei==0 else 1.
   side=(90. if s>0 else -90.)
   mid=s*(INNER+W)
   y=end+u*.156
   g.box(mid,y,-.685,W*2,.366,.729,'Granite')
   g.box(mid,y,5*H-.458,W*2+.716,1.659,.439,'IvoryGable')
   for f in range(5):
    z=f*H
    # Ground-level studio facing the western court gets a real entrance.
    studio=(ei==0 and w<0 and f==0 and s>0)
    if studio:
     for d in (-1.,1.):
      g.box(mid+d*3.791,y,-.564,4.103,.334,H+.531,'Portal')
     g.box(mid,y,z+3.455,3.576,.335,H-3.478,'Portal')
     g.box(mid,y-.196,2.872,1.796,.104,.382,'BlueSign',solid='metal')
     g.sign([mid,y-.271,3.063],'竞秀南楼  ·  体操房',1.53,.171,0,'Snow')
     g.steps(mid,-1.376,-.459,4.269,.344,.153,3,k='Portal')
     g.box(mid,-.145,-.55,4.274,.291,.55,'Portal')
     for d in [-1.,1.]:g.box(mid+d*1.948,-.687,-.618,.313,1.481,.769,'Portal')
     continue
    g.box(mid,y,z,2*W,.282,H-.004,'Portal')
    for k in range(3):
     v=mid+(k-1)*3.457
     g.box(v,y+u*.171,z+.824,2.794,.132,2.519,'Steel',solid='glass')
     for n in [-1.,0.,1.]:
      g.box(v+n*.873,y+u*.245,z+.918,.816,.059,2.309,'Window' if k%2 else 'CityGlass',solid=False)
     g.box(v,y+u*.261,z+2.637,2.783,.053,.073,'Silver',solid=False)
     g.box(v,y+u*.149,z+.689,3.011,.632,.169,'IvoryGable')
    g.box(mid,y+u*.115,z+3.328,2*W,.355,.071,'MusicStone',solid=False)
    g.box(mid,y+u*.061,z+3.837,2*W,.591,.231,'IvoryGable')
   for n in [-1,1]:g.box(mid+n*(W-.231),y+u*.178,0,.436,.441,H*5-.332,'IvoryGable')
 # The west view has a very slender reveal with bronze raised lettering.
 s=-w
 x=s*(OUTER+.599)
 y=2.223*PITCH
 g.box(x,y,H*4+.843,.211,6.206,1.492,'Portal')
 g.sign((x+s*.118,y,H*4+1.591),'竞 秀 北 楼'if w>0 else'竞 秀 南 楼',5.372,.949,s*90,'Bronze',font='ink',size=134)
 # Column line and roof returns around the ends of a raised corridor.
 for s in [-1.,1.]:
  for y in [.251,LEN-.253]:
   g.box(s*(INNER+.089),y,-.576,.521,.433,H*5+.438,'IvoryGable')
  for y in [0.,LEN]:
   g.box(s*(INNER-.312),y,5*H-.533,1.737,1.619,.499,'IvoryGable')
 for y in [0.,LEN]:
  g.box(0,y,-.728,2*INNER,.314,.712,'Granite')
  g.box(0,y,5*H-.489,2*INNER,1.442,.473,'IvoryGable')
 for i,row in enumerate(STUDY[w]):
  for k in [6,7]:
   if not row[k]:continue
   y=0. if k==6 else LEN
   d=-1. if k==6 else 1.;z=i*H
   g.box(0,y+d*.188,z-.153,2*L,.512,1.044,'Portal')
   g.box(0,y+d*.19,z+3.171,2*L,.502,.873,'Academy')
   for x in [-L+.135,0.,L-.135]:g.box(x,y+d*.141,z,.444,.548,H,'IvoryGable')
   g.box(0,y+d*.121,z+.776,2*L,.857,.117,'IvoryGable')
def crossing(g):
 from amenities import tree
 # Two free pedestrian passages beside the hall. An outdoor upper
 # terrace spans the main underpass above a gridded soffit.
 ends=(OFFSET,-OFFSET)
 a=13.026;b=OFFSET
 C=sh.box(-a,-b,a,b)
 cutout=sh.box(-HALLW,-HALLD,HALLW,HALLD)
 for f in [1,2,3]:
  z=f*H
  deck=C.difference(cutout)if f<3 else C
  g.poly(deck,z-(.272 if f!=2 else .204),(.272 if f!=2 else .204),'Terrazzo','slab')
  g.floorlight('jn_centre'+str(f),z,(-a-.023,-b-.023,a+.023,b+.023),'paving',512,512,7,1.07,'Terrazzo')
  for s in [-1.,1.]:
   x=s*a
   guard(g,x,-b,x,b,z)
   if f<3:
    for y in np.linspace(-b+.813,b-.861,9):
     g.box(x,y,z+1.086,.131,.128,H-1.241,'Silver',solid='metal')
     g.box(x-s*1.825,y,z+H-.393,.653,.42,.126,'BrightStrip',solid=False)
    g.pane(x,0,z+1.09,b*2,H-1.284,s*90,mat='cg_window')
    g.box(x-s*.071,0,z+3.171,.205,2*b,.092,'Silver',solid=False)
   g.box(x,0,z-.592,.423,2*b,.601,'Silver',solid='base')
   g.box(x+.196*s,0,z-.477,.089,2*b,.138,'RoomBlue',solid=False)
  for w in (-1.,1.):
   for s in [-1.,1.]:
    x0=AX*w+s*INNER
    x1=s*a
    if s*x0<a:guard(g,x0,w*(b-.154),x1,w*(b-.154),z)
 for s in [-1.,1.]:
  for j in range(4):
   x=s*(a-.323);y=(j-1.5)*6.771
   g.box(x,y,-.821,.719,.77,H+.817,'Portal')
   g.box(x,y,-.82,.746,.79,.938,'Granite')
   for k in range(5):g.box(x,y,.477+.683*k,.732,.783,.021,'MusicStone',solid=False)
   g.box(x,y,H-.819,.823,.848,.658,'IvoryGable')
  # Small covered promenade adjoining the cafe.
 for j in range(39):
  y=(j-19)*.623
  g.box(0,y,H-.457,a*2,.067,.188,'DeskIvory',solid=False)
 for j in range(43):
  x=(j-21)*.602
  g.box(x,0,H-.478,.061,b*2,.204,'DeskIvory',solid=False)
 for x in [-9.393,0.,9.393]:
  for y in [-7.459,.0,7.459]:
   g.box(x,y,H-.513,.535,.541,.099,'ColdWhite',solid=False)
 # An actual underside protects against shots from the undercroft.
 g.box(0,0,H-.502,2*a,2*b,.196,None,solid='metal')
 # Diagonal white steel borders on the beds in the coffee courtyard.
 for x,y,size in [(-18.311,5.868,6.162),(-20.613,-5.268,3.91),(18.729,-.629,6.466)]:
  zz=-.146 if y>0 or x>0 else -.332
  g.box(x,y,zz-.66,size,2.883,.713,'Portal')
  g.box(x,y,zz+.053,size-.523,2.44,.032,'Soil',solid='base')
  for s in (-1,1):
   yy=y+s*1.416
   for u in (0.,.477):g.box(x,yy,zz+.075+u,size,.058,.052,'Snow',solid='metal')
   for k in range(round(size/.529)):
    a1=x-size*.5+k*size/round(size/.529)
    a2=x-size*.5+(k+1)*size/round(size/.529)
    g.beam((a1,yy,zz+.118+.425*(k%2)),(a2,yy,zz+.118+.425*(1-k%2)),.036,.039,'Snow',solid='metal')
   g.box(x+s*(size/2-.057),y,zz+.081,.07,2.801,.461,None,solid='metal')
   for u in (0.,.477):g.box(x+s*(size/2-.057),y,zz+.075+u,.069,2.873,.052,'Snow',solid='metal')
   for v in (-1,1):
    g.box(x+s*(size/2-.048),y+v*1.412,zz,.092,.072,.581,'Snow',solid='metal')
  for s in [-1.,1.]:
   tree(g,x+s*(size*.258),y,zz+.052,5.55 if x<0 else 6.78,'tree_A',21*x+93*s,.647)
 # The north annex has a short raised link to the upper doors.
 a=HALLX+HALLW
 b=HALLY-HALLD
 c=a+3.719
 for z in [0.,2*H]:
  if not z:g.box(HALLX,HALLY,-.616,2*HALLW,2*HALLD,.344,'Granite')
  g.box((a+c)*.5,(b+7.11+SHELL)*.5,z-.274,c-a,b+7.11-SHELL,.274,'Paver',solid='slab')
  g.box((a+AX-INNER)*.5,(SHELL+b)*.5,z-.274,a-AX+INNER,b-SHELL,.274,'Paver',solid='slab')
  if z>0.:
   guard(g,c,SHELL,c,b+7.11,z)
   guard(g,a,b+7.11,c,b+7.11,z)
   guard(g,AX-INNER,SHELL,AX-INNER,b,z)
   guard(g,AX-L,SHELL,c,SHELL,z)
   # Upper hall on the west side opens onto a short guarded balcony.
   west=HALLX-HALLW
   ye=HALLY-jaud.ENTRY
   g.box(west-1.579,ye,z-.285,3.178,6.028,.285,'Paver')
   guard(g,west-3.123,ye-2.941,west-3.123,ye+2.941,z)
   for d in [-1.,1.]:guard(g,west-3.123,ye+d*2.941,west,ye+d*2.941,z)
  g.floorlight('jn_annex'+str(int(z/H)),z,(-30.228,SHELL-.15,-4.106,b+9.14),'paving',512,256,7,1.09,'Paver')
 for x in [c-.309,a+.352]:
  for y in [b+.346,b+6.891]:g.box(x,y,0,.428,.394,2*H-.269,'Portal')
 g.box(HALLX,HALLY,4*H-.273,2*HALLW+.723,2*HALLD+.827,.487,'IvoryRoof')
 for s in [-1,1]:
  y=HALLY+s*HALLD
  for k in range(4):
   g.box(HALLX,y+.131*s,H*k-.026,2*HALLW+.155,.529,.371,'IvoryGable')
   for x in np.linspace(-6.974,6.974,5):
    g.box(x+HALLX,y+.082*s,H*k+1.03,2.869,.179,2.46,'Window',solid='glass')
    g.box(x+HALLX,y+.191*s,H*k+1.04,.056,.071,2.426,'Silver',solid=False)
   for x in [-8.717,8.717]:g.box(x+HALLX,y+.176*s,H*k,1.096,.433,H,'Portal')
 g.sign([HALLX,HALLY+HALLD+.319,H*4-.712],'竞秀楼报告厅',7.731,.813,180,'GoldLetter',font='kai')
def build():
 p=Pack('jingxiu')
 if '--class' in sys.argv:p=Pack('jtrial')
 specials(p)
 if '--class' not in sys.argv:
  for w,tag in [(1,'jn_north'),(-1,'jn_south')]:
   g=panel(w,tag)
   gallery(g,w);face(g,w);doorway_labels(w,g)
   g.finish(p,ao=10,step=1367,limit=8279)
  g=base('jn_link');crossing(g);g.finish(p,ao=10,step=1371,limit=8142)
 p.save()
if __name__=='__main__':build()
