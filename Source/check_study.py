"""Connectivity regression. Disk radius 34 cm, walls and furniture from study.nau.
Assesses horizontal approach routes and the two stair runs separately.
"""
import os,sys,json,zipfile,math
import cv2 as cv, numpy as np
from shapely.geometry import shape, Point,Polygon,box
import shapely as sh
from geom import ROOT,rect,rot
dst=ROOT/'Source'
def check(radius=.34,debug=False):
 with zipfile.ZipFile(dst/'study.nau') as z:
  data=json.loads(z.read('scene.json'));route=json.loads(z.read('navigation.json'))
 coll=data['colliders'];elev=route['floors']
 rooms=route['rooms'];flights=route['flights']
 def pt(x,y):return int(round(12*(x+69))),int(round(12*(81-y)))
 def path(vs):return np.int32([pt(*i) for i in vs])
 summary=[]
 for L in elev:
  l=L['level'];z=L['z'];floor=shape(L['plan'])
  field=np.zeros((1570,1430),'uint8')
  for g in sh.get_parts(floor):
   cv.fillPoly(field,[path(g.exterior.coords)],255)
   for ring in g.interiors:cv.fillPoly(field,[path(ring.coords)],0)
  boxes=[];wall=[];furniture=[]
  for key,x,y,p,w,d,h,a in coll:
   if p+h<=z+.06 or p>=z+1.93:continue
   b=rect(x,y,w,d,a);boxes.append(b)
   if key in ('SHELF','TABLE','咖啡座'):furniture.append(Polygon(b))
   else:wall.append(Polygon(b))
   cv.fillPoly(field,[path(b)],0)
  # Treat the footprints of stairs as obstacles until reaching their actual start landing.
  stations=[]
  for i in range(4):
   runs=[f for f in flights if f['core']==i]
   if not runs or max(f['level'] for f in runs)+1<l:continue
   X1,Y1,_=runs[0]['line'][0];X2,Y2,_=runs[1]['line'][1]
   cv.fillPoly(field,[path(rect((X1+X2)*.5,Y1+2.962,3.772,5.928))],0)
   if l>1:stations.append((str(i)+'下行',X2,Y1-1.02))
   if max(f['level'] for f in runs)>=l:stations.append((str(i)+'上行',X1,Y1-1.02))
  tests=stations[:]
  for r in rooms:
   if r['level']!='L'+str(l):continue
   x,y,_=r['portal'];u,v=rot(0,1.341,r['angle'])
   for s in (-1,1):tests.append((r['label']+('内' if s>0 else '外'),x+u*s,y+v*s))
  if l==1:tests+=[('主门',22.813,-20.331),('服务台',12.647,-2.37)]
  if l<=3:tests.append(('附楼连廊',-34.13,30.48))
  f=cv.distanceTransform(field,cv.DIST_L2,cv.DIST_MASK_PRECISE)
  n,comp,info,cs=cv.connectedComponentsWithStats(np.uint8(f>radius*12+.23),connectivity=4)
  chosen=1+int(np.argmax(info[1:,cv.CC_STAT_AREA]))
  bad=[]
  canvas=cv.cvtColor(field//2,cv.COLOR_GRAY2BGR)
  canvas[comp==chosen]=(95,142,65)
  for title,x,y in tests:
   u,v=pt(x,y)
   ok=(comp[v,u]==chosen)
   if not ok:bad.append([title,x,y])
   cv.circle(canvas,(u,v),6,(50,217,255) if ok else (0,0,254),-1)
  if debug:cv.imwrite('inspect_L%d.png'%l,canvas)
  tree=sh.STRtree(furniture)
  conflicts=sum(sh.intersection(w,furniture[k]).area>.006 for w in wall for k in tree.query(w))
  print(l,'tested',len(tests),'room/stair stops. disconnected:',bad,'furniture conflicts',conflicts)
  summary.append(dict(level=l,stops=len(tests),connected=len(tests)-len(bad),failed=bad,conflicting_furniture=int(conflicts),clear_area=round(info[chosen,cv.CC_STAT_AREA]/144,1)))
 runok=True
 for f in flights:
  x,y,z=f['line'][0];u,v,w=f['line'][1]
  if not (f['width']>radius*2 and abs((w-z)-f['rise']*f['steps'])<.003 and .25<math.hypot(x-u,y-v)/f['steps']<.4):runok=False
 report={'disk_radius_m':radius,'grid_m':1/12,'floors':summary,'flights':len(flights),'flight_dimensions':runok}
 (dst/'study_checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 return report
if __name__=='__main__':check(debug='--debug' in sys.argv)
