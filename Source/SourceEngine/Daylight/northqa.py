from audit import *
import northline as n,bankplan as bk
from kit import Geo
FEET=[[-16,-16,0],[16,16,72]]
def north():
 g=Geo('',xyz(n.GATE),n.YAW)
 def see(name,q,t,delay=.75):aim(name,g.where(q),g.where(t),delay)
 see('ng_01',(.611,6.65,1.603),(.17,-.7,1.73),1.2)
 see('ng_02',(1.918,3.044,1.618),(3.,-.02,1.702))
 see('ng_03',(.391,-3.926,1.641),(0,-.22,1.324))
 see('ng_04',(-.152,-2.357,1.63),(0,-13.22,-1.666))
 see('ng_05',(-.191,-8.215,-.047),(-.336,-2.994,1.063))
 see('ng_06',(.43,-19.,-1.771),(-.1,-3.41,.28))
 see('ng_wide',(18.22,-24.673,20.56),(1.1,-6.25,-.541))
 for name,w,q in [('ng_07',[-229.,862.,8.57],[-218,828,8.5]),('ng_08',[-224.6,844.2,8.584],[-186,845,9.6]),('ng_09',[-208.,844.,8.624],[-186.1,844.,9.443]),('ng_10',[-212.,811.,8.59],[-168,782,13.9]),('ng_11',[-185.7,807.,8.63],[-163.4,788.1,12.67]),('ng_12',[-274.,853.,45.],[-172.,803.,5.98]),('ng_13',[-193.1,729.,23.],[-131.,775.,12.1])]:
  aim(name,xyz(w),xyz(q),.74)
 for j in (-1,1):
  line('ng_pillar'+str(j),g.where((j*3.28,1,1.59)),g.where((j*3.28,-.47,1.59)))
  line('ng_rails'+str(j),g.where((2*j,-8.5,-.845)),g.where((3*j,-8.5,-.845)))
 for i,x in enumerate([-.1945,1.4985]):
  line('ng_lane'+str(i),g.where((x,2.36,.054)),g.where((x,-3.498,.054)),'empty',FEET)
  probe('ng_bottom'+str(i),g.where((x,-13.31,-3.402)))
 for i,x in enumerate([-1.041,.652,2.345]):
  line('ng_turn'+str(i),g.where((x,.099,.84)),g.where((x,-.78,.84)))
 for j,(start,z)in enumerate([(n.T1,0),(n.T2,-1.7)]):
  for i in range(10):
   y=start-n.D*(i+.5);h=z-n.H*(i+1)
   probe(f'ng_step{j}_{i}',g.where((-.184,y,h)),True,False)
   h+=min(i+1,2)*n.H+.05
   line(f'ng_air{j}_{i}',g.where((-.184,y,h)),g.where((-.184,y,h+.073)),'empty',FEET)
 for x in [-1.55,-.19,.9,1.7]:probe('ng_landing'+str(x),g.where((x,-8.495,-1.70)))
 for turn in [False,True]:
  for i,y in enumerate(np.arange(883,769,-1.25)):
   x=n.lane(y)-1.26 if not turn else n.lane(y)+.17
   q=xyz([x,y,0]);q[2]=terrain2.ground(q[:2])
   probe('ng_road'+str(int(turn))+'_'+str(i),q,False,True)
 for j,(a,b,y) in enumerate([(-222.,-198.21,844.56),(-217.,-163.,806.71),(-223.,-160.74,768.194)]):
  for i,x in enumerate(np.arange(a,b,.67)):
   # From the crossing turn into the courtyard, north of parked cars.
   yy=y if j!=2 else y+np.clip((x+194.32)/12.6,0.,1.)*6.336
   q=xyz([x,yy,0]);q[2]=terrain2.ground(q[:2])
   if j==2 and 4.5<x-n.lane(y)<29.5:q[2]=(bk.height(y)+.081)*M
   probe('ng_leg'+str(j)+'_'+str(i),q,False,True)
 def walk(k,q,d,seconds,pitch=5):
  view(k,g.where(q)+[0,0,67],pitch,n.YAW+d,seconds+1.,seconds)
 walk('ng_down',(-.1945,2.105,0),-90.,3.9,9)
 walk('ng_up',(1.4985,-14.86,-3.40),90.,3.6)
 for name,x,y,a,s in [('ng_take',-220.5,844.61,0,2.45),('ng_dorm',-217.5,806.71,0,5.49)]:
  q=xyz([x,y,0]);q[2]=terrain2.ground(q[:2])+67
  view(name,q,2,A+a,s+1.,s)
 for i,x,y,z in [(1,-163.36,788.35,7.01),(2,-145.747,751.779,6.52)]:
  q=xyz([x,y,z])+V(-9.133 if i==2 else 0,0,0)@rot(A)*M
  aim('ng_ext'+str(i),q+V(1.33,11.891,1.654)@rot(A)*M,q+V(0,4.27,1.716)@rot(A)*M,.79)
  line('ng_wall'+str(i),q+V(0,8.00,1.662)@rot(A)*M,q+V(0,2.53 if i==1 else 3.92,1.637)@rot(A)*M)
  for j in range(16):
   s=q+V(0,7.79+.291*j,0)@rot(A)*M;s[2]=terrain2.ground(s[:2])
   probe('ng_toward'+str(i)+'_'+str(j),s,False,True)
 for i,x,y in [(1,-225.,853.),(2,-219.,815.)]:
  aim('ng_sign'+str(i),xyz([x,y,8.595]),xyz([x+8.3,y-5.22,8.704]),1.)
