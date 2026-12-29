"""Three large Jingxiu lecture theatres, with real banks and stepped aisles.
Two rooms share the north annex. The third spans the two main wings."""
from kit import *
from jxplan import *
from repeat import instantiate
STEP=.791
RISE=.145
YSEAT=4.329
ENTRY=5.688
LAYOUT=[(-5.982,6),(0.,8),(5.982,6)]
W0=HALLW;D0=HALLD
def halls():
 g=base()
 for i,(cap,x,y,h,ang) in enumerate([(315,0.,0.,H,0),(320,HALLX,HALLY,2*H,180),(314,HALLX,HALLY,0.,180)]):
  yield i,cap,Geo('jn_aud',g.where([x,y,h]),A+ang)
def stripe(i):return YSEAT-i*STEP
def seats(i,cap):
 for j,(c,n) in enumerate(LAYOUT):
  run=n if i else (cap-312 if j==1 else n)
  for k in range(run):yield c+(k+.5-.5*run)*.556
def bench(g,x,y,z):
 g.box(x,y,z,.176,.271,.407,'RafterDark',solid='metal')
 g.box(x,y,z+.389,.511,.429,.123,'Claret',solid='seat',lux=1.279)
 for s in [-1,1]:
  g.box(x+s*.255,y,z+.417,.047,.474,.222,'WoodSide',solid=False)
  g.box(x+s*.255,y,z+.639,.049,.499,.036,'BeigeWood',solid=False)
 a=boxpts(x,y-.266,z+.448,.524,.107,.564)
 a[:,1]-=(a[:,2]-z-.448)*.132
 g.block(a,'ClothRed',solid='seat',lux=1.201)
 g.box(x,y-.301,z+.995,.509,.118,.046,'ClaretSeat',solid=False)
 # Folded individual writing tablet attached to the rear.
 g.box(x,y-.374,z+.589,.364,.033,.286,'BeigeWood',solid=False)
 g.box(x,y-.401,z+.608,.344,.032,.019,'Nickel',solid=False)
