"""Qinyuan PE hall, two training courts within the surveyed dual roof envelope."""
from kit import *
from city import world
from raised import relief
from stairwell import flight
SITE=V(*world().a.objects[165]['frame'][:3])
W=12.845;D=14.528;TC=6.017
def court():
 return Geo('sup_qvolley',xyz(SITE)+V(0.,0.,.241*M),A+30.)
def glasswall(g):
 for s in [-1,1]:
  Y=s*D;a=0. if s<0 else 180.
  for d in [-1,1]:
   x=1.511*d
   g.door(x,Y,.0,2.743,2.812,a,'Steel')
   g.box(x,Y,2.906,3.028,.281,.781,'Steel')
   g.pane(x,Y-.032*s,3.044,2.773,.526,a,False,'cg_inner')
   for c in range(3):
    w=(W-3.043)/3.
    x=(3.043+(c+.5)*w)*d
    for z,h,k in [(-1.84,2.807,'Academy'),(3.593,1.589,'Lime'),(9.381,1.546,'Academy')]:
     g.box(x,Y,z,w,.343,h,k)
    for z,h in [(.964,2.633),(5.169,4.215)]:
     g.pane(x,Y,z,w,h,a)
     for u in [-.331,0,.331]:g.box(x+u*w,Y,z,.063,.148,h,'Alu',solid=False)
     for u in [.063,h*.72,h-.059]:g.box(x,Y,z+u-.031,w,.174,.057,'Zinc',solid=False)
    g.box(x-d*w*.5,Y,-.652,.376,.423,11.585,'Deyi')
    for z in [1.003,3.617,5.129,9.359]:
     g.box(x,Y+.194*s,z,w+.043,.247,.123,'Silver',solid='metal')
  g.box(0,Y,3.62,6.152,.339,7.412,'Lime')
  g.box(0,Y-.226*s,3.165,1.493,.159,.369,'ExitLight',solid='metal')
  g.sign([0,Y-.317*s,3.347],'安全出口  EXIT',1.361,.205,180-a,'Snow')
  g.box(0,Y+.364*s,5.932,7.168,.67,1.862,'Portal')
  relief(g,V(0,Y+.719*s,6.828),'沁园体育馆',6.675,1.117,a,'ScriptGold','Bronze','ink',d=.096,eps=2.067)
  for x in [-4.533,-3.23,3.23,4.533]:
   g.box(x,Y+.72*s,-.677,.511,1.803,6.71,'Academy')
   g.box(x,Y+1.661*s,.516,.224,.067,4.711,'Zinc',solid='metal')
   g.box(x,Y+.72*s,-.082,.61,2.031,.699,'Granite')
  g.box(0,Y+1.22*s,4.793,11.793,2.976,.438,'Deyi')
  g.box(0,Y+1.395*s,4.711,11.353,3.207,.11,'RafterDark',solid='metal')
  for x in [-3.912,-1.987,.0,1.987,3.912]:
   g.box(x,Y+1.331*s,4.673,.204,2.05,.078,'WhiteLED',solid='metal')
  g.box(0,Y+.812*s,-1.522,10.371,1.727,1.52,'Portal',solid='stairs')
  g.steps(0,Y+s*3.282,-.669,10.341,.401,.16725,4,a,'Portal',sides=True)
  for x in [-.027,3.446,-3.446]:
   g.rail([x,Y+s*3.29,-.532],[x,Y+s*1.681,.022],.933,'Nickel',2)
  g.box(s*W,0,-1.491,.373,2*D,6.693,'Portal')
  for y in [-14.546,-11.744,-8.851,-5.927,-2.963,0.,2.963,5.927,8.851,11.744,14.546]:
   g.box(s*W,y,-.516,.562,.383,11.576,'Academy')
   g.box(s*W-s*.278,y,0,.157,.414,2.193,'RoomBlue',solid='frame')
   if y<14:
    g.pane(s*W,y+1.457,5.167,2.918,4.224,90*s)
    for k in [-.653,0,.653]:g.box(s*W,y+1.447+k,5.171,.164,.059,4.197,'Steel',solid='metal')
  for z in [5.318,6.802,8.391,9.326]:g.box(s*W,0,z,.226,2*D,.081,'Alu',solid='metal')
  g.box(s*W,0,9.382,.452,2*D,1.61,'Academy')
  for z in [3.676,4.159,5.106,9.369]:g.box(s*(W+.219),0,z,.263,2*D,.202,'Silver',solid='metal')
  g.box(s*(W-.214),0,.003,.056,2*D,.317,'RafterDark',solid='frame')
  for j in range(17):
   g.box(s*(W-.196),-14.3+(j+.5)*1.685,.29,.082,1.665,2.511,'GymOak',solid='wood')
   g.box(s*(W-.242),-14.3+(j+.5)*1.685,2.769,.058,1.649,.071,'RafterDark',solid=False)
