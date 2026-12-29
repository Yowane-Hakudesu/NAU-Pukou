"""Runyuan station 10, north-facing gallery. Closed living spaces.
Dimensions are inferred from the spacing of the stairs, the floor grid and
the photographs. Door and window details are independent of occupants."""
from kit import *
import amenities
BASESITE=[-163.43,788.27,7.]
H=3.056
X=21.444
CX=-10.72
WEST=CX-2.148
EAST=CX+2.148
ROAD=9.68
LO=ROAD-1.618
HI=ROAD+1.618
SY=1.014
EY=SY-2.804
LEVELS=6
YL=2.921
NORTH=5.788
STATIONS=np.linspace(-X,X,7)
def site(tag='sup_ten'):return Geo(tag,xyz(BASESITE),A)
def panel(g,a,b,z,t,h,k,yaw=0,solid=False):
 x1,y1=a;x2,y2=b
 g.box((x1+x2)*.5,(y1+y2)*.5,z,hypot(x2-x1,y2-y1),t,h,k,yaw or degrees(atan2(y2-y1,x2-x1)),solid)
def wall(g,x0,x1,y,z,h,t=.196,k='Snow',solid=True):
 g.box((x0+x1)*.5,y,z,x1-x0,t,h,k,solid=solid)
def rail(g,x0,x1,y,z,corners=False):
 # Blue-painted rectangular tube with four horizontal bars.
 w=x1-x0
 n=max(1,round(w/.817))
 for t in np.linspace(x0+.047,x1-.047,n+1):
  g.box(t,y,z,.062,.083,1.036,'RoomBlue',solid='metal',lux=1.13)
 for k0,d,h in [(.147,.049,.043),(.359,.049,.043),(.571,.049,.043),(.783,.049,.043),(1.007,.088,.075)]:
  g.box((x0+x1)*.5,y,z+k0,w,d,h,'RoomBlue',solid='metal',lux=1.24)
  g.box((x0+x1)*.5,y,z+k0+h,w,d*.953,.008,'RoomPale',solid=False,lux=1.25)
def inside(g,u,v,z):
 # Keep the stairwell clear, as well as the cross passage on the first level.
 g.box((u+v)*.5,(-5.136+YL)*.5,z,v-u,5.136+YL,H-.179,'Snow')
 g.box((u+v)*.5,YL+.016,z,v-u,.047,.139,'Slate',solid=False)
 n=max(1,round((v-u)/3.543))
 dx=(v-u)/n
 for j in range(n):
  mid=u+(j+.5)*dx
  if dx<2.415:continue
  e=mid+dx*.289
  a=mid-dx*.151
  g.box(e,YL+.039,z,1.012,.079,2.421,'Steel',solid=False)
  g.box(e,YL+.085,z+.024,.886,.083,2.339,'RoomPale',solid='metal')
  g.box(e,YL+.151,z+1.826,.348,.061,.142,'RoomDark',solid=False)
  g.box(e-.332,YL+.155,z+.914,.052,.042,.246,'Steel',solid=False)
  g.box(e-.277,YL+.201,z+1.004,.17,.054,.029,'Silver',solid='metal')
  g.box(e,YL+.057,z+2.421,.992,.072,.165,'GlassDark',solid=False)
  w=min(1.42,dx*.42)
  g.box(a,YL+.068,z+.829,w+.08,.147,1.568,'Zinc',solid=False)
  g.box(a,YL+.151,z+.882,w-.04,.04,1.459,'CarGlass',solid='glass')
  g.box(a,YL+.182,z+.871,.046,.036,1.492,'RoomDark',solid=False)
  g.box(a,YL+.185,z+2.03,w,.04,.041,'Steel',solid=False)
  g.box(a,YL+.125,z+.813,w+.145,.272,.059,'ServiceGrey',solid='base')
  for s in (-1,1):
   g.box(a+s*w*.317,YL+.178,z+2.25,w*.386,.016,.041,'Window',solid=False)
 # Rear fenestration at lower and upper storeys.
 n=max(1,round((v-u)/3.58))
 for a in u+(np.arange(n)+.5)*((v-u)/n):
  d=min(2.412,(v-u)/n*.72)
  g.box(a,-5.175,z+.4,d+.083,.111,2.171,'Zinc',solid=False)
  g.box(a,-5.246,z+.488,d-.039,.059,2.014,'Window',solid='glass')
  for f in [-.165,.165]:
   g.box(a+f*d,-5.293,z+.45,.036,.04,2.112,'Silver',solid=False)
  g.box(a,-5.287,z+1.943,d,.055,.046,'Steel',solid=False)
  g.box(a,-5.391,z+.353,d+.359,.529,.112,'IvoryGable')
