"""Access doors, reusable classroom shell and equipment.
The old local classroom coordinates are preserved at the blackboard and dais.
Aisles are checked against the diagonal projection of a stock Source hull."""
from repeat import *
W=4.26
L=5.26
YDOOR=3.931
REAR=-4.111
PITCH=10.655
HOUR=4.16
ROW=2.354
def trim(g,w):
 t,k,u=w.tris(w.a.objects[0],False)
 # Reuse the actual five window casements and gathered curtains. Replace the
 # solid blue backplate of the old isolated scene with transparent panes.
 a=t.mean(1)
 use=(a[:,0]<-3.59)&(np.abs(a[:,1])<5.133)&(~np.isin(k,[MATS[v]for v in ('ClearStudy','ArenaWin','Terrazzo','FloorSkirt','DeskIvory','BeigeWood','ClassTrim','ClassGroove')]))
 g.add(t[use],k[use])
 g.box(-4.294,0,-.075,.187,10.463,1.008,'Academy')
 g.box(-4.294,0,3.084,.187,10.463,.599,'Academy')
 g.pane(-4.295,0,.914,10.278,2.183,-90,'glass','cg_window')
 g.box(-4.191,0,.009,.056,10.143,.11,'FloorSkirt',solid=False)
 for s in [-1.,1.]:
  g.box(-4.254,5.139*s,.91,.282,.267,2.242,'Academy')
  g.box(0,s*5.16,-.092,8.571,.20,3.871,'BeigeWood',solid='wall')
  g.box(0,s*5.028,.021,8.519,.068,.111,'FloorSkirt',solid=False)
  g.box(0,s*5.041,3.448,8.512,.064,.11,'BeigeWood',solid=False)
 # Preserve the 536 closely spaced wood strips from the room archive. Hidden
 # sides and the backs of the individual grooves are unnecessary at this scale.
 n,_=raw_norm(t)
 take=np.isin(k,[MATS['ClassGroove'],MATS['ClassTrim']])&(n[:,1]*np.sign(a[:,1])<-.891)
 g.add(t[take],k[take],np.where(k[take]==MATS['ClassGroove'],.733,1.018))
 g.box(0,0,-.19,8.603,10.491,.19,'Terrazzo',solid='slab')
 g.box(4.254,0,-.021,.21,6.246,1.122,'DeskIvory')
 g.box(4.254,0,2.66,.21,6.246,1.035,'DeskIvory')
 g.box(4.136,0,.007,.045,6.144,.097,'FloorSkirt',solid=False)
 for y in [-2.972,2.972]:g.box(4.25,y,1.089,.228,.334,1.59,'DeskIvory')
 for z in (1.076,2.611):g.box(4.235,0,z,.29,5.769,.063,'ClassTrim',solid=False)
 for y in np.arange(-2.838,2.90,1.419):g.box(4.241,y,1.131,.119,.047,1.501,'Zinc',solid=False)
 g.pane(4.284,0,1.129,5.71,1.526,90,mat='cg_inner')
 for s in (-1.,1.):
  y=YDOOR if s>0 else REAR
  if s>0:g.box(4.254,s*5.089,0,.214,.375,3.713,'DeskIvory')
  else:
   g.box(4.254,-5.164,0,.214,.181,3.713,'DeskIvory')
   g.box(4.254,-3.144,0,.217,.162,3.713,'DeskIvory')
  g.box(4.251,y,2.524,.227,1.921,1.187,'DeskIvory')
  g.door(4.251,y,0,1.681,2.423,90,'ClassTrim',1.,False)
  g.box(4.101,y,2.652,.126,.491,.193,'ExitLight',solid='metal')
  g.sign((4.032,y,2.749),'安全出口',.386,.094,-90,'Snow')
 g.mesh(w,1)
 for y in [-3.022,0,3.022]:g.box(0,y,3.491,8.57,3.037,.134,None,solid='frame')
 t,k,u=w.tris(w.a.objects[1],False)
 q=t[t.mean(1)[:,2]<3.26]
 if len(q):
  lo=q.min((0,1));hi=q.max((0,1))
  if max(hi[:2]-lo[:2])<2:g.box(*((lo+hi)*.5)[:2],lo[2],*(hi-lo),None,solid='metal')
def lecture(g,w):
 for i in (2,3,4):
  g.mesh(w,i)
 for a in [(0,4.872,.92,4.526,.423,2.407),(1.186,4.598,3.224,2.736,.178,.19),(-1.078,3.733,.005,1.873,.794,1.006),(-.878,3.621,1.005,.82,.21,.415),(-1.729,3.747,1.013,.197,.45,.49),(-.445,4.001,1.014,.116,.221,.37),(-2.967,4.942,1.125,1.408,.228,1.276),(3.081,4.938,1.109,1.302,.199,1.063),(-2.741,4.937,2.967,.569,.201,.248)]:
  g.box(*a,None,solid='frame')
 for s in [-1,1]:g.box(s*3.714,4.866,2.764,.267,.26,.478,None,solid='metal')
 # Projected lecture sheet on the right, sliding chalkboard on the left.
 g.box(1.11,4.621,1.551,2.329,.047,1.716,'DeskWhite',solid='metal',lux=1.105)
 g.box(1.11,4.621,1.514,2.375,.063,.048,'Zinc',solid=False)
 g.box(1.11,4.59,2.925,2.291,.014,.246,'BlueSign',solid=False)
 g.sign((.377,4.576,3.041),'审计学原理',.628,.13,0,'Snow')
 g.sign((1.91,4.574,3.032),'南京审计大学',.527,.089,0,'Snow',font='ink')
 g.sign((.432,4.589,2.667),'审计证据',.642,.16,0,'BlueSign',font='serif')
 g.box(1.12,4.589,2.505,2.031,.011,.014,'MutedGold',solid=False)
 for j,(term,k)in enumerate([('相关性','DaisBlue'),('可靠性','BlueSign'),('充分性','Ink')]):
  x=.439+.673*j
  g.box(x,4.583,1.972,.581,.018,.313,k,solid=False)
  g.sign((x,4.567,2.129),term,.369,.122,0,'Snow')
  g.box(x,4.579,1.899,.329,.019,.018,'MutedGold',solid=False)
