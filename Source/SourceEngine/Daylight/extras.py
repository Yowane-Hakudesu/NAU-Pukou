"""Campus landmarks, track furniture and first-person sports equipment."""
from kit import *
from city import world,frame
from raised import relief
from amenities import tree
from rainbow import shrub
import terrain2
def space(i,name,offset=(0.,0.,0.),z=.0,angle=.0):
 o=world().a.objects[i]['frame']
 return Geo('sup_'+name,frame(i,np.array(o[:3])+V(*offset)@rot(o[3]))+V(0,0,z*M),A+o[3]+angle)
def field(i=150):return space(i,'runp'if i==145 else 'qinp',z=.048)
def netting():
 # One trilinearly filtered lattice. This removes thousands of thin edges
 # from distant views while leaving the back, roof and side nets physical.
 im=Image.new('RGBA',(256,256),(224,228,229,0));d=ImageDraw.Draw(im)
 for v in range(-1,257,32):
  d.rectangle((v,0,v+1,255),fill=(224,228,229,229))
  d.rectangle((0,v,255,v+1),fill=(224,228,229,229))
 vtf(ASSET/'n2_goal',im,False)
 vmt(ASSET/'n2_goal','UnlitGeneric',{'$basetexture':'nau/n2_goal','$model':1,'$nocull':1,'$translucent':1,'$surfaceprop':'cloth'})
def goals(p,i):
 g=field(i);large=i==145
 L=(52.5*25.1 if large else 40.5*25.)/M
 # The goal mouth keeps regulation player height even though the aerial
 # survey has to be compressed to fit on one Source map.
 for s in [-1,1]:
  y=L*s
  g.rod([-3.72,y,2.5],[3.72,y,2.5],.061,'Snow',14,'metal')
  g.rod([-3.72,y+1.709*s,2.033],[3.72,y+1.709*s,2.033],.032,'Portal',10,'metal')
  g.rod([-3.72,y+1.735*s,.04],[3.72,y+1.735*s,.04],.035,'Snow',8,'metal')
  def net(v,w,h):
   g.exact(T4(v),UV4*[w,h],'n2_goal')
   g.hull(prism3(np.asarray(v),.059),'net')
  net([[-3.722,y+1.735*s,.04],[3.722,y+1.735*s,.04],[3.722,y+1.709*s,2.033],[-3.722,y+1.709*s,2.033]],7.5,2.)
  net([[-3.722,y,2.5],[3.722,y,2.5],[3.722,y+1.709*s,2.033],[-3.722,y+1.709*s,2.033]],7.5,1.875)
  for j in [-1,1]:
   x=j*3.72
   g.pole(x,y,-.114,.06,2.646,'Snow',14,'metal')
   side=[[x,y,.04],[x,y+1.735*s,.04],[x,y+1.709*s,2.033],[x,y,2.51]]
   net(side,1.75,2.125)
   for a,b in zip(side,side[1:]):g.rod(a,b,.037,'Silver',9,'metal')
   for w in [-.088,.088]:g.box(x+w,y+1.687*s,.005,.117,.236,.075,'Steel',solid='metal')
  g.pin(('润园' if large else '沁园')+'球场'+('北'if s>0 else '南')+'门',[1.,y-s*2.217,.173],s*90)
 g.finish(p,ao=6,step=1185)
