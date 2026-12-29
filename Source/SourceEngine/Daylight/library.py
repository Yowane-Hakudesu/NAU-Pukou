"""Deyi Library. Retain the five linked metric plans in study_layout.json,
clear stairs and balcony voids. Keep scale and orientation uniform through doors."""
from kit import *
import csv
LAY=js(INPUT/'study_layout.json')
FLOORS=LAY['floors']
HEIGHTS=[d['z'] for d in FLOORS]+[29.14]
F=HEIGHTS[0]
SITE=xyz([0,0,0])
P=48.05
def at(u,d,z):return V(u,-d,z)@rot(P)
def point(q):return np.array(q)@rot(A)*M+SITE
def room_polys():
 return [sh.geometry.shape(d['plan'])for d in FLOORS]
def desks(i):
 if i>=3:return [boxpts(0,0,.012,1.907,.564,1.978)]
 h=[]
 def b(*a):h.append(boxpts(*a))
 if i==2:
  a=np.arange(10)*pi/5
  h.append(extrusion(np.stack([np.cos(a),np.sin(a)],1)*.555,.703,.766))
  b(0,0,.015,.139,.139,.714)
  b(0,0,.012,.53,.53,.042)
 else:
  b(0,0,.687,2.42,1.33,.057)
  b(0,0,.742,2.292,.055,.409)
  b(0,0,1.131,2.252,.139,.075)
  for s in [-1,1]:
   for k in [-1,1]:b(s*1.07,k*.555,.008,.071,.071,.701)
 for s in [-1,1]:
  for x in ([0] if i==2 else[-.589,.589]):
   v=.747 if i==2 else .913
   b(x,s*v,.415,.456,.428,.07)
   b(x,s*(v+.191),.469,.431,.061,.358)
   # Keep the space under the seat open between the leg pairs.
   for a in [-1,1]:
    for d in [-1,1]:h.append(linebox([x+a*.214,s*(v+d*.194),.014],[x+a*.163,s*(v+d*.152),.435],.035))
   if i==1:
    b(x,s*.179,.851,.511,.053,.308)
    b(x,s*.172,.747,.091,.093,.104)
    b(x,s*.463,.743,.408,.145,.026)
   if i==0 and x>0:b(x+.39,s*.264,.744,.081,.081,.207)
 return h
def bookcase(w,i):
 # Front cut of each spine and both exposed paper edges, preserving the actual
 # gaps and colours while removing internal bottoms and labels hidden in wood.
 t,k,u=w.tris(w.a.objects[i],False)
 n,a=raw_norm(t);c=t.mean(1)
 books=np.array([s.startswith('Book') for s in KEYS])[k]
 label=np.isin(k,[MATS[x]for x in ['Page','Paper','LabelRed']])&(abs(c[:,1])>.12)&(np.ptp(t,axis=1)[:,0]<.119)
 label&=(np.ptp(t,axis=1)[:,1]<.008)
 keep=(~(books|label))|(n[:,1]*np.sign(c[:,1])>.51)|(books&((n[:,2]>.5)|(abs(n[:,0])>.56)))
 return t[keep],k[keep]
def furniture(g,p,w):
 for i in range(9):
  key=w.a.objects[i]['name']
  entries=w.ids[key];tag=f'lx_furn{i}'
  if i==8:
   t,k,u=w.tris(w.a.objects[i],False)
   for item in entries:
    g.add(w.transform(t,item),k)
    pt=boxpts(0,0,.003,.438,.438,.382)
    g.hull(w.transform(pt,item),'wood')
    g.hull(w.transform(boxpts(0,0,.375,.433,.422,.716),item),'wood')
   continue
  parts=desks(i)
  sub=Geo(tag)
  if i>=3:sub.add(*bookcase(w,i))
  else:sub.mesh(w,i)
  data=sub.bake(ao=9)
  spots=[]
  for x,y,z,sx,sy,sz,r,*_ in entries:
   assert max(abs(s-1)for s in [sx,sy,sz])<.0001
   f=rot(degrees(r));o=V(x,y,z)
   spots.append((point(o),A+degrees(r)))
   # Contact occlusion includes the seating even though the render models are shared.
   keep=[parts[0]]if i>=3 else parts
   for a in keep:g.occluders.append(a[TRI]@f+o)
  print('Seating/stack',key,len(spots),len(parts),len(data[0]),flush=True)
  sendtemplates(p,tag,*data,spots,fade=3180 if i>=3 else 2880,physics=[b*M for b in parts],kind='wood')
