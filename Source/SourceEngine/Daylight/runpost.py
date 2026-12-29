"""Parcel station northwest of the gallery. The blue fascia and the two
corrugated roofs with different heights are visible from the staircase."""
from kit import *
from amenities import tree
def palm(g,x,y,z,h,idx):
 rng=np.random.default_rng(6841+idx)
 a=V(x,y,z-.186);tip=a+V(.106,-.084,h)
 g.rod(a,tip,.203,'PalmTrunk',8,'wood',.176)
 for i in range(6):
  ang=i*pi/3+idx*.792
  for j in [0,1,2]:
   u=ang+j*.382
   d=V(cos(u),sin(u),0)
   cross=V(-sin(u),cos(u),0)
   start=tip-[0,0,(2-j)*.171]
   slope=.033+(j-1)*.81
   joint=start+(d*cos(slope)+[0,0,sin(slope)])*rng.uniform(.713,1.162)
   g.beam(start,joint,.04,.039,'Leaf9',False)
   bright=int(rng.choice([2,8,9,12,20,21,27]))
   leaves=17
   for k in range(leaves):
    t=(k-(leaves-1)*.5)/leaves*2.45
    reach=rng.uniform(1.03,1.354)
    shape=d*cos(slope)+V(0,0,sin(slope))
    def pt(a,b,height):
     return joint+(shape*cos(a)+cross*sin(a))*reach*b+V(0,0,height)
    q=pt(t-.084,.594,.031);p=pt(t+.084,.591,.031)
    e=pt(t,.972,rng.uniform(-.399,-.121))
    g.add(np.array([[joint,q,p],[p,q,e]]),'Leaf'+str(bright),lux=.981+k%3*.098)
def corrugated():
 # Amber runoff on pale zinc, interrupted raised seams and a fine grain.
 v,u=np.mgrid[0:512,0:512]/512.
 seed=np.random.default_rng(34585)
 stain=np.zeros_like(u)
 for j,k in [(5,.386),(19,.39),(12,.291)]:
  stain+=k*np.sin((j*u+np.cos(6.283*v*(j%3+1))*.063)*6.283)
 stain=(.43+stain*.424+np.sin(6.283*39*u)*.11+.1*np.cos(v*6.283*4)).clip(0,1)
 shade=14*np.sin(6.283*26*u)-29*((u*26.)%1<.077)+seed.normal(0,4.,u.shape)
 pic=(np.array([213,213,198])-np.array([32.,79.,119.])*stain[:,:,None]+shade[:,:,None]).clip(0,255).astype('B')
 vtf(ASSET/'ry_zinc',pic,True,True)
 vmt(ASSET/'ry_zinc','UnlitGeneric',{'$model':1,'$nocull':1,'$basetexture':'nau/ry_zinc','$surfaceprop':'metal'})
def roof(g,x,y,z,w,d,h,hip):
 # Actual triangular hips with a solid prism under each inclined face.
 a=w*.5;b=d*.5;c=a-hip
 def P(u,v,t=0):return V(x+u,y+v,z+t)
 g.box(x,y,z-.296,w-.175,d-.2,.257,'IvoryGable')
 g.box(x,y,z-.121,w-.095,d-.131,.133,'RoomDark')
 for s in (-1.,1.):
  pts=np.array([P(-a,s*b),P(a,s*b),P(c,0,h),P(-c,0,h)])
  t=T4(pts);u=(t[:,:,0]-x)/3.17;v=(t[:,:,1]-y)/3.17
  g.exact(t,np.stack([u,v],-1),'ry_zinc')
  g.hull(np.vstack([pts,pts-[0,0,.123]]),'metal')
  if hip:
   t=np.array([[P(s*a,-b),P(s*a,b),P(s*c,0,h)]])
   g.exact(t,t[:,:,[1,0]]/3.17,'ry_zinc')
   g.hull(np.vstack([t[0],t[0]-[0,0,.119]]),'metal')
   for sign in [-1,1]:g.beam(P(s*a,sign*b,.02),P(s*c,0,h),.117,.121,'IvoryRoof','metal')
  else:
   q=np.array([P(s*a,-b),P(s*a,b),P(s*a,0,h)])
   g.add(q[None],'IvoryRoof')
   g.hull(np.vstack([q,q-[.15,0,0]]),'base')
 g.beam(P(-c,0,h),P(c,0,h),.147,.119,'IvoryRoof','metal')
