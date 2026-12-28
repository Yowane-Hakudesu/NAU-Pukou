"""Additional evidence from the September site photographs. Site dimensions
are estimates in the same grid as the general plan, not survey controls."""
from geom import *
from terrain import G
from shapely.geometry import LineString
from architecture import site,plane
rng=random.Random(290821)
U=rng.uniform
monument=(959.63,760.48)
direction=116.22
Z=6.71
t=(*pos(*monument),Z,direction)
def world(u,v):return at(*t[:2],direction,u,v)
def grade():
 # A gap in the avenue opens out onto three flights and a stone terrace.
 X,Y,k=G.cell(*t[:2],49,42)
 theta=radians(direction)
 lateral=(X-t[0])*cos(theta)+(Y-t[1])*sin(theta)
 along=(X-t[0])*sin(theta)-(Y-t[1])*cos(theta)
 a=np.abs(lateral)
 delta=np.hypot(np.maximum(0,a-6.93),np.maximum(0,np.abs(along-9.)-17))
 height=Z-.294-4.892*np.clip((along-5.)/25.33,0,1)
 height-=.16*np.clip((along-6.)/3,0,1)*np.clip((34-along)/2.,0,1)
 blend=np.clip((16.-delta)/15.36,0,1)*np.clip((38.5-along)/2.55,0,1)
 blend=blend**2*(3-2*blend)
 G.grid[k]+=(height-G.grid[k])*blend
 G.clear(*world(0,-15.98),15.56,45,direction)
 G.clear(*world(0,-3.4),22,17,direction)
 G.clear(*pos(826,339),47.82,34.4)
 G.patch(*pos(830.5,343.35),13.,13.97,0,6.718,3.669)
 G.clear(*pos(844,361),38.2,16.3)
 G.patch(*pos(818,339),4.5,25.61,0,10.511,8.42)
 G.clear(*pos(1378.1,1072.66),17.38,47.6,1.6)
 G.clear(*pos(692.1,1174.46),53.49,23.71,0.)
 G.patch(*pos(1374.06,1072.66),12.,46.4,1.6,6.804,3.16)
 G.patch(*pos(690.562,1172.),43.171,12.56,0,14.557,4.86)
 for i in (-9,-6,-4,0,4,6,9):
  G.morepoints.append(np.asarray([world(i,-j) for j in np.arange(-5.,35,1.5)]))
def rock(frame1):
 code='G-05'
 # The lettering plane is flat, the weathered boulder behind is rounded at its top edges.
 profile=[(-3.161,.54),(3.185,.54),(3.188,1.16),(3.129,1.48),(3.02,1.828),(2.771,1.974),(2.35,2.007),(1.852,2.031),(1.46,2.06),(1.013,1.955),(.776,1.988),(.462,2.189),(.229,2.221),(-.41,2.22),(-1.432,2.28),(-2.063,2.271),(-2.56,2.23),(-2.883,2.152),(-3.093,1.941),(-3.184,1.633)]
 with Mesh('润园 · 旧校名石岩体','gate',frame1,smooth=True,code=code) as m:
  L=LineString(profile+[profile[0]]).segmentize(.061)
  P=[(x+U(-.0081,.0081),z+U(-.0081,.0081))for x,z in list(L.coords)[:-1]]
  n=len(P)
  for k,(parts,yy,noise) in enumerate([(1.,0,.0),(1.015,.058,.014),(1.038,.168,.019),(1.045,.376,.026),(1.027,.865,.031),(.973,1.121,.031),(.826,1.296,.047),(.64,1.338,.038)]):
   for x,z in P:
    m.v.append((x*parts+U(-noise,noise),yy+U(-noise,noise),((z-.866)*parts+.866)+U(-noise,noise)))
   if k:
    for j in range(n):
     b=(j+1)%n;i=j+(k-1)*n;l=b+(k-1)*n
     mat='Granite' if j<n*.29 else ('Portal' if k>1 else 'MusicStone')
     m.idx(mat,i,i+n,l+n);m.idx(mat,l+n,l,i)
  for i,j,k in ear.triangulate_float64(np.asarray(P,'d'),np.array([n],np.uint32)).reshape(-1,3).tolist():
   m.idx('Granite',n*7+k,n*7+j,n*7+i)
 with Mesh('润园 · 雨蚀立面','gate',frame1,code=code) as m:
  m.v=[(x,-.00014,z) for x,z in P]
  for i,j,k in ear.triangulate_float64(np.asarray(P,'d'),np.array([n],np.uint32)).reshape(-1,3).tolist():
   m.idx('OldGranite',i,j,k,uv=[(3.633+P[r][0]*1.066,P[r][1]+3.496) for r in (i,j,k)])
 with Mesh('南京审计学院 · 原题字','gate',frame1,.0009,code=code) as m:
  strokes=json.loads((ROOT/'Source'/'oldstone.json').read_text())
  for shape in strokes:
   outline=np.vstack(shape);n=len(outline);i=len(m.v)
   for y in [-.0165,.011]:
    for x,z in outline:m.v.append((x,y,z))
   ends=np.cumsum(list(map(len,shape)),dtype=np.uint32)
   for a,b,c in ear.triangulate_float64(outline,ends).reshape(-1,3).tolist():
    m.idx('GoldLetter',i+a,i+b,i+c)
    m.idx('Gilt',i+c+n,i+b+n,i+a+n)
   start=0
   for end in ends.tolist():
    for k in range(start,end):
     p=i+k;q=i+(k+1 if k+1<end else start)
     m.idx('Golden',p,q,q+n,p+n)
    start=end
