"""书院和公寓。公寓编号为模型索引，未采用住户或门牌数据。
Split also-rans are described explicitly in the survey manifest.
"""
from architecture import *
from terrain import G
rng=random.Random(7449)
U=rng.uniform
RUN=[(861.6,398.1,70.78,0),(879.0,434.23,84.51,0),(910.1,470.96,77.95,0),(930.7,507.52,83.39,0),(942.8,543.91,83.3,0),(961.7,580.13,101.16,0),(986.2,616.4,109.0,0),(985.2,652.54,43.22,0),(1053.15,652.21,42.34,0),(1040.84,688.55,90.42,0)]
ZE=[(621.2,715.21,50.64,29),(644.1,746.02,50.34,29),(680.44,767.78,49.01,29),(642.56,807.54,49.09,29),(692.04,823.17,50.12,29),
 (661.51,854.34,27.97,26),(709.5,858.63,48.58,29),(692.55,904.55,27.23,29),(730.04,886.2,45.37,29),(746.6,915.51,35.78,29),
 (715.52,965.18,29.49,18),(755.29,946.1,43.45,18),(759.64,985.53,51.37,18),(738.41,1030.41,27.78,18),(777.161,1018.8,48.72,18),
 (765.4,1072.33,49.03,18),(812.13,1049.51,46.751,18),(804.43,1097.74,68.14,18),(785.02,1152.88,47.41,18),(833.0,1132.1,50.27,18)]
CHENG=[(549.1,1152.84,47.47,-22),(587.06,1176.03,29.76,-21),(535.11,1185.47,51.96,-22),(519.68,1218.27,51.22,-22),(565.96,1221.81,31.33,-20),
 (512.16,1262.86,51.25,-22),(557.65,1257.04,46.79,-18),(525.77,1308.87,30.36,-22),(683.26,1604.5,55.26,42),(710.46,1632.15,56.06,42),(740.57,1658.26,56.95,42),(769.04,1687.43,56.89,42)]
QIN=[(1525.02,841.51,46.02,30),(1569.83,815.52,46.02,30),(1543.6,869.32,46.02,30),(1587.5,844.96,46.02,30),(1561.24,898.88,43.89,30),(1604.51,873.04,46.02,30),
 (1580.54,932.71,43.92,30),(1620.08,907.47,33.31,30),(1620.37,958.28,63.21,27),(1639.18,997.82,60.32,27),(1654.72,1030.39,51.89,27)]
def portal(m,x,y,h=3.184,a=0):
 def b(u,v,z,w,d,k,color):m.box(*at(x,y,a,u,-v),z,w,d,k,color,a)
 b(0,.584,.081,3.794,1.127,h-.224,'GlassDark')
 b(0,.956,h-.286,5.543,2.737,.274,'Cap')
 b(0,2.306,h-.286,5.561,.097,.213,'Zinc')
 for j in range(3):b(0,2.31+j*.333,-.175,5.36,.575,.496-j*.097,'Concrete')
 for s in (-1,1):
  b(s*2.32,1.844,.123,.315,.323,h-.299,'Edge')
  for t in (0.,.961,1.886):b(s*t,1.182,.233,.064,.093,2.441,'Nickel') if t!=0. or s>0 else None
 b(0,1.223,2.388,3.83,.117,.076,'Silver')
 b(0,1.677,h-.337,.92,.168,.065,'Lantern')
def eave(m,x,y,z,w,d,mat,amount,extra=.611):
 m.box(x,y,z-.344,w+.86,d+.954,.187,'IvoryGable')
 m.box(x,y,z-.185,w+2*extra,d+2*extra,.19,'Zinc' if mat=='Slate' else 'Cap')
 m.box(x,y,z-.058,w+2*extra+.038,d+2*extra+.042,.08,'Edge')
 W=w+2*extra;D=d+2*extra
 R=max(.0,W-.809*D)
 m.roof(x,y,z+.022,W,D,amount,mat,ridge=R)
 color='Slate' if mat=='Slate' else 'IvoryGable' if mat=='IvoryRoof' else 'Terracotta'
 for s in [-1,1]:
  for k in [-1,1]:m.beam((x+s*R/2,y,z+amount+.061),(x+s*W/2,y+k*D/2,z+.065),.139,.102,color)
 m.box(x,y,z+amount+.022,max(.1,R),.214,.111,color)
