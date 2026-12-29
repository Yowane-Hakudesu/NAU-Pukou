"""S12 covers the original aerial footprint. The stands and ceremony floor
of the earlier independent scene can both be visited, via the common foyer."""
from stands import *
from city import world
from parts import pieces,convex_shapes,prism3
from types import SimpleNamespace
from stairwell import flight
GYM=V(*world().a.objects[164]['frame'][:3])
GX=-4.0;GY=20.;AY=-37.71;ENTRY=17.109
GX0=GX-27.2;GX1=GX+27.2;GY0=GY-31.441;GY1=GY+31.441
AX0=GX-26.071;AX1=GX+26.071;AY0=AY-16.848;AY1=AY+16.848
def context():
 g=Geo('gym_facade',xyz(GYM))
 return g,Geo('gym_play',g.where([GX,GY,0])),Geo('gym_ceremony',g.where([GX,AY,0]))
def importgeometry(g,w,i,lux=1.1,change=None,skip=None,filter=None,solid='arch',minimum=0.):
 t,k,u=w.tris(w.a.objects[i],False)
 if filter:
  vis=filter(t,k)
  t,k=t[vis],k[vis]
 if change:t=change(t)
 g.add(t,k,lux)
 if not solid:return
 for form,mat,q in pieces(w.a,i):
  if skip and skip(form,mat,q):continue
  if change:q=change(q)
  if np.ptp(q,0).max()<minimum:continue
  typ=('glass' if mat in ('ClearStudy','GlassDark','GymGlass','Glass')else solid)
  if form=='face':
   if np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))>.002:
    for f in T4(q):g.hull(prism3(f,.046),typ)
   continue
  for shape in convex_shapes(form,mat,q):g.hull(shape,typ)
def main_floor(g,w):
 g.box(0,0,-.642,53.05,61.472,.642,'SportOak',solid='wood',lux=1.136)
 g.floorlight('n2_game',0,(-26.71,-30.966,26.71,30.966),'gym',4096,4096,7,1.116,'SportOak')
 for a in [0,180]:longbank(g,a)
 for a in [-90,90]:shortbank(g,a)
 # The transparent plate and iron bracket stop a thrown prop, the rim
 # is a polygonal annulus, and its centre and the string net stay open.
 for i in [27,28]:
  importgeometry(g,w,i,1.22,skip=lambda f,k,q:k=='CourtWhite' or (k=='Hoop' and f!='block'),solid='metal')
  for a in np.arange(3.,363.,20.):
   g.box(*(V(-12.425 if i==27 else 12.425,0.,3.026)+V(.232,0,0)@rot(a)),.038,.102,.039,None,a,'metal')
 for i in [14,15,17,20,23,24,25]:
  importgeometry(g,w,i,1.23 if i in [23,24,25]else 1.15,solid='metal' if i>=23 else 'arch',minimum=.143)
 for item in w.ids['ArrayPA']:
  importgeometry(g,w,22,1.13,lambda q:w.transform(q,item),solid='metal',minimum=.073)
 for i,s in [(16,1),(19,-1)]:
  def filter(t,k):
   # Remove the continuous piece across the lower passages.
   return ~((k==MATS['GymOak'])&(t[:,:,2].min(1)<.04)&(np.abs(t[:,:,0]).min(1)>26.498))
  importgeometry(g,w,i,1.143,skip=lambda f,k,q:k=='GymOak'and q[:,2].min()<.04 and np.ptp(q,0)[1]>58,filter=filter,minimum=.131)
  for y0,y1 in [(-30.94,-ENTRY-1.19),(-ENTRY+1.19,ENTRY-1.19),(ENTRY+1.19,30.94)]:
   g.box(s*26.816,.5*(y0+y1),-.118,.594,y1-y0,9.112,'GymOak')
  for side in [-1,1]:
   y=ENTRY*side
   g.box(s*26.816,y,2.773,.594,2.38,6.221,'GymOak')
   g.box(s*26.818,y,-.361,.612,2.38,.361,'BowlSteps',solid='stairs')
   for x in [20.726,22.851,25.846]:
    g.box(s*x,y,2.88,.266,1.534,.128,'WhiteLED',solid='metal')
   for offset in [-1.198,1.198]:
    g.box(s*23.576,y+offset,-.092,5.846,.133,3.17,'TierEnd')
    g.box(s*23.577,y+offset*.946,.079,5.854,.039,.17,'Bronze',solid=False)
   g.box(s*20.753,y,2.571,.218,1.662,.348,'ExitLight',solid='metal')
   g.sign([s*20.635,y,2.739],'安全出口  EXIT',1.448,.213,-90*s,'Snow')
   g.door(s*26.906,y,0,2.265,2.643,90*s,'GymBlack',.98,False)
 g.signs(w,lambda t:t['group'] in ['hoop','wall'])
 # The original scene saw only trusses from below. Close the roof here.
 g.box(0,0,22.808,55.182,63.229,.297,'Baffle')
 g.pin('新体育馆·主场',[-6.46,4.76,.06],-32)
 g.pin('新体育馆·上层看台',[6.386,26.2,8.978],-112)