MX=23.769; QDEP=.753; QR=.335; QN=8; AISLES=(-18.25,0.,18.25)
def terrace(p):
 g=field();g.tag='sup_qsteps'
 ys=[-21.447,-19.325,-17.175,-1.075,1.075,17.175,19.325,21.447]
 # Aisles split the tall terraces into two familiar stair risers.
 for j in range(QN):
  for i,(a,b) in enumerate(zip(ys,ys[1:])):
   n=1 if i%2==0 else 2
   for k in range(n):
    z=QR*(j+(1+k)/n);x=-MX-(j+(k+.5)/n)*QDEP
    g.box(x,(a+b)*.5,-1.343,QDEP/n,b-a,z+1.343,'OldGranite'if n==1 else 'Paver',solid='stairs',lux=.77 if n==1 else .94)
    g.box(x+QDEP/(2*n)-.06,(a+b)*.5,z-.007,.107,b-a-.013,.015,'ZeSlate' if n==1 else 'Lime',solid=False)
    if n==1 and b-a>5:
     for y in np.arange(a+.916,b-.751,1.727):
      g.box(x,y,z-.012,QDEP-.027,.016,.018,'Steel',solid=False)
  for s in [-1,1]:
   y=s*21.582
   g.box(-MX-(j+.5)*QDEP,y,-1.373,QDEP,.267,(j+1)*QR+1.652,'Granite',solid='stairs')
 z=QR*QN;x=-MX-QN*QDEP
 g.box(x-.912,0,-1.371,1.824,43.43,z+1.371,'OldGranite',solid='stairs')
 g.rail([x-1.694,-21.544,z],[x-1.694,21.544,z],1.092,'Snow',27)
 for s in [-1,1]:
  g.rail([-MX,s*21.588,.237],[x,s*21.588,z+.219],1.033,'Snow',5)
  g.rail([x,s*21.588,z+.214],[x-1.695,s*21.588,z+.214],1.033,'Snow',2)
  # At the opening in the fence leave a wide approach to each aisle.
  for a,b in [(1.134,16.962),(19.451,21.351)]:
   g.rail([-22.648,s*a,-.005],[-22.648,s*b,-.005],.962,'Snow')
 for s in [-1,1]:
  for y in [-20.416,-11.177,10.934,20.537]:
   x=22.633*s
   g.pole(x,y,-.816,.057,5.482,'Silver',9,'metal',.039)
   g.pole(x,y,-.327,.121,.611,'Steel',8,'metal')
   g.beam([x,y,4.473],[x-s*.324,y,4.744],.066,.074,'Alu','metal')
   g.rod([x-s*.365,y-.229,4.666],[x-s*.365,y+.229,4.666],.079,'Steel',6,'metal')
   g.box(x-s*.421,y,4.512,.083,.488,.294,'Steel',solid='metal')
   g.box(x-s*.475,y,4.539,.032,.451,.225,'ColdWhite',solid=False)
 g.pin('沁园操场·台阶看台',[-25.886,6.34,1.273],0)
 g.finish(p,ao=8,step=1602)
def southbank(p):
 g=field();g.tag='sup_qhedge'
 # The rows of clipped box on the bank read left to right from the track.
 rng=np.random.default_rng(525902)
 letters=[
 [(0,0,0,1),(0,1,1,0),(1,0,1,1)],
 [(0,0,.437,1),(.437,1,.578,1),(.578,1,1,0),(.229,.402,.786,.402)],
 [(0,1,0,.291),(0,.291,.091,.106),(.091,.106,.277,.0),(.277,0,.723,0),(.723,0,.909,.106),(.909,.106,1,.291),(1,.291,1,1)]]
 for j,strokes in enumerate(letters):
  planted=[]
  for x0,y0,x1,y1 in strokes:
   count=math.ceil(math.hypot((x0-x1)*5.811,(y0-y1)*4.478)/.305)
   for t in np.linspace(0,1,count+1):
    x=8.264-j*8.264+(x0+(x1-x0)*t-.5)*-5.811
    y=-45.816-(y0+(y1-y0)*t)*4.478
    if any(math.hypot(x-q,y-r)<.243 for q,r in planted):continue
    planted.append((x,y))
    z=terrain2.ground(g.where([x,y,.0])[:2])/M-3.098
    shrub(g,x,y,z-.106,.872,.743,.673+rng.random()*.128,rng,'Moss')
    # Contrasting leaf tips preserve the outline in green weather.
    for k in [-1,0,1]:
     o=V(x+.206*k,y+rng.uniform(-.137,.137),z+.486+rng.random()*.153)
     g.pole(*o,.158,.061,'Leaf5'if k==0 else'MossPale',6,False,.079)
 for s in [-1,1]:
  g.rail([s*.11,-44.661,.003],[s*10.928,-44.661,.003],.833,'Snow',8)
  for i in range(6):
   x=-16.823+i*6.531+rng.uniform(-.734,1.251);y=-52.87-(s+1)*1.351
   z=terrain2.ground(g.where([x,y,.0])[:2])/M-3.098
   tree(g,x,y,z-.052,rng.uniform(5.5,9.53),'tree_A' if i%2 else'tree_B',rng.random()*360,.739)
 # Flag pole at the head of the curve.
 x=4.083;y=-43.964
 g.box(x,y,-.848,1.321,1.125,1.012,'OldGranite')
 g.box(x,y,.156,.933,.926,.239,'Portal')
 g.pole(x,y,.391,.098,10.23,'Silver',10,'metal',.056)
 g.pole(x,y,10.592,.09,.161,'ScriptGold',8,'metal',.02)
 g.finish(p,ao=6,step=1701)
