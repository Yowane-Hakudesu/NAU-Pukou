"""Open-air performance space, secondary survey photographs 15–16.
Canonical local coordinates. The seats are on the positive-Y / NW side.
"""
from geom import *
from terrain import G
from architecture import site
from random import Random
U=Random(447).uniform
uv=(846.18,747.2)
grade=17.77
turn=42.
def bowl(x,y,z,a):
 # Roll the existing terrain into the buried tiers. Keep the central trough empty.
 X,Y,t=G.cell(x,y,37,37)
 R=np.hypot(X-x,Y-y)
 L=-(X-x)*sin(radians(a))+(Y-y)*cos(radians(a))
 edge=np.clip((L+6.)/6.,0,1)
 slope=np.clip((R-14.75)/7.32,0,1.)
 rim=(R-14.65)/1.94
 Z=z-.12+np.minimum(.88,edge)*2.416*slope+np.clip(rim,-1.51,0)
 Z-=np.maximum(0,1-(L+2)/6).clip(0,1)*np.clip((R-14.7)*.048,0.,.35)
 Z+=np.clip(R-24.13,0,5.7)*.305*edge
 Z=np.minimum(Z,z+2.125+np.clip(R-24.25,0,6)*.313)
 Z-=.218*np.clip((24.6-R)/1.25,0.,1.)
 blend=np.clip((35.-R)/6.73,0,1)*np.clip((L+30.)/10.82,0,1)
 blend=blend*blend*(3-2*blend)
 G.grid[t]+=blend*(Z-G.grid[t])
 # A final constraint protects the upper walk from adjacent pavement grades.
 G.protect(ring(27.,0,360,72,x,y))
 for rad in (13,14,14.7,15.1,16.6,18.7,20.8,22.1,24.23,24.92,27.,29.):
  G.morepoints.append(np.asarray(ring(rad,-42,222,63,x,y)))
def wall(m):
 z0=.329
 # Shallow splayed stone wings with side entrances and four square acoustic piers.
 m.box(0,-5.275,z0,5.69,.571,3.741,'MusicStone')
 m.box(0,-5.275,4.06,5.76,.648,.045,'Edge')
 for x in (-1.394,-.47,.47,1.394):
  m.box(x,-4.852,z0,.311,.36,4.194,'MusicStone')
  m.box(x,-4.852,4.508,.327,.381,.052,'StoneBorder')
  for j in range(1,7):
   m.box(x,-4.681,z0+.598*j,.315,.023,.01,'StoneBorder')
 blocker('CUL-03 screen',0,-5.06,.33,5.66,.9,4.18,parent=m.frame)
 for s in (-1,1):
  a=s*12.7
  def plus(i,j):return at(2.23*s,-5.217,a,s*i,j)
  def bx(i,j,z,w,d,h,mat):m.box(*plus(i,j),z,w,d,h,mat,a)
  bx(1.39,0,z0,2.78,.676,3.07,'MusicStone')
  bx(3.91,0,2.495,2.26,.676,.904,'MusicStone')
  bx(4.72,0,z0,.64,.676,2.24,'MusicStone')
  bx(2.499,0,3.398,5.102,.713,.052,'StoneBorder')
  # Negative grooves with semicircular crowns, raised reveals and returns.
  for u in (.68,1.395,2.11):
   bx(u,.344,z0+.04,.407,.018,2.158,'StoneBorder')
   bx(u,.359,z0+.04,.353,.012,2.117,'MusicStone')
   for v in (-.241,.241):bx(u+v,.452,z0,.118,.22,2.107,'MusicStone')
   for i in range(12):
    th=pi*i/12;ph=pi*(i+1)/12
    x0,x1=.18*cos(th),.18*cos(ph);z1,z2=2.435+.18*sin(th),2.435+.18*sin(ph)
    def P(dx,j,dz):return (*plus(u+dx,j),dz)
    quad=[P(x0,.562,z1),P(x1,.562,z2),P(x1,.562,2.705),P(x0,.562,2.705)]
    m.face('MusicStone',*(quad[::-1] if s>0 else quad))
    m.face('StoneBorder',P(x0,.345,z1),P(x1,.345,z2),P(x1,.562,z2),P(x0,.562,z1))
  for u in (.181,1.037,1.751,2.61):bx(u,.43,z0,.36 if u in (.181,2.61) else .164,.264,2.444,'MusicStone')
  bx(1.39,.44,2.702,2.783,.241,.696,'MusicStone')
  bx(4.721,.452,.326,.641,.213,3.067,'MusicStone')
  bx(3.567,.45,2.499,1.702,.215,.896,'MusicStone')
  for u,w in ((1.39,2.78),(4.72,.64)):blocker('CUL-03 wing',*plus(u,.116),z0,w,.9,3.08,a,m.frame)
  for u in (1.,3.42):
   x,y=plus(u,1.09)
   m.box(x,y,.324,.269,.217,.142,'Black',a)
   m.box(x,y,.46,.224,.179,.015,'Lantern',a)
   lamp('音乐台 · 洗墙灯',x,y,.494,44,(1,.745,.481),.22,(0,-.46,1),.34,m.frame)
