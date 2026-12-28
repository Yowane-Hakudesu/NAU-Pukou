"""Garden canteens. Reconstructed roof footprints, eaves, glazed cloisters,
kitchen additions and forecourts. Unit grids are inferred from external imagery.
"""
from architecture import *
from eastern import lightbay
def unit(m,x,y,w,d,levels=3,roof='hip',z=0,ang=0,shade='Refec',step=4.31,blank=()):
 # Each wing receives its own section so that roof valleys remain visible.
 h=levels*step+.539
 envelope(m,x,y,z,w,d,h,shade,ang)
 m.box(x,y,z-.217,w+.28,d+.28,.921,'StoneBorder',ang)
 for t in [0,90,180,270]:
  if t in blank:continue
  a=ang+t;W,D=(d,w) if t%180 else (w,d)
  def p(u,v=0):return at(x,y,a,u,-D*.5-v)
  def line(u,v,base,width,depth,height,color):m.box(*p(u,v),base,width,depth,height,color,a)
  n=max(2,round((W-1.631)/4.119))
  pitch=(W-1.31)/n
  for i in range(n+1):
   u=pitch*(i-n/2)
   line(u,.087,z+.072,.501,.43,h-.113,'Lime')
   if i in [0,n]:
    line(u,.303,z+.712,.124,.076,h-1.085,'Nickel')
    m.rod((*p(u,.42),z+.177),(*p(u,.42),z+h-.19),.077,'Alu',8)
    for q in range(levels*2):
     m.rod((*p(u,.42),z+.42+q*.5*step),(*p(u,.42),z+.476+q*.5*step),.093,'Steel',8)
  for j in range(levels):
   T=z+j*step;glazed=j==0
   line(0,.131,T+step-.353,W+.124,.381,.237,'Edge')
   line(0,.201,T+step-.116,W+.309,.488,.089,'Lime')
   for k in range(n):
    u=pitch*(k-(n-1)/2)
    w1=pitch-(.682 if glazed else .872)
    y0=T+.781 if glazed else T+1.006
    h1=step-1.403 if glazed else step-1.618
    lightbay(m,(*p(u,.071),y0),a,w1,h1,k+2*j,4 if w1>3 else 3,2)
    if j==levels-1:
     for dx in [-.3,.3]:
      line(u+dx*w1,.293,y0+h1-.26,.069,.581,.469,'Alu')
     for q in range(4):line(u,.133+q*.148,y0+h1-.087-q*.029,w1+.284,.113,.085,'Lime')
    if j==1 and k%2:
     line(u,.077,y0-.639,w1-.374,.102,.347,'Siding')
     for q in range(4):plate(m,*p(u,.138),y0-.601+q*.087,w1-.373,.035,'Nickel',a)
  # warm eave lights
  for k in range(n):
   if k%2:line((k-(n-1)/2)*pitch,.38,z+h-.3,.41,.19,.085,'Lantern')
 cornice(m,x,y,z+h,w,d,ang,roof,.811,2.54 if min(w,d)>18 else 1.941)
 return z+h
def extract(m,x,y,z,n=4,a=0):
 # Commercial stainless steel stacks with louvres, cowls and raised footings.
 for j in range(n):
  u,v=at(x,y,a,(j-(n-1)*.5)*2.411,0)
  m.box(u,v,z,2.121,2.274,.254,'Concrete',a)
  m.box(u,v,z+.251,1.813,1.922,1.153,'ServiceGrey',a)
  for side in [-1,1]:
   for k in range(7):
    m.box(*at(u,v,a,0,.972*side),z+.405+k*.117,1.592,.079,.074,'Steel',a)
  m.pillar(u,v,z+1.397,.64,.221,'Alu',14,.559)
  m.pillar(u,v,z+1.611,.526,.506,'Steel',16,.45)
  m.pillar(u,v,z+2.086,.773,.142,'Nickel',18,.691)
