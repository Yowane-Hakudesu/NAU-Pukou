"""QA of court gates, parking and field paths in a real Sandbox session."""
from audit import *
import courtgate as cg
from amenities import spot
FEET=[[-16,-16,0],[16,16,72]]
def path(k,pt,a,b,n=12):
 for j,f in enumerate(np.linspace(0.,1.,n+1)):
  p=pt(*(np.array(a)*(1.-f)+np.array(b)*f))
  line(k+'_clear'+str(j),p+[0,0,12],p+[0,0,13],'empty',FEET)
  probe(k+'_walk'+str(j),p,False,False)
def fieldgates():
 for i in range(155,163):
  g=cg.surround(None,i)
  for j,(a,d)in enumerate(g.openings):
   tag='court'+str(i)+'_'+str(j)
   n=V(-d[1],d[0],0)
   def foot(t,u):
    pt=g.where(a+n*t+d*u);pt[2]=terrain2.ground(pt[:2])
    return pt
   path(tag,foot,[-1.622,0.],[1.622,0.],6)
   for s in [-1,1]:
    for v in [.44,1.762]:
     line(f'{tag}_net{s}_{v}',foot(-.41,1.546*s)+V(0,0,v*M),foot(.416,1.546*s)+V(0,0,v*M))
   if not j or i==155:
    b=foot(-1.735,0.)+V(0,0,68)
    view(tag+'_in',b,2,g.yaw+degrees(math.atan2(n[1],n[0])),1.948,.846)
 for k,s,t in [
 ('viewsky',[63.,393.,68.],[137.,413.,1.6]),
 ('viewroad',[104.238,449.1,1.648],[105.11,403.47,1.398]),
 ('viewcross',[107.518,422.041,1.649],[173.5,407.,1.304]),
 ('viewgate',[109.2,423.509,1.648],[145.3,439.46,1.03]),
 ('viewgate2',[115.465,420.698,1.648],[130.6,415.74,1.176]),
 ('viewside',[124.46,423.1,1.663],[123.76,374.45,1.11]),
 ('viewnotice',[121.148,418.482,1.65],[127.16,416.942,1.52]),
 ('viewnorth',[130.8,464.63,1.66],[133.66,473.94,1.14]),
 ('viewhoop',[148.37,439.23,1.65],[144.68,430.732,2.55]),
 ('viewtennis',[122.53,295.471,1.679],[106.92,295.371,1.98]),
 ('viewwest',[125.661,379.23,1.647],[184.19,350.4,2.17]),
 ('viewwest2',[107.43,395.07,1.652],[121.05,423.83,1.15]),
 ('viewturn',[109.13,399.41,1.641],[107.28,437.712,1.141]),
 ('viewlawn',[128.16,406.1,1.654],[160.39,432.36,1.19]),
 ('viewstand',[134.634,398.95,1.736],[233.,343.,5.64])]:aim('wg_'+k,spot(*s),spot(*t),1.033)
 for k,a,b,n in [
 ('lane',[106.1,462.44],[106.84,373.881],110),
 ('curb',[108.1,423.73],[124.415,423.86],24),
 ('track',[124.849,423.752],[124.641,362.21],89),
 ('tennis',[124.104,357.14],[123.79,270.314],129),
 ('enter',[124.857,380.38],[142.541,380.62],29),
 ('court',[119.904,421.544],[120.36,445.93],39),
 ('cafe',[77.583,438.57],[100.381,438.77],36)]:
  path('wg_'+k,spot,a,b,n)
  q=spot(*a);r=spot(*b)-q
  seconds=np.linalg.norm(r[:2])/200.+.066
  view('wg_walk_'+k,q+[0,0,68],3,degrees(math.atan2(r[1],r[0])),seconds+1.04,seconds)
 for i in (498,500):
  ar=world().a;o=ar.objects[i];v,*_=ar.mesh(o);raw=ar.coords(o,v)
  mid=(raw.min(0)+raw.max(0))*.5;t=cg.frame(i,mid)
  if i==498:off=V(-1.378,-1.72,.341)
  else:off=V(.385,-1.154,.35)
  aim('mascot'+str(i),t+off@rot(A)*M,t,1.144)
  for j in range(3):
   f=rot(A)[j]
   line(f'figure_{i}_{j}',t+.293*M*f,t-.275*M*f)
