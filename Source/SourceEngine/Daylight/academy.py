"""Min teaching courts and Zhiyuan. Geometry is aligned to the gates, not
the world axes. Room, gallery, entrance and ground are in one connected space."""
from kit import *
from city import world
from raised import relief
from stairwell import Fold,gang,flight
from lessons import PITCH,W,HOUR,YDOOR,REAR,deploy
from amenities import tree
LABELS=['敏达楼','敏行楼','敏知楼','致远楼']
class School:
 def __init__(self,i):
  self.i=i;self.title=LABELS[i];self.zh=i==3;self.md=i==0
  self.f=V(*world().a.objects[[17,18,19,37][i]]['frame'])
  self.a=self.f[3]+A-(90 if self.zh else 0)
  self.g=Geo('a2_site'+str(i),xyz(self.f[:3]),self.a)
  self.w=[-25.975,-25.76,-22.981,-26.019][i]
  self.e=[25.39,25.305,22.191,26.85][i]
  self.r=[7.266,7.266,7.139,6.42][i]
  self.out=self.r+8.657
  self.alc=self.r-3.152
  self.levels=[4,3,4,4][i]
  self.banks={1:self.levels,-1:4 if self.zh else 3}
  self.start=[-17.137,-17.024,-16.297,-17.018][i]
  self.stop=self.start+PITCH*3
  self.fold=Fold(self.w+2.872,-.648)
  self.well=(self.start+2.43,self.stop-2.74)
  self.rooms=[]
  for side in [-1,1]:
   for j in range(self.banks[side]):
    for i in range(3):
     x=self.start+PITCH*(i+.5);y=side*(self.r+4.25);z=j*HOUR
     self.rooms.append((V(x,y,z),-90*side,f'{j+1}{i+(1 if side>0 else 4):02}'))
 def modules(self):return [(self.g.where(v),a+self.a)for v,a,k in self.rooms]
 def front(self,u,v,z):return V(self.e-v,u,z)
 def tile(self,g):
  w=self.w;e=self.e;b=self.r;O=self.out
  # Street entrance has an accessible top sill; courtyard has a real opening to the sky.
  g.box((w+e)/2,0,-1.586,e-w,O*2,1.385,'Granite')
  for side in (-1,1):
   g.box((e+w)/2,(O+.137)*side,-.63,e-w+.68,.366,.664,'Portal')
  ix,jx=self.well
  for floor in range(self.levels):
   z=HOUR*floor
   east=e if not self.zh or floor==0 else (e-7.411 if floor==1 else e-9.924)
   p=sh.box(w,-b+.052,east,b-.052)
   if floor:
    p=p.difference(sh.box(ix,-self.alc,jx,self.alc)).difference(self.fold.hole())
    if self.i in [1,2]and floor==1:p=p.difference(sh.box(e-4.578,-5.51,e+1.1,5.51))
   g.poly(p,z-.218,.218,'Terrazzo','slab')
   # Continuous circuit around the planted central court.
   if floor>0:
    for s in [-1,1]:
     gang(g,(ix,s*self.alc,z),(jx,s*self.alc,z),foot='Nickel')
     gang(g,((ix if s<0 else jx),-self.alc,z),((ix if s<0 else jx),self.alc,z),foot='Nickel')
    if self.i in [1,2] and floor==1:
     gang(g,(e-4.625,-5.561,z),(e-4.625,5.561,z),foot='Nickel')
     for s in [-1,1]:gang(g,(e-4.623,s*5.56,z),(e-.051,s*5.56,z))
    if self.zh:
     t=east-.068
     if floor>1:gang(g,(t,-b+.123,z),(t,b-.123,z),1.082,foot='Steel')
     else:
      for s in [-1,1]:gang(g,(t,s*4.331,z),(t,s*(b-.099),z))
   self.fold.add(g,floor,self.levels,'Portal','Zinc','Edge','Nickel')
   for s in (-1.,1.):
    # Lighting, room bands and signage on the galleries.
    for k in range(8):
     x=self.start+(.54+k)*3.968
     if floor+1<=self.banks[s]:g.box(x,(b-1.378)*s,z+3.868,1.071,.181,.062,'CeilingPanel',solid='metal')
   if floor==0 or floor==1 and self.zh:
    g.light(e-6.08,0,z+3.135,158)
   g.light(w+5.947,-4.26,z+3.29,134)
   if floor<self.levels-1:g.sign([w+.224,-3.757,z+2.504],f'{floor+1}F',1.157,.742,90,'BlueSign')
   for s in [-1.,1.]:
    for x in [ix,jx]:
     g.box(x,s*self.alc,z,.419,.432,HOUR-.165,'Academy',solid='arch')
     g.box(x,s*self.alc,z,.478,.494,.16,'Granite',solid=False)
  # Twin deep roof strips leave the light well open.
  for s,n in self.banks.items():
   r=HOUR*n
   roof=self.alc if n==self.levels else b+.073
   if n<self.levels:
    g.rail((self.start,s*b,r),(self.stop,s*b,r),1.116,'Steel')
   g.box((self.start+self.stop)*.5,s*(roof+O)*.5,r-.443,self.stop-self.start,O-roof,.47,'Lime')
   g.box((self.start+self.stop)*.5,s*(roof+O+.242)*.5,r+.027,self.stop-self.start+.256,O-roof+.241,.126,'RoofZinc')
   g.box((self.start+self.stop)*.5,s*(roof+O)*.5,r+.153,self.stop-self.start,O-roof,.106,'RoofFelt')
   for j in range(4):
    x=self.start+j*PITCH
    g.box(x,(self.r+4.248)*s,-.194,.164,8.681,r-.215,'Academy')
    g.box(x,(self.r+8.629)*s,.016,.273,.168,r-.321,'Lime')
   for j in range(n):
    z=HOUR*j
    g.box((self.start+self.stop)*.5,s*(b+4.241),z+3.603,self.stop-self.start,8.658,.366,'Academy')
    g.box((self.start+self.stop)*.5,s*(O-.039),z+3.647,self.stop-self.start,.254,.198,'Lime')
    g.box((self.start+self.stop)*.5,s*(O+.048),z+.785,self.stop-self.start,.289,.105,'Portal',solid='frame')
  for si,(a,c)in enumerate(((w,self.start),(self.stop,e if not self.zh else e-10.001))):
   if c<a+.1:continue
   n=self.levels if not si or self.zh else 3
   if n<self.levels:continue
   g.box((a+c)*.5,0,n*HOUR-.254,c-a+.165,b*2,.332,'Academy')
   g.box((a+c)*.5,0,n*HOUR+.076,c-a+.397,b*2+.123,.079,'RoofZinc')
  # Deliberate roof over the return walks on the short sides.
  for a,c in [(self.start,ix),(jx,self.stop)]:
   g.box((a+c)/2,0,HOUR*self.levels-.38,c-a,self.alc*2,.423,'Lime')
   g.box((a+c)/2,0,HOUR*self.levels+.043,c-a,self.alc*2,.083,'RoofFelt')
  # Planting, metal drainage edge and paired seat walls.
  centre=(ix+jx)*.5
  for j,x in enumerate((ix+4.093,jx-4.093)):
   g.box(x,0,.024,5.314,3.62,.291,'Edge')
   g.box(x,0,.315,5.073,3.394,.039,'Grass')
   tree(g,x,0,.358,7.933+j*.827,'tree_B' if j else 'tree_A',j*61,.869)
   for s in [-1,1]:
    g.box(x,s*1.869,.251,4.896,.466,.132,'Portal')
    for t in [-1.,0.,1.]:g.box(x,s*1.869+t*.135,.383,4.902,.124,.052,'Wood',solid='wood')
   for s in [-1,1]:g.box(x+2.774*s,0,.006,.088,3.71,.019,'Steel',solid=False)
  g.floorlight('n2_ct'+str(self.i),0.,(w-.02,-b-.1,e+.02,b+.1),'terrazzo',1024,512,8,1.095,'Terrazzo')
 def numbers(self,g):
  for pt,a,num in self.rooms:
   x,y,z=pt
   s=1 if y>0 else -1
   yp=self.r*s;ang=0 if s>0 else 180
   d=x+s*(YDOOR-1.201)
   g.box(d,yp-.141*s,z+2.09,.609,.06,.362,'BlueSign',solid='frame')
   g.sign((d,yp-.183*s,z+2.302),num,.412,.191,ang,'Snow',font='latin')
   g.box(d,yp-.179*s,z+2.133,.457,.013,.024,'MutedGold',solid=False)
   for u in [-1.,1.]:
    q=x+s*(YDOOR if u>0 else REAR)
    g.box(q,yp-.137*s,z+2.628,.529,.046,.192,'Edge',solid='metal')
    g.sign((q,yp-.175*s,z+2.724),self.title+' '+num,.483,.108,ang,'Ink')
   if num.endswith('02')or num.endswith('05'):g.light(x,y,z+3.015,166,(241,235,217),388)
 def corner(self,g,a,c,s,levels,onEast):
  # Side wings are solid service cores. Deep sill reveals and mullions are
  # separate from classroom windows. Continuous parapet behind the eave.
  R=self.r;O=self.out;X=(a+c)*.5;Y=s*(O+R)*.5
  H=levels*HOUR+(.69 if onEast else .29)
  width=c-a;depth=O-R
  g.box(X,Y,-.179,width,depth,H+.179,'Academy')
  g.box(X,Y,H,width+.451,depth+.462,.203,'Lime')
  g.box(X,Y,H+.203,width+.362,depth+.37,.096,'Zinc')
  g.box(X,Y,H+.299,width+.125,depth+.127,.092,'RoofFelt')
  g.box(X,Y,.006,width+.034,depth+.046,.466,'Portal',solid=False)
  def bay(x,y,angle,length,divs,inward=False):
   def pos(u,z,d):return V(x,y,0)+V(u,-d,z)@rot(angle)
   L=length/divs
   for j in range(levels):
    h=HOUR*j
    g.box(*pos(0,h+3.61,.046),length+.032,.139,.182,'Lime',angle,False)
    for i in range(divs):
     u=(i+.5)*L-length*.5
     if onEast and not inward and i==divs-1 and not self.zh and angle==90:
      ww=1.03
     else:ww=L*.746
     g.box(*pos(u,.812+h,.046),ww,.108,2.329,'Steel',angle,False)
     g.box(*pos(u,.859+h,.104),ww-.105,.027,2.215,['RoomPale','RoomBlue','RoomDark','RoomGrey','RoomWarm'][(i+2*j+(1 if s>0 else 3))%5],angle,False)
     g.box(*pos(u,h+.735,.104),ww+.217,.232,.09,'Porcelain',angle,'frame')
     g.box(*pos(u,2.707+h,.142),ww-.081,.042,.042,'Nickel',angle,False)
     for b in ([-.244,0,.244]if ww>2.83 else[0]):
      g.box(*pos(u+b*ww,.846+h,.133),.045,.057,2.213,'Steel',angle,False)
    if self.zh and inward:
     for f in range(4):
      g.box(*pos(0,h+1.099+f*.231,.257),length-.287,.195,.048,'Nickel',angle,'metal'if f%2 else False)
  bay(c if onEast else a,Y,90 if onEast else -90,depth,3)
  bay(X,s*O,180 if s==1 else 0,width,max(2,round(width/3.42)))
  if onEast:
   bay(X,s*R,0 if s==1 else 180,width,max(2,round(width/3.58)),True)
   if self.i!=3:
    dim=width*.416
    g.box(c-dim*.5-.188,Y,H+.302,dim,4.991,.879,'Lime')
    g.box(c-dim*.5-.188,Y,H+1.181,dim+.394,5.088,.081,'Zinc')
    for j in range(5):g.box(c-.181,Y,H+.463+j*.093,.083,2.727,.039,'Zinc',solid=False)
 def rear(self,g):
  w=self.w;R=self.r
  g.box(w-.483,0,-.539,1.031,2*R,.393,'Portal')
  g.box(w-.118,0,-.217,.237,2*R,.208,'Paver')
  g.box(w+.046,0,-.006,.212,7.262,3.978,'Deyi')
  g.box(w-.073,0,.887,.065,6.417,2.397,'Window',solid=False)
  for u in [-2.866,-1.477,0.,1.477,2.866]:
   g.box(w-.113,u,.87,.109,.073,2.426,'Silver',solid=False)
  for s in [-1.,1.]:
   y=(R+3.61)*s/2
   g.door(w+.104,y,0,2.13,2.634,-90,'Steel')
   for r in [-1,1]:
    g.box(w+.104,y+r*(1.16+(R-5.93)/4),0,.24,(R-5.93)/2,2.782,'Academy')
   g.box(w+.083,y,2.745,.294,R-3.572,1.241,'Deyi')
   g.box(w-.128,y,2.784,.136,1.419,.651,'BlueSign',solid='frame')
   g.sign((w-.216,y,3.113),self.title,1.16,.362,-90,'Snow',font='ink')
   g.box(w-.823,y,3.473,1.789,R-3.126,.105,'Edge')
   g.box(w-.397,y,3.426,.419,.62,.061,'BrightStrip',solid='metal')
  for j in range(1,self.levels):
   z=HOUR*j
   g.box(w+.143,0,z-.213,.329,2*R,.961,'Academy')
   g.box(w+.145,0,z+3.242,.319,2*R,.806,'Deyi')
   for k in range(9):
    yw=R/4.5
    y=(k-4)*yw
    g.box(w+.095,y-yw*.5,z+.694,.179,.089,2.644,'Zinc')
    g.pane(w+.136,y,z+.71,yw-.068,2.581,-90)
    g.box(w+.081,y,z+2.704,.126,yw,.053,'Steel',solid=False)
  # Frosted stair windows and fire exit signs face the landing.
  for j in range(self.levels):
   t=HOUR*j
   for s in [-1,1]:
    g.box(w+.177,s*(R-.058),t,.362,.17,HOUR-.125,'Lime')
   g.box(w+2.895,-R+.012,t+.031,2.865,.064,3.481,'Lime',solid=False)
   g.box(w+2.895,-R+.057,t+1.218,1.271,.061,1.264,'Deyi',solid='frame')
   g.sign((w+2.895,-R+.119,t+1.887),str(j+1)+' F',.827,.709,180,'BlueSign',font='latin')
 def entrance(self,g):
  r=self.r;e=self.e
  def b(u,v,z,wide,deep,h,k,solid=True):g.box(*self.front(u,v,z),wide,deep,h,k,90,solid)
  # Three deep bays in light stone. The middle one remains clear on axis.
  a=4.296;top=7.161
  for s in [-1,1]:
   b(s*a*.5,.41,0,.727,1.411,top,'Deyi')
   b(s*6.449,.516,0,.873,1.717,top,'Deyi')
   b(s*(r-.174),.23,.004,.476,.742,top+.641,'Academy')
   for h in np.arange(.396,top-.11,.731):
    for u in (s*a*.5,s*6.449):
     b(u,-.344 if abs(u)>5 else -.295,h,.872 if abs(u)>5 else .731,.013,.015,'Granite',False)
  b(0,.548,top,13.968,1.894,1.706,'Deyi')
  b(0,.513,top+1.691,14.327,1.984,.152,'Portal')
  b(0,-.401,top+.876,13.97,.013,.014,'Granite',False)
  for u in np.arange(-6.133,6.4,1.12):b(u,-.403,top+.017,.013,.012,1.65,'Granite',False)
  relief(g,self.front(0,-.417,8.056),self.title,4.721,.989,90,'BlueSign','Steel','ink',d=.086,eps=1.731,lux=1.05)
  for i in range(3):
   u=(i-1)*a
   if self.md:
    g.door(*self.front(u,1.004,.0),3.073,2.722,90,'Steel',1.)
    b(u,.437,3.054,3.681,1.241,1.602,'Deyi')
    b(u,1.032,2.826,3.628,.218,.235,'Steel')
    for j in [-1,0,1]:
     g.pane(*self.front(u+j*1.07,.404,4.667),1.067,2.496,90)
     b(u+j*1.07-.538,.398,4.626,.071,.148,2.586,'Nickel')
    b(u,.354,6.611,3.608,.147,.074,'Steel')
    b(u,.143,4.631,2.239,.221,.63,'Lime')
    b(u,.02,4.713,1.787,.053,.427,'RoomDark',False)
   else:
    # Outdoor porticoes have two-storey headroom.
    b(u,2.384,7.787,3.672,3.003,.115,'Ceiling')
    for t in [-1.,1.]:b(u+t*1.134,2.589,7.704,.762,1.081,.053,'CeilingPanel','metal')
  b(0,.268,8.711,2*r,.441,.451,'Academy')
  for i in range(6):
   u=(i-2.5)*2.319
   b(u-1.157,.329,9.126,.249,.557,2.566,'Lime')
   g.pane(*self.front(u,1.026,9.129),2.156,2.583,90)
   for du in [-.586,0,.586]:b(u+du,1.,9.128,.053,.076,2.59,'Nickel',False)
   b(u,.987,11.211,2.157,.115,.046,'Steel',False)
   if not self.md:g.pole(*self.front(u-1.15,-.128,8.968),.144,3.009,'Edge',14)
  b(0,.659,11.691,r*2,.639,.587,'Lime')
  b(0,.441,12.132,r*2+.629,2.02 if self.md else 4.369,.389,'Lime')
  b(0,.441,12.516,r*2+.678,2.027 if self.md else 4.422,.093,'Zinc')
  if self.md:
   g.rail(self.front(-r+.299,.372,12.603),self.front(r-.299,.372,12.603),1.012,'Steel')
  else:
   # Rail at the top of the portico stays behind the columns.
   g.rail(self.front(-r+.329,.37,8.822),self.front(r-.329,.37,8.822),.965,'Steel')
  if self.levels==4:
   # Three-storey bridge with roof access from the fourth-floor gallery.
   g.rail(self.front(-r+.145,-.211,12.61),self.front(r-.155,-.211,12.61),1.043,'Steel')
  b(0,-.317,-.462,14.365,.643,.462,'Portal')
  b(0,-.812,-.438,14.39,.352,.321,'Edge')
  b(-6.42,-.359,1.407,.423,.044,.36,'BlueSign','frame')
  g.sign(self.front(-6.42,-.396,1.602),f'T0{self.i+1}',.324,.161,90,'Snow')
 def zhi(self,g):
  r=self.r;e=self.e;stop=self.stop
  def b(u,v,z,w,d,h,k,solid=True):g.box(*self.front(u,v,z),w,d,h,k,90,solid)
  length=7.411
  h=HOUR/24
  # Wide external staircase, dual round blue lights, paired triple handrails.
  flight(g,self.front(0,0,.005),8.46,24,length/24,h,90,'Portal','Concrete','Silver','Zinc')
  for s in [-1,1]:
   for off in [.166,.339]:
    v=s*(4.192+off)
    g.rail(self.front(v,0,.095),self.front(v,length,HOUR+.095),.991+off*.19,'Zinc',5)
   for i in range(4):
    v=s*(4.771+.18*i)
    b(v,3.674,.006,.161,7.306,.079,'Concrete')
   x=4.776*s
   g.pole(*self.front(x,4.998,0),.092,4.764,'BlueSign',10)
   g.pole(*self.front(x,4.998,4.569),.139,.31,'Silver',10)
   g.pole(*self.front(x,4.998,4.816),.076,.249,'WhiteLED',16,'metal',.284)
   g.pole(*self.front(x,4.998,5.065),.283,.173,'WhiteLED',16,'metal',.077)
   for j in range(6):
    b(s*(r-.104),1.618+j*1.617,1.47,.059,1.086,4.968,'Nickel','metal')
    for t in range(11):
     b(s*(r-.067),1.618+j*1.617,1.516+t*.443,.117,1.074,.041,'Zinc',False)
   # End fill under steps with an undercroft and a through passage on either side.
   g.beam(self.front(s*4.391,.16,.207),self.front(s*4.391,7.317,4.196),.13,.155,'Concrete','base')
  b(0,7.599,0,8.481,.421,4.074,'Academy')
  b(0,-.332,-.438,8.849,.665,.312,'Edge')
  for t in [9.922,10.486]:
   for u in [-r+.063,-4.57,-1.97,1.97,4.57,r-.063]:
    b(u,t,HOUR-.142,.329,.369,3*HOUR+.382,'Lime')
  # Portal bridge and horizontal inscription seen from the stair foot.
  for z in [2*HOUR,3*HOUR,4*HOUR]:
   b(0,10.016,z-.738,2*r,.609,.811,'Deyi')
   b(0,10.144,z+.133,2*r,.539,.096,'Portal')
   if z>=3*HOUR:g.rail(self.front(-r+.152,9.99,z+.227),self.front(r-.152,9.99,z+.227),.903,'Steel')
  relief(g,self.front(0,9.703,2*HOUR-.337),'致远楼',3.339,.563,90,'BlueSign','Steel','ink',d=.066,eps=1.727)
  # Laboratory screen at the landing. Leave both sides open to the teaching galleries.
  b(0,12.26,HOUR,5.642,.205,2.792,'BlueSign')
  for j in range(60):
   b((j-29.5)*.091,12.131,HOUR+.031,.055,.074,2.737,'Railing',False)
  b(0,12.069,HOUR+1.018,5.409,.075,.802,'Lime',False)
  g.sign(self.front(.14,12.008,HOUR+1.513),'江苏省公共工程审计重点实验室',4.387,.273,90,'Ink',font='bold')
  g.sign(self.front(.14,12.006,HOUR+1.191),'JIANGSU PUBLIC PROJECT AUDIT LABORATORY',4.217,.094,90,'BlueSign',font='latin')
  for u in np.arange(-r+.4,r,.309):b(u,11.145,HOUR*2-.551,.068,1.632,.132,'Steel',False)
  for u in [-4.579,-2.35,0,2.35,4.579]:g.pole(*self.front(u,11.16,HOUR*2-.592),.093,.091,'BrightStrip',10)
  # The open outline over the stair is visible against the sky, not a glass roof.
  for u in [-r+.21,-3.205,0.,3.205,r-.21]:
   b(u,10.018,HOUR*4+.147,.216,.275,2.73,'Concrete')
  for u in [-r+.176,r-.176]:
   b(u,5.52,HOUR*4+2.826,.243,9.312,.274,'Concrete')
   for v in [.881,3.918,6.926]:b(u,v,HOUR*4+.129,.234,.231,2.781,'Concrete')
  b(0,10.018,HOUR*4+2.826,r*2,.281,.273,'Concrete')
  g.light(e-11.041,0,HOUR+2.93,261,(237,246,253),430)
 def generate(self,p):
  g=self.g
  self.tile(g)
  self.numbers(g)
  for s in (-1,1):
   self.corner(g,self.w,self.start,s,self.levels,False)
   self.corner(g,self.stop,self.e,s,4 if self.zh else self.banks[s],True)
  self.rear(g)
  if self.zh:self.zhi(g)
  else:self.entrance(g)
  g.pin(self.title,self.front(0,-1.082,.054),180)
  g.finish(p,ao=9,step=2750)
  print(self.title,len(self.rooms),'classrooms',flush=True)
def main():
 schools=[School(i)for i in range(4)]
 p=Pack('academy')
 for school in schools:school.generate(p)
 deploy(p,[spot for school in schools for spot in school.modules()])
 p.save()
if __name__=='__main__':main()
