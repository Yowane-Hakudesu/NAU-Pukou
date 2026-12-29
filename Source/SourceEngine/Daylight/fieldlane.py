"""Access between the Runyuan dining hall and the northwest track gate.
The road, curb cuts and ironwork are painted into the same mip chain as the grass.
The ENU coordinates intentionally follow the campus survey, not picture pixels.
"""
from cfg import *
def avenue(y):
 return np.interp(y,[316,322,326,330,335,343,353,365,380,396,411,431,454,461,468,473,476,481], [50.,68.,78.,84.,90.8,97.,101.2,104.4,106.7,107.4,107.5,107.4,106.6,105.,101.4,95.,85.,66.])
def east(y):
 return np.interp(y,[267,326,366,394,406,422],[123.6,124.1,124.8,124.9,124.8,124.6])
def hstreet(y):
 return np.interp(y,[319,330,342,369,400,427,454,473,487],[2.013,2.016,1.887,1.709,1.697,1.88,1.957,2.289,2.368])
def clear(x,y):
 return ((x>78.)&(x<133.7)&(y>333.5)&(y<484.47)&((x>avenue(y)-8.65)|(y>465.)|(y<353.)))|((x>120.541)&(x<132.1)&(y>265)&(y<345))|((x>109.)&(x<199.)&(y>419.)&(y<499.8))
def level(z,x,y):
 def set0(t,target):z[:]+=np.clip(t,0,1)*(target-z)
 # 6 outdoor courts, all with level basket bases and the same approach height.
 q=np.maximum(np.abs(x-155.)-40.61,np.abs(y-461.6)-35.2)
 set0((3.95-q)/4.01,1.954)
 # Walk to the courts from the track. The inside line shadows the actual
 # edge of the running surface, the outer verge rises gently to meet asphalt.
 h=hstreet(y)
 s=avenue(y);r=east(y)
 a=np.clip((y-331.1)/5.6,0,1)*np.clip((481.2-y)/7.,0,1)
 set0(np.clip((12.4-np.abs(x-s))/5.26,0,1)*a,h)
 rise=np.maximum(np.clip((y-405.)/20.,0,1),np.clip((323-y)/43.,0,1)*.64)
 path=1.198+rise*.747
 w=1.-np.clip((x-112.)/11.,0,1)
 v=np.maximum(80.-x,np.maximum(332.-y,x-131.6))
 e=np.clip((y-328.3)/12.,0,1)*np.clip((433.6-y)/8.22,0,1)
 set0(np.clip((4.-v)/5.,0,1)*np.clip((x-s-4.32)/3.,0,1)*e,h*w+path*(1.-w))
 set0(np.clip((y-253.)/14.,0,1)*np.clip((427.-y)/7.,0,1)*np.clip((6.6-abs(x-r))/3.49,0,1),path)
 # Do not let the tennis base break through at the west side.
 set0(np.clip((4.26-np.maximum(abs(x-103.26)-18.553,abs(y-296.64)-35.676))/4.26,0,1),1.967)
 set0(np.clip((3.1-np.maximum(abs(x-137.51)-20.93,abs(y-435.82)-11.42))/3.17,0,1),1.954)
def manhole(layer,x,y,a,b,r=.601):
 near=(abs(x-a)<r+.06)&(abs(y-b)<r+.06)
 if not near.any():return
 u=x[near]-a;v=y[near]-b
 q=np.hypot(u,v)/r
 cover=layer[near].astype('f')
 d=np.sin(47*(u+v))*np.sin(47*(u-v))
 t=(np.sin(24.*np.arctan2(v,u))>.38)&(q>.64)&(q<.79)
 cover[q<1.]=[169,163,146]
 cover[q<.941]=[62,62,58]
 use=q<.837;cover[use]=[102,103,99]+d[use,None]*24.
 cover[t]=[64,60,52]
 cover[(q<.508)&(q>.411)]=[83,80,73]
 cover[q<.305]=[126,121,115]
 layer[near]=np.clip(cover,0,255)
def paving(layer,x,y,tint):
 # North road follows the creek, swings into the old east access behind
 # the dining block and turns southwest just before the tennis courts.
 s=avenue(y).astype('f')
 r=east(y).astype('f')
 v=x-s;tick=(y>318.77)&(y<479.9)
 width=np.interp(y,[318,324,330,345,400,457,462,467,472,476,480],[14.92,10.51,7.6,5.5,5.463,5.463,5.594,6.14,8.1,13.16,17.32])
 lane=tick&(np.abs(v)<width)
 lot=(y>366.1)&(y<461.48)&(v>3.516)&(v<7.012)
 lawn=(x>97.)&(x<131.57)&(y>334.86)&(y<426.94)
 lawn|=(x>91.)&(x<115.76)&(y>415.)&(y<466.6)
 lawn|=(x>121.9)&(x<130.54)&(y>290)&(y<335.5)
 turf=(x>127.68)&(x<149.43)&(y>387.6)&(y<427.78)
 # Do not repaint the curve or its lane markings.
 m=np.hypot(x-180.13,np.maximum(0.,abs(y-335.02)-42.198))
 lawn=(lawn|turf)&(m>49.22)&~((x<121.44)&(y<332.4))
 tint(lawn,'Grass',.965,7.5)
 tint(((abs(x-r)<2.248)&(y>260.2)&(y<425.3))|((x>126.1)&(x<137.14)&(abs(y-380.61)<2.3)&(m>47.22)),'Paver',1.017)
 tint((x>109.)&(x<129.45)&(y>419.2)&(y<428.752),'Granite',1.024,4.51)
 tint(((x>114.)&(x<132.41)&(y>423.76)&(y<428.94))|((x>109.)&(x<118.18)&(y>427.)&(y<455.455)),'Paver',.991)
 # West path and the break under the tall planting.
 tint(((y>338.)&(y<467.9)&(v< -5.4)&(v> -9.14))|((x>71.8)&(x<106.3)&(abs(y-438.65)<3.13)),'Paver',.975)
 tint(lane|lot,'Road',1.163,6.25)
 curb=(y>352.)&(y<458.)&((abs(v+5.53)<.161)|((abs(v-7.017)<.146)&(abs(y-423.77)>5.43)))
 layer[curb]=np.clip(layer[curb]*.48+[82,81,74],0,255)
 # Cracks and paired circular access covers are albedo, never a second polygon.
 u=abs(y-421.28-.44*(x-105.4)-.596*np.sin((x+y)*1.34)-.16*np.cos(x*9.3))
 layer[lane&(u<.057)]=(layer[lane&(u<.057)]*.57).astype('B')
 for a,b in [(106.6,446.22),(106.97,428.33),(103.44,403.82),(106.7,379.17),(103.54,360.11)]:
  manhole(layer,x,y,a,b,.569)