def endwall(m,x,y,d,levels,H,sgn,ma):
 a=90*sgn
 m.box(x,y,.421,.21,d+.116,H-.754,ma)
 for k in [-1,1]:
  m.box(x+.078*sgn,y+k*(d/2-.78),.121,.18,.343,H-.382,'Edge')
 for j in range(levels):
  z1=(H-.473)/levels*j
  plane(m,x+sgn*.132,y-.081,z1+1.34,.928,1.163,'RoomDark' if j%3 else 'RoomPale',a)
  m.box(x+.083*sgn,y-.076,z1+1.27,.362,1.223,.123,'Cap')
def run(m,w,d,k):
 n=6;H=19.651
 double=w>60.
 split=w*(.026 if k not in [5,6] else (.099 if k==6 else -.058))
 for s in ((-1,1) if double else [(-1 if k==7 else 1)]):
  if double:
   L=w/2-split*s-2.59;X=(w/2-L/2)*s
  else:L=w;X=0
  envelope(m,X,0,0,L,d,H,'College')
  m.box(X,0,.073,L+.178,d+.175,.46,'Portal')
  for angle in [0,180]:
   baywall(m,X,-(1 if not angle else -1)*d/2,angle,L,n,3.182,style='residence',ma='Lime',width=3.678,front=not angle,skip=None)
  # Narrow transverse return seen on the northern end of each wing.
  x=X+s*(L/2-4.682)
  m.box(x,d/2-.346,-.134,9.38,6.02,H+.128,'IvoryGable')
  for j in range(n):
   for off in (-2.,1.87):plane(m,x+off,d/2+2.781,j*3.181+.737,2.93,1.842,window(),180)
   m.box(x,d/2+2.672,3.182*j+.187,9.62,.31,.176,'Edge')
  eave(m,X-.719*s,.0,H,L-1.15,d,'IvoryRoof',1.852)
  m.box(x,1.314,H-.372,9.99,d+3.372,.337,'Cap')
  m.roof(x,1.284,H-.034,10.472,d+3.53,1.91,'IvoryRoof',ridge=d-3.)
  m.box(x,1.284,H+1.881,.21,d-2.93,.106,'IvoryGable')
  endwall(m,X+s*L/2,0,d,n,H,s,'IvoryGable')
  for c in ([-1,1] if L>39.72 else [s]):
   u=X+c*(L/2-8.816)
   m.box(u,-d/2+.81,.046,4.137,3.615,H+.56,'College')
   m.box(u,-d/2+.805,H+.532,4.543,3.885,.311,'Edge')
   for j in range(n):
    plane(m,u,-d/2-1.063,.552+j*3.182,2.743,2.241,'RoomBlue' if j%2 else 'RoomGrey')
    for e in (-.589,.591):plate(m,u+e,-d/2-1.081,.552+j*3.182,.041,2.27,'Nickel')
  for c in (-1,1):
   m.pillar(X+(L/2-.216)*c,-d/2-.628,.074,.061,H-.523,'Nickel',8)
  if not double:portal(m,0,-d/2-.282)
 if double:
  m.box(split,.851,.093,5.652,d-2.239,H-2.142,'College')
  blocker(m.code,split,.582,0,5.311,d-2.43,H-1.23,parent=m.frame)
  for s in (-1,1):
   for j in range(5):
    plane(m,split,.851+s*(d/2-1.054),3.001+j*3.081,3.741,2.11,'RoomBlue' if j%3 else 'RoomPale',180 if s>0 else 0)
  m.box(split,.819,H-1.971,6.018,d-1.883,.226,'Cap')
  m.box(split,1.324,H-1.758,4.27,7.119,.294,'RoofFelt')
  m.box(split,-d*.5,.113,5.261,2.593,3.022,'Council')
  portal(m,split,-d/2-.678)
  if k%2==0:lamp('润园 · 楼门',split,-d/2-2.047,2.69,71,r=.47,parent=m.frame)