def entry(m,x,y,a,name,w=12.42,sign=True):
 portico(m,x,y,w,4.438,a=a,ma='Refec',steps=3)
 for q in range(6):
  u=(q-2.5)*1.333
  k=at(x,y,a,u,-.626)
  plate(m,*k,.44,1.241,2.337,'RoomWarm' if q in [1,4] else 'RoomGrey',a)
  for h in [.393,1.657,2.73]:m.box(*at(*k,a,0,-.036),h,1.274,.071,.061,'Alu',a)
  m.box(*at(*k,a,.536*(-1)**q,-.116),1.087,.043,.067,.652,'Silver',a)
  m.box(*at(x,y,a,u,-2.44),4.312,.417,.165,.047,'Ceiling',a)
 if sign:
  m.box(*at(x,y,a,0,-3.536),3.355,w*.763,.193,1.212,'Sand',a)
  m.box(*at(x,y,a,0,-3.644),3.402,w*.75,.057,1.111,'Ink',a)
  label(name,*at(x,y,a,0,-3.686),3.947,.862,'GlowSign',a,False,m.frame,True,'food')
 for s in [-1,1]:
  lamp('餐厅 · 门廊',*at(x,y,a,s*3.14,-2.045),3.805,79,(1,.724,.424),.294,(0,0,-1),.571,m.frame)
  instance('bin',*at(x,y,a,s*(w*.51+.697),-2.079),.069,1,a,'street/餐厅',m.frame)
  for j in range(3):
   instance('walker'+str((j+s*3)%8),*at(x,y,a,s*(1.32+j*.654),-4.88-j*(.892 if s<0 else .365)),.088,.942+j*.062,60*j+s*90,'street/人物',m.frame)