def service(g,x,y,z):
 g.box(x,y,z,.671,.109,1.556,'Silver',solid='metal')
 g.box(x,y+.067,z+.049,.571,.058,1.422,'Zinc',solid=False)
 g.box(x,y+.106,z+.5,.465,.043,.879,'RoomDark',solid=False)
 g.box(x,y+.134,z+.581,.127,.033,.531,'ClothRed',solid=False)
 g.sign((x,y+.15,z+.322),'消火栓',.357,.105,180,'Snow',size=36)
def glassbrick():
 # Frosted glass brick, with raised edging and actual mortar joins.
 n=512
 v,u=np.mgrid[0:n,0:n]/(n*.25)
 a=u%1;b=v%1;d=np.minimum(np.minimum(a,b),np.minimum(1-a,1-b))
 t=14*np.sin(a*11+b*2)*np.sin(b*10+a*4)+4*np.cos(a*39-b*17)
 t+=np.where(d<.033,-39,np.where(d<.068,39.,0))
 t+=17*np.sin(a*4.7+1.33)*np.cos(b*4.77)
 amp=np.array([174,192,189])+t[:,:,None]
 img=np.clip(amp,0,255).astype('B')
 vtf(ASSET/'ry_glassbrick',img,False,True)
 vmt(ASSET/'ry_glassbrick','UnlitGeneric',{'$basetexture':'nau/ry_glassbrick','$model':1,'$envmap':'nau/rz_cube','$envmaptint':'[.08 .085 .09]','$nocull':'1','$surfaceprop':'glass'})
def brick(g,x,y,z,w,h):
 g.box(x,y,z,w,.168,h,None,solid='glass')
 for q in (-1,1):
  v=boxpts(x,y+q*.087,z,w,.003,h)
  g.exact(T4(v[[0,1,5,4]]),UV4*[round(w/.193)*.25,round(h/.193)*.25],'ry_glassbrick')