def shellphys(g,w):
 # Real openings, doors and stair voids rather than the outside bounding box.
 with (ROOT/'Game/Metadata/study_boxes.csv').open('r',encoding='utf-8-sig')as f:
  for tag,*row in list(csv.reader(f))[1:]:
   if tag in ['SHELF','TABLE','咖啡座']:continue
   if tag.startswith('LL')and tag.endswith('Wall'):continue
   if tag in ('立柱','服务台','电梯示意') or tag.endswith('隔墙'):continue
   x,y,z,wid,d,h,a=map(float,row)
   if tag=='Curtain':
    g.hull(boxpts(x,y,z,wid,.182,h,a),'glass')
   else:raise ValueError(tag)
 plans=room_polys()
 for i,pg in enumerate(plans):
  z=HEIGHTS[i]
  # Work around tiny edge slivers in the 0.001 m plan, preserving circulation.
  floor=pg.buffer(.002,join_style='mitre').buffer(-.002,join_style='mitre').simplify(.009)
  for loop in decompose(floor):
   if sh.Polygon(loop).area>.0015:g.hull(extrusion(loop,z-.252,z),'slab')
  exclude=plans[i+1] if i<4 else sh.Polygon()
  if i>=2:
   cover=pg.difference(exclude)
   if i==3:cover=cover.union(sh.Polygon(next(r for r in pg.interiors if abs(sh.Polygon(r).area-203.6)<1)))
   for loop in decompose(cover.simplify(.022)):
    if sh.Polygon(loop).area>.008:g.hull(extrusion(loop,HEIGHTS[i+1]-.246,HEIGHTS[i+1]),'slab')
  # The exterior perimeter below level one is continuous down to the ground.
  if i==0:
   for ring in [pg.exterior,*pg.interiors]:
    if sh.Polygon(ring).area<.1:continue
    vs=list(ring.simplify(.011).coords)
    for a,b in zip(vs,vs[1:]):
     pts=np.array([a,b]);mid=pts.mean(0)
     if np.linalg.norm(pts[1]-pts[0])<.04:continue
     pos=mid@rot(P)[:2,:2].T
     if pos[1]<-31. and abs(pos[0])<2.5:continue
     g.beam([*a,z-1.58],[*b,z-1.58],.23,2.715,'Granite','arch')
  for j in (1,2,3,4):
   for form,k,q in pieces(w.a,9+i*5+j):
    x,y,h=np.ptp(q,axis=0)
    group='arch'
    if j==1:
     if k in ['Steel','Nickel','Edge']:continue
     if k=='ClearStudy':
      if h>1.7 and h<2.95:continue
      group='glass'
     if k=='Lime' and h<1.2:continue
     if k=='Maple':group='rail'
    if j==2:
     if k in ('Nickel','Silver'):continue
     if k=='Maple':group='rail'
     if k=='Steel'and form=='pipe':group='rail'
     if k=='PearlFloor':group='stairs'
    if j==3:
     if k in ['Frost','Golden','ScriptGold','DeskLum','DeskLum','Ink'] or max(x,y,h)<.081:continue
     if k=='InkMarble' and h<.14:continue
     if k=='Edge' and h<.208:continue
     if k=='ClearStudy':group='glass'
     elif k in ['Maple','Sienna','Felt','Calligraphy']:group='wood'
    if j==4:
     if form not in ['block','post','pipe'] or k in ['DeskLum','ClearStudy']:continue
     if h<.026:continue
    for shape in convex_shapes(form,k,q):g.hull(shape,group)
 # Fill just the top of each staircase enclosure, leaving the last landing open.
 for x,y,level in [(-11.49,-7.99,5),(-37.82,-22.61,4),(38.56,-3.72,5),(-59.81,32.42,3)]:
  g.box(x,y+2.93,HEIGHTS[level]-.251,3.812,5.888,.249,'Lime',solid='slab')
