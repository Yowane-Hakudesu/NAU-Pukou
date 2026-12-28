"""Runze Square, in the library axis frame. All units are metres.
Platform details, a pair of alumni photo props, and the creator's two flags.
Glyph outlines become solid meshes, no fonts have to be shipped.
"""
from geom import *
from terrain import axis
from pathlib import Path
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import shapely as sh
from shapely.geometry import Polygon
FRAME=(*axis(0,0),0.,45.)
GROUP='gate/润泽广场 · 归来'
Z=1.276
class Ink(BasePen):
 def __init__(self,glyphs):
  super().__init__(glyphs);self.loops=[];self.row=[]
 def _moveTo(self,p):
  self._endPath();self.row=[p]
 def _lineTo(self,p):self.row.append(p)
 def _qCurveToOne(self,p,q):
  a,b,c=np.array(self.row[-1]),np.array(p),np.array(q)
  parts=max(2,min(8,int(np.linalg.norm(a-2*b+c)**.5*.48)+1))
  for j in range(1,parts+1):
   u=j/parts
   self.row.append(tuple(a*(1.-u)**2+2*b*u*(1-u)+c*u*u))
 def _curveToOne(self,p,q,r):
  a,b,c,d=map(np.array,(self.row[-1],p,q,r))
  for j in range(1,9):
   u=j/8
   self.row.append(tuple(a*(1-u)**3+3*b*u*(1-u)**2+3*c*u*u*(1-u)+d*u**3))
 def _endPath(self):
  if len(self.row)>2:self.loops.append(self.row)
  self.row=[]
 def _closePath(self):self._endPath()
@lru_cache
def font(name):
 path=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/name
 if not path.is_file():path=Path(os.getenv('NAU_CJK_FONT','C:/Windows/Fonts/simkai.ttf'))
 ft=TTFont(path,fontNumber=0);return ft.getGlyphSet(),ft.getBestCmap()
def polys(obj):
 if obj.geom_type=='Polygon' and not obj.is_empty:yield obj
 elif hasattr(obj,'geoms'):
  for o in obj.geoms:yield from polys(o)
@lru_cache
def glyph(name,c):
 glyphs,cmap=font(name);pen=Ink(glyphs)
 glyphs[cmap[ord(c)]].draw(pen);pen._endPath()
 sheet=Polygon()
 for coords in pen.loops:
  patch=Polygon(coords).buffer(0)
  if not patch.is_empty:sheet=sheet.symmetric_difference(patch)
 return sheet.simplify(.00093*(sheet.bounds[3]-sheet.bounds[1]),preserve_topology=True)
def slab(m,shape,x,y,z,w,h,d,mat):
 # Extrude along y. +X projects to the right when seen from the south gate.
 x0,z0,x1,z1=shape.bounds
 def p(X,Z,k):
  return x+w*((X-x0)/(x1-x0)-.5),y+k*d*.5,z+h*(Z-z0)/(z1-z0)
 for part in polys(shape):
  if part.area/shape.area<.000025:continue
  part=sh.orient_polygons(part)
  for tri in sh.get_parts(sh.constrained_delaunay_triangles(part)):
   abc=list(sh.orient_polygons(tri).exterior.coords)[:3]
   m.face(mat,*(p(*v,-1.)for v in abc))
   m.face(mat,*(p(*v,1.)for v in abc[::-1]))
  for loop in [part.exterior,*part.interiors]:
   a=list(loop.coords)
   for b,c in zip(a,a[1:]):
    if b==c:continue
    m.face(mat,p(*b,-1.),p(*b,1.),p(*c,1.),p(*c,-1.))
def heart():
 def pt(a,b,c,d,t):
  return tuple(np.array(a)*(1-t)**3+3*np.array(b)*t*(1-t)**2+3*np.array(c)*t*t*(1-t)+np.array(d)*t**3)
 p=[]
 for controls in [((0,.793),(.19,1.068),(.48,.984),(.499,.72)),((.499,.72),(.526,.478),(.297,.289),(0,0))]:
  p += [pt(*controls,j/21) for j in range(21)]
 return Polygon(p+[(0,0)]+[(-x,y) for x,y in p[::-1]])