def arcade(g):
 for f in range(LEVELS):
  z=f*H
  # Through gallery and solid parapets. Nothing crosses the stair void.
  g.box(0,4.426,z-.18,2*X+.348,2.999,.18,'RoomGrey')
  g.box(0,5.731,z,2*X+.166,.364,.14,'IvoryGable')
  g.box(0,5.554,z,2*X,.084,.095,'Steel',solid=False)
  g.box(0,4.372,z+H-.236,2*X+.254,2.784,.052,'ServiceGrey',solid=False,lux=1.32)
  g.box(0,5.903,z+H-.272,2*X+.711,.141,.266,'IvoryGable',solid=True)
  for x in STATIONS:
   g.box(x,5.626,z,.497,.713,H-.185,'IvoryGable')
  for j,(l,r)in enumerate(zip(STATIONS[:-1],STATIONS[1:])):
   if not f:
    # Glass brick and barred windows along the ground corridor.
    u=l+.248;v=r-.248
    wall(g,u,v,5.755,z,1.005)
    wall(g,u,v,5.755,z+2.506,H-2.68)
    x0=u+1.494;x1=v-1.399
    for a,b in [(u,x0),(x1,v)]:
     brick(g,(a+b)*.5,5.755,z+1.006,b-a,1.497)
    w=x1-x0;mx=(x0+x1)/2
    g.pane(mx,5.699,z+1.005,w,1.509,180,mat='cg_inner')
    for x in np.linspace(x0,x1,16):
     g.box(x,5.527,z+1.001,.029,.059,1.62,'Steel',solid='metal')
    for t in [1.008,2.265,2.56]:
     g.box(mx,5.537,z+t,w+.16,.11,.062,'Zinc',solid='metal')
    g.box(mx,5.75,z+1.004,.057,.153,1.53,'Zinc',solid=False)
    if j in [0,2,4]:
     g.box(mx,5.624,z+.323,.4,.068,.201,'ShelfSign',solid=False)
     g.sign((mx,5.577,z+.425),'←  出口',.333,.117,0,'Snow',size=54)
   else:
    rail(g,l+.239,r-.239,5.747,z+.141)
   # A recessed light in every other 600 mm ceiling panel.
   mid=(l+r)*.5
   g.box(mid,4.28,z+H-.257,.638,.593,.023,'ColdWhite',solid=False,lux=.98)
   for s in [-1,1]:
    g.box(mid+1.492*s,4.301,z+H-.25,.013,2.489,.017,'Nickel',solid=False)
  for s in [-1,1]:
   g.box(s*X,4.372,z,.194,2.809,.181,'Snow')
   for h in [.38,.624,.856,1.118]:
    g.box(s*X,4.184,z+h,.047,2.22,.047,'RoomBlue',solid='metal')
   g.box(s*X,4.167,z,.072,.071,1.182,'RoomBlue',solid='metal')
  # Two conduits held on dark brackets above the doors.
  for dy,k in [(.258,'Edge'),(.372,'Railing')]:
   g.rod([-X,YL+dy,z+2.671],[X,YL+dy,z+2.671],.041,k,7,'metal')
  for x in np.linspace(-X+.17,X-.17,19):
   g.box(x,YL+.201,z+2.595,.042,.476,.034,'Steel',solid=False)
   g.beam([x,YL,z+2.286],[x,YL+.318,z+2.589],.027,.028,'Steel',False)
  for a,b in [(-X,WEST),(EAST,LO),(HI,X)]:inside(g,a,b,z)
  if f:
   inside(g,LO,HI,z)
  service(g,1.29,3.045,z+.343)
  for a,b in ([(-X,WEST),(EAST,LO),(HI,X)] if f==0 else [(-X,WEST),(EAST,X)]):
   g.box((a+b)*.5,-1.103,z-.183,b-a,8.101,.183,'Snow' if f else 'Granite')
  if f==0:
   g.box(ROAD,-1.155,z-.075,HI-LO-.012,8.16,.075,'RoomGrey')
   for s in (-1.,1.):
    g.box(ROAD+s*1.592,-1.115,z,.07,8.012,.138,'Slate',solid=False)
   for y in [-4.28,-.65,1.911]:
    g.box(ROAD,y,z+2.817,.616,.646,.062,'ColdWhite',solid=False)
  g.floorlight(f'ry_north_{f}',z,(-22.,-5.635,22.,6.061),'dorm',2048,512,11,1.088,key='RoomGrey')
 g.box(0,.388,H*LEVELS-.18,2*X+.438,11.84,.29,'IvoryRoof')
 g.box(0,.427,H*LEVELS+.11,2*X+.607,12.121,.141,'IvoryGable')
 for s in (-1.,1.):
  g.box(X*s,-1.118,-.396,.158,8.137,H*LEVELS+.389,'IvoryGable')
  g.box(X*s,2.88,-.396,.37,.36,H*LEVELS+.39,'Snow')

