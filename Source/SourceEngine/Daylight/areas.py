"""Repeated play tests at native Sandbox scale. Development only."""
from audit import *
from fieldqa import fieldgates
from brookqa import brooktest
from jingqa import jing,m2quick
from jstreetqa import coffee,roadquick
from runqa import stations,runbrief
from library import *
from northqa import north
from schoolqa import school
from diningqa import dining,wingtest
from sportqa import sports,quickfood
from extraqa import flighttest,fieldviews,extras
FEET=[[-16,-16,0],[16,16,72]]
def eye(g,v):return g.where(v)+[0,0,64]
def arrive(k,g,x,y,z,yaw,seconds,pitch=2):
 view(k,eye(g,V(x,y,z))+[0,0,3],pitch,g.yaw+yaw,seconds+1.,seconds)
def teachcheck():
 n=len(views)
 school()
 views[n:]=[v for v in views[n:] if v[0] in ['s3_hero','s3_enter','s3_class','s3_turn','s2_enter']]
def sidebrief():
 n=len(views)
 jing()
 names=('jm0_','jm1_','jm2_','jx_drink','jx_courtn','jr1-0','jx_to','jx_gym')
 views[n:]=[v for v in views[n:] if v[0].startswith(names) or v[0].endswith(('_through','_lab','_large','_studio','_pcback','_public'))]
def hall():
 g=Geo('none',SITE)
 def s(k,x,y,z,xx,yy,zz,delay=.67):
  aim(k,point(V(x,y,z)),point(V(xx,yy,zz)),delay)
 s('overview',113,-137,36,0,0,12)
 s('arc',77,3,18,12,-10,16)
 s('crown',61,54,53,1,3,11)
 s('librarywest',-98,-13,15,-42,33,17)
 s('annex',6,64,13,-25,59,17)
 s('outside1',50,-43,12,20,-21,10.9)
 for j in range(3):
  a=-28.+j*.026
  aim('shade'+str(j),point(polar(a,48.8,7.245)),point(polar(a+8.992,49.154,5.4)),.74)
 aim('front',point(at(0,45.,7.246)),point(at(0,32.,10.4)),1.3)
 aim('doors',point(at(.942,35.356,8.061)),point(at(0,25.9,8.28)),.91)
 aim('lobby',point(at(.36,29.92,8.064)),point(V(14,-1.14,8.98)),.96)
 aim('exit',point(at(-1,21.338,8.066)),point(at(0,31.86,9.3)),.8)
 s('counter',15.97,-7.47,8.061,12.51,-.56,8.27)
 s('ceil',21.18,-20.29,7.8,18.,-14,19.3)
 s('portal',31.4,-2.146,8.065,31.56,5.74,8.24)
 s('south',-11.54,-14.506,8.065,-11.71,-20.44,7.76)
 s('between',4.69,11.39,8.07,15.38,11.38,7.82)
 s('reading',17.18,24.244,8.07,13.129,29.5,7.692)
 s('stairs',-12.3,-11.33,8.074,-12.469,-4.07,8.856)
 s(' landing'.strip(),-12.458,-3.163,10.182,-10.39,-9.51,11.38)
 s('balcony',19.4,-21.056,12.303,16.,-11.26,8.48)
 s('computers',23.98,4.315,16.7,22.09,12.385,15.93)
 s('study5',19.255,23.91,25.755,22.65,20.02,25.52)
 s('desk5',5.42,24.056,25.755,6.86,26.52,24.93)
 for j,room in enumerate(LAY['rooms']):
  t=np.array(room['portal']);d=rot(room['angle'])[1]
  line(f'room_{j}',point(t-.745*d)+[0,0,3],point(t+.745*d)+[0,0,3],'empty',FEET)
  probe(f'room_floor_{j}',point(t))
 for j,flight in enumerate(LAY['flights']):
  a,b=np.array(flight['line'])
  for l in range(flight['steps']):
   t=a+(b-a)*((l+.5)/13);t[2]+=(b[2]-a[2])*.5/13
   probe(f'step_{j}_{l}',point(t),True,False)
   # At each step ensure full standing head room from the front of the player.
   t[2]+=min(2,12-l)*((b[2]-a[2])/13)+.041
   line(f'clearance_{j}_{l}',point(t),point(t)+[0,0,4],'empty',FEET)
  q=V(a[0],(b[1] if j%2==0 else a[1])+.93,b[2] if j%2==0 else a[2])
  probe('landing_'+str(j),point(q))
 for z in HEIGHTS[:-1]:
  a=point(V(-11.57,-13.37,z)) if z<24 else point(V(31.51,3.12,z))
  probe('lobby_'+str(z),a)
 for i in range(35):
  t=point(at(0,36.12-i*.347,F))
  probe('entrance_'+str(i),t)
  line('entryclear_'+str(i),t+[0,0,3],t+[0,0,5],'empty',FEET)
 for j in range(5):
  probe('step_in_'+str(j),point(at(0,36.43+j*.384,F-j*.166-.012)),box=False)
 for i in range(58):
  a=-76.+i*2.16;p=point(polar(a,48.18,0));p[2]=terrain2.ground(p[:2])
  probe(f'walkaround_{i}',p,False,False)
 x=art('study')
 for i in range(9):
  k=x.a.objects[i]['name'];v=np.array(x.ids[k])
  for j,r in enumerate(v):
   a=point(r[:3])
   if i==8:h=1.
   elif i<3:h=.73
   else:h=1.98
   if i in [0,1]:a+=V(.31,.492,0)@rot(degrees(r[6])+A)*M
   line(f'furniture_{i}_{j}',a+[0,0,(h+.19)*M],a+[0,0,(h-.278)*M])
 arrive('walk_into',g,*at(0,40.06,5.59),P+90,3.10)
 arrive('walk_up',g,-12.469,-8.82,6.42,90,1.21)
 arrive('walk_next',g,-10.511,-3.177,8.535,270,1.22)
 arrive('walk_room',g,31.51,1.474,6.42,90,.78)
def polar(a,r,z):return V(r*cos(radians(a)),r*sin(radians(a)),z)
if __name__=='__main__':
 name=sys.argv[1]
 for area in sys.argv[2:]:globals()[area]()
 save(name,'outside'in sys.argv)