def ze(m,w,d,k):
 n=6;F=3.186;H=19.544
 envelope(m,0,0,0,w,d,H,'ZeBuff')
 m.box(0,0,-.154,w+.071,d+.067,6.591,'ZeLower')
 m.box(0,0,.001,w+.197,d+.194,.541,'StoneBorder')
 bay_count=round((w-.931)/3.891);stride=(w-.93)/bay_count
 for side in (-1,1):
  ang=0 if side<0 else 180
  for j in range(n):
   z=F*j
   if j==5:m.box(0,side*(d/2+.017),z+.312,w-.731,.128,2.815,'GlassDark')
   for i in range(bay_count):
    x=(i+.5-bay_count/2)*stride
    y=side*(d/2+.124)
    windowmat=window()
    ma='ZeLower' if j<2 else 'ZeBuff'
    base=z+.627 if j!=5 else z+.479
    bh=1.982 if j<5 else 2.23
    L=stride-.483
    plane(m,x,y,base,L,bh,windowmat,ang)
    # Recessed returns and asymmetric twin lights
    for s in [-1.,1.]:plate(m,x+s*L*.194,y+.024*side,base,.057,bh,'Alu',ang)
    plate(m,x,y+.027*side,base+bh*.727,L,.051,'Alu',ang)
    if j<=1 and side<0:
     for t in evenly(-L*.457,L*.457,11):plate(m,x+t,y+.062*side,base,.029,bh*.793,'Nickel',ang)
    if j in [1,2,3,4] and rng.random()<.077:
     plate(m,x+L*.314,y+.053*side,base+.116,L*.273,1.219,'Screen',ang)
    if i%2==0 and j<5:
     X=x+stride*.5
     m.box(X,side*(d/2+.209),z+.099,.727,.421,F,'ZeBuff' if j>1 else 'ZeLower')
     plate(m,X,side*(d/2+.433),z+.184,.577,F-.331,'ZeSlate',ang)
     for v in ((-.19,0,.19) if j<2 else []):m.box(X+v,side*(d/2+.471),z+.164,.061,.07,F-.254,'ZeBuff')
    if j in [5] and i%3==0:m.box(x,side*(d/2+.146),z+.261,.124,.321,3.276,'IvoryGable')
   if j in (2,5):m.box(0,side*(d/2+.214),z-.066,w+.32,.601,.454,'ZeBuff')
  endwall(m,.5*w*side,0,d,n,H,side,'IvoryGable')
 eave(m,-2.26,0,H,w-4.271,d,'Slate',1.995,.817)
 m.box(w/2-2.19,0,H-.367,4.851,d+.971,.191,'Lime')
 m.box(w/2-2.187,0,H-.174,4.629,d+.735,.086,'RoofFelt')
 m.box(w/2-1.161,0,1.174,2.419,d+.088,H-1.43,'IvoryGable')
 for x in ((-w*.219,w*.217) if w>34 else [0.]):
  m.box(x,d/2-.801,-.12,3.745,4.656,H+1.012,'College')
  m.box(x,d/2-.792,H+.886,4.047,5.026,.327,'Lime')
  for j in range(n):
   plane(m,x,d/2+1.588,j*F+.74,1.724,2.015,'RoomBlue',180)
   m.box(x,d/2+1.559,j*F+.199,3.801,.213,.24,'Edge')
 portal(m,0,-d/2-.351)
 if k in [2,6,12,17]:lamp('泽园 · 门灯',0,-d*.5-2.3,2.579,73,r=.39,parent=m.frame)