def stair(g):
 # Two turning flights per storey. The north doorway is wide enough for
 # the normal Source hull to pass either side of the centre newel.
 for s in (-1,1):
  x=CX+s*2.145
  g.box(x,-1.125,-.31,.176,8.164,LEVELS*H+.15,'Snow')
  g.box(x,-5.13,-.26,.436,.419,LEVELS*H+.102,'IvoryGable')
 g.box(CX,-5.071,-.38,EAST-WEST,.18,.863,'Porcelain')
 g.pane(CX,-5.069,.483,EAST-WEST,H*6-.88,0,mat='cg_window')
 for x in np.linspace(CX-2.,CX+2.,6):
  g.box(x,-5.064,.44,.073,.128,H*6-.587,'RoomDark',solid='metal')
 for f in range(LEVELS):
  z=f*H
  for t in [0.,1.041,2.069]:
   g.box(CX,-5.064,z+t,4.214,.138,.078,'RoomDark',solid='metal')
  g.box(CX,(SY+YL)/2,z-.189,EAST-WEST,YL-SY+.013,.189,'RoomGrey')
  if not f:g.box(CX,(SY-5.08)/2,-.193,EAST-WEST,SY+5.08,.193,'RoomGrey')
  for s in (-1,1):
   # Grey fire doors rest against the side jambs.
   g.box(CX+s*2.004,YL-.031,z,.215,.207,2.325,'IvoryGable')
   g.box(CX+s*1.887,YL+.016,z,.088,.236,2.362,'Nickel',solid='metal')
   g.box(CX+s*1.966,YL-.687,z+.027,.088,1.218,2.21,'RoomPale',solid='metal')
   g.box(CX+s*1.906,YL-.689,z+1.223,.062,.566,.535,'Silver',solid=False)
   g.box(CX+s*1.86,YL-.689,z+1.281,.036,.481,.406,'CarGlass',solid=False)
   g.box(CX+s*1.811,YL-1.128,z+1.026,.128,.154,.036,'Steel',solid='metal')
   g.box(CX+s*1.869,YL+.139,z+.112,.043,.022,.166,'Granite',solid=False)
   for j in range(5):
    g.box(CX+s*1.879,YL+.14,z+1.812+j*.103,.035,.027,.056,'PaintedTube',solid=False)
  g.box(CX,YL-.031,z+2.324,EAST-WEST,.216,H-2.495,'Snow')
  g.box(CX,YL+.063,z+2.299,3.863,.159,.081,'Nickel',solid='metal')
  g.box(CX,YL+.137,z+2.468,.752,.074,.26,'ShelfSign',solid='metal',lux=.688)
  g.sign((CX+.055,YL+.188,z+2.609),'安全出口   EXIT',.561,.122,180,(201,252,157),size=60)
  # Small pictogram and the floor number face opposite directions.
  x0=CX-.273
  g.pole(x0,YL+.196,z+2.642,.019,.039,'ExitLight',6,False)
  for a,b in [((0,.116),(.027,.069)),((.027,.069),(.059,.013)),((.027,.069),(-.029,.053)),((-.029,.053),(-.045,.005)),((0,.116),(.044,.124))]:
   g.beam((x0+a[0],YL+.207,z+2.518+a[1]),(x0+b[0],YL+.207,z+2.518+b[1]),.019,.021,'ExitLight',False)
  g.sign((CX,YL-.168,z+2.585),str(f+1)+'F',.362,.281,0,'Granite',font='latin')
  for t in [SY+.843]:
   g.box(CX,t,z+H-.214,.574,.382,.041,'ColdWhite',solid=False)
  if f==LEVELS-1:
   g.rail([CX-2.056,SY+.019,z],[CX+.152,SY+.019,z],k='Silver')
   continue
  # Low-shine granite on the midlanding. A return guard sits just in front
  # of the large multipane window, where the campus is visible from the turn.
  zm=z+.5*H
  g.box(CX,(-5.039+EY)/2,zm-.192,EAST-WEST,EY+5.039,.192,'Slate')
  g.rail([WEST+.163,-4.813,zm],[EAST-.163,-4.813,zm],k='Zinc',n=4)
  for s in [-1,1]:
   x=CX+s*1.117
   start=SY if s<0 else EY
   Z=z if s<0 else zm
   rise=H/20.;run=(SY-EY)/10.
   for j in range(10):
    y=start+s*(j+.5)*run
    g.box(x,y,Z+rise*j-.047,1.891,run+.001,rise+.047,'Granite',solid='stairs')
    g.box(x,y-s*run*.5,Z+rise*(j+1)-.033,1.889,.032,.032,'Nickel',solid=False)
    for k in range(2):
     g.box(x,y-s*(run*.5-.044-.029*k),Z+rise*(j+1)+.001,1.869,.011,.0027,'Slate',solid=False)
   # A flush concrete soffit covers the stepped underside.
   pts=boxpts(x,(EY+SY)*.5,Z-.223,1.918,SY-EY+.009,.178)
   pts[:,2]+=s*(pts[:,1]-start)*H/(2*(SY-EY))
   g.block(pts,'Snow','stairs',1.187)
   ra=V(CX+s*.169,start,Z+.087);rb=V(ra[0],start+s*(SY-EY),Z+H*.5+.087)
   g.rail(ra,rb,1.017,'Silver',n=3)
   g.beam(ra-[0,0,.116],rb-[0,0,.116],.139,.243,'Edge','base')
  for y,t in [(SY,z),(EY,zm)]:
   if f==0 and y==SY:continue
   g.rail([CX-.171,y,t+.021],[CX+.171,y,t+.021],k='Silver',h=1.051,n=1)
  if f==0:g.rail([CX-.171,SY,.031],[CX+.171,SY,.031],k='Silver',h=1.026,n=1)
  g.box(CX,-3.446,min(zm+H,LEVELS*H)-.244,.591,.427,.052,'ColdWhite',solid=False)
  g.floorlight('ry_turn_'+str(f),zm,(WEST-.136,-5.14,EAST+.136,EY+.193),'dorm',512,512,13,1.211,key='Slate')