def trench(m,x,y,z,length,a=0,width=.325):
 m.box(x,y,z-.038,length,width,.04,'Seal',a)
 N=max(1,round(length/.087))
 for i in range(N):m.box(*at(x,y,a,-length*.5+(i+.5)*length/N,0),z-.003,length/N*.484,width,.009,'Steel',a)
 for s in (-1,1):m.box(*at(x,y,a,0,s*(width/2-.021)),z-.002,length,.043,.01,'Nickel',a)
def bollard(m,x,y,z,r=.24,a=0):
 m.pillar(x,y,z,.9*r,.28*r,'MusicStone',20,.76*r)
 m.pillar(x,y,z+.27*r,.764*r,.19*r,'MusicStone',20,.515*r)
 m.orb(x,y,z+1.32*r,r,r,r,'Portal',25,14)
 m.arc(x,y,z+1.188*r,.966*r,1.008*r,a-124,a-56,.232*r,'Flag',13)
def pond(m):
 m.box(0,.322,-.49,8.172,3.144,.734,'MusicStone')
 m.box(0,.33,.173,7.969,3.065,.311,'Pond')
 m.box(0,.65,.032,6.35,1.344,.59,'StoneBorder')
 for s in (-1,1):
  for j in range(9):
   x=(j-4)*.899
   m.box(x,.31+s*1.504,.031,.895,.211,.469,'MusicStone')
   m.box(x,.31+s*1.504,.495,.894,.25,.103,'Portal')
  for j in range(3):
   y=.31+(j-1)*.906
   m.box(3.939*s,y,.016,.217,.903,.488,'MusicStone')
   m.box(3.939*s,y,.503,.252,.903,.097,'Portal')
 for i in range(140):
  x=U(-3.682,3.659);y=U(-.998,-.171)
  if x>-.42 and rng.random()<.74:continue
  if x>1.5 and rng.random()<.49:continue
  instance('lotus0',x,y,.48+U(.0,.01),U(.389,.85),U(-180,180),'plants/润园睡莲',m.frame)
  if rng.random()<.067: 
   for j in range(19):
    a=137.53*j;d=.049-j*.0015
    p,q=pol(d,a,x,y)
    m.rod((x,y,.513),(p,q,.538+j*.0023),.0134,'PetalPearl',6,.0017)
   m.orb(x,y,.566,.014,.014,.013,'PetalGold',7,4)
  if i<3:lamp('润园 · 题字洗墙灯',(i-1)*2.18,-.827,.514,13.,(1,.82,.489),.17,(0,1,.616),.29,m.frame)