def eaves(g):
 g.box(0,0,10.908,2*W+1.17,2*D+1.185,.318,'RafterDark')
 for s in (-1,1):
  x=s*(W*.5+.025)
  g.box(x,0,11.121,W-.673,2*D-.267,1.105,'Zinc')
  g.box(x,0,12.208,W-.268,2*D+.156,.133,'Silver')
  g.beam([x,-D-.165,14.569],[x,D+.165,14.569],.208,.187,'Zinc','metal')
  for l in [-1,1]:
   y=l*(D+.017)
   q=np.array([[x-W*.5+.128,y,12.313],[x+W*.5-.128,y,12.313],[x,y,14.559]])
   g.add(q[None,::(-l)],'Rafter')
   g.hull(prism3(q,.116),'arch')
   p=x+l*(W*.5-.067)
   roof=[[x,-D-.162,14.566],[p,-D-.162,12.344],[p,D+.162,12.344],[x,D+.162,14.566]]
   g.face(roof if l>0 else roof[::-1],'Arena','metal')
   for Y in np.arange(-14.472,14.86,.968):
    g.beam([x,Y,14.616],[p,Y,12.386],.056,.069,'Zinc',False)
 for y in np.linspace(-13.524,13.524,7):
  for z in [9.488,10.588]:g.box(0,y,z,2*W,.158,.145,'RafterLight',solid='metal')
  for j in range(20):
   x=-W+j*.1*W
   g.beam([x,y,9.541+(j%2)*1.131],[x+.1*W,y,10.672-(j%2)*1.131],.096,.094,'RafterLight','metal')
  for x in [-9.242,-5.872,-2.372,2.372,5.872,9.242]:
   g.pole(x,y,9.218,.232,.293,'Silver',8,'metal',.186)
   g.pole(x,y,9.201,.206,.04,'WhiteLED',8,False)
 for x in np.linspace(-12.049,12.049,8):g.box(x,0,10.275,.133,29.022,.266,'Baffle',solid='metal')
 for s in [-1,1]:
  # Wall scoreboard with realistic display scale, not gameplay UI.
  y=s*(D-.426);a=0 if s>0 else 180
  g.box(0,y,5.281,5.934,.384,3.747,'Steel',solid='metal')
  g.box(0,y-s*.204,5.461,5.645,.074,3.354,'GymBlack',solid='metal')
  g.sign([0,y-s*.253,8.244],'南京审计大学',3.421,.395,a,'Snow')
  g.sign([0,y-s*.253,7.421],'主  队          客  队',4.113,.368,a,'Snow')
  for d in [-1,1]:g.sign([s*d*1.605,y-s*.259,6.417],'00',1.535,1.093,a,'RedLED' if d<0 else 'ExitLight',font='latin')
  g.sign([0,y-s*.262,6.484],':',.212,.643,a,'Snow',font='latin')
def equipment(g):
 # Single-sided fibre grid viewed from either side; a physics sheet fills
 # the net to the tape, leaving the open clearance beneath it.
 for s in [-1,1]:
  C=s*TC
  g.box(C,0.,1.48,9.917,.034,.941,None,solid='net')
  for j in range(99):
   x=C-4.907+j*.1
   g.box(x,0,1.476,.008,.008,.937,'GymBlack',solid=False)
  for j in range(10):g.box(C,0,1.495+j*.098,9.867,.009,.008,'GymBlack',solid=False)
  for z,h in [(1.427,.055),(2.361,.069)]:g.box(C,0,z,9.924,.024,h,'CourtWhite',solid='net')
  for d in [-1,1]:
   x=C+d*4.981
   g.pole(x,0,.0,.058,2.611,'Silver',10,'metal')
   g.pole(x,0,.016,.126,1.983,'DaisBlue',12,'frame')
   g.pole(x,0,.002,.191,.112,'Silver',10,'metal')
   for k in range(9):
    g.pole(C+d*4.478,0,2.417+k*.104,.017,.104,'ClothRed' if k%2==0 else 'CourtWhite',6,'metal')
   for j in [-1,1]:
    g.box(C+d*5.204,j*7.43,.035,.066,.076,.735,'Steel',solid='metal')
    g.box(C+d*5.204,j*7.43,.611,.25,.124,.349,'RoomBlue',solid='frame')
    g.box(C+d*5.204,j*7.43,.001,.271,.231,.073,'Steel',solid='metal')
  # Raised referee station stands beside the outside pole.
  x=C+s*5.697
  for t in [-.322,.322]:
   g.box(x+t,0,0,.062,.061,2.487,'Steel',solid='metal')
   g.beam([x+t,1.16,.003],[x+t,.462,1.459],.061,.059,'Steel','metal')
   g.beam([x+t,.46,1.421],[x+t,.46,2.482],.051,.052,'Steel','metal')
   g.box(x+t,.229,2.419,.056,.483,.059,'Steel',solid='metal')
  for i in range(6):g.box(x,1.106-.116*i,.172+.228*i,.671,.144,.051,'Silver',solid='metal')
  g.box(x,.181,1.379,.713,.716,.111,'DaisBlue',solid='metal')
  for j in [-1,1]:
   y=j*12.841
   for z in [.381,.907]:
    g.box(C,y+(z-.381)*j,z,6.06,.616,.131,'GymOak',solid='wood')
    for t in [-2.81,-1.344,0.,1.344,2.81]:g.box(C+t,y+(z-.381)*j,.023,.104,.501,z-.01,'Steel',solid='metal')
   g.box(C,y+.865*j,.943,6.061,.068,.51,'SeatBlue',solid='frame')
   g.box(C,y+1.452*j,5.811,2.496,.271,2.26,'RoomBlue',solid='frame')
   g.sign([C,y+1.292*j,6.937],'01' if s<0 else '02',1.765,1.393,0 if j>0 else 180,'Snow',font='latin')
def build(p):
 g=court()
 g.box(0,0,-1.396,W*2,D*2,1.396,'SportOak',solid='slab')
 g.floorlight('n2_volley',0,(-12.856,-14.559,12.856,14.559),'volleyball',2048,2048,14,1.133,'SportOak')
 glasswall(g);eaves(g);equipment(g)
 g.pin('沁园体育馆·排球场',[TC,-10.386,.051],90)
 g.finish(p,ao=10,step=1689)
if __name__=='__main__':
 p=Pack('volley')
 build(p);p.save()