def event_floor(g,w):
 g.box(0,0,-.622,51.684,33.371,.622,'SportOak',solid='wood')
 g.floorlight('n2_show',0,(-25.932,-16.811,25.932,16.811),'pine',2048,1024,7,1.133,'SportOak')
 def flag(q):return q-[0,5.347*np.sign(q[...,1].mean()),3.913]
 def high(q):return q-[0,0,3.5]
 for i in [18,21,29,30,31,32,33,34]:
  # Flags are sheets. Match the occupied envelope without making the gaps solid.
  if i in [29,30]:
   importgeometry(g,w,i,1.261,flag,solid=False)
   n=9 if i==29 else 8
   for j in range(n):
    x=(j-(n-1)*.5)*3.579;y=(1 if i==29 else -1)*14.70
    g.box(x,y,8.519,1.864,.107,6.331,None,solid='frame')
    g.box(x,y,14.813,2.01,.081,.091,None,solid='metal')
    for s in [-1,1]:g.pole(x+s*.796,y,14.791,.016,1.976,'Steel',6,'metal')
  else:importgeometry(g,w,i,1.25,high if i==31 else None,minimum=.069)
 g.floorlight('n2_event_mat',.036,(-19.174,-10.761,19.174,10.761),'assembly',2048,1024,14,1.141,'CourtMat')
 labels=[]
 for t in w.scene['texts']:
  if t['group']!='event':continue
  u=t.copy()
  if t['vertical']:
   if t['stretch']<0:continue
   u['p']=flag(np.array(t['p']))
  labels.append(u)
 g.signs(SimpleNamespace(scene={'texts':labels}))
 # Assembly stage and the two side exits are lit from the open service corridor.
 for s in [-1,1]:
  y=s*16.732
  g.box(0,y,-.327,51.85,.323,16.84,'Acoustic')
  g.box(0,y-.171*s,0,51.861,.088,3.42,'GymOak')
  g.box(0,y-.174*s,4.37,51.839,.088,3.181,'GymOak')
  for z in [.107,3.37,4.372,7.501,10.936,15.206]:
   g.box(0,y-.233*s,z,51.757,.137,.067,'RafterDark',solid='metal')
  for x in np.arange(-25.575,25.9,1.351):
   g.box(x,y-.253*s,7.582,.059,.102,8.87,'Baffle',solid='metal')
  x=25.917*s
  for y0,y1 in [(-16.748,-14.64),(-11.571,11.571),(14.64,16.748)]:
   g.box(x,(y0+y1)*.5,-.368,.379,y1-y0,16.897,'GymOak')
  for y1 in [-13.104,13.104]:
   g.box(x,y1,2.91,.379,3.075,13.622,'GymOak')
   g.door(x,y1,0,2.852,2.841,90*s,'Steel')
   g.box(x-.237*s,y1,2.985,.13,1.513,.386,'ExitLight',solid='metal')
   g.sign([x-.321*s,y1,3.17],'安全出口  EXIT',1.294,.231,-90*s,'Snow')
  g.box(x-.25*s,0,8.281,.351,11.038,6.271,'GymBlack')
  for y in np.linspace(-10.93,10.93,34):
   if abs(y)<6:continue
   g.box(x-.213*s,y,4.477,.197,.161,11.816,'RafterDark')
  for y in [10.88,9.41,-10.88,-9.41]:
   g.box(x-.231*s,y,0,.637,1.252,7.231,'RafterLight')
 g.box(0,0,16.451,52.344,34.061,.335,'Baffle')
 for x in np.arange(-24.8,25.11,4.514):
  for z in [15.547,16.321]:g.box(x,0,z,.169,33.51,.123,'Rafter',solid='metal')
  for j in range(18):
   y=-16.49+j*1.839
   g.beam([x,y,15.608+.721*(j%2)],[x,y+1.839,16.329-.721*(j%2)],.096,.095,'RafterLight','metal')
  for y in [-12.4,-8.24,-4.09,0.,4.09,8.24,12.4]:
   g.pole(x,y,15.31,.284,.211,'Silver',8,'metal')
   g.pole(x,y,15.29,.242,.041,'ArenaLED',8,False)
 for y in np.arange(-15.,15.7,3.751):g.box(0,y,16.165,51.765,.128,.176,'Rafter',solid='metal')
 g.pin('新体育馆·典礼厅',[-20.49,2.841,.082],-7)
def build():
 p=Pack('gym')
 g,b,e=context()
 w=art('arena')
 for q,seat,fn in [(b,[0,1,2],main_floor),(e,[3,4],event_floor)]:
  fn(q,w)
  n=populate(q,p,w,seat)
  print(q.tag,len(q.chunks),len(q.stickers),n,Counter({k:len(v)for k,v in q.coll.items()}),flush=True)
  q.finish(p,ao=10,step=3100)
 p.save()
 if '--inside' not in sys.argv:
  from gymfront import build as wing
  wing()
if __name__=='__main__':build()
