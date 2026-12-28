"""West stair photographed by NAU. South facade interpreted from site geometry.
Procurement NSCDL2023-080 specifies about 868 m2 on levels 2--5,
15 pairs of aluminium tubular jambs on each floor. It doesn't locate individual
windows on a plan. The distribution along this wing is a scaled inference.
"""
from architecture import *
from terrain import G
origin=pos(1404,1173.6)
def grade():
 # Landing, shrubs and a small paved apron immediately beyond the end stairs.
 for x,y,w,d,z,fade in [(-43.14,-8.21,11.76,25.24,9.621,9.87),(-52.94,-9.15,9.72,21.72,9.319,9.97),(-4.,-19.37,81.77,6.76,9.616,7.89)]:
  X,Y=at(*origin,7,x,y)
  G.patch(X,Y,w,d,7,z,fade)
  G.clear(X,Y,w+.31,d+.52,7)
def build():
 with site('A-02','位育楼','admin',1404,1173.6,9.74,79,42,21.615,7,5,'B','校方 2023 年改造公告提及二至五层外廊合计约 868 ㎡、每层 15 处百叶构件。西侧端墙参考校方照片。窗墙分配、南向面宽和标高按影像推算。') as m:
  m.box(-4.31,-9.66,-1.44,78.36,16.42,1.485,'Paver')
  m.box(30.513,2.69,-1.127,18.47,39.41,1.159,'Paver')
  F=3.922
  # Main body closes behind the glazed corridor. Preserve separate ground porch.
  hall(m,-2.713,-9.39,63.11,11.35,5,F,'school','Academy','flat',ends=False)
  hall(m,31.461,2.273,37.919,12.67,5,F,'school','Academy','flat',90)
  # Clerestory caps, western stair flight and landings based on the 2019 photo.
  envelope(m,-35.764,-7.328,0,6.78,7.09,19.892,'Lime')
  m.box(-39.131,-7.223,.004,.315,6.297,18.322,'IvoryGable')
  m.box(-39.172,-7.27,18.281,.322,6.392,1.649,'Spandrel')
  m.box(-35.796,-7.322,19.907,7.18,7.46,.156,'Zinc')
  m.box(-36.721,-10.53,-.017,5.145,.373,19.97,'Lime')
  for i in range(6):
   z=F*i
   top=1.39 if i==5 else 1.07 if i==1 else .696
   m.box(-36.457,-13.276,z-.34,5.456,4.932,.336,'Concrete')
   if i>0:
    m.box(-39.269,-13.275,z-.264,.221,4.972,top+.312,'Spandrel')
    m.box(-39.324,-13.278,z+top+.051,.236,5.024,.052,'Edge')
    m.box(-36.51,-15.754,z-.13,5.706,.191,top+.213,'Spandrel')
    for q in range(1,5):
     m.box(-39.397,-10.795-.997*q,z-.242,.016,.017,top+.263,'Nickel')
   if i<5:
    y=-11.72
    for u in range(11):
     m.box(-38.781+.28*u,y,z+.04+u*F/22,.307,1.79,.19,'Concrete')
     m.box(-35.981-.28*u,y-2.074,z+.04+F/2+u*F/22,.307,1.794,.199,'Concrete')
    m.box(-35.072,-12.747,z+F/2-.145,1.68,3.93,.233,'Concrete')
    m.rod((-38.811,y-.91,z+.961),(-35.821,y-.91,z+2.874),.032,'Nickel',8)
  blocker(m.code,-36.495,-13.176,-.26,5.436,5.496,20.49,0,m.frame)
  label('位育楼',-39.358,-6.471,14.67,1.394,'Ink',-90,True,m.frame,True,'admin')
  # Aluminium window area is the gross opening, including frames.
  step=4.96
  width=step-.112
  wh=868./(width*60)
  assert abs(width*wh*60-868)<1.e-6
  cx=.233
  for j in range(16):
   x=cx+(j-7.5)*step
   m.box(x,-16.363,.02,.316,1.34,3.934,'Lime')
   m.box(x,-16.831,.06,.48,.461,.578,'StoneBorder')
   m.box(x,-16.961,3.82,.112,.292,F*4+.321,'IvoryGable')
  for j in range(5):
   z=(j+1)*F
   m.box(cx,-15.968,z-.171,74.64,2.217,.264,'Lime')
   m.box(cx,-17.076,z-.059,74.81,.31,.151,'StoneBorder')
   m.box(cx,-16.814,z+.061,74.498,.523,.757,'Academy')
   m.box(cx,-17.108,z+.731,74.719,.541,.112,'Cap')
   if j==4:break
   m.box(cx,-16.847,z+.836+wh,74.529,.539,F-wh-.759,'Lime')
   for k in range(15):
    u=cx+step*(k-7.);h=z+.836
    # A fixed louvred ventilator between paired 100 x 50 mm face sections.
    panel=.711;v=u+.087*(-1 if k%2 else 1)
    windowcol=rooms[(k*23+7*j)%len(rooms)] if k%3 else 'Glass'
    plate(m,u,-17.012,h,width,wh,windowcol)
    for yy in [0,.47,wh-.623,wh]:
     m.box(u,-17.05,h+yy-.028,width,.092,.056,'Silver')
    for side in (-1,1):
     x=v+side*(panel*.5+.025)
     m.box(x,-17.125,h,.05,.10,wh,'Alu')
     for f in (.5,1.):
      m.box(x+f*(u+side*width*.5-x),-17.058,h,.046,.083,wh,'Silver')
    m.box(v,-17.048,h+.022,panel,.058,wh-.044,'RoofDark')
    for q in range(21):
     m.box(v,-17.119,h+.065+q*(wh-.13)/20,panel,.102,.05,'Nickel')
    m.box(u,-17.089,h-.009,width+.03,.237,.053,'IvoryGable')
  for s in (-1,1):
   m.box(cx+37.264*s,-16.041,4.0,.15,2.168,16.34,'Lime')
   m.pillar(cx+s*36.487,-17.306,.004,.074,20.17,'Cap',10)
   for h in np.arange(.54,19.88,2.12):
    m.box(cx+s*36.487,-17.213,h,.20,.258,.066,'Nickel')
  portico(m,.185,-15.71,8.59,3.633)
  for i in range(8):
   m.box(-43.21-.742*i,-9.66,-1.214,.768,15.67,1.213-i*.061,'Paver')
  for s in [-1,1]:
   m.box(-42.417,-7.54+2.762*s,-.262,5.742,.24,.564,'Granite')
  m.box(-42.4,-7.54,-.284,5.41,5.371,.482,'Soil')
  for i in range(7):
   x,y=pol(1.628,360*i/7,-42.429,-7.541)
   instance('brush2',x,y,.16,(1.79,1.89,2.1+.223*(i%3)),41.*i,'plants/位育楼',m.frame)
  for j,u in enumerate((-36.68,-30.96,-25.186,-16.57,18.5,29.6)):
   # Landscaping strip is clear of the driveway, aligned with the southern sill.
   instance('crown'+str(j%3),u,-20.02,-.15,(7.76,8.04,8.88+.663*(j%4)),117+j*66,'plants/位育楼',m.frame)
   for q in (-2,0,2):
    instance('shrubC',u+q,-19.624,-.159,1.772,33*j+q,'plants/位育楼',m.frame)
  for x in [-23.812,12.318,32.749]:
   lamp('位育楼 · 廊灯',x,-16.191,3.622,116,(1,.698,.436),.21,(0,-.39,-1),1.242,m.frame)
  # Signed orientation marker beside the side entrance.
  m.pillar(-43.61,-16.991,-.411,.046,2.743,'Zinc',9)
  m.box(-43.61,-16.991,2.18,.076,.722,.824,'BlueSign')
  label('P',-43.677,-16.994,2.619,.458,'Snow',-90,False,m.frame,False,'admin')

