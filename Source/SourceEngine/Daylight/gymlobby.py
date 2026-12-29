"""Hall finishes, display recesses and the central waiting area."""
from kit import *
def trophy(g,x,y,z,a,key,h):
 def P(u,v,b):return V(x,y,z)+V(u,v,b)@rot(a)
 for top,r0,r1,lo,k in [(.0,.159,.159,.078,'InkMarble'),(.078,.118,.101,.098,key),(.177,.055,.056,.159,key),(.325,.082,.166,.108,key),(.429,.166,.201,.166,key),(.591,.205,.204,.027,key)]:
  g.pole(*P(0,0,h*top),h*r0,h*lo,k,10,False,h*r1)
 g.box(*P(0,0,0),h*.381,h*.316,h*.619,None,a,'metal')
 for s in [-1,1]:
  points=[(.167,.586),(.257,.61),(.268,.551),(.228,.448),(.141,.403)]
  for (u,t),(v,b)in zip(points,points[1:]):
   g.rod(P(s*u*h,0,t*h),P(s*v*h,0,b*h),.016,key,5,False)
def public(g):
 for s in [-1.,1.]:
  y=-11.523 if s<0 else -20.792
  a=0 if s<0 else 180
  def P(x,t,z):return V(x,y+s*t,z)
  # Arc of light on the long side of the hall, dark skirting and wood panelling.
  g.box(*P(-4,.077,.03),51.774,.156,.373,'Granite',solid='arch')
  g.box(*P(-4,.044,4.83),51.85,.088,.374,'Portal',solid='arch')
  g.box(*P(-4,.207,5.121),51.855,.264,.061,'GlowSign',solid='metal')
  for j,x in enumerate([-26.177,-18.777,-11.387,-3.997,3.397,10.777,18.167]):
   for t in [-3.437,3.439]:
    g.box(*P(x+t,.186,.031),.458,.309,9.72,'Academy',solid='arch')
    g.box(*P(x+t,.309,.015),.489,.238,.647,'Granite',solid='arch')
   for z in [1.085,3.896]:g.box(*P(x,.163,z),6.486,.427,.123,'RafterDark',solid='metal')
   if (j%2==0)==(s==1):
    g.box(*P(x,.124,1.206),6.393,.164,2.68,'Steel')
    g.box(*P(x,.197,1.299),6.22,.055,2.519,'RoomBlue')
    g.sign(P(x,.243,2.952),('篮球' if j<3 else '羽毛球')if s<0 else('体育健身中心'if j==0 else '南京审计大学'),3.537,.657,a,'Snow',font='ink')
    g.sign(P(x,.243,1.94),'N A N J I N G    A U D I T    U N I V E R S I T Y',4.732,.245,a,'Gilt',font='latin')
    g.box(*P(x,.361,.404),4.583,.617,.152,'GymOak',solid='wood')
    for t in [-1.776,1.776]:
     g.box(*P(x+t,.361,.012),.227,.481,.401,'Zinc',solid='metal')
   else:
    g.box(*P(x,.136,1.233),6.386,.123,2.612,'RoomDark')
    for dz in [1.177,2.345,3.641]:
     g.box(*P(x,.411,dz),6.394,.663,.078,'GymOak',solid='wood')
     g.box(*P(x,.543,dz-.055),6.315,.147,.036,'WhiteLED',solid='metal')
    for t in [-3.11,0.,3.11]:
     g.box(*P(x+t,.372,1.207),.087,.684,2.63,'Zinc',solid='metal')
    for row in [0,1]:
     for l in range(8):
      xx=x+(l-3.5)*.734
      trophy(g,*P(xx,.431,1.254+1.168*row),a,['Gilt','Bronze','Silver'][(l+j*2+row)%3],.85+((l+row*2)%4)*.137)
    g.pane(*P(x,.773,1.221),6.382,2.545,a,solid='glass',mat='cg_inner')
    for t in [-3.155,0,3.155]:
     g.box(*P(x+t,.781,1.19),.041,.059,2.542,'Silver',solid=False)
   for k in range(8):
    g.box(*P(x+(k-3.5)*.808,.078,5.285),.133,.241,4.31,'RafterDark',solid='arch')
 for x in [-24.191,-15.134,-6.077,2.981,12.03,21.084]:
  g.box(x,-16.148,9.274,.783,9.434,.581,'Deyi')
  for s in [-1,1]:
   g.box(x+s*.426,-16.148,9.256,.133,9.12,.086,'WhiteLED',solid='metal')
 # Ribbed stone bands keep scale visible on both sides of each archway.
 for x,s in [(23.311,1.),(-31.298,-1.)]:
  for y in [-4.886,10.581,18.43,26.46,43.479]:
   for t in [-1.112,-.743,-.371,0.,.371,.743,1.112]:
    g.box(x+s*.094,y+t,.08,.223,.124,9.616,'RafterDark')
  for z in [.048,5.373]:
   for y,w in [(-5.19,11.85),(20.,28.683),(45.599,10.984)]:
    g.box(x+.12*s,y,z,.252,w,.226,'Portal')
 for x in np.arange(-28,20.51,6.78):
  g.box(x,51.517,.127,5.982,.12,8.936,'Portal')
  g.box(x,51.826,1.002,5.399,.523,2.465,'Steel')
  g.box(x,52.093,1.097,5.196,.069,2.277,'GymOak')
  for t in [-2.443,-1.208,0.,1.208,2.443]:
   g.box(x+t,52.187,1.135,.059,.125,2.198,'Nickel',solid=False)
  g.box(x,52.186,.445,5.096,.733,.096,'GymOak',solid='wood')
  for t in [-2.232,2.232]:g.box(x+t,52.177,.011,.211,.488,.443,'Steel',solid='metal')