def sign(x,y,z,pier):
 name='亲水木台' if pier else '叠石花坛'
 # The two photographed dates use different faces for the Latin letters.
 serif='cambriab.ttf' if not pier else 'arialbd.ttf'
 size=3.94 if pier else 4.37
 factor=size/4.
 h=.357*factor
 with Mesh('归来 · '+name+' · 圆角烤漆底座',GROUP,FRAME,.004) as m:
  capsule=sh.LineString([(-1.822,0),(1.822,0)]).buffer(.178,quad_segs=10)
  slab(m,capsule,x,y,z+.008,size,h,.389,'ZzWhite')
  for bx in [-.33,.33]:
   m.box(x+size*bx,y,z+.003,.463,.414,.022,'Silver')
   for i in [-1,1]:
    m.pillar(x+size*bx+i*.156,y-.197,z+.019,.0085,.006,'Zinc',6)
 base=z+.008+h-.004
 with Mesh('归来 · '+name+' · I ❤ NAU',GROUP,FRAME,.006) as m:
  for c,xx,w,hh in [('I',-1.539,.489,1.227),('❤',-.831,.951,.888),('N',.082,.766,.893),('A',.867,.817,.893),('U',1.532,.689,.893)]:
   if pier and c!='I':hh*=.911
   outline=heart() if c=='❤' else glyph('cambriab.ttf' if c=='I' else serif,c)
   slab(m,outline,x+xx*factor,y+(.014 if c=='A' else -.026 if c=='❤' else 0),base,w*factor,hh*factor,.165 if c=='❤' else .146,'ZzLove' if c=='❤' else 'ZzWhite')
 with Mesh('归来 · '+name+' · 欢迎校友常回家看看',GROUP,FRAME) as m:
  for i,c in enumerate('欢迎校友常回家看看'):
   unit=glyph('STXINGKA.TTF',c)
   a,b,A,B=unit.bounds
   w=min(.272,.218*(A-a)/(B-b))
   slab(m,unit,x+(i-4)*.301*factor,y-.197,z+.008+h*.206,w*factor,.216*factor,.008,'ZzInk')
 blocker('W-02' if pier else 'G-04',x,y,z,size,.41,h+factor*1.024,parent=FRAME)
 for dx in [-1.,1.]:
  lamp('归来 · 地灯',x+dx*size*.548,y-.694,z+.126,13.,(.99,.805,.631),.165,(-dx*.73,.722,.58),1.31,FRAME)

def guard(a,b,bays):
 dx,dy=(b[0]-a[0])/bays,(b[1]-a[1])/bays
 ux,uy=dx/hypot(dx,dy),dy/hypot(dx,dy)
 tag='西' if dx==0 and a[0]<0 else '东' if dx==0 else '北'
 with Mesh('亲水木台 · '+tag+' · 白钢双立柱及横索',GROUP,FRAME) as m:
  def pt(u,z,q=0.):return (a[0]+dx*u-uy*q,a[1]+dy*u+ux*q,Z+z)
  m.rod(pt(-.02,1.103),pt(bays+.02,1.103),.052,'ZzWhite',16,caps=True)
  for j in range(bays+1):
   x,y,z=pt(j,0.)
   m.box(x,y,z,.187,.193,.022,'ZzWhite')
   for k in (-1,1):
    lower=pt(j+k*.028,.022);upper=pt(j+k*.028,1.101)
    m.box(lower[0],lower[1],lower[2],.034 if dx else .094,.094 if dx else .034,1.081,'ZzWhite')
    m.box(lower[0],lower[1],lower[2],.036 if dx else .125,.125 if dx else .036,.27,'ZzWhite')
    for s in (-1,1):
     u,v,w=pt(j+k*.037,.022,s*.068)
     m.pillar(u,v,w,.0085,.006,'Silver',6)
   if j==bays:break
   for k in range(7):
    z=.116+.138*k
    # The thin horizontal members run between paired supports.
    m.rod(pt(j,z),pt(j+1,z),.0128,'ZzWhite',6)
  blocker('W-02',(a[0]+b[0])*.5,(a[1]+b[1])*.5,Z,.135+abs(b[0]-a[0]),.135+abs(b[1]-a[1]),1.147,parent=FRAME)
