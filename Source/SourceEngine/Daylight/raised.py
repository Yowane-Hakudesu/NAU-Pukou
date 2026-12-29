"""Raised metal lettering for major inscriptions with dimensional edges."""
from kit import *
@lru_cache(None)
def glyph(ch,face,eps):
 fp=ImageFont.truetype(str(FONTS/{'ink':'STXINGKA.TTF','kai':'simkai.ttf','bold':'msyhbd.ttc','regular':'msyh.ttc','serif':'STZHONGS.TTF'}.get(face,face)),340)
 layer=Image.new('L',(512,512),0)
 ImageDraw.Draw(layer).text((235,243),ch,anchor='mm',font=fp,fill=255,stroke_width=3 if face=='ink'else 0,stroke_fill=255)
 yy,xx=np.where(np.array(layer)>114)
 if not len(xx):return np.empty((0,3,3)),np.empty((0,3,3))
 cx=(xx.min()+xx.max())/2;cy=(yy.min()+yy.max())/2
 scale=max(np.ptp(xx),np.ptp(yy))
 loops,hi=cv2.findContours((np.array(layer)>114).astype('B'),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
 def crack(k):
  xy=cv2.approxPolyDP(loops[k],eps,True).reshape(-1,2)
  return ((xy-[cx,cy])*[1,-1])/scale
 front=[];edges=[]
 for i,h in enumerate(hi[0]):
  if h[3]!=-1:continue
  a=crack(i)
  if len(a)<3:continue
  holes=[crack(k) for k,r in enumerate(hi[0])if r[3]==i]
  p=sh.Polygon(a,[l for l in holes if len(l)>2])
  p=sh.orient_polygons(p.buffer(0))
  for f in sh.constrained_delaunay_triangles(p).geoms:
   q=np.asarray(sh.orient_polygons(f).exterior.coords)[:3]
   front.append(np.c_[q[:,0],-np.ones(3),q[:,1]])
  for r in sh.get_rings(sh.get_parts(p)):
   ring=np.asarray(r.coords)
   for a,b in zip(ring,ring[1:]):
    edges.append(T4([(a[0],-1,a[1]),(a[0],0,a[1]),(b[0],0,b[1]),(b[0],-1,b[1])]))
 return np.array(front),np.concatenate(edges)
def relief(g,centre,txt,w,h,yaw=0,k='BlueSign',edge='Ink',face='ink',vertical=False,d=.027,eps=2.0,lux=1.):
 axis=rot(yaw)
 for i,ch in enumerate(txt):
  if ch.isspace():continue
  c=(i+.5)/len(txt)-.5
  scale=[w,d,h/len(txt)*.91] if vertical else [w/len(txt)*.91,d,h]
  loc=(V(0,0,-h*c)if vertical else V(w*c,0,0))@axis+centre
  for q,key in zip(glyph(ch,face,eps),(k,edge)):
   if len(q):g.add((q*scale)@axis+loc,key,lux)