def crown(p):
 g=space(33,'crown',(-32.619,16.247,22.674))
 # Roof frame of the square corner block seen from Qinyuan.
 r=3.47
 g.box(0,0,-.235,7.495,7.496,.637,'Slate')
 for i in range(4):
  a=i*90.;mat=rot(a)
  def at(x,y,z):return V(x,y,z)@mat
  g.box(*at(-r,-r,.285),.441,.45,5.613,'ZeSlate',a)
  g.box(*at(.0,-r,5.568),2*r-.198,.471,.491,'Steel',a,solid='metal')
  g.box(*at(.0,-r,6.023),2*r+.493,.493,.121,'Alu',a,solid='metal')
  g.box(*at(.0,-r+1.081,.263),4.73,.331,1.764,'Silver',a,solid='metal')
  # Arch spandrels stop below the open square coping.
  t=np.linspace(-pi*.5,pi*.5,16)
  for j,k in zip(t,t[1:]):
   u,v=2.367*sin(j),2.367*sin(k)
   z1,z2=1.937+1.948*cos(j),1.937+1.948*cos(k)
   lo=at(u,-r+.932,z1);hi=at(v,-r+.932,z2)
   g.beam(lo,hi,.347,.217,'ZeSlate','metal')
   g.face([lo,hi,at(v,-r+.932,4.346),at(u,-r+.932,4.346)],'Steel','metal')
   g.face([at(u,-r+1.152,z1),at(u,-r+1.152,4.346),at(v,-r+1.152,4.346),at(v,-r+1.152,z2)],'Steel')
  for x in [-2.867,2.867]:
   g.box(*at(x,-r+1.025,.437),1.024,.401,3.921,'Steel',a,solid='metal')
  g.box(*at(0,-r+1.063,4.27),6.776,.532,.186,'ZeSlate',a,solid='metal')
  g.box(*at(-r,-r,6.104),.029,.031,.398,'Steel',a,False)
 g.finish(p,ao=8,step=1253)
def gallery():
 return space(125,'centre',(15.,-11.,.1))