def platform():
 frame1=catalog('G-05','润园 · 南京审计学院旧校名石','gate',*monument,Z,8.18,3.32,2.41,direction,1,'B','实拍 01 确认题字和睡莲石槽。台地中心、石体深度及山坡高差依影像与照片估计。')
 rock(frame1)
 with Mesh('润园 · 睡莲池与登阶','gate',frame1,code='G-05') as m:
  pond(m);blocker('G-05',0,.33,-.056,8.16,3.16,1.88,parent=m.frame)
  m.box(0,-1.213,-1.611,15.3,11.894,1.668,'Paver')
  m.box(0,-1.229,.044,15.3,11.917,.025,'Portal')
  trench(m,0,-5.682,.069,14.99)
  # Stair widths and heights interpolated between the two landings.
  for i in range(3):
   top=.071-1.485*i;y=7.132+8.01*i
   for j in range(10):
    z=top-j*.1485
    m.box(0,-(y+(j+.5)*.482),z-1.54,9.889,.489,1.54,'Paver')
    m.box(0,-(y+(j+.95)*.482),z-.029,9.891,.074,.031,'MusicStone')
   m.box(0,-(y+6.411),top-3.41,9.88,3.207,1.929,'Paver')
   for s in (-1,1):
    m.box(5.092*s,-(y+6.411),top-3.38,.299,3.201,2.121,'StoneBorder')
    m.beam((s*5.092,-y,top+.142),(s*5.092,-y-4.825,top-1.341),.308,.263,'Portal')
    for j in range(3):
     m.box(s*5.092,-(y+j*1.604+.802),top-2.56,.3,1.609,2.34-j*.496,'StoneBorder')
    for j in (0.,2.41,4.82):
     m.pillar(s*4.9,-y-j,top-j*.308,.044,1.01,'Silver',10)
    m.rod((s*4.9,-y,top+1.0),(s*4.9,-(y+4.844),top-.489),.044,'Silver',12)
    m.rod((s*4.9,-y-4.824,top-.486),(s*4.9,-y-8.02,top-.486),.045,'Silver',12)
  for j in range(5):
   m.box(0,-31.71-j*1.083,-5.921-j*.134,10.02,1.098,1.529,'Paver')
  for s in (-1,1):
   for j in range(7):
    x=s*U(5.94,6.48);d=7.861+j*3.65
    xx,yy=world(x,-d);h=G.sample(xx,yy)
    instance('topiary',xx,yy,h-.06,U(.85,1.234),group='plants/润园前坡')
   for j in range(8):
    x=s*U(8.91,13.51);d=-5.81+j*5.1
    xx,yy=world(x,-d);h=G.sample(xx,yy)
    instance('tree_A' if j%3 else 'tree_B',xx,yy,h-.174,U(7.91,12.417),group='plants/润园前坡')
  for x in (-7.,7.):
   m.pillar(x,1.,.066,.141,.289,'Granite',16)
   m.pillar(x,1.,.353,.06,3.039,'Steel',10,.043)
   m.box(x,1.,3.34,.457,.457,.679,'Steel')
   m.box(x,1.,3.388,.479,.482,.573,'Lantern')
   m.box(x,1.,3.986,.539,.539,.076,'Steel')
   lamp('润园 · 广场灯',x,1.,3.67,88,(1,.89,.58),.39,parent=t)
  for i in range(10):
   xx,yy=world(3.575*i-15.222,U(6,8.682))
   instance('crown'+str(i%3),xx,yy,G.sample(xx,yy)-.09,U(6.7,11.5),group='plants/润园前坡')
 for sign in [-1,1]:
  for i in range(5):
   xx,yy=world(sign*U(8.1,12.956),-U(6.1,18.28))
   instance('taxodium',xx,yy,G.sample(xx,yy)-.1,U(10.71,16.43),group='plants/润园前坡')

# Service station facade is oriented towards the former west-side access lane.
parcel=(844.44,339.32)
def sheet_roof(m,x,y,z,w,d,rise,hip=True):
 # Profile parallel to the slope. UV V is measured along each fold.
 ridge=max(.38,w-d*.824) if hip else w
 A=rect(x,y,w,d,0)
 Q=[(*p,z) for p in A]+[(x-ridge/2,y,z+rise),(x+ridge/2,y,z+rise)]
 for k,indices in enumerate([(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4)]):
  if not hip and k%2:
   m.face('Academy',*[Q[i] for i in indices])
   continue
  pts=[Q[i] for i in indices]
  t=math.hypot(d*.5 if k%2==0 else (w-ridge)*.5,rise)
  m.face('RoofZinc',*pts,uv=[(p[0] if k%2==0 else p[1],(p[2]-z)/rise*t) for p in pts])
  U0,U1=pts[0],pts[1]
  V0,V1=pts[-1],pts[2]
  e=math.dist(U0,U1);f=math.dist(V0,V1)
  for j in range(1,round(e/.30)):
   p=j*.3;s=p/e
   def lerp(A,B,s):return tuple((1-s)*x+s*y for x,y in zip(A,B))
   start=lerp(U0,U1,s)
   u=2*min(p,e-p)/max(.01,e-f)
   if u<1:end=lerp(U0 if s<.5 else U1,V0 if s<.5 else V1,u)
   else:end=lerp(V0,V1,(p-(e-f)*.5)/f)
   m.beam(start,end,.032,.041,'Edge')
  m.beam(U0,U1,.054,.053,'Edge')
  if hip:m.rod(U0,V0,.077,'RoofZinc',8)
 m.rod(Q[4],Q[5],.084,'Alu',10)