def platform():
 # White rails stop at the junction with the open stone path.
 guard((-15.532,-194.292),(-15.532,-177.437),9)
 guard((-15.532,-177.437),(15.532,-177.437),16)
 guard((15.532,-177.437),(15.532,-194.292),9)
 with Mesh('亲水木台 · 双向错缝防腐木',GROUP,FRAME,.002) as m:
  for x in [-15.635,15.635]:m.box(x,-185.911,Z-.095,.198,17.27,.095,'Deck')
  m.box(0,-177.212,Z-.107,31.263,.191,.107,'Deck')
  m.box(0,-177.101,Z-.183,31.359,.052,.115,'Steel')
  g=random.Random(7782)
  low=-194.544;w=17.237/117.
  for j in range(117):
   y=low+(j+.5)*w
   x=-15.528
   while x<15.52:
    r=x+(1.863+(j%4)*.918 if x<-15.5 else 4.996)
    if r>14.72:r=15.528
    m.box((x+r)*.5,y,Z-.069,r-x-.006,w-.005,.069,'Deck')
    x=r
  m.box(0,low-.092,1.201,31.339,.183,.058,'Granite')
  for j in range(4):m.box(0,low-.022-j*.0375,1.257,31.361,.015,.007,'Silver')
  blocker('W-02',0,-185.912,1.19,31.42,17.249,Z-1.19,parent=FRAME)
 # A restrained, warm strip under the lip, seen from across the lake at dusk.
 with Mesh('亲水木台 · 沿湖灯带',GROUP,FRAME) as m:
  m.box(0,-177.068,Z-.166,31.323,.024,.022,'Lantern')
  for a in [-1,1]:m.box(15.731*a,-185.873,Z-.123,.016,17.22,.018,'Lantern')
  for u in [-13.,-7.,0.,7.,13.]:
   lamp('亲水木台 · 水线洗光',u,-176.958,Z-.192,9.6,(1.,.54,.207),.42,(0.,.491,-1.),1.72,FRAME)
 sign(.076,-179.541,Z,True)
 sign(-1.852,-237.819,1.212,False)
def flags():
 for q,key,zh in [(-1,'ZzRed','左 · 红色插画徽'),(1,'ZzBlue','右 · 蓝色校徽')]:
  # Full-resolution, unmodified JPEGs. UVs follow the woven cloth on both
  # sides. The two print faces read in the normal order when viewed up close.
  x=3.34*q;y=-297.48;z=14.43+.59;w=2.65;h=1.77
  sz=1.288 if q<0 else 1.242
  left=(w-sz)/2;low=(h-sz)/2
  u=np.r_[np.linspace(0,left,11)[:-1],np.linspace(left,w-left,31)[:-1],np.linspace(w-left,w,11)]
  v=np.r_[np.linspace(0,low,5)[:-1],np.linspace(low,h-low,27)[:-1],np.linspace(h-low,h,5)]
  phase=q*.612
  def point(a,b,side):
   f=a/w;l=b/h
   bend=.146*sin(8.87*f+l*.91+phase)+.048*sin(16.7*f-l*1.6)+.014*cos(29*f+l*2.746)
   return x-a+.064*f*f+.058*f*l,y+(.68*f+.32*sqrt(f))*bend+.21*f+.004*side,z-b-.169*f*f+f*(.068*sin(9.4*f+phase+.947*l)-.037*l)
  def ink(a,b,side):
   du=(a-w*.5)/sz*side;dv=-(b-h*.5)/sz
   return (.489+.692*du,.534+.692*dv) if q<0 else (.5+du,.5+dv)
  with Mesh('三旗台 · '+zh,GROUP,FRAME,smooth=True) as m:
   for side in (-1,1):
    start=len(m.v)
    m.v.extend(point(a,b,side) for a in u for b in v)
    for i in range(len(u)-1):
     for j in range(len(v)-1):
      order=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
      if side>0:order.reverse()
      valid=10<=i<40 and 4<=j<30
      m.idx(key if valid else 'ZzSilk',*(start+ii*len(v)+jj for ii,jj in order),uv=[ink(u[ii],v[jj],side)for ii,jj in order])
  with Mesh('三旗台 · '+zh+' · 包边与扣件',GROUP,FRAME) as m:
   for b in (0,h):
    for a1,a2 in zip(u,u[1:]):m.rod(point(a1,b,0),point(a2,b,0),.008,'Snow',5)
    m.rod((x-.021,y,z-b),(x-.124,y,z-b),.0184,'Silver',7)
   m.rod((x-.078,y,z-h),(x-.078,y,z),.021,'Snow',10)
   for j in [0,.52,.97]:
    m.pillar(x,y,z-h*j-.049,.079,.033,'Silver',14)
