"""Field approaches and walk-in court entrances, with physical posts and nets."""
from kit import *
from city import world,frame
from amenities import spot,tree
import fieldlane as fl
import terrain2
from PIL import ImageDraw
def rail_textures():
 for k in ['picket','practice']:
  paint=Image.new('RGBA',(512,512),(43,86,82,0) if k=='practice' else (220,222,215,0))
  d=ImageDraw.Draw(paint)
  if k=='practice':
   for x in range(-512,1040,32):
    for dr in [-1,1]:
     d.line([x,0,x+dr*512,512],(35,84,78,207),3)
     d.line([x,0,x+dr*512,512],(93,152,136,255),1)
  else:
   for i in range(8):
    a=32+64*i
    d.polygon([(a-8,24),(a,0),(a+8,24),(a+5,28),(a-5,28)],fill=(212,217,206,255))
    d.rectangle((a-5,21,a+5,509),fill=(200,206,201,255))
    d.rectangle((a-5,21,a-2,509),fill=(238,241,233,255))
    d.rectangle((a+3,22,a+5,509),fill=(144,149,143,255))
  name='n2_'+k
  vtf(ASSET/name,paint,False)
  vmt(ASSET/name,'UnlitGeneric',{'$basetexture':'nau/'+name,'$model':1,'$nocull':1,'$translucent':1,'$surfaceprop':'metal'})
def wire(g,v,w,h,k='practice'):
 v,w=np.array(v),np.array(w)
 L=np.linalg.norm((w-v)[:2]);dh=V(0,0,h)
 r=(1.42 if k=='practice' else 1.174)
 t=np.array([v,w,w+dh,v+dh])
 g.exact(T4(t),T4([[0,1],[round(L/r),1],[round(L/r),0],[0,0]])*(V(1,2) if k=='practice'else V(1,1)),'n2_'+k)
 g.hull(prism3(t,.045),'net')
def surround(pack,i):
 o=world().a.objects[i]
 v=world().a.sites[o['code']];p=V(*o['frame'][:3]);a=o['frame'][3]
 # Preserve the exact yaw of the old slab even when the surroundings deform.
 g=Geo('sup_court'+str(i),frame(i,p),A+a)
 def loc(x,y,ang=a):
  q=(frame(i,p+V(x,y,0)@rot(ang))-g.anchor)@g.matrix.T/(M*M)
  h=(terrain2.ground((g.where(q))[:2])-g.anchor[2])/M
  q[2]=max(-.065,h)-.015
  return q
 w,d=v['width']*.5-.561,v['depth']*.5-.561
 if i==155:
  # South pair faces the running track, open on the western side.
  ends=[(-w,d,w,d),(w,d,w,-.021),(w,-.021,.04,-.021),(.04,-.021,.04,-d)]
 else:ends=[(-w,-d,w,-d),(w,-d,w,d),(w,d,-w,d),(-w,d,-w,-d)]
 for j,(x,y,u,v)in enumerate(ends):
  a=loc(x,y);b=loc(u,v)
  l=np.linalg.norm((b-a)[:2])
  if l<3.4:continue
  D=(b-a)/l
  # Put entrances toward a corner so even a one-court site has a clear
  # run into play. Do not put a gate directly behind the basket support.
  r=2.227
  offset=2.488 if j%2 else l-2.611-r
  offset=min(l-3.093,max(1.85,offset))
  for c,e in [(0,offset),(offset+r,l)]:
   length=e-c;cnt=max(1,int(round(length/3.104)))
   verts=[]
   for m in range(cnt+1):
    t=c+length*m/cnt
    pos=a+D*t
    pos[2]=max(-.238,(terrain2.ground(g.where(pos)[:2])-g.anchor[2])/M)
    if m or c>0 or (i==155 and j==0):
     g.pole(*pos-[0,0,.239],.044,3.281,'Jade',8,'metal')
     g.pole(*pos+[0,0,3.042],.056,.06,'FernGreen',8,False)
    verts.append(pos)
   for p0,p1 in zip(verts,verts[1:]):
    wire(g,p0+[0,0,.036],p1+[0,0,.036],2.99)
    for f in [.153,1.535,3.006]:
     g.beam(p0+[0,0,f],p1+[0,0,f],.044,.039,'FernGreen',False)
   gatepost=verts[0]if c>0 else verts[-1]
   for f in [1.02,1.154]:g.pole(*gatepost+[0,0,f],.051,.071,'Snow',8,False)
  if not hasattr(g,'openings'):g.openings=[]
  g.openings.append((a+D*(offset+r*.5),D))
 return g
