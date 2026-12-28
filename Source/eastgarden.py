"""Small near-shore garden and resting platform, after the eastern lake reference.
The shapes are ground-level studies. They are approximate at the scale of the lake.
"""
from terrain import *
import grove
rr=random.Random(83145);U=rr.uniform
def trunk(m,pts,rads,paint=False,N=12):
 # Transport a section along the stem, letting the grain follow its length.
 x=np.array(pts,'d')
 dirs=np.gradient(x,axis=0);dirs/=np.linalg.norm(dirs,axis=1)[:,None]
 k=np.array([1.,0.,0.])
 phase=U(-.1,.1)
 pathlen=0.
 for j,(pt,d,r) in enumerate(zip(x,dirs,rads)):
  k=k-(k@d)*d;k=k/np.linalg.norm(k)
  h=np.cross(d,k)
  begin=len(m.v)
  for i in range(N):
   a=i*2*pi/N+phase+.16*sin(j*.92)
   V=pt+(cos(a)*k+sin(a)*h)*r*(1+U(-.12,.112)+.04*sin(a*5-.6*j))
   m.v.append(tuple(V))
  if not j:continue
  length=np.linalg.norm(pt-x[j-1])
  for i in range(N):
   k1=begin+i;k2=begin+(i+1)%N
   mat='Bark'
   if paint and (j<=3):mat='TreePaint'
   delta=2*pi*max(rads[0],.18)/N
   m.idx(mat,k1-N,k2-N,k2,k1,uv=uvbox(delta*i,pathlen,delta,length))
  pathlen+=length
 m.idx('Bark',*range(begin,begin+N))