def plaza(m,x,y,w,d,ma='Paver',a=0,z=.073):
 m.box(x,y,z-.914,w,d,.914,ma,a)
 for k in range(1,int(w//5)+1):
  m.box(*at(x,y,a,5*k-w*.5,0),z,.149,d,.008,'Granite',a)
 for k in range(1,int(d//5)+1):
  m.box(*at(x,y,a,0,5*k-d*.5),z,w,.149,.009,'Granite',a)
def forecourt(m,x,y,s=1,tree='crown0'):
 m.pillar(x,y,.06,2.848*s,.415,'StoneBorder',44)
 m.arc(x,y,.451,2.366*s,2.91*s,0,360,.094,'Granite',48)
 m.pillar(x,y,.433,2.421*s,.133,'Soil',40)
 instance(tree,x,y,.524,8.171*s,32,group='plants/餐厅',parent=m.frame)
 for i in range(8):
  instance('shrubC',*pol(1.581*s,i*45,x,y),.531,(1.721*s,1.565*s,1.04*s),45*i,'plants/餐厅',m.frame)
 for i in range(35):
  instance('flower'+str(i%4),*pol(2.233*s,i*36/3.5,x,y),.558,.657,49*i,group='plants/餐厅花坛',parent=m.frame)
def curved(m,x,y,r,a,b,h=4.21,tiers=2,glass=False):
 # Curved pergola and platforms supported on columns.
 for j in range(tiers):
  z=j*h
  m.arc(x,y,z-.16,r-3.1,r,a,b,.279,'Edge',48,top='Paver')
  if glass:
   m.arc(x,y,z+.1,r-.871,r-.781,a,b,h-.231,'RoomGrey',50)
   for k in evenly(a,b,23):
    m.box(*pol(r-.684,k,x,y),z+.16,.105,.087,h-.227,'Nickel',k)
   m.arc(x,y,z+2.92,r-1.04,r-.661,a,b,.118,'Cap',45)
  if j:
   for k in evenly(a,b,31):m.pillar(*pol(r-.129,k,x,y),z+.081,.027,1.121,'Steel',6)
   for t in (.47,.64,1.057):
    m.arc(x,y,z+t,r-.182,r-.079,a,b,.062,'Alu',46)
  for k in evenly(a,b,8):
   m.pillar(*pol(r-.459,k,x,y),z+.091,.246,h-.105,'Lime',12)
   m.pillar(*pol(r-.459,k,x,y),z,.327,.48,'Granite',14)
 m.arc(x,y,h*tiers-.169,r-3.41,r+.29,a,b,.466,'Lime',46,top='Zinc')
 for k in evenly(a,b,39):
  m.beam((*pol(r-3.52,k,x,y),h*tiers+.291),(*pol(r+.331,k,x,y),h*tiers+.437),.127,.123,'Nickel')
def canteens():
 import dining_survey as dining
 dining.kit()
 with site('F-01','润园食堂','food',1063.9,742.4,2.81,68.7,65.9,16.981,0,3,'B','东翼、南厅、北侧门廊和西北入口庭院由屋面拟合。校方列出一至三层。') as m:
  # East wing, main south hall and a separate lower kitchen.
  m.box(2.42,-4.3,-.718,69.6,52.675,.755,'Concrete')
  m.box(15.78,23.411,-.672,40.84,20.825,.704,'Paver')
  m.box(-1.117,-27.4,-.84,58.33,11.9,.866,'Paver')
  unit(m,19.872,2.849,22.15,50.28,blank=[270])
  unit(m,-12.047,-8.48,41.943,26.78,shade='Refec',z=.047,blank=[90])
  unit(m,.649,23.765,15.122,13.821,step=4.14,shade='Deyi',blank=[90])
  unit(m,-3.464,-26.56,19.73,9.157,levels=2,roof='flat',step=4.109,shade='Council',blank=[180])
  hall(m,19.087,-26.412,17.806,8.73,2,4.093,'refectory','Refec','flat',ends=False)
  extract(m,19.18,-27.298,9.047,4)
  extract(m,-4.42,-26.71,9.17,5)
  # Long roof lights are set on the pitched wing, with small standing seams.
  for k,(y,w) in enumerate([(-13.729,6.14),(-4.997,13.971),(9.224,11.49)]):
   x=18.287
   for i in range(round(w/1.36)):
    X=x-w/2+1.36*i+.661
    h=16.373-max(0,abs(X-19.872)-.369)*.206
    m.box(X,y,h-.741,1.411,2.842,.734,'Zinc')
    m.box(X,y,h,1.32,2.521,.067,'Skyglass2')
    for a in [-.66,.66]:m.box(X+a,y,h,.068,2.631,.118,'Alu')
  # Curve of the lawn rounds out the inside corner of the two dining rooms.
  plaza(m,-14.41,17.94,41.4,25.76)
  m.arc(8.671,5.399,.078,.214,14.873,90,180,.198,'Grass',40)
  m.arc(8.671,5.399,.064,14.774,15.061,90,180,.213,'Edge',40)
  for a in range(94,178,7):
   instance('shrubC',*pol(13.443,a,8.671,5.399),.156,1.64,2*a,'plants/润园餐厅',m.frame)
  instance('crown0',1.19,10.873,.212,8.421,219,'plants/润园餐厅',m.frame)
  forecourt(m,-27.12,22.631,1.113,'crown1')
  entry(m,-18.846,4.93,180,'润园餐厅',14.671)
  entry(m,-32.977,-4.021,-90,'润园餐厅',9.882)
  for i in range(5):instance('bike',-29.628+i*1.161,8.106,.166,1,68+i*4,'street/单车',m.frame)
  for j in range(2):
   m.box(32.737,1.57+13*j,.064,3.473,11.151,4.29,'Council')
   m.box(32.734,1.57+13*j,4.35,3.792,11.319,.296,'Nickel')
   extract(m,32.801,1.61+13*j,4.658,4,90)
  for u in evenly(-27,8,8):
   instance('shrubL',u,-23.77,.124,1.791,int(u*31),'plants/润园餐厅',m.frame)
  instance('crown2',-23,-25.63,.061,8.099,250,'plants/润园餐厅',m.frame)
 with site('F-02','泽园食堂','food',685.4,1136.26,14.65,66.6,63.84,17.41,0,3,'B','实拍 10 的两层玻璃弧廊、百叶屏、饮品店和石球，置于南侧弧面。具体店铺位置和内设为推断。') as m:
  pad(m,60.312,58.491,'Concrete',2.74)
  unit(m,11.788,1.191,17.011,51.697,shade='Refec',step=4.441,blank=[0])
  unit(m,-3.803,22.441,26.683,9.362,shade='Lime',step=4.226,blank=[90])
  unit(m,1.479,-21.1,47.399,9.461,z=.147,step=4.32,blank=[180])
  unit(m,-12.541,-10.185,30.983,10.685,z=.262,step=4.353,blank=[90,0])
  unit(m,-24.24,-11.498,15.725,18.987,step=4.166,blank=[90])
  unit(m,-20.112,8.647,22.582,15.93,levels=2,roof='flat',step=4.321,shade='Lime')
  hall(m,-4.61,6.01,16.29,20.217,2,4.412,'low','Council','flat')
  for i in range(2):extract(m,-18.016,6.981+i*3.931,9.64,5)
  plaza(m,25.671,3.733,17.6,32.82,ma='Paver')
  curved(m,-4.111,-7.162,34.615,2,36,4.568,2)
  dining.ze(m)
  entry(m,20.28,1.08,90,'泽园餐厅',11.293)
  for j in range(5):instance('walker'+str(j),31.62+j*.631,j*1.742-6.43,.083,1,135+j*19,'street/人物',m.frame)
  for x,y in [(28.612,20.82),(28.719,-19.147),(-25.651,25.736)]:forecourt(m,x,y,.943)
 with site('F-03','沁园食堂','food',1346.04,1072.66,6.92,53.2,65.17,16.825,1.6,3,'B','实拍 04 的挑空中庭、商铺和上部天桥。道路侧朝向及局部进深由航拍推定。') as m:
  dining.qin(m)
 with site('F-04','澄园食堂 · 美食街','food',559.4,1386.22,17.64,78.76,19.821,8.245,-69,1,'C','航片可见一条长屋面，校方列明澄园一层就餐。屋顶高度和小铺格数为推定。') as m:
  pad(m,78.81,20.377,'Paver',2.08)
  unit(m,0,-.886,77.41,17.06,1,'hip',step=5.03,shade='Refec',blank=[180])
  for i in range(14):
   x=(i-6.5)*5.326
   lightbay(m,(x,7.726,.237),180,4.348,3.477,i,5,2)
   m.box(x,7.916,3.897,5.066,.374,.948,'Ink' if i%3 else 'Lamella')
   m.box(x,9.262,3.553,5.273,3.51,.226,'Zinc')
   m.box(x,10.936,3.341,5.279,.173,.333,'Lime')
   m.box(x,10.493,3.467,1.736,.219,.113,'Ceiling')
   if not i%3:lamp('澄园 · 沿街餐厅',x,8.945,3.253,46,(1,.658,.43),.456,parent=m.frame)
   if not i%2:instance('bike',x,11.56,.124,1,98+i*6,'street/单车',m.frame)
  m.box(0,8.035,4.321,13.241,.42,1.73,'Lime')
  label('澄园餐厅',0,8.253,5.244,1.083,'Ink',180,False,m.frame,True,'food')
 with site('F-05','沁园 · 超市与服务','food',1340.3,1005.7,5.86,47.7,49.87,9.16,0,2,'C','北部小体量、低层围合组团。用途与层数未核实。') as m:
  pad(m,45,48.2,'Concrete',1.46)
  unit(m,8.196,16.042,25.47,14.953,2,'flat',step=3.931)
  unit(m,-12.84,10.129,19.774,12.852,2,'hip',step=3.45)
  unit(m,-3.303,-16.616,18.71,16.632,1,'flat',step=4.362)
  entry(m,9.21,8.431,0,'',8.76,False)
  for i in range(10):
   m.box(6.028+(i-4.5)*2.615,1.711,2.938,2.59,4.946,.193,'Edge')
   m.pillar(6.028+(i-4.5)*2.615,-.426,.087,.0873,2.89,'Nickel',8)
 with site('F-06','泽园超市','food',806,1175,11.67,21,22,10.85,0,2,'C','按导览图推定方位。') as m:
  pad(m,20.8,21.8,'Concrete',2.42)
  unit(m,0,0,20.77,21.536,2,'hip',step=3.95,shade='Academy')
  entry(m,0,-10.77,0,'泽园超市',9.36)