def swindow(m,x,y,z,w,h,ma='RoomDark'):
 plane(m,x,y,z,w,h,ma)
 m.box(x,y-.026,z,.052,.065,h,'Steel')
 m.box(x,y-.036,z+.762*h,w,.052,.046,'Steel')
 m.box(x,y-.08,z-.087,w+.18,.218,.086,'Concrete')
def station():
 with site('F-07','润园快递服务中心','food',*parcel,6.96,28.45,21.4,9.83,-90,'1–2','B','实拍 02 为准。压型板缓坡、氧化、蓝底挑檐和门面据照片重塑，遮蔽侧、朝向及屋面尺寸估算。')as m:
  m.box(0,-2.53,-.65,30.72,24.913,.702,'Concrete')
  for k,(x,y,w,d,h) in enumerate([(-7.414,-.471,12.94,10.44,3.944),(6.437,1.684,14.76,12.34,7.484)]):
   m.box(x,y,-.438,w,d,h+.438,'Academy')
   blocker(m.code,x,y,-.09,w,d,h,parent=m.frame)
   m.box(x,y,.024,w+.083,d+.073,.47,'MusicStone')
   m.box(x,y,h-.154,w+1.49,d+1.61,.251,'MusicStone')
   m.box(x,y,h+.082,w+1.55,d+1.63,.064,'Lime')
   m.box(x,y,h+.14,w-.245,d-.6,.28,'Seal')
   sheet_roof(m,x,y,h+.362,w+1.322,d+1.26,1.628 if not k else 2.124,k==1)
   for s in (-1,1):
    Y=y+s*(d/2+.049)
    for level in range(k+1):
     for j in range(4):
      xx=x+(j-1.5)*w/4
      height=1.545 if k else 2.1
      z=level*3.459+.846
      if s<0:swindow(m,xx,Y,z,w/7.86,height,'RoomBlue' if j==2 else 'RoomDark')
      else:plane(m,xx,Y,z,1.922,height,'RoomGrey',180)
     for j in (-1,0,1):plane(m,x+s*(w/2+.065),y+j*3.212,level*3.459+.819,1.8,1.653,'RoomPale' if j else 'RoomDark',s*90)
    m.rod((x+s*(w/2-.21),y-d/2-.094,.061),(x+s*(w/2-.21),y-d/2-.094,h),.058,'Nickel',10)
   if k:
    m.box(x,y-d/2-.037,5.98,w+.22,.281,.196,'Edge')
    m.box(x,y-d/2-.054,3.911,w+.162,.194,.104,'Cap')
    for xx in (.38,8.978):
     m.box(xx,y-d/2-.27,3.931,.911,.453,.659,'Lime')
     m.box(xx,y-d/2-.507,3.99,.803,.04,.536,'ServiceGrey')
     for l in range(9):m.box(xx,y-d/2-.526,4.02+.053*l,.698,.043,.021,'Zinc')
  m.box(1.233,-4.682,.071,3.951,.64,2.997,'RoomDark')
  for u in [-.638,.172,1.342,2.512,3.18]:m.box(u,-5.061,.041,.046,.099,2.932,'Alu')
  m.box(6.341,-5.115,3.121,15.041,.32,.789,'ParcelBlue')
  label('南京审计大学（润园）快递服务中心',6.344,-5.289,3.509,.603,'GlowSign',parent=m.frame,group='food',stretch=1.1)
  # Covered queue and parcel shelves.
  m.box(3.473,-10.226,3.097,4.63,10.791,.178,'ParcelBlue')
  for j in range(17):m.box(1.26+j*.275,-10.226,3.243,.047,10.732,.067,'BlueSign')
  for s in (-1,1):
   x=3.49+s*2.323
   m.box(x,-10.303,2.727,.076,10.788,.891,'ParcelBlue')
   label('南京审计大学润园快递服务中心',x+s*.064,-10.18,3.176,.479,'GlowSign',s*90,parent=m.frame,script=False,group='food',stretch=1.182)
   for j in range(4):
    y=-5.448-3.314*j
    m.box(x-s*.212,y,.061,.092,.092,3.08,'Silver')
    m.box(3.484,y,2.97,4.863,.092,.128,'Steel')
   for j in range(5):
    y=-6.41-j*1.788
    z=.13
    if s>0:
     for k in range(4):
      m.box(x-.71,y,z,.749,1.78,.038,'Steel')
      for p in range(3):m.box(x-.722,y-.621+p*.571,z+.039,U(.281,.742),U(.253,.503),U(.116,.376),rng.choice(['Sand','Paper','Wood','BrownBox','GreyParcel']))
      z+=.493
  m.box(3.481,-15.711,2.727,4.72,.083,.892,'Canvas')
  label('菜鸟驿站',3.48,-15.776,3.169,.586,'BlueSign',parent=m.frame,group='food')
  for j in range(3):
   m.box(3.47,-7.42-3.421*j,2.933,1.2,.28,.058,'ColdLamp')
  for x in (-6.52,3.51,10.83):lamp('润园驿站',x,-5.814,2.796,87,(1,.97,.882),.34,parent=m.frame)
  trench(m,-4.81,-10.259,.055,11.28)
  m.box(3.43,-16.728,-.387,5.198,4.963,.449,'Paver')
  m.box(11.54,-17.616,-.579,13.913,3.488,.644,'Paver')
  # Chinese fan palm rows on the sloping side of the access lane.
  for j in range(12):
   x=-13.34+1.796*j+U(-.463,.493)
   y=-13.412+U(-1.883,.85) if x<.42 else -18.598-U(.72,2.819)
   if x>.42:x+=4.381
   instance('fan_palm',x,y,-.123,(1.,1.,U(.841,1.28)),U(1,360),'plants/润园驿站',m.frame)
  for s in (-1,1):
   for j in range(3):instance('taxodium',16.4*s+U(-1.1,1.2),-7.682+j*5.132,-.224,U(8.1,11.85),U(1,360),'plants/润园驿站',m.frame)
  for x in (9.31,11.16,13.675):
   instance('fan_palm',x,-10.828,-.061,U(.891,1.106),U(1,360),'plants/润园驿站',m.frame)
 with site('F-08','润园北 · 沿街商铺','food',824.28,316.292,7.762,40.417,8.02,4.91,-1.34,1,'C','校方公告有快递站西侧自建商铺。影像北侧长条状低层用房按沿街服务带复原，各档口的归属待核。') as m:
  m.box(0,-.9,-1.41,42.,10.922,1.49,'Paver')
  m.box(0,0,-.119,40.285,7.639,3.62,'Academy')
  m.box(0,0,-1.391,40.167,7.594,1.34,'Concrete')
  blocker(m.code,0.,0.,0.,40.25,7.639,3.61,parent=m.frame)
  sheet_roof(m,0,0,3.609,41.07,8.318,1.073,False)
  for j in range(8):
   x=(j-3.5)*4.969
   swindow(m,x,-3.869,.091,4.551,2.658,'RoomWarm' if j%3==0 else 'RoomDark')
   m.box(x,-4.142,2.915,4.93,.551,.647,['BlueSign','Ceramic','Ink','Jade','Birch','BlueSign','Flag','LabelRed'][j])
   m.box(x,-4.218,2.753,4.867,1.292,.109,'Cap')
   m.box(x,-4.326,2.698,2.322,.153,.063,'Ceiling')
  for x in (-15.,0.,15.):lamp('北街外带区',x,-4.771,2.617,87,parent=m.frame)
