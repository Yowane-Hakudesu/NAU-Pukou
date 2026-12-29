"""Grade plus access street following the north-up Runyuan images.
East/north are site metres, the gate detail itself lives in the player frame."""
from cfg import *
GATE=V(-236.32,907.94,10.319)
H=.17
TOP=GATE[2]
BOT=TOP-20*H
YAW=A+.21
D=.327
T1=-4.256
T2=T1-D*10-1.877
END=T2-10*D
def gateuv(x,y):
 q=(xy(np.stack([x,y],-1))-xy(GATE))@rot(-YAW)[:2,:2]/M
 return q[...,0],q[...,1]
def lane(y):
 import bankplan
 return np.interp(y,list(bankplan.Y)+[826,862,876,886,932],list(bankplan.X)+[-219.46,-226.8,-231.2,-235.8,-236.32])
def flat(x,y):
 return ((x>-239.)&(x<-172.)&(y>815.)&(y<885.))
def grade(z,x,y):
 reach=(x>-330)&(x<-100)&(y>560)
 if not reach.any():return
 def apply(mask,h,alpha=1):
  z[mask]=z[mask]*(1.-np.broadcast_to(alpha,x.shape)[mask])+np.broadcast_to(h,x.shape)[mask]*np.broadcast_to(alpha,x.shape)[mask]
 cx=lane(y);d=np.abs(x-cx)
 a=np.clip((14-d)/5,0,1)
 a*=np.clip((y-733)/23,0,1)*np.clip((894-y)/9,0,1)
 apply(a>0,np.interp(y,[721,755,794,818,886],[6.33,6.53,6.866,6.914,BOT]),a)
 for X,Y,r,h in [(-202.,848.,17.,6.868),(-181.6,847.7,14.,6.892),(-204.,870.6,17.,7.38),(-190.87,802.25,20.,6.941),(-182.5,768.02,20.,6.61)]:
  d=np.maximum(abs(x-X)-r,abs(y-Y)-(13.21 if Y==848 else 6.45))
  a=np.clip((6.-d)/6.,0,1)
  apply(a>0,h,a)
 u,v=gateuv(x,y)
 # Hold up the roadside and make a genuine cutting for the stairs. The
 # shared displacement stays below both the tread and the landing.
 target=BOT+(TOP-BOT)*np.clip((v-END-1.84)/9.42,0,1)-.095
 target=np.where(v>=.215,TOP-.087,target)
 target=np.where((v<-1.1)&(v>END),np.minimum(target,BOT+.038),target)
 target=np.where(v<=END,BOT-.054,target)
 target=np.where(v>14.,TOP-.087-2.87*np.clip((v-20.)/15.,0,1),target)
 a=np.clip((16-np.abs(u))/7.4,0,1)*np.clip((v-END+5.2)/3.8,0,1)*np.clip((25.-v)/4.1,0,1)
 apply(a>0,target,a)
 road=np.clip((v+1.1)/3.,0.,1.)*np.clip((30.-v)/9.,0,1)*np.clip((53.-abs(u))/14.,0,1)
 apply(road>0,TOP-.105-.025*np.maximum(0,u-9),road)
def clear(x,y):
 u,v=gateuv(x,y)
 route=((abs(x-lane(y))<6.25)&(y>762)&(y<886))
 stop=((abs(u)<7.45)&(v<5.4)&(v>END-8.))|((abs(u)<42)&(v>1.2)&(v<17.2))
 return route|stop|((x>-220)&(x<-154)&(abs(y-768.24)<4.147))|((abs(x+163.34)<5.55)&(y>792.)&(y<812.))|((abs(x+160.71)<6.48)&(y>754.)&(y<772.))|((x>-226)&(x<-187)&(abs(y-844)<3.3))|((x>-223)&(x<-145)&(abs(y-806.6)<5.65))