EXITX=7.623
LANES=(-9.761,-11.344,-12.927)
def turnstile(g,x,y,z):
 # Twin round stainless pillars, toughened glass and freestanding card reader.
 for sx in [-1.,1.]:
  g.pole(x+sx*.554,y,z,.119,.978,'Silver',14,'metal')
  g.pole(x+sx*.554,y,z+.794,.122,.028,'ExitLight',14,False)
  g.pole(x+sx*.554,y,z+.979,.071,.016,'Steel',14,False)
 g.box(x,y,z,1.11,.222,.182,'Nickel',solid='metal')
 g.box(x,y,z+.763,1.11,.224,.207,'Silver',solid='metal')
 g.pane(x,y,z+.174,1.194,.629,0,mat='cg_inner')
 g.pole(x+.405,y,z+.964,.032,.186,'Silver',8,'metal')
 g.box(x+.419,y,z+1.135,.058,.197,.346,'Zinc',solid='metal')
 g.box(x+.463,y,z+1.153,.036,.166,.299,'RoomDark',solid=False)
 for s in [-1,1]:
  g.box(x+s*.485,y,z+.864,.014,.229,.013,'RoomGrey',solid=False)
 g.sign((x+.489,y,z+1.337),'通行',.117,.051,90,'Snow',size=32)
 g.box(x+.489,y,z+1.211,.017,.119,.027,'PaleGreen',solid=False)
