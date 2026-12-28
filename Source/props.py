"""Hand-built site furniture and low-poly scale figures. All prototypes face +X."""
from terrain import *
from architecture import plate
rng=random.Random(229)
def fixtures():
 with Mesh('streetpole','proto') as m:
  for z,r,h,r2 in [(-.36,.175,.55,.145),(.18,.135,.78,.12),(.96,.151,.071,.15),(1,.092,6.29,.055)]:
   m.pillar(0,0,z,r,h,'Railing',14,r2)
  for i in [.09,.21,.97,1.05,6.62,7.12]:m.pillar(0,0,i,.165 if i<1 else .118,.046,'Snow',12)
  m.rod((0,0,6.71),(.49,0,7.31),.063,'Silver',9,.047)
  m.rod((0,0,7.2),(1.27,0,7.61),.06,'Railing',9,.046)
  m.orb(1.28,0,7.62,.49,.216,.109,'Railing',12,6)
  m.orb(1.33,0,7.53,.41,.19,.053,'Bulb',10,5)
 with Mesh('pathpole','proto') as m:
  m.pillar(0,0,-.21,.094,3.76,'Bronze',10,.045)
  m.pillar(0,0,3.55,.22,.076,'Bronze',12)
  m.pillar(0,0,3.63,.139,.23,'Lantern',10,.18)
  m.pillar(0,0,3.86,.32,.118,'Bronze',12,.043)
 with Mesh('bollard','proto',bevel=.0025) as m:
  for z,w,h in [(-.092,.23,.114),(.022,.205,.023),(.044,.173,.012),(.055,.137,.528),(.589,.175,.039),(.62,.183,.014)]:
   m.box(0,0,z,w,w,h,'Bronze')
  m.box(0,0,.636,.137,.137,.236,'Lantern')
  for q in [-1,1]:
   for s in [-1,1]:m.box(q*.073,s*.073,.628,.019,.019,.26,'Bronze')
   for a in range(7):
    t=.018*(a-3)
    m.box(t,q*.069,.637,.002,.003,.232,'Sand');m.box(q*.069,t,.637,.003,.002,.232,'Sand')
  m.box(0,0,.867,.233,.233,.014,'Bronze');m.roof(0,0,.88,.24,.24,.069,'Bronze',ridge=0)
  m.pillar(0,0,.947,.019,.018,'Golden',9)
  m.orb(0,0,.978,.016,.016,.021,'Bronze')
 with Mesh('bench','proto',bevel=.004) as m:
  for q in (-1,1):
   m.box(.86*q,0,-.092,.195,.58,.522,'Granite')
   m.box(.86*q,0,.43,.21,.59,.042,'Edge')
   m.box(.86*q,0,.32,.21,.58,.038,'Zinc')
  for j in range(4):m.box(0,(j-1.5)*.13,.396,1.57,.113,.062,'Bench')
  for i in [-1,1]:m.box(i*.751,0,.341,.063,.49,.066,'Bronze')
 with Mesh('bin','proto') as m:
  for q in (-1,1):m.box(q*.196,0,-.056,.362,.42,.81,'Bronze')
  for j in range(13):m.box((j-6)*.059,-.208,.022,.036,.03,.688,'Lamella')
  m.box(0,0,.804,.828,.513,.083,'Zinc')
  for i in (-1,1):m.box(.21*i,-.102,.723,.25,.12,.076,'Interior')
 with Mesh('life','proto') as m:
  for i in range(32):
   p=lambda j:(.32*cos(j*pi/16),0,.32*sin(j*pi/16))
   m.rod(p(i),p(i+1),.067,'Snow' if i%8<2 else 'Orange',8)
  m.box(0,.085,-.17,.054,.047,.44,'Line')
 with Mesh('rail','proto') as m:
  m.box(0,0,-.02,.089,.117,1.057,'Railing')
  m.box(0,0,.089,.129,.172,.136,'Snow')
  for i in range(7):m.box(.501,0,.18+i*.126,1.007,.035,.037,'Railing')
  m.box(.5,0,1.022,1.011,.094,.069,'Snow')
 with Mesh('bike','proto') as m:
  for x in [-.486,.486]:
   for j in range(14):
    q=lambda i:(x+.327*cos(pi*i/7),0,.341+.327*sin(pi*i/7))
    m.rod(q(j),q(j+1),.018,'Tyre',5)
    m.rod(q(j),(x,0,.341),.002,'Nickel',3)
  for x,s,z in [(0,1,.28),(.35,1,.78),(-.18,-1,.81)]:
   m.rod((x,0,z),(.486*s,0,.341),.021,'Steel',5)
   m.rod((x,0,z),(0,0,.28),.018,'Steel',6)
  m.rod((-.18,0,.827),(.35,0,.762),.018,'Jade',7)
  m.box(-.187,0,.855,.247,.14,.046,'Tyre')
  m.rod((.35,0,.736),(.325,0,.98),.018,'Nickel',5)
  m.box(.324,0,.98,.04,.51,.027,'Black')
from vehicles import cars
from passers import people
def parking():
 import parking as lot
 lot.build()
 for name,u,v,a,n in [('润',1061,779,0,11),('泽',714,1177,2,15),('沁',1304,881,0,11),('文',1036,923,86,15),('体',1197,1696,90,20),('敏',956,1278,88,15)]:
  x,y=pos(u,v)
  for j in range(n):
   p=at(x,y,a,(j-n*.5)*.84,0)
   instance('bike',*p,G.sample(*p)+.007,1,a+67+rng.uniform(-10,10),'street/单车')
def build():
 fixtures();cars();people();parking()
 # Staggered silhouettes and companion groups, kept away from the main doors.
 for k,u,d,delta,sz in [(2,-22.34,44,0,1.01),(5,-21.11,44.3,0,1.01),(3,-14,42,0,.99),(4,-5.11,38.99,178,.977),(1,1.62,35.5,74,1.021),(11,3.4,37.99,161,.938),(6,15.1,42.,190,1.002),(10,22,43,0,.97),(0,23,43.6,0,1.013)]:
  x,y=at(0,0,48.05,u,-d)
  z=G.sample(x,y)+.069 if d>38.47 else 6.42-.17*max(0,min(5,int((d-36.07)/.37)+1))
  instance('walker'+str(k),x,y,z,sz,48.05+delta,'street/人物')
 for i in range(27):
  r=rng.choice([k for k in range(len(G.roads)) if 10<k<73])
  d=G.roads[r];k=rng.randint(1,len(d['p'])-2)
  x,y=d['p'][k]+d['normal'][k]*(d['w']*.35)
  a=degrees(atan2(-d['normal'][k,0],d['normal'][k,1]))
  if hypot(x,y)<60 or (69<x<104 and 105<y<162) or (153<x<213 and abs(y-6)<16):continue
  for q in range(1+(i%3==0)):
   instance('walker'+str(rng.randrange(8)),x+.52*q,y+.64*q,G.sample(x,y)+.121,rng.uniform(.92,1.06),a,'street/人物')
 log('furniture')