def cheng(m,w,d,k):
 n=6;H=19.81
 if k<8:
  # Narrow folded gable and shallow white perpendicular stair projections.
  envelope(m,0,.661,0,w,d-1.49,H,'Academy')
  for angle in (0,180):
   baywall(m,0,.661-(1 if not angle else -1)*(.5*d-.745),angle,w,n,3.221,style='dorm',ma='College',width=3.551,front=not angle)
  eave(m,0,.66,H,w,d-1.37,'Slate',2.398,.81)
  K=3 if w>35 else 2
  for j in range(K):
   x=(j-(K-1)/2)*(w-9.34)/(K-1)
   m.box(x,-d/2+.881,-.256,6.374,4.69,H+.74,'IvoryGable')
   for level in range(n):
    plane(m,x,-d/2-1.511,.911+level*3.217,3.655,1.636,'RoomGrey')
    m.box(x,-d/2-1.457,.721+level*3.217,4.128,.446,.171,'Edge')
   m.box(x,-d/2+2.683,H+.311,7.119,8.923,.174,'Lime')
   m.roof(x,-d/2+2.692,H+.472,7.133,8.918,1.643,'Slate',ridge=7.137)
   m.box(x,-d/2+2.667,H+2.067,.14,7.287,.104,'Silver')
  for s in (-1,1):
   endwall(m,s*w/2,.11,d,n,H,s,'IvoryGable')
  portal(m,0,-d/2-1.271)
 else:
  # SW four blocks form two double courts with stepped, flat parapets.
  tile='RoofFelt' if k<10 else 'IvoryGable'
  step=1.829 if k<10 else 3.341
  dh=14.31 if k<10 else 15.976
  F=3.215 if k<10 else 3.293
  H=n*F+.5
  for s in (-1,1):
   x=s*w/4;y=s*step*(-1 if k%2 else 1)
   envelope(m,x,y,0,w/2,dh,H,'College')
   baywall(m,x,y-dh/2,0,w/2,n,F,style='dorm',ma='College',width=3.641,front=True)
   baywall(m,x,y+dh/2,180,w/2,n,F,style='residence',ma='Lime')
   m.box(x,y,H-.203,w/2+.221,dh+.411,.354,'Edge')
   m.box(x,y,H+.154,w/2-.48,dh-.23,.081,tile)
   for t in (-1,1):
    m.box(x+t*(w/4-.112),y,H+.102,.23,dh+.217,.437,'IvoryGable')
    m.box(x,y+t*.5*dh,H+.103,w/2+.223,.24,.445,'IvoryGable')
   if k<10:
    for j in range(4):
     rx=x+(j-1.5)*5.761
     m.box(rx,y+1.6,H+.22,2.242,1.15,1.13,'ServiceGrey')
     m.box(rx,y+1.602,H+1.324,2.298,1.219,.116,'Lime')
     m.box(rx,y+.981,H+.431,2.134,.02,.604,'StoneBorder')
   m.box(x+s*1.77,y+dh/2-.295,.041,5.23,2.219,H+.612,'IvoryGable')
   m.box(x+s*1.77,y+dh/2-.301,H+.591,5.444,2.617,.311,'ZeSlate')
   for j in range(n):
    plane(m,x+s*1.77,y+dh/2+.907,.77+j*F,2.229,1.971,'RoomPale',180)
   endwall(m,s*w/2,y,dh,n,H,s,'Lime')
   portal(m,x-2.14*s,y-dh/2-.356)
  if k in (9,10):lamp('澄园 · 楼门',7.,-9.895,2.391,67,r=.641,parent=m.frame)
def qin(m,w,d,k):
 # Five pitched roofs to the north. The remaining blocks are comb-shaped.
 n=6;H=19.58
 if k in (0,1,2,3,5):
  envelope(m,0,.0,0,w,d,H,'Deyi')
  for angle in (0,180):baywall(m,0,-(1 if not angle else -1)*d/2,angle,w,n,3.17,style='residence',ma='Deyi',front=not angle)
  eave(m,0,0,H,w,d,'RedTile',2.363,.587)
  for s in [-1,1]:
   x=w*.279*s
   m.box(x,d/2-1.343,.022,4.,5.,H+.12,'College')
   for j in range(6):plane(m,x,d/2+1.239,1.041+j*3.165,1.892,1.91,'RoomGrey',180)
   m.roof(x,d/2-2.022,H+.131,4.637,7.23,1.36,'RedTile',ridge=5.533)
   endwall(m,s*w/2,0,d,n,H,s,'IvoryGable')
   for j in [-1,1]:m.pillar(w*.479*s,j*d*.498,.037,.062,H-.251,'Edge',8)
  portal(m,.01,-d/2-.684)
 else:
  pods=max(2,round(w/11.066));step=w/pods
  for j in range(pods):
   x=(j-(pods-1)*.5)*step
   y=-(j-(pods-1)*.5)*(.876 if pods<5 else .546)
   D=d-1.32;W=step
   envelope(m,x,y,0,W,D,H,'College')
   for a in [0,180]:
    baywall(m,x,y-(-1 if a else 1)*D/2,a,step,n,3.186,style='residence',ma='College',width=3.61,front=not a)
   m.box(x,y,H-.314,W+.138,D+.534,.425,'IvoryGable')
   m.box(x,y,H+.14,W-.346,D-.146,.084,'RoofFelt')
   for s in [-1,1]:
    m.box(x+s*W*.492,y,H+.066,.166,D+.431,.347,'Cap')
    m.box(x,y+s*D/2,H+.069,W+.12,.202,.356,'Cap')
   m.box(x-1.643,y+D/2-.464,.031,3.621,2.943,H+.94,'Academy')
   m.box(x-1.643,y+D/2-.484,H+.944,3.769,3.082,.164,'Edge')
   m.box(x+2.585,y-2.792,H+.159,3.21,4.387,.327,'Cap')
   m.box(x+2.585,y-2.79,H+.477,2.897,4.069,.087,'Skyglass')
   for s in [-1,0,1]:m.box(x+2.581+s*.789,y-2.792,H+.536,.076,4.136,.124,'Silver')
   if j==0 or j==pods-1:
    S=1 if j else -1
    endwall(m,x+step*.5*S,y,D,6,H,S,'Lime')
  portal(m,0,-d/2-.322)