def palms():
 # Metric fan palm. Pleats share a stem, outer fingers become longer and bend.
 with Mesh('fan_palm','proto') as m:
  m.pillar(0,0,-.523,.162,3.193,'Bark',12,.127)
  for i in range(24):
   m.pillar(0,0,i*.097,.16,.077,'PalmTrunk',12,.181,i*39)
  for i in range(32):
   a=i*137.52;h=2.318+i*.015;phi=-1.13+i*.081
   d=U(.53,1.087);b=cos(phi)*d
   p=(*pol(b,a),h+sin(phi)*d)
   m.rod((0.,0.,h),p,.023,'Bamboo' if i<6 else 'Leaf8',6,.012)
   for j in range(37):
    k=(j-18.)/18.;theta=k*1.236
    length=U(.712,.951)*(1.-.146*abs(k))
    def L(t,offset):
     u=length*t*cos(theta+offset)
     v=length*t*sin(theta+offset)
     return (*at(*p[:2],a,u*cos(phi),v),p[2]+u*sin(phi)+(.038 if offset==0 else 0)*sin(pi*t)-t**3*U(.14,.22))
    mat='Leaf'+str(rng.choice([18,19,28,29] if i<5 else [6,7,11,25,26,27,33,34,35,36]))
    for s in [-1.,1.]:
     md=L(.581,0);e=L(1.,0);k0=L(.612,s*.034)
     m.face(mat,p,md,k0)
     m.face(mat,md,e,k0)
def north():
 palms()
 station()