def hall(g):
 mid=ROAD;top=5.518
 # Glass link between the two blocks. The vertical slot admits light from above.
 g.box(mid,-9.996,-.285,4.319,9.572,.285,'PearlFloor')
 g.box(mid,-9.938,top,4.623,10.096,.241,'Snow')
 g.box(mid,-9.938,top+.241,4.876,10.192,.157,'IvoryRoof')
 g.box(mid,-14.682,0,4.342,.17,top,'Snow')
 g.box(mid,-14.504,0,4.088,.213,.148,'Slate')
 g.box(mid,-14.529,1.221,3.176,.14,1.269,'Zinc',solid='glass')
 for s in (-1,1):
  for t in range(2):
   g.box(mid+(.387+t*.766)*s,-14.425,1.292,.729,.087,1.104,'Window',solid=False)
 for y in [-6.164,-9.848,-13.784]:
  g.box(mid,y,top-.162,4.391,.26,.272,'Porcelain')
  g.box(mid,y,top-.185,.623,.234,.034,'ColdWhite',solid=False)
 for x in [7.619,11.747]:
  for y in [-5.432,-9.369,-13.316,-14.691]:
   g.box(x,y,0,.238,.272,top,'IvoryGable')
  for a,b in [(-14.644,-13.338),(-13.338,-9.376),(-9.376,-5.039)]:
   y=(a+b)/2;w=b-a
   g.box(x,y,2.972,.228,w,top-2.933,'Snow')
   g.box(x,y,2.911,.203,w,.093,'RoomDark',solid='metal')
   g.box(x,y,2.312,.141,w,.071,'RoomDark',solid='metal')
   g.pane(x,y,2.393,w,.541,90,mat='cg_door')
   door=x<mid and b==-9.376
   if door:
    # Both glass leaves stand open outside the main lane.
    for sy in [-1.,1.]:
     yp=y+sy*1.806
     g.box(x-.728,yp,0,1.44,.089,2.334,'GlassClear',solid='glass')
     g.box(x-.728,yp,1.062,1.441,.115,.098,'Mint',solid=False)
     g.box(x-1.272,yp-sy*.088,.884,.032,.067,.605,'Silver',solid='metal')
    g.box(x-.147,y,2.384,.276,1.383,.493,'Porcelain')
    g.sign((x+.022,y,2.702),'润 园 公 寓',1.052,.219,90,'ShelfSign',font='kai')
    g.box(x+.087,y,2.994,.081,.684,.256,'ShelfSign',solid=False)
    g.sign((x+.142,y,3.124),'安全出口',.528,.126,90,'Snow')
   elif x>mid and b==-5.039:
    g.box(x,y,0,.186,w,.807,'Snow')
    g.box(x,y,.799,.207,w,.094,'RoomDark',solid=False)
    g.pane(x,y,.888,w,1.439,90,mat='cg_inner')
    for yy in [a+w*.298,b-w*.241]:
     g.box(x,yy,.883,.128,.051,2.109,'Steel',solid='metal')
   else:
    g.box(x,y,0,.191,w,2.345,'Snow')
    g.box(x,y,0,.211,w,.129,'Slate',solid=False)
    if x<mid and b==-5.039:
     for s in [-1,1]:
      g.box(x+.133,y-.249+s*.414,0,.119,.837,2.347,'Zinc',solid='metal')
      g.box(x+.194,y-.245+s*.414,.746,.042,.708,1.477,'Frost',solid=False)
      g.box(x+.23,y-.245+s*.113,1.007,.053,.105,.061,'Silver',solid=False)
 # Folding barrier arms park on the bodies. Two usable through lanes.
 for y in LANES:turnstile(g,7.219,y,0)
 for y,edge in [(LANES[0],-9.397),(LANES[-1],-13.302)]:
  g.rail([7.673,y,0],[7.673,edge,0],k='Nickel',n=1)
 # Chalk display, legible at standing height without any personal material.
 g.box(11.597,-11.315,1.243,.131,3.51,1.031,'ShelfSign',solid='wood')
 g.box(11.509,-11.315,1.287,.092,3.393,.936,'RoomDark',solid=False)
 g.sign((11.442,-11.315,1.998),'润园生活 · 一站一景',2.45,.188,-90,'Snow',font='kai')
 for i,s in enumerate(['随手关灯    人走断电','文明有序    轻声慢行','及时取件    爱护环境']):
  g.sign((11.44,-10.217-1.11*i,1.614),s,.952,.104,-90,'Railing',font='kai',size=48)
  g.box(11.444,-10.217-1.11*i,1.788,.018,.363,.029,['Book2','Book7','Book9'][i],solid=False)
 # Work desk, drawers, monitor, pedestal, notebook and a small shelf.
 x,y=10.327,-11.191
 g.box(x,y,0,.629,1.391,.717,'BeigeWood',solid='wood')
 for i in range(3):
  g.box(x+.327,y-.369,.092+.184*i,.044,.513,.166,'Wood',solid=False)
  g.box(x+.361,y-.369,.185+.184*i,.032,.193,.033,'Silver',solid=False)
 g.box(x,y,.717,.722,1.489,.053,'BeigeWood',solid='wood')
 g.box(x+.041,y,.772,.209,.356,.045,'Steel',solid=False)
 g.box(x+.041,y,.813,.034,.082,.148,'Steel',solid='metal')
 g.box(x-.021,y,.884,.048,.53,.339,'RoomDark',solid='metal')
 g.box(x+.014,y,.905,.031,.485,.292,'LineBlue',solid=False)
 g.box(x+.19,y,.771,.144,.374,.033,'Zinc',solid=False)
 for j in range(4):g.box(x+.014,y+.469,.772+j*.027,.211,.322,.026,'Paper'if j!=2 else'Book4',solid=False)
 for yy in [-12.388,-12.033]:
  g.box(11.092,yy,.0,.077,.068,.448,'Steel',solid='metal')
  g.box(11.498,yy,.0,.077,.068,.448,'Steel',solid='metal')
 g.box(11.295,-12.221,.448,.543,.504,.072,'Book5',solid='wood')
 g.box(11.512,-12.221,.494,.088,.539,.466,'Book5',solid='wood')
 # Three rows of directional decals are part of the porcelain finish.
 g.floorlight('ry_cross',0,(7.471,-14.816,11.936,-5.184),'frontdesk',512,1024,16,1.101,key='PearlFloor')
 g.light(9.061,-10.075,3.993,103,(237,245,254),278)
 # The landing projects beyond the canopy, followed by one low step.
 g.box(5.943,-11.357,-.251,3.405,4.226,.241,'Terrazzo',solid='base')
 g.box(5.637,-11.35,3.011,4.02,4.398,.219,'IvoryGable')
 g.box(5.613,-11.351,3.23,4.086,4.476,.061,'IvoryRoof')
 for s in [-1,1]:
  g.box(4.048,-11.345+s*2.089,-.271,.351,.347,3.336,'IvoryGable')
  g.box(4.048,-11.345+s*2.089,-.248,.387,.383,.618,'Terrazzo')
  g.box(5.215,-11.345+s*1.331,2.965,.32,.312,.047,'ColdWhite',solid=False)
 g.sign((3.621,-11.345,3.122),'润园学生公寓',1.844,.148,-90,'RoomDark',font='kai')
 g.pin('润园 · 10 站连廊',[ROAD,4.103,3*H+.051],180.)