# White painted steel along the west side of the 400 m track. Leave
# access to the track at the two cross-paths and around the corner.
def perimeter():
 g=Geo('sup_ry_perim',xyz([124.,390.,1.2]),A)
 def loc(x,y):return (spot(x,y)-g.anchor)@g.matrix.T/(M*M)
 for u,v in [(263.,317.84),(323.1,378.35),(382.82,419.26)]:
  n=max(1,round((v-u)/3.971))
  rails(g,[loc(float(fl.east(y))+2.27,y)for y in np.linspace(u,v,n+1)])
 rails(g,[loc(x,425.44)for x in np.linspace(127.93,146.24,6)])
 rails(g,[loc(x,425.41)for x in np.linspace(151.69,174.24,7)])
 for y in [281.,307.4,335.,359.1,376.17,400.9,418.78]:
  x=float(fl.east(y))+2.72
  a=loc(x,y)
  g.box(*a-[0,0,.062],.175,.175,.285,'Steel',solid='metal')
  g.pole(*a,.059,2.517,'Steel',9,'metal')
  g.box(*a+[0,0,2.416],.278,.278,.481,'ColdLamp',solid='glass')
  # Thin muntins frame frosted panes on all four sides.
  for t in [-1,1]:
   for j in [-1,1]:
    g.box(*a+[.121*t,.121*j,2.44],.026,.026,.462,'Steel',solid=False)
   for h in [2.416,2.863]:
    g.box(*a+[.137*t,0,h],.021,.297,.037,'Steel',solid=False)
    g.box(*a+[0,.137*t,h],.297,.021,.037,'Steel',solid=False)
  g.box(*a+[0,0,2.877],.409,.409,.067,'Steel',solid='metal')
  g.box(*a+[0,0,2.944],.293,.293,.049,'Jade',solid=False)
  g.box(*a+[0,0,2.993],.198,.198,.051,'Steel',solid=False)
 return g
def rails(g,line):
 for a in line:
  g.box(*a-[0,0,.091],.071,.071,1.322,'Snow',solid='metal')
  g.box(*a+[0,0,1.231],.099,.099,.056,'Line',solid=False)
 for a,b in zip(line,line[1:]):
  wire(g,a+[0,0,.043],b+[0,0,.043],1.114,'picket')
  for h in [.204,.928]:
   g.beam(a+[0,0,h],b+[0,0,h],.049,.035,'Snow',False)
def gateboard(g,x,y,z,a=90.):
 o=V(x,y,z)
 def at(u,v,h):return o+V(u,v,h)@rot(a)
 def box(u,v,h,w,d,t,k,solid='metal'):g.box(*at(u,v,h),w,d,t,k,a,solid)
 for s in [-1,1]:
  box(.912*s,0,-.084,.075,.075,2.228,'Jade')
  box(.912*s,0,-.035,.188,.184,.126,'Steel')
  box(.912*s,0,1.913,.084,.56,.058,'FernGreen')
 box(0,.008,.647,1.781,.072,1.333,'Steel')
 box(0,-.03,.715,1.723,.025,1.187,'Line',False)
 box(0,-.067,1.733,1.693,.036,.166,'CityRed',False)
 box(0,-.064,.729,.037,.057,1.004,'Jade',False)
 box(0,-.037,2.031,2.132,.671,.066,'FernGreen')
 box(0,-.309,1.993,2.131,.103,.043,'Jade',False)
 box(0,.243,2.097,2.119,.064,.032,'Jade',False)
 g.sign(at(0,-.094,1.815),'润 园 运 动 场',1.145,.126,a,'Snow')
 box(-.424,-.066,.772,.747,.016,.898,'BlueSign',False)
 g.sign(at(-.418,-.08,1.57),'运动场使用提示',.605,.076,a)
 for j,r in enumerate(['热身后再开始运动','请爱护草坪和塑胶跑道','跑道上请按同一方向慢跑','散步请走外侧步道','离开时请带走随身物品']):
  g.sign(at(-.424,-.082,1.428-.131*j),r,min(.681,len(r)*.058),.047,a,'Snow',size=47)
 box(.426,-.066,.772,.742,.015,.898,'Snow',False)
 g.sign(at(.427,-.082,1.544),'场地指引',.478,.088,a,'Jade')
 for j,(title,detail)in enumerate([('篮球场','BASKETBALL'),('田径场','ATHLETICS'),('看  台','STANDS')]):
  g.sign(at(.443,-.079,1.391-.196*j),title,.28,.079,a,'Steel')
  g.sign(at(.449,-.078,1.322-.196*j),detail,.488,.045,a,'BlueSign',font='latin')
  box(.427,-.081,1.277-j*.196,.574,.01,.009,'Jade',False)
 # Back panel is visible from the track.
 g.sign(at(0,.051,1.421),'润 园',.751,.246,a+180,'Snow')
 g.sign(at(0,.051,1.106),'RUNYUAN',.824,.122,a+180,'Line',font='latin')