# Parallel stalls keep the three side paths clear, leaving a walkable
# strip even at the kink in Wenxin Road. Native cars are 72.68 HU wide.
PARALLEL_BAYS=((868.55,1),(852.70,4),(835.76,0),(819.82,4))
PARK_D=3.018
def paint(layer,x,y,tint):
 cx=lane(y);d=x-cx
 use=(y>=759.)&(y<=888.)
 lane0=use&(abs(d)<4.91)
 tint(use&(abs(d)<7.79),'Paver',.931)
 tint(lane0,'Road',1.06,6.4)
 for a,b,c,v in [(-229,-184,844.5,4.6),(-219,-150,806.6,4.1),(-216,-155,768.229,3.888),(-229,-178,828.1,3.51),(-229,-175,861.2,3.51)]:
  tint((x>a)&(x<b)&(abs(y-c)<v*.5)&~lane0,'Paver',.976)
 for a,b,c in [(-163.34,794.,809.),(-160.71,758.,771.)]:tint((abs(x-a)<2.49)&(y>b)&(y<c),'Paver',.943)
 u,v=gateuv(x,y)
 tint((abs(u)<9.8)&(v>END-2.1)&(v<5.12),'Paver',.954,4.74)
 u=u.astype('f');v=v.astype('f')
 # Shishan Road on the public side of the entrance.
 edge=(abs(u)<41.7)&(v>1.76)&(v<18.07)
 tint(edge,'Paver',.924,4.79,(u,v))
 public=edge&(v>5.086)&(v<15.62)
 tint(public,'Road',1.12,7.31,(u,v))
 layer[public&((abs(v-10.27)<.061)|(abs(v-10.494)<.061))]=[211,184,118]
 layer[public&(((abs(v-7.74)<.071)|(abs(v-12.93)<.071))&(u%6.227<2.351))]=[202,200,189]
 layer[public&((abs(v-5.31)<.077)|(abs(v-15.39)<.077))]=[187,186,178]
 layer[public&(u>8.8)&(u<12.11)&(v%1.2<.56)]=[191,190,182]
 layer[edge&(abs(v-2.928)<.164)]=[175,150,109]
 # Yellow edge, hatched parking and perpendicular crossing under the canopy.
 k=lane0&(y<882.)&(np.abs(np.abs(d)-4.6)<.072)
 stops=np.zeros_like(lane0)
 for center,model in PARALLEL_BAYS:
  t=abs(y-center)
  stops|=lane0&(d>1.17)&(d<4.6)&(t<5.186)&((d<1.294)|(t>5.044))
 zebra=lane0&(abs(y-806.12)<2.31)&((d+.38)%1.024<.417)
 layer[k]=[216,189,108];layer[stops|zebra]=[183,183,171]

RUN_SITE=[-163.43,788.27,7.]
def ry_uv(x,y):
 q=xy(np.stack([x,y],-1))
 u=xyz(RUN_SITE)
 a=(q[...,0]-u[0])/M;b=(q[...,1]-u[1])/M
 return a*ROT[0,0]+b*ROT[0,1],a*ROT[1,0]+b*ROT[1,1]
def ry_ground(z,I,J):
 import siteplans
 x,y=siteplans.local2(I,J,RUN_SITE,A)
 # One low step over the threshold from the service street and a small
 # apron to allow vehicles to sit level. Fall away to the next pair of halls.
 for a,b,c,d,h in [(-21.657,22.14,-5.33,6.14,6.838),(-17.28,35.81,-24.96,-14.68,6.623),(-22.1,14.083,-14.651,-5.216,6.826),(-21.,2.23,21.491,40.663,6.861)]:
  dst=np.maximum.reduce([a-x,x-b,c-y,y-d])
  z+=np.clip((3.544-dst)/3.033,0.,1.)*(h-z)
 t=(x>-9.223)&(x<1.387)&(y<-8.722)&(y>-14.352)
 z[t]=6.831
def ry_clear(x,y):
 u,v=ry_uv(x,y)
 return ((u> -25.752)&(u<39.481)&(v>-27.783)&(v<7.528))|((u>-23.05)&(u<19.531)&(v>=7.541)&(v<42.045))
def ry_paint(layer,x,y,tint):
 u,v=(a.astype('f')for a in ry_uv(x,y))
 south=(u>-26.943)&(u<7.904)&(v<-5.055)&(v>-15.112)
 drive=(u>-27.62)&(u<-15.17)&(v<-6.855)&(v>-29.118)
 tint(south|drive,'Road',1.132,5.444,(u,v))
 tint((u<-2.522)&(u>-18.371)&(v<-5.631)&(v>-7.343),'Grass',1.046)
 tint(((u<-15.284)&(u>-26.831)&(v<-13.916)&(v>-17.563))|((u<-21.789)&(u>-26.106)&(v<-2.701)&(v>-7.322)),'Grass',1.037)
 tint((u>1.674)&(u<6.719)&(v<-5.233)&(v>-8.572),'Paver',.977,4.61,(u,v))
 # Screening planting between the parcel station and the north arcade.
 tint((u>=-21.78)&(u<19.839)&(v>11.919)&(v<20.522),'Grass',.988)
 tint(((u>-24.158)&(u<-.11)&(v>20.191)&(v<40.16))|((u>-8.587)&(u<-5.113)&(v>8.798)&(v<24.253))|((u>-23.889)&(u<-20.09)&(v>6.202)&(v<30.16)),'Paver',1.011,3.41,(u,v))
 tint((u>-23.153)&(u<22.513)&(v>6.005)&(v<8.711),'Paver',.924,4.21,(u,v))
 # Inlaid square access covers and parking markings stay on the same ground.
 for px,py in [(-4.186,-9.437),(-12.928,-11.316),(-20.852,11.396),(-11.55,19.703)]:
  f=np.hypot(u-px,v-py)
  layer[(f<.296)]=[91,92,86]
  layer[(f<.264)&(f>.245)]=[56,61,62]
  layer[(f<.19)&(((u+v)*13)%1<.283)]=[82,81,78]
 for cx in (-8.335,-5.39,-3.825,-1.029):
  layer[(abs(u-cx)<.037)&(v>-13.81)&(v<-9.861)]=[184,183,176]