def facing(g):
 # The second block presents its open side to the courtyard. Four equal rails
 # and square glass units mirror the view from the drive towards the lobby.
 left=-14.552;right=36.345
 width=right-left;mid=(right+left)/2
 y=-14.98;z=-.184
 length=10.792
 g.box(mid,y-.5*length,-1.62,width,length,1.42,'Terrazzo')
 g.box(mid,y-(length+2.3)*.5,z-.124,width,length-2.3,H*6+.243,'IvoryGable')
 g.box(mid,y-1.144,z-.144,width,2.38,2*H+.184,'IvoryGable')
 g.box(mid,y-length-.048,z-.131,width,.187,H*6+.099,'Porcelain',solid=False)
 g.box(mid,y-5.55,z+H*6,width+.624,12.328,.285,'IvoryGable')
 g.box(mid,y-5.418,z+H*6+.285,width+.729,12.71,.068,'Silver')
 # Narrow reversed, dark-glazed courses over the lower floor plinth.
 grid=np.linspace(left+.34,right-.34,8)
 for i,x in enumerate(grid):
  g.box(x,y+.133,z-.588,.791,.316,H*6+.589,'Porcelain')
  brick(g,x,y+.318,z+.089,.616,5.409)
  if i in [1,3,7]:
   g.box(x-.435,y+.32,z,.067,.112,H*6,'Nickel',solid='metal')
 for i,(a,b)in enumerate(zip(grid[:-1],grid[1:])):
  u=(a+b)/2;w=b-a
  g.box(u,y+.041,z-.41,w-.694,.152,1.547,'Terrazzo')
  for x in np.linspace(a+.988,b-.988,5):
   for j in range(4):
    g.box(x,y+.074,z+1.511+.777*j,.473,.166,.448,'RoomDark',solid=False)
    g.box(x,y+.169,z+1.511+.777*j,.512,.136,.051,'Deyi',solid=False)
  for t in [-1.,1.]:
   g.box(u+t*w*.241,y+.021,z+4.386,1.548,.129,1.244,'GlassDark',solid=False)
   for dx in np.linspace(-.696,.696,8):
    g.box(u+t*w*.241+dx,y+.104,z+4.401,.028,.043,1.205,'Steel',solid=False)
  for f in range(2,6):
   floor=z+H*f
   g.box(u,y-1.027,floor-.248,w,2.623,.249,'RoomPale')
   g.box(u,y+.094,floor-.329,w,.393,.604,'IvoryGable')
   for j in [-1,1]:
    x=u+j*.25*w
    g.box(x-.467,y-2.253,floor+.802,1.519,.124,1.601,'Window',solid='glass')
    g.box(x-.467,y-2.172,floor+.809,.059,.048,1.606,'Silver',solid=False)
    g.box(x+.993,y-2.209,floor+.013,1.058,.236,2.428,'RoomGrey',solid='metal')
    g.box(x+.786,y-2.075,floor+.976,.13,.053,.042,'Silver',solid=False)
   rail(g,a+.379,b-.38,y+.09,floor+.271)
  for f in range(6):
   for j in (-1,1):
    x=u+j*w*.251
    g.box(x,y-length-.184,z+f*H+.422,2.244,.157,2.193,'Window',solid='glass')
    g.box(x,y-length-.278,z+f*H+.408,.077,.048,2.211,'Silver',solid=False)
    g.box(x,y-length-.286,z+f*H+1.827,2.272,.05,.067,'Steel',solid=False)
 for f in range(6):
  g.box(mid,y+.218,z+H*(f+1)-.376,width+.031,.14,.124,'IvoryRoof',solid='base')
  for x in [left+.039,right-.039]:
   g.box(x,y-length*.5,z+H*f,.113,length+.31,.033,'Edge',solid=False)
   g.box(x,y-1.2,z+H*f,.144,2.7,H,'Snow')
  g.box(left-.088,y-3.788,z+H*f,.224,.703,H,'Frost',solid='glass')
 # A notice panel and a covered book exchange cabinet flank two vehicles.
 g.box(-6.169,-14.088,-.397,3.645,.211,2.427,'Steel',solid='metal')
 g.box(-6.169,-13.941,.441,3.362,.119,1.417,'LobbyGold',solid=False)
 g.box(-6.169,-14.061,2.021,3.782,.523,.148,'RoomDark',solid='metal')
 g.sign((-6.169,-13.866,1.503),'和 谐 校 园',1.577,.309,180,'Claret',font='ink')
 g.sign((-6.169,-13.861,.928),'文明 · 友善 · 互助',2.258,.17,180,'Granite',font='regular')
 g.box(-10.717,-13.983,-.312,1.082,.914,2.571,'IvoryGable')
 g.box(-10.717,-13.989,2.212,1.351,1.134,.284,'ClothRed',solid='metal')
 g.sign((-10.717,-13.386,2.352),'润园书角',.746,.147,180,'Snow')
 g.box(-10.717,-13.497,.263,.897,.12,1.838,'RoomGrey',solid=False)
 for r in range(4):
  for i in range(8):
   g.box(-11.093+i*.105,-13.397,.287+r*.433,.088,.127,.33+.025*((i+2*r)%4),'Book'+str((i+r*3)%12),solid=False)
 for t in range(2):
  g.box(-10.907+t*.392,-13.297,.229,.021,.03,1.964,'Silver',solid=False)