def pavilion(g):
 corrugated()
 g.box(-9.912,31.017,-.381,19.296,18.085,.317,'Terrazzo')
 g.box(-9.163,32.435,3.094,18.414,14.838,.298,'Porcelain')
 # T-shaped plan, with an L-shaped street arcade open to the west and south.
 g.box(-14.863,34.541,-.11,6.525,10.861,3.451,'Snow')
 g.box(-12.056,39.72,-.127,12.167,.514,3.212,'IvoryGable')
 g.box(-4.217,35.686,-.117,.311,8.673,3.286,'IvoryGable')
 g.box(-8.217,31.53,-.088,5.613,.187,.972,'Porcelain')
 for x in [-4.238,-8.972,-13.719,-18.14]:
  for y in [25.296,29.027]:
   g.box(x,y,-.176,.312,.331,3.403,'IvoryGable')
   g.box(x,y,-.122,.341,.376,.465,'Granite')
 g.box(-5.87,32.666,3.285,11.516,14.19,3.229,'IvoryGable')
 for x in np.linspace(-10.226,-1.435,5):
  g.box(x,25.528,3.587,1.476,.152,1.68,'Zinc',solid='glass')
  for s in [-1.,1.]:
   g.box(x+s*.334,25.436,3.652,.627,.056,1.521,'Window'if s<0 else'CarGlass',solid=False)
  g.box(x,25.401,3.524,1.626,.363,.126,'Porcelain',solid=True)
  if -7.14<x<-4.61:
   for j in range(2):
    g.box(x+.66,25.147,3.582+j*.698,.683,.498,.632,'Edge',solid='metal')
    for k in range(8):g.box(x+.66,24.884,3.682+j*.698+k*.057,.566,.046,.027,'Nickel',solid=False)
 for y in np.linspace(27.,38.122,5):
  g.box(-.068,y,3.721,.171,1.707,1.629,'Steel',solid='glass')
  g.box(.035,y,3.821,.086,1.531,1.429,'Window',solid=False)
  g.box(-11.667,y,4.86,.168,1.437,.827,'Window',solid='glass')
 for y in [30.325,32.474,34.556,36.645,38.616]:
  g.box(-18.184,y,.821,.154,1.663,1.712,'Zinc',solid='glass')
  g.box(-18.271,y,.881,.074,1.519,1.569,'Window',solid=False)
  g.box(-18.318,y,1.955,.061,1.645,.092,'Silver',solid=False)
 g.box(-5.877,25.51,5.556,11.787,.42,.235,'IvoryRoof')
 roof(g,-5.794,32.652,6.811,12.63,15.376,1.765,3.872)
 # Lower west wing is corrugated at a shallower pitch.
 g.box(-14.876,32.671,3.328,6.31,15.214,.584,'IvoryGable')
 roof(g,-15.19,32.479,4.037,7.243,15.992,1.031,0.)
 # Blue pickup canopy projects south toward the palms.
 g.box(-4.198,27.738,2.977,7.99,11.392,.212,'ParcelBlue',solid='metal')
 for y in [22.297,25.93,29.42]:
  for x in [-7.906,-.489]:
   g.box(x,y,-.194,.168,.157,3.22,'Silver',solid='metal')
 g.box(-4.213,22.027,2.711,8.106,.231,.928,'BlueSign',solid='metal')
 g.sign((-4.213,21.883,3.128),'南京审计大学润园快递服务中心',7.424,.473,0,'Snow',size=76)
 g.box(-8.113,23.88,2.685,.159,3.649,.812,'ParcelBlue',solid='metal')
 g.sign((-8.217,23.891,3.127),'菜鸟驿站',2.661,.493,-90,'Snow')
 g.box(-18.387,32.593,2.725,.359,15.816,.714,'BlueSign',solid='metal')
 g.sign((-18.594,35.632,3.086),'菜鸟驿站',4.791,.494,-90,'Snow')
 g.sign((-18.595,29.098,3.082),'润园快递服务中心',6.481,.389,-90,'Snow',size=74)
 g.box(-13.06,24.887,2.727,10.25,.467,.62,'ParcelBlue',solid='metal')
 g.sign((-13.06,24.639,3.022),'南京审计大学（润园）快递服务中心',9.223,.414,0,'Snow')
 g.pin('菜鸟驿站 · 润园',[-20.77,27.431,-.04],0)
 for x,y in [(-16.281,28.505),(-13.167,28.482),(-6.541,38.794),(-9.68,38.794)]:
  g.box(x,y,-.194,2.816,.472,.247,'Zinc',solid='metal')
  for j in range(3):g.box(x+(j-1)*1.356,y,.021,.049,.457,2.224,'Silver',solid='metal')
  for j in range(5):
   g.box(x,y,.027+j*.545,2.764,.549,.063,'ParcelBlue',solid='metal')
   if j>=4:continue
   for k in range(5):
    a=x+(k-2)*.509;z=.091+j*.545
    h=.221+.059*((3*j+2*k)%4)
    g.box(a,y,z,.459,.425,h,'BrownBox' if (j+k)%3 else'GreyParcel',solid='wood')
    g.box(a,y-.215,z+.062,.135,.018,.092,'Page',solid=False)
    g.box(a+.113,y-.216,z,.032,.022,h,'Deyi',solid=False)
 g.box(-11.21,29.867,-.163,.94,1.587,.982,'DeskIvory',solid='wood')
 g.box(-11.217,29.867,.817,1.029,1.668,.087,'BlueSign',solid='wood')
 g.box(-10.997,29.87,.911,.137,.524,.377,'Zinc',solid='metal')
 for x,y in [(-15.489,25.824),(-11.382,25.831),(-8.41,29.337),(-9.607,35.657)]:
  g.box(x,y,3.033,1.273,.197,.072,'ColdWhite',solid=False)
 g.light(-8.601,32.31,2.666,114,(250,251,251),397)
 # Fan palms grow in staggered groups, leaving a clear path at each end.
 for j,x in enumerate([-18.267,-15.891,-13.671,-11.583,-2.844,-.617,2.85,5.211,7.513,9.996,12.674]):
  y=15.092+(j%2)*1.481
  palm(g,x,y,-.366,4.037+np.sin(j*3.967)*.718,j)
 for j,(x,y,h)in enumerate([(2.288,17.386,11.847),(10.722,22.667,9.28),(-19.062,41.964,7.978),(13.667,19.066,8.564)]):
  tree(g,x,y,-.311,h,'tree_B',51*j,.831)