def moat(m):
 # Complete circular moat with a narrower apron behind the screen.
 m.pillar(0,0,-1.57,14.06,.82,'Mosaic',108)
 m.pillar(0,0,-.761,14.044,.426,'Pond',108)
 m.arc(0,0,-1.23,13.71,14.32,0,360,1.54,'Mosaic',136,top='WetSlate')
 m.arc(0,0,.309,13.704,14.333,0,360,.056,'WetSlate',136)
 m.arc(0,0,-1.13,14.32,15.26,0,360,1.399,'WetSlate',144)
 m.pillar(0,0,-1.06,8.521,1.385,'Mosaic',112)
 m.pillar(0,0,.218,8.613,.114,'WetSlate',112)
 for r in [1.65,7.62,7.78,8.27,8.48]:m.arc(0,0,.331,r,r+.035,0,360,.004,'StoneBorder',128)
 for i,a in enumerate(evenly(-6,186,6)):
  x,y=pol(7.915,a)
  mat='Grass' if i in (1,3,5) else 'Mosaic'
  m.pillar(x,y,-.985,2.974,1.077,'Mosaic',40)
  m.pillar(x,y,.09,2.943,.016,mat,42)
  m.arc(x,y,-.4,2.942,3.136,a-54.79,a+54.79,.597,'Mosaic',23,top='MusicStone')
  if i in (0,6):
   lo,hi=(a-84.4,a-54.79) if i==0 else (a+54.79,a+84.4)
   m.arc(x,y,-.4,2.942,3.136,lo,hi,.597,'Mosaic',12,top='MusicStone')
  if mat=='Grass':
   for j in range(39):
    xx,yy=pol(U(8.91,10.666),a+U(-9.8,9.8))
    if hypot(xx-x,yy-y)<2.76:instance('shortgrass',xx,yy,.092,U(.62,1.2),parent=m.frame)
   xx,yy=pol(10.28,a)
   m.pillar(xx,yy,.097,.029,.41,'Steel',8)
   m.box(xx,yy,.438,.55,.19,.211,'Black',a-90)
   m.box(xx,yy,.641,.537,.18,.018,'ColdLamp',a-90)
  for j in (a-11,):
   m.box(*pol(8.09,j),.328,.185,.134,.131,'Steel',j)
   m.box(*pol(8.09,j),.462,.162,.128,.012,'Lantern',j)
 for a in (218.,322.):
  m.box(*pol(11.11,a),-.63,6.014,2.582,.956,'WetSlate',a)
  for d in (-1,1):m.box(*at(0,0,a,11.12,1.291*d),.31,5.87,.13,.088,'MusicStone',a)
 m.arc(0,0,-.941,8.5,13.778,209,331,1.205,'WetSlate',52)
def tiers(m):
 # Four terraces, separated by two oak staircases with granite cheek walls.
 for i in range(4):
  r=15.26+i*1.57;t=.27+.485*(i+1)
  ang=degrees(math.asin(1.16/(r+.76)))
  for lo,hi in [(-7,19-ang),(19+ang,161-ang),(161+ang,187)]:
   m.arc(0,0,-2.73,r,r+1.59,lo,hi,t+2.725,'MusicStone',56,top='Grass')
   m.arc(0,0,t-.039,r-.02,r+.37,lo,hi,.118,'WetSlate',51)
   m.arc(0,0,t-.056,r+.39,r+1.521,lo,hi,.063,'Grass',55)
   for a in range(int(lo)+6,int(hi),17):
    m.box(*pol(r-.005,a),t-.35,.169,.037,.093,'Black',a+90)
    m.box(*pol(r-.024,a),t-.333,.133,.011,.062,'Lantern',a+90)
  for a in (19,161):
   for j in range(3):
    u=r+.272+j*.522;v=t-.16166*(2-j)
    m.box(*pol(u,a),-1.93,2.396,.533,v+1.906,'MusicStone',a+90)
    for k in (-1,1):m.box(*pol(u+.126*k,a),v-.043,2.418,.246,.052,'Deck',a+90)
   for k in (-1,1):
    p=lambda rad:at(0,0,a,rad,1.239*k)
    m.box(*p(r+.79),-1.368,.214,1.604,t+1.43,'MusicStone',a+90)
    m.beam((*p(r),t+.047),(*p(r+1.572),t+.49),.246,.075,'WetSlate')
 m.arc(0,0,-2.74,21.55,24.217,-7,187,4.954,'StoneBorder',134,top='MossPaver')
 m.arc(0,0,2.209,21.48,21.68,-7,187,.023,'MusicStone',144)
 m.arc(0,0,1.891,24.217,24.836,-7,187,.317,'Grass',146,top='Grass',slope=.01)
 m.arc(0,0,2.207,23.95,24.24,-7,187,.022,'Seal',137)
 for a in evenly(-7,187,423):
  m.box(*pol(24.083,a),2.223,.276,.089,.01,'Steel',a)
 m.arc(0,0,-3.13,14.322,14.622,0,180,3.424,'Seal',127)
 for a in evenly(0,180,341):m.box(*pol(14.47,a),.292,.303,.060,.012,'Steel',a)
 for a in (22,51,87,118,151):
  x,y=pol(25.08,a)
  m.box(x,y,2.047,.41,.334,.496,'Black',a)
  m.box(x,y,2.329,.36,.345,.267,'Lantern',a)
  m.box(x,y,2.591,.431,.376,.052,'Steel',a)
