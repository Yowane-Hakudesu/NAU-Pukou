"""Native-scale fixtures and deliberate collision for street and sports equipment."""
from city import *
from scipy.spatial import cKDTree
def post(x,y,z,r,h,n=8):
 a=np.arange(n)*2*pi/n
 return extrusion(np.stack([x+r*np.cos(a),y+r*np.sin(a)],1),z,z+h)
def local_body(k):
 H=[]
 def b(*p):H.append(boxpts(*p))
 if k.startswith('car') or k=='campusvan':
  # The two axles remain separate and the glasshouse narrows at the top.
  if k=='campusvan':
   b(-.31,0,.19,4.09,1.63,2.03);b(2.01,0,.26,.805,1.59,.68);b(1.891,0,.926,.61,1.50,1.12)
   r=.315;dx=1.51;dy=.75
  else:
   i=int(k[-1]);w=[4.61,4.62,4.8,4.24,4.83][i];h=[1.725,1.451,1.75,1.54,1.50][i]
   r=.346;dx=w*.313;dy=.839
   z=.90 if h>1.60 else .79
   b(0,0,.18,w-.195,1.86,z-.164)
   a=boxpts(-.254,0,z,w*.719,1.814,h-z)
   a[4:,0]=-.341+(a[4:,0]+.254)*(.755 if h>1.6 else .697);a[4:,1]*=.886;H.append(a)
   for s in [-1.,1.]:b(s*(w*.5-.072),0,.315,.142,1.555,.332)
  for u in [1,-1]:
   for v in [1,-1]:
    a=post(dx*u,r-.011,-.101,r,.202,9)
    a=a[:,[0,2,1]];a[:,1]+=v*dy
    H.append(a)
 elif k=='pathpole':
  H.extend([post(0,0,-.18,.092,3.75),post(0,0,3.51,.251,.428)])
 elif k=='streetpole':
  H.append(post(0,0,-.26,.113,7.52))
  b(1.02,0,7.37,1.391,.275,.297)
  b(.241,0,7.051,.576,.133,.338)
 elif k=='walkPole':
  H.extend([post(0,0,-.12,.094,3.535),post(0,0,3.352,.312,.482)])
 elif k=='nauPole':
  H.append(post(0,0,-.12,.111,7.05))
  b(.77,0,6.866,1.978,.152,.188);b(1.745,0,7.038,.741,.238,.184)
 elif k=='lampBanner':b(0,0,3.22,.704,.097,1.56)
 elif k=='bike':
  b(0,0,.387,1.043,.14,.375)
  b(-.261,0,.746,.298,.175,.147)
  b(.33,0,.755,.114,.104,.206)
  b(.32,0,.957,.092,.495,.068)
  for u in [-.509,.509]:H.append(post(u,.342,-.042,.326,.084,10)[:,[0,2,1]])
 elif k=='bin':b(0,0,-.04,.806,.492,.927)
 elif k=='bench':
  b(0,0,.34,1.557,.506,.122)
  for u in (-.866,.866):b(u,0,-.059,.185,.565,.528)
 elif k=='skySeat':
  b(0,0,.128,.47,.383,.109)
  b(0,.215,.22,.421,.082,.299)
 elif k=='foodtable':
  b(0,0,.683,1.17,1.208,.102);b(.006,.005,.028,.16,.167,.67)
  for x in [-.535,.535]:
   for y in [-.537,.537]:b(x,y,.098,.374,.4,.443)
 elif k=='rail':
  b(.5,0,.95,1.003,.110,.127)
  b(.495,0,.52,.986,.063,.085)
  b(.016,0,-.016,.072,.098,.985)
 elif k=='bollard':H.append(post(0,0,-.072,.104,1.058))
 elif k=='life':b(0,0,-.355,.714,.123,.713)
 elif k=='tennis':
  b(0,0,.068,12.53,.048,1.008)
  for u in [-6.279,6.279]:b(u,0,.045,.094,.112,1.09)
 elif k in ['hoops','hoops_blue']:
  for s in [-1,1]:
   b(0,s*14.67,.010,1.19,1.47,.78)
   b(0,s*14.67,.775,.39,.42,2.855)
   a=boxpts(0,s*13.765,3.057,.22,1.81,.22);a[:,2]-=(a[:,1]*s-13.765)*.597;H.append(a)
   b(0,s*12.79,2.94,1.80,.092,1.09)
   # Use actual rim segments so balls and bullets can pass through the centre.
   for j in range(12):
    a=(j+.5)*pi/6
    b(.221*cos(a),s*12.43+.221*sin(a),3.024,.135,.054,.052,degrees(a)+90)
 else:raise ValueError(k)
 return H
