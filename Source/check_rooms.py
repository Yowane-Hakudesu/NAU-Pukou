"""Walkable width test. Disc sweep in plan from just inside each closed door
to a point short of glazing. Seats move with furniture as separate colliders.
Test grid 1 cm. Includes ladder clearance, excludes beds, desks and chair backs.
This is a virtual avatar fit test, not an egress or code analysis.
"""
from geom import rect
from nau_io import *
import cv2
ROUTES={
 'S':[(1.065,1.689),(.254,.49),(0,-1.586)],
 'N1':[(-.213,-1.),(-.123,.941),(-1.85,.667)],
 'N2':[(-.213,-1.),(-.034,.969)],
 'Q13':[(1.077,1.67),(.097,.726),(.026,-1.62)],
 'Q10':[(0,-2.715),(.003,-.859),(.069,2.709)]}
def check(data,debug=False):
 out=[]
 for code,route in ROUTES.items():
  a=data.sites[code];origin=a['x']
  field=np.ones((762,674),'uint8')*255
  def pt(x,y):return round(x*100)+337,381-round(y*100)
  def obstruction(x,y,w,d,ang):
   cv2.fillPoly(field,[np.int32([pt(*c) for c in rect(x-origin,y,w,d,ang)])],0)
  chair_count=0
  for key,x,y,z,w,d,h,ang in data.scene['colliders']:
   if abs(x-origin)>6. or z>1.82:continue
   obstruction(x,y,w,d,ang)
   if 'chair' in key:chair_count+=1
  if not chair_count:
   for key,g,els in data.scene['instances']:
    if 'Chair' in key and g.startswith(code+'/'):
     for x,y,z,sx,sy,sz,r in els:
      obstruction(x,y,.447*sx,.483*sy,np.degrees(r));chair_count+=1
  lim=cv2.distanceTransform(field,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
  def fits(radius):
   n,ac=cv2.connectedComponents((lim>=radius+.48).astype('uint8'),connectivity=4)
   components=[ac[pt(x,y)[::-1]]for x,y in route]
   return components[0]>0 and len(set(components))==1,ac,components[0]
  lo=0;hi=100
  while hi-lo>1:
   mid=(lo+hi)//2
   if fits(mid)[0]:lo=mid
   else:hi=mid
  ok,cc,i=fits(34)
  res=dict(code=code,radius_m=.34,grid_m=.01,chair_count=chair_count,route=route,clear_width_m=2*lo/100,connected=bool(ok))
  if debug:
   canvas=cv2.cvtColor(field//2,cv2.COLOR_GRAY2BGR)
   canvas[cc>0]=(68,66,51)
   if i>0:canvas[cc==i]=(65,152,68)
   for x,y in route:cv2.circle(canvas,pt(x,y),6,(62,178,253),-1)
   cv2.imwrite('access_'+code+'.png',canvas)
  print(code,chair_count,'chairs. Clear diameter',2*lo/100,'pass at r=0.34:',bool(ok))
  out.append(res)
 return out
if __name__=='__main__':
 import sys
 out=check(Archive('qinroom.nau'),'--debug' in sys.argv)
 (SRC/'room_checks.json').write_text(json.dumps(out,indent=1),encoding='utf8')
 if not all(r['connected'] for r in out):sys.exit(1)
