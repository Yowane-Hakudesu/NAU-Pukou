"""Verify a crossing in both directions and the route to Runyuan."""
from audit import *
import brook as b
FEET=[[-16,-16,0],[16,16,72]]
def route(name,q,p,pitch=3.,v=200.):
 w=p-q
 seconds=np.linalg.norm(w[:2])/v+.088
 view('bk_run_'+name,q+[0,0,67],pitch,degrees(math.atan2(w[1],w[0])),seconds+1.021,seconds)
def brooktest():
 g=b.plan()
 def pt(d,y,z):
  return xyz([b.road(y)+d,y,b.height(y)+z])
 def ground(d,y):
  q=pt(d,y,0)
  q[2]=terrain2.ground(q[:2]);return q
 def walk(d,y):
  c=b.cross(y)
  if c:
   h=.081 if b.span(c,y)else .222
  else:h=.151
  return pt(d,y,h)
 for i,c in enumerate(b.CROSS):
  for j,dy in enumerate([0,3.755,-3.747] if c in b.AVENUES else [0.]):
   tag=f'bk_{i}_{j}_'
   z=.081 if not j else .222
   y=c+dy
   for n,d in enumerate(np.arange(5.532,27.696,.692)):
    q=pt(d,y,z)
    probe(tag+str(n),q,True,False)
    if not j or (6.473<d<26.591):
     line(tag+'step'+str(n),q+[0,0,10],q+[0,0,11],'empty',FEET)
   if j:
    for d in [11.133,15.77,18.699,22.061,23.731]:
     s=1 if j==1 else -1
     line(tag+'rail'+str(d),pt(d,c+s*(b.HALF-1.384),.958),pt(d,c+s*(b.HALF+.936),.954))
   if j==0:
    for n,d in enumerate(np.arange(1.268,32.,.563)):
     if 4.952<d<28.037:continue
     q=ground(d,y)
     if d>28. and d<29.3:q=pt(d,y,.081-.132*(d-28.017)/1.436)
     probe(tag+'ground'+str(n),q,False,False)
     line(tag+'head'+str(n),q+[0,0,17],q+[0,0,18],'empty',FEET)
  a=ground(.79,c);e=ground(31.88,c)
  route(str(i),a,e)
  route(str(i)+'rev',e,a)
  if c in b.AVENUES:
   for j,dy in enumerate([3.746,-3.754]):
    y=c+dy
    route(f'side{i}_{j}',pt(7.496,y,.222),pt(26.262,y,.222))
  else:
   for side in (-1,1):
    for d in [11.133,15.77,18.699,22.061,23.731]:
     line(f'bk_footrail{i}_{side}_{d}',pt(d,c+side*(b.half(c)-1.154),.913),pt(d,c+side*(b.half(c)+.936),.913))
 for i,y in enumerate(b.LEDGES):
  x=b.WATER_A
  start=pt(x+4.064,y,-1.077)
  end=pt(8.583,y,.151)
  for j,d in enumerate([.164,.48,.81,1.192,1.572]):
   q=g.where(b.at(g,x,y,.017)+[d,0,-.182*(j+1)])
   probe(f'bk_escape{i}_{j}',q,True,False)
  if i in [1,4,5,7]:route('out'+str(i),start,end,5.)
  probe(f'bk_silt{i}',start,True,False)
 for i,y in enumerate(np.arange(508.666,789.65,.487)):
  wp=walk(8.397,y)
  probe('bk_way'+str(i),wp,False,False)
  line('bk_step'+str(i),wp+[0,0,11],wp+[0,0,13],'empty',FEET)
  q=ground(-.464,y)
  probe('bk_gnd'+str(i),q,True,False)
  line('bk_lane'+str(i),q+[0,0,13],q+[0,0,14],'empty',FEET)
 for i,(y,k)in enumerate(b.CARS):
  q=ground(3.248,y)
  line('bk_car'+str(i),q+[0,0,89],q+[0,0,15])
 for i,y in enumerate(b.LIGHTS):
  line('bk_lamp'+str(i),pt(9.412,y,1.841),pt(12.688,y,1.841))
 for i,(y,z)in enumerate([(781.11,759.415),(748.96,726.788),(719.65,689.45),(689.36,666.137),(650.611,616.34),(617.144,589.41),(582.891,557.581),(553.222,520.61)]):
  route('ave'+str(i),ground(-.673,y),ground(-.673,z))
 for i,(y,z)in enumerate([(778.22,760.85),(748.718,735.164),(715.,691.771),(680.776,663.232),(646.927,630.154),(609.64,582.477),(573.08,556.44),(543.891,526.734)]):
  route('walk'+str(i),walk(8.366,y),walk(8.366,z))
 for i,y in enumerate(np.arange(512.,788.,.559)):
  q=pt(25.77,y,.081 if b.cross(y)else .069)
  if b.cross(y)and not b.span(b.cross(y),y):q=pt(25.77,y,.222)
  line(f'bk_east{i}',q+[0,0,13],q-[0,0,15],'floor')
  line(f'bk_ehead{i}',q+[0,0,11],q+[0,0,13],'empty',FEET)
 for i,(s,t)in enumerate([(777.,757.),(748.,731.),(716.,683.),(648.,628.),(598.,579.),(557.,538.)]):
  route('east'+str(i),pt(25.873,s,.104),pt(25.873,t,.087))
 # Follow the 10-station side street around the cars instead of walking
 # straight into them; also test the return to the three bridge approaches.
 a=ground(31.68,768.194)
 b0=ground(33.113,774.53)
 b1=ground(65.316,774.529)
 route('ry10',b1,b0);route('ryturn',b0,a)
 route('ryreturn',a,b0);route('ryhome',b0,b1)
 for j,(start,end)in enumerate([(a,b0),(b0,b1)]):
  for i,f in enumerate(np.linspace(0,1,83)):
   pos=start*(1.-f)+end*f
   pos[2]=terrain2.ground(pos[:2])
   probe(f'bk_path{j}_{i}',pos,False,False)
   line(f'bk_road{j}_{i}',pos+[0,0,12],pos+[0,0,14],'empty',FEET)
 for tag,x,y,h,a,c,z in [
 ('bridge',32.458,767.896,1.488,11.37,768.273,1.212),
 ('side',26.836,770.97,1.955,9.312,769.548,1.259),
 ('road',1.701,766.224,1.652,1.824,742.,1.261),
 ('light',3.41,765.978,1.67,11.69,759.475,3.432),
 ('walk',8.479,750.33,1.866,8.471,777.68,.896),
 ('car',8.068,747.489,1.844,4.593,752.219,1.017),
 ('ravine',9.476,779.494,1.863,17.824,766.752,-.245),
 ('water',12.858,757.114,1.545,19.634,741.71,-.024),
 ('under',17.386,589.741,.594,16.651,584.121,-.123),
 ('avenue',-.247,680.924,1.646,-.387,637.98,1.249),
 ('ahead',8.443,640.225,1.763,8.229,617.061,1.008),
 ('north',8.249,532.65,1.764,8.771,562.38,1.051),
 ('view',-17.004,757.918,29.47,26.775,763.153,1.649),
 ('campus',-32.815,588.514,59.862,32.112,639.,.513),
 ('dorm',-.814,766.47,1.665,43.121,770.234,2.799),
 ('front',25.66,768.194,1.75,45.81,767.56,2.91),
 ('east',31.28,696.416,1.67,51.07,696.41,2.763),
 ('exit',15.647,774.07,1.312,12.885,779.87,-.31)
 ]:
  aim('bk_'+tag,pt(x,y,h),pt(a,c,z),.95)