def desk(g,x,y):
 g.box(x,y,.732,1.224,.438,.032,'DeskIvory',solid='desk')
 g.box(x,y,.759,1.222,.437,.0055,'DeskWhite',solid=False)
 for s in [-1,1]:
  def b(mu,v,z,w,d,h,k='PaintedTube',c=False):g.box(x+s*mu,y+v,z,w,d,h,k,solid=c)
  b(.563,-.03,.04,.048,.084,.679,c='metal')
  b(.56,0,.668,.058,.372,.064)
  b(.56,.011,.01,.052,.467,.033,c='metal')
  for t in [-1,1]:b(.566,.219*t,.002,.058,.069,.037,'Tyre')
  for u in [.511,.025]:
   for v in [-.179,.168]:b(u,v,.543,.021,.022,.188)
   b(u,-.007,.542,.021,.353,.021)
  for v in [-.114,-.049,.026,.104]:b(.267,v,.548,.488,.013,.014)
  for z in [.57,.633,.688]:b(.267,.157,z,.514,.016,.016)
 g.box(x,y,.546,1.026,.324,.022,None,solid='metal')
 g.box(x,y+.145,.297,1.087,.048,.067,'PaintedTube',solid='metal')
def seat(g,q,angle,variant):
 def at(x=0,y=0,z=0):return V(x,y,z)@rot(angle)+q
 def b(x,y,z,w,d,h,k='PaintedTube',c=False):
  g.box(*at(x,y,z),w,d,h,k,angle,solid=c)
 for s in [-1,1]:
  b(.181*s,-.017,.015,.036,.422,.037)
  for t in (-1,1):b(.181*s,t*.185-.012,.0,.043,.059,.035,'Tyre')
  b(.181*s,.034,.038,.027,.041,.361)
  g.beam(at(.18*s,-.121,.021),at(.18*s,-.155,.41),.032,.027,'PaintedTube',False)
  g.beam(at(.18*s,-.14,.382),at(.18*s,-.217,.762),.029,.032,'PaintedTube',False)
  b(.181*s,-.031,.011,.041,.373,.391,None,'metal')
 b(0,0,.386,.396,.36,.037,'Maple',False)
 b(0,0,.417,.401,.368,.018,'DeskIvory',False)
 b(0,0,.382,.401,.368,.053,None,'chair')
 b(0,-.217,.625,.398,.032,.193,'Maple',False)
 b(0,-.223,.631,.401,.037,.177,'DeskIvory',False)
 b(0,-.216,.448,.404,.041,.372,None,'chair')
 b(0,.03,.123,.346,.026,.032)
 if variant:
  b(.097 if variant==2 else -.131,-.219,.806,.077,.039,.007,'ChipPly')
def remap(a,chairs=False):
 p=np.array(a[:3])
 i=round((ROW-p[1]-(.397 if chairs else 0))/.992)
 s=np.sign(p[0]);d=abs(p[0])
 p[0]+=s*(.245 if d<1.93 else .1)
 p[1]+=i*.133+(.059 if chairs else 0.)
 return p
def furniture(g,w):
 for name,spots in w.ids.items():
  for r in spots:
   chair='Chair'in name or 'Backpack'in name
   p=remap(r,chair);x,y,z=p;angle=degrees(r[6])
   if name=='PupilDesk':desk(g,x,y)
   elif name.startswith('PupilChair'):seat(g,p,angle,int(name[-1]))
   elif name=='LectureBackpack':
    g.box(x,y,z,.282,.223,.363,'Jeans',angle,'wood')
    g.box(*(p+V(0,.132,.037)@rot(angle)),.224,.038,.176,'DaisBlue',angle,False)
    g.box(x,y,z+.361,.119,.041,.052,'Shroud',angle,False)
   elif name=='PaperBottle':
    g.pole(x,y,z,.031,.182,'QinTube',9,'glass')
    g.pole(x,y,z+.071,.034,.06,'Banner2',9,False)
    g.pole(x,y,z+.18,.021,.027,'DeskWhite',9,False)
   elif name.startswith('Notebook'):
    g.box(x,y,z,.192,.258,.018,['DaisBlue','WarmEnd','ClothRed','PetalPearl','Drape'][int(name[-1])],angle,'desk')
    g.box(x,y,z+.018,.189,.249,.004,'RockWhite',angle,False)
   else:
    g.box(x,y,z,.012,.153,.013,['DaisBlue','WarmEnd','ClothRed','PetalPearl','Drape'][int(name[-1])],angle,False)
def deploy(p,spots):
 shell=Geo('a2_bay');lect=Geo('a2_lec');contents=Geo('a2_desk')
 w=art('classroom');trim(shell,w);lecture(lect,w);furniture(contents,w)
 shell.floorlight('n2_cls_floor',0,(-4.35,-5.26,4.35,5.26),'terrazzo',512,512,14,1.06,'Terrazzo')
 shell.occluders.extend(np.concatenate([t for t,k,l in a.chunks])for a in [contents,lect])
 instantiate(shell,p,spots,ao=9)
 instantiate(lect,p,spots,ao=7,fade=2050)
 instantiate(contents,p,spots,ao=5,fade=1830)
if __name__=='__main__':
 p=Pack('roomtrial')
 deploy(p,[(V(0,0,0),A+90)])
 p.save()