def build():
 start=len(objects)
 import karst
 platform();flags();karst.build(FRAME,GROUP)
 log('Homecoming',len(objects)-start,'objects')

def clear_walk():
 # The edge lights in the photos follow the two stone promenades beyond the
 # projection. Keep the lamp spacing and the symmetry of the two planters.
 from geom import instances,lights
 def local(x,y,z,*_):return rot(x-FRAME[0],y-FRAME[1],-45)
 for (key,group),items in instances.items():
  for p in items:
   x,y=local(*p)
   if abs(x)>16. or not -194.4<y<-176.7:continue
   side=-1 if x<0 else 1
   if key=='bollard' and group=='water/亲水平台':
    x=side*([19.01,23.59,28.19][int(round((-y-178.97)/6.84))] if y< -178 else 33.09 if abs(x)<8 else 37.68)
    y=-194.643;p[2]=1.204
    p[3:6]=[.74,.74,.341]
   elif key=='bench':p[2]=Z
   elif key.startswith('flower'):
    x=side*(18.71+abs(x)*.967);y-=17.616;p[2]=1.203
   elif key in ['rush','reed']:
    if y< -178.6:
     x=side*15.926;p[2]=-.094
     p[3:6]=[s*1.27 for s in p[3:6]]
    elif y< -177.11:
     # Receding sedges either side of the deck leave the full central view.
     x=side*(15.84+max(0.,abs(x)-6.91)*.73);y=-194.008;p[2]=-.093
    else:
     y=-176.935;p[2]=-.107
   else:continue
   p[0],p[1]=axis(x,-y)
 for lamp in lights:
  x,y=local(*lamp['p'])
  if abs(x)>16. or not -194.4<y<-176.7 or lamp['name'] not in ('水畔灯','台阶灯'):continue
  side=-1 if x<0 else 1
  x=side*([19.01,23.59,28.19][int(round((-y-178.97)/6.84))] if y< -178 else 33.09 if abs(x)<8 else 37.68)
  lamp['p']=[*axis(x,194.643),1.518]
 for s in manifest:
  if s['code']=='W-02':
   s.update(label='润泽广场 · 亲水木台',z=Z,height=1.155,note='据补充照片还原白色三面栏杆、木面与校友牌，栏间距及标语位置按画面估算。')
  elif s['code']=='G-04':s['note']='按航拍图拟合植草方格、十字步道和中间置石。假山前与平台各设一处校友纪念字。'
def pier_sedges():
 # The photographs show sedges below the lower promenade, leaving the full
 # white guard and walkway clear. Read the authored ground triangles, so the
 # roots follow the submerged and dry portions of the same changing bank.
 from nau_io import Height
 rs=random.Random(21371)
 er=rs.uniform
 pts=[]
 for side in [-1,1]:
  for j in range(52):
   x=side*er(16.76,38.44)
   if 27.76<abs(x)<30.11:continue
   shore=189.98+.283*sin(x*1.37) if side==-1 else 186.66-.155*(x-17.)+.216*sin(.827*x)
   for l in range(rs.randint(5,10)):
    xx=x+er(-.555,.555);r=shore+er(-.27,1.246)
    pts.append(axis(xx,r))
 h=Height()(np.asarray(pts))
 group='plants/润泽广场 · 斜岸芦苇'
 for (x,y),z in zip(pts,h):
  if not -.596<z<.804:continue
  sz=er(1.034,1.774)
  k=rs.choice(['rush','reed','reed','rush','rush'])
  instance(k,x,y,float(z)-.048,(sz,sz,sz*er(.94,1.18)),er(-180,180),group)
def finalize():
 clear_walk()
 build()
 pier_sedges()