def verge(pack):
 g=Geo('sup_ry_av',xyz([110.,413.,1.68]),A)
 def here(x,y):return (spot(x,y)-g.anchor)@g.matrix.T/(M*M)
 gateboard(g,*here(127.263,416.914),-90.)
 for x,y,zl in [(127.154,414.385,'bin'),(127.476,425.802,'bin')]:
  pack.place('n2_prop_'+zl+'_1000',spot(x,y),A-90.,solid=True,src='西侧入口')
 for i,(x,y,a) in enumerate([(114.763,417.698,89.57),(114.782,426.532,90.41)]):
  p=here(x,y);q=here(x,y+(-1 if i==0 else 1)*5.1)
  g.beam(p+[0,0,.011],q+[0,0,.011],.382,.206,'Granite','base')
  for j in range(1,9):
   v=p+(q-p)*j/9.
   g.box(*v+[0,0,.107],.383,.012,.011,'Steel',solid=False)
 # Whitewashed deciduous trunks, on opposing sides of the asphalt.
 for i,y in enumerate([353.3,365.,376.,387.085,398.,409.,417.089,430.996,443.,454.572,464.]):
  for s in [-1,1]:
   u=y+(i%3)*1.231-(s<0)*.965
   x=float(fl.avenue(u))+(8.291 if s==1 else -7.535)
   if 434.<u<442. and s<0:continue
   pos=here(x,u)
   tree(g,*pos,8.53+(i%3)*.945,'tree_A' if (i+s)%3 else 'tree_B',45.1*i+17*s,.883)
 for i,y in enumerate([440.265,429.77,409.08,393.74,372.8,353.7]):
  x=float(fl.avenue(y))-5.867
  if 435.1<y<444.4:continue
  pack.place('n2_prop_streetpole_1000',spot(x,y),A+2.,fade=5200,solid=True,src='润园场边路')
 for j,y in enumerate([455.,445.528,435.783,412.63,402.915,393.4,383.043,372.3]):
  x=float(fl.avenue(y))+5.107
  car=['campusvan','car0','car3','car1','car4','car0','car1','car2'][j]
  yaw=A-90.+degrees(math.atan((fl.avenue(y+2)-fl.avenue(y-2))/-4.))
  park(pack,car,x,y,yaw)
 for x,y in [(122.815,396.1),(124.715,423.63)]:g.pin('润园场边路' if y<400 else '篮球场西南口',here(x,y)+[0,0,.071],85.)
 return g
def park(p,k,x,y,yaw):
 loc=spot(x,y)
 fwd=rot(yaw)[0,:2];right=rot(yaw)[1,:2]
 def gr(f,d):
  return terrain2.ground(loc[:2]+fwd*f+right*d)
 slope=-degrees(math.atan2(gr(51,0)-gr(-51,0),102.))
 bank=degrees(math.atan2(gr(0,31)-gr(0,-31),62.))
 loc[2]=np.mean([gr(f,d)for f in [-53,53]for d in [-32,32]])+.1
 p.place('n2_prop_'+k+'_1000',loc,yaw,pitch=slope,roll=bank,fade=5876,solid=True,src='路侧停车')
def mascots(p):
 from parts import cap_hull
 from city import legacy
 # Traceable softly rounded figurines without thousands of whisker or
 # fur triangles in VPhysics. Take slices of the actual render vertices.
 animal=[[],[]]
 for r,(T,N,U,J,G,B)in legacy.yield_mesh('detail'):
  if '晚归'in r['source']:
   bird=(T.mean(1)[:,2]>3.821)&(T.mean(1)[:,2]<4.66)&(np.abs(T.mean(1)[:,0]-46.274)<.23)&(T.mean(1)[:,1]>486.22)
   animal[1].append(T[bird])
  else:animal[0].append(T)
 pieces=[]
 for j,batch in enumerate(animal):
  raw=np.concatenate(batch)
  i=(499,497)[j]
  T=frame(i,raw)
  axis=T.mean(1)@rot(-A)
  along=axis[:,j+1];piv=np.linspace(along.min(),along.max(),6)
  for a,b in zip(piv,piv[1:]):
   q=T[(along>=a-.073)&(along<=b+.073)].reshape(-1,3)
   s=cap_hull(q,30)
   if s is not None:pieces.append(s)
  print('Figurine',i,len(T),np.ptp(axis,axis=0))
 p.collisions(pieces,'animals','plastic',step=774)
if __name__=='__main__':
 p=Pack('fieldside')
 rail_textures()
 for i in range(155,163):
  g=surround(p,i)
  g.finish(p,ao=4,step=1544)
 for g in [perimeter(),verge(p)]:g.finish(p,ao=5,step=1841)
 mascots(p)
 p.save()