def mature():
 x0,y0=147.91,49.22
 z0=G.sample(x0,y0)-.09
 with Mesh('东岸 · 老树','plants/亲水花园',(x0,y0,z0,0),smooth=True) as m:
  stem=[(.0,0,-.27),(-.029,-.017,.26),(-.024,-.079,.88),(.014,-.14,1.19),(.121,-.17,1.64),(.14,-.063,2.132),(.12,.098,2.749),(.25,.291,3.427),(.104,.414,4.34),(.07,.587,5.11),(-.123,.612,6.125)]
  trunk(m,stem,[.47,.384,.3,.282,.25,.215,.196,.159,.139,.123,.095],True,24)
  trunk(m,[(.036,-.13,1.56),(-.08,-.38,1.48),(-.02,-.876,1.53),(.101,-1.26,1.4),(.115,-1.422,1.47),(-.055,-1.592,1.542)],[.193,.184,.144,.122,.081,.042],False,17)
  trunk(m,[(-.02,-.86,1.51),(-.151,-1.15,1.7),(-.195,-1.221,2.06),(-.268,-1.363,2.228)],[.111,.105,.055,.034],False,14)
  for i in range(9):
   a=U(-pi,pi)
   trunk(m,[(.07*cos(a),.07*sin(a),.41),(.296*cos(a),.296*sin(a),.19),(.62*cos(a),.62*sin(a),.043),(1.16*cos(a),1.16*sin(a),-.12)],[.16,.149,.088,.036],False,11)
  def shoot(p,a,l,r,slope,depth):
   alpha=radians(a)
   dx=cos(alpha)*l;dy=sin(alpha)*l
   def advance(t):return (p[0]+dx*t+U(-.079,.079)*l,p[1]+dy*t+U(-.071,.071)*l,p[2]+t*slope*l+U(-.08,.12)*l)
   q=advance(1);mid=advance(.67)
   trunk(m,[p,advance(.29),mid,q],[r,r*.86,r*.71,r*.41],False,8 if depth else 6)
   if depth>0:
    shoot(q,a+U(-32,37),l*U(.51,.72),r*.59,U(.17,.88),depth-1)
    for sign in [-1,1]:shoot(mid,a+sign*U(27,71),l*U(.32,.69),r*.42,U(.05,.83),depth-1)
   else:
    for k in range(4):
     x,y=pol(U(.08,.45),90*k+U(-56,37),*q[:2]);z=q[2]+U(.0,.4)
     m.rod(q,(x,y,z),.006,'Twig',5,.002)
     for i in range(22):
      P=(*pol(U(.052,.281),U(0,360),x,y),z+U(-.21,.18))
      Q=(*pol(U(.084,.21),U(0,360),*P[:2]),P[2]+U(-.09,.13))
      groove=rr.choice([1,2,3,4,5,6,8,9,10,16,17])
      grove.lance(m,P,Q,U(.045,.105),grove.leaf(groove),.28)
  shoot((-.268,-1.363,2.228),-68,.255,.019,.24,1)
  shoot((-.055,-1.592,1.542),-71,.412,.016,.182,0)
  shoot(stem[4],70,2.2,.172,.36,3)
  shoot(stem[5],110,2.27,.129,.68,3)
  shoot(stem[5],178,1.92,.139,.84,3)
  for j in range(12):
   shoot(stem[6+j//3],j*137.48,U(1.44,2.41),U(.057,.109),U(.36,.84),3)
  for i in range(65):
   h=U(4.49,7.98)
   x,y=pol(U(.1,3.46),U(-180,180))
   grove.tuft(m,x,y,h,U(.301,.885),[0,1,2,3,4,5,6,8,17],278,True,9,.74)
def dock():
 # The narrow platform supports two steel chairs, facing over the water.
 T=(143.68,39.87,.51,3.5)
 catalog('W-03','东岸 · 亲水木台','water',*pix(T[0],T[1]),T[2],2.82,9.16,1.2,3.5,1,'C','由用户林下水岸照片推断。')
 with Mesh('竞秀 · 亲水木台','water',T,.008) as m:
  for i in range(58):
   m.box(0,(i-28.5)*.158,-.055,2.82,.153,.066,'Deck' if i%6 else 'Bench')
  for x in [-1.35,-.25,1.35]:
   m.box(x,0,-.21,.126,9.16,.175,'Bronze')
   for y in [-4.23,-2.22,0,2.22,4.23]:m.pillar(x,y,-1.41,.094,1.27,'Zinc',8)
  for y in [-2.13,.9]:
   m.box(0.,y,.45,.5,.55,.029,'Steel')
   m.box(.28,y,.49,.067,.55,.31,'Steel')
   for sign in (-1,1):
    for x in [-.19,.211]:
     m.rod((x*1.42,y+.294*sign,0),(x,y+.256*sign,.61),.016,'Steel',8)
    m.rod((-.193,y+.256*sign,.61),(.241,y+.256*sign,.637),.014,'Steel',7)
    m.rod((.183,y+.255*sign,.513),(.32,y+.255*sign,.85),.015,'Steel',7)
   m.rod((.32,y-.271,.85),(.32,y+.271,.85),.017,'Steel',7)
  blocker('W-03',0,0,-.21,2.82,9.16,.215,parent=T)
def build():
 G.clear(148.,45.,16.,37.)
 # preserve the flow of people on the path, behind the photograph station
 mature();dock()
 x,y=147.57,44.47
 z=G.sample(x,y)
 instance('bench',x,y,z-.025,1.,91.,'street/座椅')
 instance('willow',145.49,35.87,max(G.sample(145.49,35.87),-.01)-.065,9.36,group='plants/亲水花园')
 instance('willow',147.07,28.95,max(G.sample(147.07,28.95),-.01)-.046,11.64,group='plants/亲水花园')
 for i in range(12):
  a=137.52*i;cx,cy=pol(U(.42,2.32),a,146.65,35.67)
  if G.sample(cx,cy)>.02:instance('shrubB',cx,cy,G.sample(cx,cy)-.14,U(.7,1.6),group='plants/亲水花园')
 for i in range(4970):
  x=U(145.32,156.31);y=U(35,55)
  a=G.sample(x,y)
  if a>.036 and not G.roadmask[round(y)+G.size,round(x)+G.size]:
   instance('meadow' if i%13==0 else 'shortgrass',x,y,a-.017,U(.58,1.34),group='plants/亲水花园')
 for i in range(175):
  y=U(32,58)
  x=144.46+max(0,y-43)*.126+U(.01,1.39)
  z=G.sample(x,y)
  if z<-.24:continue
  instance('rush' if i%4 else 'reed',x,y,z-.08,U(.61,1.22),group='plants/亲水花园')
 for x,y in [(147.4,39.42),(148.6,53.8),(149.12,31.67)]:
  z=G.sample(x,y)
  instance('bollard',x,y,z,.99,89.,'street/路灯')
  lamp('湖畔低灯',x,y,z+.81,8.,r=.25)
 log('near shore')

