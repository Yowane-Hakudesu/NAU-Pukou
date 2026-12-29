"""Apron on west side of Runyuan. All positions use the dining hall frame."""
from cfg import *
import siteplans
SITE=V(41.396117,439.871698,2.81)
def uv(x,y):
 q=xy(np.stack([x,y],-1))
 return siteplans.local2(q[...,0],q[...,1],SITE,A-90.)
def level(z,I,J):
 x,y=siteplans.local2(I,J,SITE,A-90.)
 edge=np.maximum.reduce([-15.511-x,x-26.913,-46.183-y,y+21.])
 t=np.clip((4.331-edge)/4.173,0,1)
 z+=t*(2.41-z)
def removed(x,y):
 a,b=uv(x,y)
 return (a>-12.75)&(a<27.529)&(b>-45.171)&(b<-21.816)
def apron(layer,x,y,tint):
 u,v=(a.astype('f')for a in uv(x,y))
 m=(v>-45.28)&(v<-21.811)&(u>-12.861)&(u<26.769)
 if not m.any():return
 tint(m,'Road',1.242,5.714,(u,v))
 tint(m&(((u>25.994)&(v>-38.172))|((u>18.02)&(v>-43.74)&(v<-39.338))),'Paver',.919,3.5,(u,v))
 # A long stainless drainage grate, flush with the pavement.
 drain=(np.abs(u+12.393)<.194)&(v<-24.166)&(v>-43.413)
 layer[drain]=[140,142,137]
 slots=drain&(abs(u+12.393)<.127)&(np.mod(v,.121)<.042)
 layer[slots& (abs(u+12.393)>.023)]=[46,49,48]
 layer[drain & (np.mod(v-1.143,.896)<.019)]=[73,74,71]
 # Leave the grade clear along the route from the stream and the library.
 for j in range(3):
  a=17.61+j*.42
  strip=(abs(u-a)<.032)&(v>-44.825)&(v<-43.671)
  layer[strip]=[182,179,168]