def island(p):
 g=gallery()
 def centre(t):return (frame(125,np.array(world().a.objects[125]['frame'][:3])+np.asarray(t))-g.anchor)@rot(-A)/M
 # Sparse circuitry detail on the blue stone pedestal.
 g.pole(0,.631,-.685,4.731,.806,'OldGranite',46)
 g.pole(0,.834,.089,4.324,.145,'Granite',44)
 g.pole(0,1.248,.213,4.078,.167,'Soil',44,'wood')
 g.arc(0,.788,4.332,.204,.133,.065,-24,211,'Silver',39,'arch')
 y=-3.236
 g.box(0,y,.086,8.479,.675,1.069,'Portal')
 g.box(0,y-.366,.217,8.232,.085,.829,'CourtWhite')
 g.box(-1.412,y-.421,.181,5.594,.167,.913,'RoomBlue')
 g.box(-1.752,y-.528,.209,4.865,.062,.854,'CourtBlue',solid=False)
 for j in range(4):
  for s in [-1,1]:
   z=.32+j*.157;off=(j%3)*.188
   x=-1.752+s*2.263
   u=-1.752+s*(1.764-off)
   v=-1.752+s*(1.571-off)
   t=-1.752+s*(.457+.2*((3-j)%3))
   pts=[(x,y-.565,z),(u,y-.566,z),(v,y-.565,z+.094),(t,y-.565,z+.094)]
   for a,b in zip(pts,pts[1:]):g.beam(a,b,.013,.023,'DaisBlue',False)
   g.rod([t,y-.563,z+.094],[t,y-.593,z+.094],.044,'RoomBlue',8,False)
 for k,txt in enumerate(['中央预算内投资支持重大项目','长三角一体化发展国家重大战略项目']):
  g.sign([2.793,y-.426,.774-k*.292],txt,2.374,.195,0,'BlueSign',font='bold')
 # The illuminated S is built as a free-standing metal channel.
 C=V(-3.253,y-.236,2.016)
 for i in range(2):
  v=np.array([[.721,-.19,.345],[.211,-.19,.757],[-.059,-.19,.661],[-.266,-.19,.39],[-.203,-.19,.169],[.064,-.19,-.238],[-.061,-.19,-.439]])
  if i:v=v*[-1,1,-1]
  for a,b in zip(v,v[1:]):
   g.beam(C+a,C+b,.204,.235,'DaisBlue','frame')
   g.beam(C+a-[0,.094,0],C+b-[0,.094,0],.131,.221,'Snow','frame')
   g.rod(C+b+[0,.083,0],C+b-[0,.164,0],.112,'Snow',10,False)
 text='长三角社会救助公共服务平台'
 # Back plate keeps the metal text readable from the gardens as well.
 g.box(.684,y-.019,1.171,6.947,.141,.077,'Steel',solid='metal')
 relief(g,V(.684,y-.143,1.484),text,6.791,.488,0,'BlueSign','Steel','bold',d=.093,eps=4.1,lux=1.115)
 g.box(.684,y-.151,1.224,6.801,.191,.483,None,solid='metal')
 for i in range(len(text)):
  g.beam([.684+(i-6)*.522,y-.062,1.155],[.684+(i-6)*.522,y-.062,1.391],.084,.059,'Silver',False)
 for x in [-2.992,-1.643,.31,2.322,3.117]:
  yy=-3.98
  g.box(x,yy-.049,.061,.282,.293,.167,'Steel',solid='metal')
  g.box(x,yy-.054,.192,.224,.17,.063,'WhiteLED',solid=False)
 tree(g,-1.689,.118,.374,4.949,'tree_A',62.,.871)
 tree(g,1.916,.471,.357,4.428,'tree_B',91.,.893)
 tree(g,-.137,2.315,.357,5.164,'tree_A',29.,.864)
 rng=np.random.default_rng(8391)
 for j in range(27):
  theta=j*2.*pi/27.
  shrub(g,cos(theta)*3.515,1.176+sin(theta)*3.148,.337,.916,.764,rng.uniform(.51,.797),rng,'Moss' if j%3 else'MossPale')
 # Curved covered walk on the slanted side, with outward leaning columns.
 def path(t,r=0.,z=0.):
  u=-7.762+37.748*t;v=12.144+5.794*sin(t*pi)+r
  X,Y,_=V(u,v,.0)@rot(-54.)
  P=centre([X-18,Y-7.,.10])
  P[2]=8.759+.492*math.sin(t*pi)+z
  return P
 for i in range(32):
  a=i/32;b=(i+1)/32
  for q in [-2.89,1.194]:
   g.beam(path(a,q),path(b,q),.229,.392,'Academy','arch')
  g.face([path(a,-3.,.109),path(b,-3.,.109),path(b,1.2,.109),path(a,1.2,.109)],'Lime','arch')
  g.face([path(a,1.2,.096),path(b,1.2,.096),path(b,-3.,.096),path(a,-3.,.096)],'Slate')
  g.beam(path(a,-3.24,-.017),path(a,1.49,-.017),.139,.164,'Alu','metal')
  if i%4==0:
   post=path(a,.34);foot=path(a,.856);foot[2]=-.23
   g.rod(foot,post,.189,'CourtWhite',10,'arch',.147)
   g.rod(foot+[0,0,.261],foot+[0,0,.611],.224,'Granite',10,'arch')
   g.beam(post-[0,0,.423],path(a,1.56,-.098),.153,.148,'Snow','arch')
   g.beam(post-[0,0,.691],path(a,-2.516,-.164),.181,.161,'Snow','arch')
 for j in range(6):
  g.beam(path(0,-3.09+j*.764,-.072),path(0,-2.675+j*.764,-.072),.211,.21,'Lime','arch')
 g.pin('大学生活动中心',[1.,-8.767,.067],90.)
 g.finish(p,ao=11,step=1470)
def build():
 netting()
 p=Pack('extra')
 goals(p,145);goals(p,150)
 terrace(p);southbank(p);crown(p);island(p)
 p.save()
if __name__=='__main__':build()
