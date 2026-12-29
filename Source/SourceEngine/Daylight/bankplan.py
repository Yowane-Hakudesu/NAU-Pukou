"""Runyuan tree-lined road, service entrances and the open drainage creek.
The survey gives the alignment and approximate crossings. Heights and piers are
reconstructed to allow continuous pedestrian and vehicle movement in Source.
"""
from cfg import *
# South to north. Do not interpolate between two displacement evaluations.
Y=np.array([457.,466.,476.,485.,495.,506.,518.,530.,543.,557.,571.,586.,600.,610.,620.,632.,647.,660.,675.,690.,704.,716.,726.,733.,741.,749.,758.,768.,778.,788.,804.])
X=np.array([-26.,-36.,-47.6,-59.,-69.5,-81.4,-92.6,-101.3,-110.,-118.,-125.,-133.6,-141.,-146.4,-151.7,-156.3,-161.6,-166.2,-171.72,-178.,-184.75,-190.,-197.5,-204.,-211.5,-219.25,-223.49,-225.68,-226.942,-227.17,-218.0])
E=np.array([2.41,2.45,2.681,2.87,3.086,3.352,3.487,3.614,3.79,3.885,4.07,4.229,4.4,4.573,4.804,4.861,5.024,5.171,5.38,5.538,5.72,5.977,6.13,6.246,6.387,6.522,6.596,6.681,6.753,6.824,6.899])
# The 08:52 Amap captures show three broad crossings. Service footpaths
# between them are estimated from breaks in the planting and white rails.
AVENUES=(549.287,696.416,768.194)
FOOT=(585.601,622.761)
CROSS=sorted(AVENUES+FOOT)
ALLEYS=(512.588,549.287,585.601,622.761,659.114,696.416,733.387,768.194)
BOUND=(508.,790.)
LM=5.358
WATER_A=13.557
WATER_B=20.934
HALF=5.723
WALK=2.568
def half(c):return HALF if c in AVENUES else 2.318
def road(y):return np.interp(y,Y,X)
def height(y):return np.interp(y,Y,E)
def walk(y):return road(y)+9.6
def level(z,x,y):
 d=x-road(y)
 q=height(y)
 mask=np.clip((y-459.)/13.,0,1)*np.clip((807.-y)/15.,0,1)
 def apply(f,h):z[:]+=np.clip(f,0.,1.)*(h-z)
 # Keep the vehicle profile at a gentle grade; hide duplicate asphalt.
 apply(np.clip((d+22.0)/13.78,0.,1.)*np.clip((36.-d)/11.,0.,1.)*mask,q)
 # Broad cut; the walking strip and abutments cover the grid near the creek.
 rim=np.clip((y-499.)/7.,0.,1.)*np.clip((798.-y)/6.,0.,1.)
 apply(np.clip((d-18.)/6.,0,1)*np.clip((36.289-d)/4.769,0,1)*rim,q-.078)
 dip=np.clip((y-503.121)/5.37,0,1)*np.clip((794.912-y)/5.645,0.,1.)
 apply(np.clip((d-8.217)/3.122,0,1)*np.clip((25.26-d)/2.516,0,1)*dip,q-1.57)
def clear(x,y):
 d=x-road(y)
 return ((y>464.)&(y<804.)&(d>-8.643)&(d<np.where(y>506.,np.where(np.abs(y-622.761)<4.518,36.032,31.72),9.842)))
def paving(layer,x,y,tint):
 from fieldlane import manhole
 dx=x-road(y).astype('f')
 q=(y>465.37)&(y<804.)
 d0=q&(abs(dx)<LM)
 mask=(y>508.)&(y<790.)
 # Remove pieces of the earlier, less accurate road, leaving the west
 # junction and the side streets open. There is no overlay decal.
 tint(q&(dx>-10.75)&(dx<12.)&~(abs(y-610.26)<5.7)&(y>482.)&(y<757.),'Grass',.986,8.7)
 tint(q&(dx<-LM)&(dx>-5.623)&(abs(y-610.37)>5.6),'Paver',.951)
 tint(q&(dx>4.988)&(dx<13.66)&mask,'Grass',.901,7.6)
 tint(mask&(dx>12.48)&(dx<24.06),'Granite',.671,6.1)
 # Lane on the far bank. Run narrow apron stubs into the dormitory gaps
 # only, retaining the paint from the ten-station courtyard to the north.
 tint(mask&(dx>22.97)&(dx<31.013)&(y<782.07),'Road',1.109,6.14)
 for j,cy in enumerate(ALLEYS):
  flag=cy in AVENUES
  apron=(dx>(LM if cy in CROSS else 25.991))&(dx<33.34)&(abs(y-cy)<half(cy))
  tint(apron,'Road'if flag else 'Paver',1.142 if flag else .983,6.344)
  if flag:tint(apron&(dx<10.51)&(abs(y-cy)>HALF-WALK),'Paver',.947)
  length=(78.,93.,106.,91.,81.,79.,79.,53.)[j]
  if cy<760.:
   tint((dx>28.923)&(dx<length)&(abs(y-cy)<3.431),'Road',1.073,6.083)
   tint((dx>28.923)&(dx<length)&(abs(abs(y-cy)-3.572)<.146),'Granite',.885)
 tint(d0,'Road',1.108,6.363)
 # Brick curb and white edge stones are integral to the road surface.
 light=q&(dx<-5.057)&(dx>-5.314)&(abs(y-609.73)>6.629)
 layer[light]=np.clip(layer[light]*.58+[85,82,77],0,255)
 layer[light&((y%.867)<.062)]=[92,89,80]
 for i,cy in enumerate([770.73,752.7,747.57,732.5,708.,690.87,667.44,652.1,637.,627.066,609.6,582.7,552.25,530.89,514.2,479.92]):
  manhole(layer,x,y,float(road(cy))+[-.7,1.781,-1.357,.511][i%4],cy,.565)