def build():
 with site('CUL-03','水上音乐台','cultural',*uv,grade,49.3,49.3,4.57,turn,1,'A','卫星弧线与实拍 15、16 对读。门洞、四根立柱、蓝色花瓣池、台阶及草坡分层建模。') as m:
  moat(m);wall(m);tiers(m)
  # segmented barriers around the water, two gaps at the access decks
  for a in range(6,360,12):
   if abs(a-218)<9 or abs(a-322)<9 or 221<a<320:continue
   blocker('CUL-03 moat',*pol(13.815,a),-.542,2.96,.28,1.163,a+90,m.frame)
def edge():
 x,y=pos(*uv)
 def plant(k,i,j,h,ratio=1):
  u,v=at(x,y,turn,i,j)
  instance(k,u,v,G.sample(u,v)-.148,(h*ratio,h*ratio,h),group='plants/山谷音乐台')
 cedar()
 for j in range(13):
  if j in (2,7,10):continue
  a=199+j*11.63+U(-3,3)
  i,b=pol(U(16.61,19.93),a)
  plant('taxodium' if j not in (0,12) else 'tree_B',i,b,U(12.13,18.87),.948 if j not in (0,12) else .692)
 for j in range(16):
  a=194+j*10.54
  i,b=pol(U(21,25),a)
  plant('tree_A' if j%3 else 'taxodium',i,b,U(14,23),.84)
 for j in range(62):
  i,b=pol(U(15.5,17.7),U(191,350))
  plant('shrubB' if j%5 else 'shrubC',i,b,U(1.01,2.77),1.36)
 for a in (177,209,327,363):
  i,b=pol(18.98,a);plant('tree_A' if a%3 else 'taxodium',i,b,U(9.52,13.91),.973)
 for j in range(308):
  a=U(3,176);i,b=pol(U(24.64,26.67),a)
  plant('shortgrass',i,b,U(.54,1.62))

def cedar():
 # Weighted branch tips on a pond cypress. Narrow paired sprays and a drooping leader.
 r=Random(3854)
 V=r.uniform
 def P(i,j,h,a):return (*rot(i,j,a),h)
 with Mesh('taxodium','proto') as m:
  m.rod((0,0,-.08),(0,0,.112),.022,'TreePaint',11,.014)
  m.rod((0,0,.111),(.002,0,.996),.0142,'Bark',11,.0017)
  for k in range(16):
   root=.17+k*.0529
   for j in range(5):
    a=k*143.38+j*72.17+V(-22,22)
    h=root+V(-.031,.029)
    l=.253*(1.12-h)**.595*V(.632,1.195)
    tip=V(-.042,.026)+.031*h
    bow=V(-.019,.016)
    def branch(t):return P(t*l,t*bow,h+.024*sin(t*2.78)+tip*t,a)
    for d in range(4):m.rod(branch(d/4),branch((d+1)/4),.0042-d*.00086,'Bark',5,.00377-d*.00088)
    for side in (-1,1):
     for d in range(8):
      t=(d+V(.11,.89))*.125;p=branch(t)
      sm=(1.11-t*.61)*V(.72,1.18);ang=a+side*V(37,79)
      L=l*.413*sm;H=V(.009,.041)
      def sub(t):
       return (*pol(t*L,ang,*p[:2]),p[2]+.024*sin(t*2.09)-H*t*t)
      m.rod(p,sub(.53),.00183,'Twig',3,.0011)
      m.rod(sub(.53),sub(1),.00115,'Twig',3,.00041)
      for b in range(6):
       A=sub((b+1.)/6.);B=ang+(-1 if b%2 else 1)*V(19,71)
       rad=V(.019,.057)*sm;dz=V(.031,.126)*sm
       phi=r.random()*5.4;M='Leaf'+str(r.choice([31,32,32,33,34,35,36]))
       def sprig(t):
        return (*pol(rad*(1.-(1.-t)**4)+.003*sin(phi+5.5*t),B,*A[:2]),A[2]+.012*sin(t*4.)-dz*t**1.55)
       last=A
       for n in range(5):
        e=(n+1)*.2;cur=sprig(e)
        dx,dy=rot(0,.004*(1.22-.79*e),B)
        t=V(-.003,.003);q=sprig(e-.117)
        m.face(M,last,(q[0]+dx,q[1]+dy,q[2]+t),cur,(q[0]-dx,q[1]-dy,q[2]-t))
        for s in (-1,1):
         tx,ty=pol(V(.005,.013)*(1.31-e*.72),B+s*V(22,115),*last[:2])
         z=last[2]-V(.001,.012)
         m.face(M,last,(tx,ty,z),q)
        last=cur