def lobby(g):
 # Three glass lights above a clear pair of open leaves.
 g.door(*at(0,31.81,F),3.434,2.714,P,'Zinc',.963)
 g.pane(*at(0,31.84,F+2.819),4.998,1.152,P,'glass','cg_door')
 for s in [-1,1]:
  g.pane(*at(s*2.152,31.84,F+.13),.663,2.669,P,'glass','cg_door')
  for u in [1.761,2.487]:g.box(*at(s*u,31.843,F),.102,.126,3.974,'Steel',P,'frame')
  for z in [.408,1.123,1.337,2.756]:
   g.box(*at(s*2.15,31.84,F+z),.681,.081,.052,'Silver',P,False)
  g.box(*at(s*2.148,31.857,F+.01),.711,.122,.151,'Zinc',P,'frame')
  g.box(*at(s*2.14,31.83,F+1.14),.653,.092,.158,'BlueSign',P,False)
  g.sign(at(s*2.14,31.886,F+1.213),'南京审计大学',.511,.078,P,'Snow')
 g.box(*at(0,31.87,F+2.773),5.023,.164,.109,'Steel',P,'frame')
 g.box(*at(0,31.776,F+3.218),2.483,.05,.489,'BlueSign',P,'frame')
 g.sign(at(0,31.732,F+3.471),'出口   EXIT',1.82,.29,P+180)
 g.sign(at(0,31.899,F+3.464),'图书馆   入口',1.841,.282,P,'Snow',font='bold',size=84)
 g.pin('得一楼主门',at(0,31.88,F),P+90)
def build():
 w=art('study');p=Pack('library');g=Geo('lx_inside',SITE)
 print('Rooms',len(LAY['rooms']),'levels',len(FLOORS),'stair flights',len(LAY['flights']),flush=True)
 for i,fl in enumerate(FLOORS):
  for j in range(5):
   t,k,u=w.tris(w.a.objects[9+i*5+j],False)
   if j==0 and i==0:
    # Raised black inlay away from z precision at the end of the reading hall.
    t[k==MATS['InkMarble'],:,2]+=.008
    t[k==MATS['Felt'],:,2]+=.022
   if j==1:
    # Solid authoring glass -> one precisely coincident render face per light.
    # Use a single pane instead of front/back double transparency.
    test=(k!=MATS['ClearStudy'])
    g.add(t[test],k[test])
    for form,mat,q in pieces(w.a,9+i*5+j):
     if mat=='ClearStudy'and form=='block':
      mid=(q[[0,1,5,4]]+q[[3,2,6,7]])*.5
      g.exact(T4(mid),UV4,'cg_window'if abs(q[:,0].mean())>25 or abs(q[:,1].mean())>27 else 'cg_inner')
    continue
   g.add(t,k)
  b=sh.geometry.shape(fl['plan']).bounds
  rect=np.array(b)+[-.64,-.64,.64,.64]
  g.floorlight('lx_floor_'+str(i),fl['z'],rect,'marble',2048 if i<4 else 1024,density=7.4,tone=1.033,key='PearlFloor')
 g.mesh(w,34)
 for form,k,q in pieces(w.a,34):
  if form=='block':g.hull(q)
 g.signs(w)
 lobby(g)
 furniture(g,p,w)
 shellphys(g,w)
 # Light the player and stock physics props from a small selection of practicals.
 for i,z in enumerate(HEIGHTS[:-1]):
  for x,y in [(14.5,-2),(-10.,-5.2),(-29.,-11.),(32,12.7),(-6,31.)]:
   if i==4 and x>8 and y<0:continue
   g.light(x,y,z+3.45,91,(255,240,219),518)
 g.light(*at(0,27,10.105),109,reach=556)
 g.finish(p,ao=10,step=4200)
 p.save()
if __name__=='__main__':build()