def asset():
 p=Pack('fixtures')
 w=world()
 seen={}
 bins=defaultdict(list)
 stats=Counter()
 cars=[]
 for r in legacy.record('props')['instances']:
  name=r['model'];k=r['source']
  if not name.startswith('prop_'):continue
  scale=float(name.split('_')[-1])/1000
  q0=np.array(r['origin'])/16.+OLD
  if in_removed_area(q0):
   if k=='bike'and np.abs(q0[0]-41.4)<38:q0[0]-=13.
   else:continue
  if q0[0]>-146 and q0[0]<90 and q0[1]<-82:
   if k=='bike'and abs(q0[1]+106.)<11:q0[1]-=15.
  loc=xy(q0)
  if not inside(loc,R-112):continue
  # Compact parking was authored with smaller spacings than today's props.
  # Skip a slot only if both tyres would occupy another car's body.
  face=r['yaw']+A
  slope=0;bank=0
  if k.startswith('car') or k=='campusvan':
   if len(cars) and min(np.linalg.norm(loc-v) for v in cars)<M*1.943:continue
   cars.append(loc)
   fwd=rot(face)[0,:2];right=rot(face)[1,:2]
   slope=-degrees(math.atan2(terrain2.ground(loc+fwd*47)-terrain2.ground(loc-fwd*47),94))
   bank=degrees(math.atan2(terrain2.ground(loc+right*30)-terrain2.ground(loc-right*30),60))
  newname='n2_'+name
  if name not in seen:
   T,N,U,J,G,B=legacy.load(name)
   if k.startswith("car") or k=="campusvan":
    from polish import car
    N,U,J=car(T,N,U,J)
   hulls=[a*(M*scale)for a in local_body(k)]
   pts=np.vstack(hulls)
   H=T*M/16.
   ext=np.minimum(H.min((0,1)),pts.min(0)),np.maximum(H.max((0,1)),pts.max(0))
   p.submit(newname,H,N,U,J,hulls,'metal' if k not in ['bench','bin']else'concrete',ext)
   seen[name]=True
  where=np.r_[loc,float(terrain2.ground(loc))+.12]
  p.place(newname,where,face,pitch=slope,roll=bank,fade=r['fade']*26,solid=True,src=k)
  stats[k]+=1
  if stats[k]<=2:p.qa.append([k,where.tolist(),face])
 for k in ['skySeat','rail','bollard','life','foodtable','hoops','hoops_blue','tennis']:
  bodies=local_body(k)
  for item in w.ids[k]:
   if not w.around(item):continue
   x,y,z,sx,sy,sz,r,*_=item
   if k=='hoops' and 153<x<199 and 419<y<461.2:continue
   host=147 if k=='skySeat'else 119 if k=='foodtable'else -1
   for a in bodies:
    t=a*[sx,sy,sz]@rot(degrees(r))+[x,y,z]
    points=equipment(t,hoopbase(item,np.sign(a[:,1].mean()))) if k.startswith('hoops') else frame(host,t)
    if k in ['rail','bollard','life']:
     import jstreet
     points=jstreet.realign(points)
    bins['seat' if k=='skySeat'else 'sport' if k in ['hoops','hoops_blue','tennis']else 'public'].append(points)
   stats[k]+=1
   if stats[k]<=2:p.qa.append([k,frame(host,np.array([x,y,z])).tolist(),degrees(r)+A])
 for n,group in bins.items():p.collisions(group,n,'plastic'if n=='seat'else'metal',step=2840)
 print('Furnishings',stats,flush=True)
 p.save()
if __name__=='__main__':asset()