def service():
 for i,(u,v,z) in enumerate([(877,418.14,6.86),(919.16,489.92,5.82),(956.98,563.,4.79),(1007.7,635.96,3.811),(1029.48,672.09,3.32)]):
  with site('R-H%d'%(i+1),'润园 · 院间小楼 %02d'%(i+1),'dorm',u,v,z,12.68,11.21,7.46,0,'1–2','C','组团间小体量屋顶位置据影像推定，功能和层数未核准。','dorm/润园') as m:
   pad(m,12.2,11.21,'Paver',.45)
   hall(m,0,0,12.09,10.773,1,4.419,'glass','College','hip')
   m.box(0,-5.391,.141,6.529,.43,3.532,'GlassDark')
   for u0 in evenly(-3.04,3.04,5):m.box(u0,-5.667,.182,.047,.104,3.31,'Silver')
   m.box(0,-5.624,3.427,10.84,1.133,.28,'Slate')
   if i==4:
    m.box(0,-6.184,2.619,7.433,.221,1.233,'Maple')
    label('润园书院',0,-6.324,3.23,.897,'BlueSign',parent=m.frame,group='dorm',script=True)
   for s in (-1,1):m.box(s*3.004,-5.981,.084,.217,.219,3.292,'Auburn')
 with Mesh('润园 · 东西翼连廊','dorm/润园',(*pos(1019.396,652.9),3.581,0)) as m:
  for x in (-10.4,10.4):
   m.box(x,1.42,.014,5.351,12.682,10.511,'College')
   for k in (1,2,3):plane(m,x,-4.979,3.205*k-2.494,3.328,2.158,'RoomWarm')
   m.box(x,1.39,10.517,5.67,13,.251,'IvoryGable')
  m.box(0,6.63,3.026,26.34,2.806,.237,'Concrete')
  m.box(0,6.63,6.14,26.34,2.834,.297,'IvoryGable')
  for x in evenly(-9.3,9.3,6):
   for s in [-1,1]:m.box(x,6.625+s*1.229,.016,.186,.186,6.32,'Edge')
  for s in [-1,1]:m.box(0,6.625+s*1.229,3.262,25.92,.123,1.12,'Edge')
def build():
 for estate,id0,data in [('润园','R',RUN),('泽园','Z',ZE),('澄园','C',CHENG),('沁园','Q',QIN)]:
  for k,(u,v,w,a) in enumerate(data):
   n=6
   note='编号为项目索引，未映射宿舍门牌。围护和开间按区域样式估算。'
   quality='B'
   if id0=='R':
    z=[7.01,6.52,6.03,5.54,5.05,4.56,4.07,3.58,3.58,3.09][k]
    d=14.78;D=19.17;H=21.611
    if k in [7,8]:note+='双翼按天井断开处分栋，连接方式和楼号待核。'
   if id0=='Z':
    z=22.8-(v-716)/424*10.5+min(2.5,max(-1,(710-u)*.016))
    d=13.91;D=16.09;H=21.51
   if id0=='C':
    if k<8:
     z=19.3-(v-1151)*.012;d=13.901;D=16.971;H=22.33
    else:
     z=[15.4,15.4,15.15,14.92][k-8];d=D=18.97 if k<10 else 23.18
     quality='C';H=20.746;note+='西南四栋按组团关系暂列澄园。归属、宿舍编号和高度待核。'
   if id0=='Q':
    z=1.75+(v-811)*.009;d=589.1/w if k in [0,1,2,3,5] else 13.818
    D=d+2.82 if k in [0,1,2,3,5] else d+4.756;H=22.068 if k in [0,1,2,3,5] else 20.681
    note+='斜顶 5 栋与 11 至 15 幢的对应为推断。平屋面按屋顶单元划分。'
   code='D-'+id0+str(k+1).zfill(2)
   with site(code,estate+' · 宿舍 %02d'%(k+1),'dorm',u,v,round(z,2),w,D,H,a,n,quality,note,'dorm/'+estate) as m:
    pad(m,w,D,'Concrete',1.779)
    {'Z':ze,'R':run,'C':cheng,'Q':qin}[id0](m,w,d,k)
 service()
 import colleges
 colleges.entries()

