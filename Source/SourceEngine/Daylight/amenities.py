"""Street objects shared by the new frontages."""
from kit import *
import forest,terrain2
@lru_cache(None)
def trees():
 for k in ('garden_ball_side','garden_ball_top'):
  if k not in forest.NAMES:forest.NAMES.append(k)
 if not forest.TABLE:forest.plant_frames(World())
 return True
def tree(g,x,y,z,h,k='tree_A',yaw=0.,spread=.95,foot=False):
 trees()
 t,u,j=forest.card_mesh(k,True)
 names=np.array([forest.NAMES[r].encode()for r in j])
 keep=names!=b'stem'
 g.exact((t[keep]*[spread,spread,1.]*h)@rot(yaw)+V(x,y,z),u[keep],names[keep])
 r=h*.0209
 q=V(x,y,z)
 a=q+V(-.047,-.003,min(1.307,h*.21))
 b=q+V(.031,.053,h*.338)
 g.rod(q-[0,0,.146],a,r*1.234,'TreeWhite',9,'wood',r)
 g.rod(a,b,r,'Bark',10,'wood',r*.774)
 for i in range(4):
  u=radians(i*90+15.68+yaw)
  v=b+[0,0,(i-2)*h*.0296]
  w=v+V(cos(u),sin(u),1.778-(i%2)*.399)*h*.128
  g.rod(v,w,r*.692,'Bark',7,'wood',r*.315)
  for j in [-1,1]:
   d=u+.733*j
   c=w+V(cos(d)*.641,sin(d)*.641,1.41)*h*.12
   g.rod(w,c,r*.315,'Bark',6,'wood',r*.105)
 if foot:
  g.box(x,y,z-.084,1.289,1.289,.094,'Granite',solid='base')
  g.box(x,y,z+.01,1.198,1.198,.009,'Soil',solid=False)
  for i in range(17):
   a=V(0,0,2*pi*i/17.)
   g.box(x+cos(a[2])*.419,y+sin(a[2])*.419,z+.019,.212,.024,.017,'Steel',degrees(a[2]),solid=False)
def spot(x,y,h=0):
 q=xy([x,y])
 return V(*q,terrain2.ground(q)+h*M)
def wayfinding(g,x,y,z,yaw,lines):
 def at(x0,y0,z0):return V(x,y,z)+V(x0,y0,z0)@rot(yaw)
 g.box(*at(0,0,-.117),.132,.141,2.629,'Steel',yaw,'metal')
 for j,(word,english,side)in enumerate(lines):
  e=2.14-.354*j
  g.box(*at(0,-.097,e),1.893,.086,.32,'BlueSign',yaw,'metal')
  g.box(*at(0,.029,e+.043),1.773,.049,.031,'Steel',yaw,False)
  for r in [-1,1]:
   back=180 if r==1 else 0
   a=yaw+back
   yy=-.097+r*.049
   sx=side
   g.sign(at(-sx*.153,yy,e+.213),word,.167*len(word),.153,a)
   g.sign(at(-sx*.153,yy,e+.067),english,min(1.28,.043*len(english)),.057,a,font='latin',size=42)
   g.box(*at(sx*.711,yy,e+.146),.216,.009,.023,'Snow',yaw,False)
   for t in [-1,1]:g.beam(at(sx*.819,yy,e+.159),at(sx*.737,yy,e+.159+t*.083),.011,.023,'Snow',False)
 g.box(*at(0,0,-.039),.441,.396,.157,'Granite',yaw,'base')