def common(g):
 # A room envelope enclosing the void below the rake avoids a solid
 # invisible lump on the roof. There is a ground-level door at each side.
 g.box(0,0,-.272,2*W0,2*D0,.272,'Terrazzo')
 g.box(0,0,2*H-.588,W0*2,D0*2,.316,'CeilingPanel',solid='frame')
 for s in [-1.,1.]:
  x=s*(W0-.162)
  g.box(0,s*(D0-.139),0,2*W0,.278,2*H-.587,'Academy',solid='wall')
  for a,b in [(-D0,ENTRY-1.268),(ENTRY+1.268,D0)]:
   mid=(a+b)*.5
   g.box(x,mid,0,.323,b-a,2*H-.561,'Portal',solid='wall')
  g.box(x,ENTRY,2.759,.336,2.619,4.994,'Portal',solid='wall')
  g.door(x,ENTRY,0,2.359,2.683,90*s,'Steel',1.,True)
  g.box(x-.179*s,ENTRY,2.951,.107,.882,.297,'ExitLight',solid='metal')
  g.sign((x-.241*s,ENTRY,3.102),'安全出口',.693,.152,-90*s,'Snow')
  for j,y in enumerate(np.linspace(-8.664,3.751,10)):
   z=max(0,(4.1-y)/STEP*.145)
   g.box(x-s*.183,y,z,.078,1.344,6.893-z,'WallFelt' if j%2 else 'Wood',solid='wood',lux=1.224)
   g.box(x-s*.228,y-.646,z,.038,.031,6.898-z,'ClassTrim',solid=False)
   if j%2==0:g.box(x-s*.236,y,4.731,.053,.238,1.216,'BrightStrip',solid=False)
  g.box(x-s*.081,-.244,7.115,.33,18.583,.482,'Maple',solid='wood')
  for y in [-6.47,-1.59,2.511]:
   g.box(x+.19*s,y,2.41,.15,3.89,3.551,'Steel',solid='metal')
   g.box(x+.276*s,y,2.517,.071,3.673,3.307,'Window',solid=False)
   for t in [-.954,0,.954]:g.box(x+.321*s,y+t,2.513,.043,.049,3.396,'Silver',solid=False)
   g.box(x+.326*s,y,4.331,.049,3.676,.047,'Zinc',solid=False)
  g.box(x+s*.266,-.128,6.174,.358,19.53,.266,'IvoryGable',solid='base')
 # Raked floor; each step and every riser is present at the same height as
 # the visible surface. Keep free aisles on the outside and between banks.
 for i in range(1,16):
  y=stripe(i)
  g.box(0,y,.0,2*W0-.663,STEP,.145*i,'WallFelt',solid='stairs')
  for x in [-8.14,-3.259,3.259,8.14]:
   g.box(x,y+STEP*.5-.031,.145*i-.001,1.428,.056,.006,'BoardRail',solid=False)
   if not i%2:g.box(x-.607,y+STEP*.5,.145*i-.087,.178,.023,.047,'ColdWhite',solid=False)
 a=stripe(15)-STEP*.5
 g.box(0,(a-D0)*.5,0,2*W0-.664,D0+a,15*RISE,'WallFelt',solid='stairs')
 g.box(0,8.271,.001,15.253,2.647,.416,'SportOak',solid='wood')
 for s in [-1.,1.]:
  g.steps(7.617*s,6.312,0,1.811,.319,.208,2,k='SportOak')
  g.box(s*6.478,9.297,.425,2.638,.296,6.482,'Claret',solid='cloth')
  for u in np.linspace(5.32,7.518,12):g.box(s*u,9.081,.423,.112,.153,6.479,'ClothRed',solid=False)
  g.box(s*5.974,8.604,4.265,.646,.522,1.353,'Shroud',solid='metal')
 g.box(0,9.178,1.112,10.456,.343,5.326,'Shroud',solid='metal')
 g.box(0,8.977,1.25,10.224,.102,5.04,'Ink',solid=False,lux=1.592)
 g.box(0,8.921,5.872,9.477,.036,.077,'MutedGold',solid=False)
 g.sign((0,8.896,4.612),'南京审计大学',5.616,.962,0,'Snow',font='ink')
 g.sign((0,8.895,3.517),'NANJING AUDIT UNIVERSITY',6.385,.337,0,'DeskWhite',font='latin')
 g.box(0,8.906,2.391,3.289,.03,.039,'MutedGold',solid=False)
 # Speaker console and microphones.
 g.box(-4.433,7.616,.418,1.163,.637,1.047,'WoodSide',solid='wood')
 g.box(-4.431,7.619,1.463,1.309,.757,.088,'BeigeWood',solid='wood')
 for s in [-1,1]:
  g.rod([-4.43+s*.357,7.726,1.549],[-4.43+s*.231,7.957,1.797],.021,'Shroud',7,'metal')
 # Acoustic ceiling rafts and linear sources.
 for i in range(11):
  y=(i-5)*1.677
  g.box(0,y,7.226,17.932,1.312,.31,'DeskWhite',solid='frame')
  for x in [-6.513,0,6.513]:g.box(x,y-.537,7.171,4.331,.115,.059,'BrightStrip',solid=False)
  for s in [-1,1]:
   g.box(3.343*s,y+.097,7.196,.655,.439,.076,'Nickel',solid=False)
   for j in range(4):g.box(s*3.343,y-.093+j*.111,7.185,.584,.031,.016,'ShadowVent',solid=False)
 g.floorlight('n2_jx_aud',0,(-W0,-D0,W0,D0),'pine',1024,1024,8,1.03,'Terrazzo')
def instantiate_aud(p):
 rows=defaultdict(list);first=defaultdict(list)
 g=Geo('jn_aud');common(g)
 o=base('jn_auds')
 instantiate(g,p,[spot(u)for j,n,u in halls()],ao=10,limit=8643)
 for j,n,u in halls():
  num=0
  for i in range(16):
   q=[u.where([0,stripe(i),i*RISE]),u.yaw]
   (first[n] if not i else rows[320]).append(q)
   num+=len(list(seats(i,n)))
  assert num==n
  az=u.yaw-A
  def q(u0,v,z):return (u.where([u0,v,z])-o.anchor)@rot(-A)/M
  title='竞秀楼第'+'一二三'[j]+'报告厅'
  o.sign(q(0.,8.89,2.806),title,2.977,.366,az,'Snow',font='serif')
  for s in [-1,1]:
   o.box(*q(W0*s,ENTRY,3.011),.146,2.466,.533,'BlueSign',az,'metal')
   o.sign(q((W0+.092)*s,ENTRY,3.298),title,2.166,.277,az+90*s,'Snow')
  o.pin(title,q(3.16,ENTRY,.061),az+90)
 for n,elt in first.items():
  data=elt+rows[n]
  a=Geo('jn_bench'+str(n))
  for x in seats(0,n):bench(a,x,0.,0.)
  instantiate(a,p,data,ao=8,fade=1741)
 o.finish(p,ao=6)