def yard(g,p):
 # The flat courtyard is a continuous walking surface. All bin and locker
 # fronts are positions from the same local frame as the paving.
 for j in range(8):
  x=1.319-.781*j;y=-5.994
  g.box(x,y,-.133,.698,.779,.995,'RoomDark',solid='arch')
  g.box(x,y,.861,.758,.832,.094,'RoomBlue',solid=False)
  g.box(x,y,.426,.229,.809,.217,'Granite' if j<6 else 'Clover',solid=False)
  g.sign((x,y-.414,.541),'其他'if j<6 else'厨余',.154,.069,0,'Snow',size=38)
  for s in [-1,1]:g.rod([x+s*.239,y,-.045],[x+s*.381,y,-.045],.098,'Tyre',7,False)
 # Faces the door diagonally across the opening.
 x,y=3.014,-6.477
 g.box(x,y,-.243,2.513,.984,.144,'ParcelBlue')
 g.box(x,y,-.123,2.447,.846,2.291,'ServiceGrey',solid='metal')
 g.box(x,y,2.151,2.762,1.061,.411,'BlueSign',solid='metal')
 g.sign((x,y-.543,2.365),'校园外卖 · 智能餐柜',2.189,.215,0,'Snow',font='regular')
 for i in range(7):
  for j in range(7):
   u=x+(i-3)*.341;v=.017+j*.301
   g.box(u,y-.431,v,.326,.048,.278,'Porcelain',solid=False)
   g.box(u,y-.467,v+.109,.196,.044,.121,'RoomDark',solid=False)
   g.box(u-.103,y-.494,v+.049,.042,.014,.024,'LineBlue',solid=False)
 # Palms just beyond the doors, shade and whitewashed trunks along the driveway.
 for j,(x,y,h) in enumerate([(-6.04,-4.78,8.286),(-12.473,-6.184,7.642),(-17.647,-7.117,8.261),(-21.438,-6.847,6.678),(-18.935,-17.401,8.255),(-15.671,-19.197,7.091),(-20.61,13.219,8.916),(16.372,11.916,7.513)]):
  if j==0:continue
  amenities.tree(g,x,y,-.308,h,'tree_B' if j%3 else'tree_A',j*47,.799)
 for j,(car,x,y,yaw) in enumerate([(1,-6.854,-11.581,88),(2,-2.42,-11.566,92)]):
  q=g.where([x,y,0]);q[2]=terrain2.ground(q[:2])+1.
  p.place('n2_prop_car%d_1000'%car,q,A+yaw,solid=True,src='润园院落')
 for j in range(3):
  q=g.where([-20.541+j*.769,7.092,0]);q[2]=terrain2.ground(q[:2])+1.08
  p.place('n2_prop_bike_1000',q,A+68.-j*2.,solid=True,src='润园院落')

def build():
 from runpost import pavilion
 p=Pack('runyuan')
 glassbrick()
 g=site()
 arcade(g);stair(g);hall(g);g.finish(p,ao=12,step=1682)
 g=site('sup_nine')
 facing(g);yard(g,p);g.finish(p,ao=10,step=1759)
 g=site('sup_post')
 pavilion(g);g.finish(p,ao=13,step=1516)
 p.save()
if __name__=='__main__':build()
