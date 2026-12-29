from northline import *
from amenities import *
from city import world,frame
def grove(g,p):
 for j,(x,y,h,kind)in enumerate([
   (-4.317,2.558,9.357,'tree_A'),(5.472,2.674,10.108,'tree_B'),
   (12.63,3.118,7.33,'tree_A'),(-12.75,3.116,8.948,'crown0'),(19.63,4.119,9.92,'tree_A'),
   (-4.42,-6.33,10.22,'tree_B'),(-5.228,-11.968,8.75,'tree_A'),(4.83,-9.97,9.848,'tree_B')]):
  Z=(terrain2.ground(g.where((x,y,0))[:2])-g.anchor[2])/M
  tree(g,x,y,.002 if j<2 else Z,h,kind,j*58+11,.974,j<2)
 for j,x in enumerate([-9.5,-2.189,4.372,13.,21.,29.,36.7]):
  y=16.621
  z=(terrain2.ground(g.where((x,y,0))[:2])-g.anchor[2])/M
  tree(g,x,y,z,7.466+(j%3)*.58,'tree_A'if j%2 else 'tree_B',66*j+91,.814)
 for j,(x,y,n,a) in enumerate([(-7.824,12.053,'campusvan',180.),(17.608,14.11,'car2',180.),(7.79,14.072,'car3',180.),(27.961,6.313,'car1',0.),(3.923,7.487,'bike',8.)]):
  if n=='bike':continue
  q=g.where([x,y,0]);q[2]=terrain2.ground(q[:2])-.1
  p.place('n2_prop_'+n+'_1000',q,YAW+a,solid=True,src='狮山路')
 # Continue the wall at both ends. Metal pickets have solid rails.
 for side,count in [(-1,3),(1,6)]:
  for i in range(count):
   x=side*(9.127+i*3.555+1.767)
   z=(terrain2.ground(g.where((x,0,0))[:2])-g.anchor[2])/M
   z=min(-.08,z)
   g.box(x,0,z-1.28,3.55,.353,2.129,'Concrete')
   g.box(x,0,z+.849,3.55,.39,.098,'Portal')
   for l in [.989,2.278]:g.box(x,.012,z+l,3.547,.073,.052,'Black',solid=False)
   for v in np.arange(-1.628,1.695,.198):g.box(x+v,0,z+.897,.028,.033,1.55,'Black',solid=False)
   g.box(x,0,z+.91,3.54,.046,1.528,None,solid='metal')
   g.box(x+side*1.774,0,z-1.344,.294,.406,3.79,'Deyi')
   g.box(x+side*1.774,0,z+2.446,.384,.509,.084,'Deyi')
def dorms(p):
 g=Geo('sup_run',xyz([-173.,787.1,7.]),A)
 def at(x,y):return (spot(x,y)-g.anchor)@g.matrix.T/(M*M)
 for x,y,lines in [(-216.394,847.942,[('菜鸟驿站','CAINIAO',1),('文心路','WENXIN RD',-1)]),(-211.32,810.28,[('润园公寓','RUNYUAN DORMS',1),('北门','NORTH GATE',-1)])]:
  # Face north. The branch towards the apartments is geographically east.
  wayfinding(g,*at(x,y),177,lines)
 for i in range(44,51):
  o=world().a.objects[i]
  x,y,z=o['frame'][:3]
  a=frame(i,[x,y,z])
  site=(a-g.anchor)@rot(-A)/M+V(5.976 if i==47 else 0,0,0)
  def local(u,v,w):return site+V(u,v,w)
  def box(u,v,w,l,d,h,k,solid=True):g.box(*local(u,v,w),l,d,h,k,solid=solid)
  box(0,5.695,.002,4.45,2.392,.081,'Paver')
  for j in (-1,1):
   box(j*1.906,5.377,.082,.29,1.611,2.836,'Deyi')
   box(j*1.906,5.396,.051,.341,1.671,.203,'Granite')
   box(j*1.047,4.686,.084,1.329,.158,2.462,'Zinc')
   box(j*.73,4.801,.086,1.349,.124,2.382,'Steel')
   box(j*.73,4.878,.195,1.21,.052,2.142,'CarGlass')
   box(j*.163,4.997,.717,.038,.048,.771,'Silver',False)
   box(j*.73,4.913,.956,1.246,.033,.092,'BlueSign',False)
  box(0,4.759,.086,.117,.259,2.399,'Zinc',solid='metal')
  box(0,5.468,2.58,4.613,2.083,.315,'Zinc')
  box(0,5.468,2.895,4.768,2.199,.068,'Edge')
  box(0,6.368,2.457,3.473,.318,.342,'BlueSign')
  g.sign(local(0,6.547,2.624),'润 园 学 生 公 寓',2.063,.207,180,'Snow',font='regular')
  box(0,4.679,2.107,2.886,.099,.494,'Zinc')
  for j in [-1,1]:
   box(j*1.232,5.755,2.536,.377,.211,.044,'WhiteLED',False)
 for i,y in enumerate([872,857,836,819,797]):
  x=lane(y)
  tree(g,*at(x-7.009,y),7.66+(i%3)*1.02,'tree_A'if i%2 else 'tree_B',81*i,.94)
 g.finish(p,ao=9,step=2200)
