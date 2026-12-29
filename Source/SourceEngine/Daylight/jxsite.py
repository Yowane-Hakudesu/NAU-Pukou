"""Grade and paving under the coffee terrace and the connecting gallery."""
from cfg import *
import siteplans,jstreet
ORIGIN=[204.,6.,1.4]
def convert(X,Y):
 q=xy(np.stack([X,Y],-1))
 return siteplans.local2(q[...,0],q[...,1],ORIGIN,A)
def removed(X,Y):
 x,y=convert(X,Y)
 return jstreet.clear(x,y)|((x>-23.316)&(x<24.71)&(abs(y)<53.831))|((x>-30.631)&(x<-13.21)&(y>-13.51)&(y<38.2))|((x>-28.3)&(x<-6.961)&(y>49.119)&(y<74.76))
def level(z,I,J):
 x,y=siteplans.local2(I,J,ORIGIN,A)
 def setflat(dist,h,fade=3.721):
  z[:]+=np.maximum(0.,np.minimum(1.,(fade+.147-dist)/fade))*(h-z)
 setflat(np.maximum(abs(x)-22.317,abs(y)-52.551),1.264,3.311)
 # Keep the west embankment between the built area and the waterside walk.
 setflat(np.maximum(abs(x+22.08)-7.657,abs(y-13.617)-25.129),1.276,2.503)
 setflat(np.maximum(abs(x+17.4)-11.069,abs(y-61.865)-11.692),1.299)
 setflat(np.maximum(abs(x+13.851)-6.57,abs(y+12.249)-2.98),.943,3.063)
 # The path down to the rainbow steps starts just east of the foyer.
 v=(x-20.41)/8.87
 f=np.clip((6.37-abs(y-30.872))/3.302,0.,1.)*np.clip((30.-x)*1.3,0.,1.)*np.clip((x-19.)*.4,0.,1.)
 z[:]+=f*(1.264+.285*np.clip(v,0.,1.)-z)
 jstreet.grade(z,x,y)
def paving(layer,X,Y,tint):
 x,y=(a.astype('f')for a in convert(X,Y))
 paths=((abs(x)<25.011)&(abs(y)<53.827))|((x>15.41)&(x<34.183)&(abs(y-31.251)<3.065))|((x>-29.416)&(x<-7.18)&(y>46.35)&(y<74.991))
 terrace=(x>=-29.779)&(x<=-7.391)&(y> -14.172)&(y<35.81)
 if not np.any(terrace|paths):
  jstreet.paint(layer,x,y,tint);return
 tint(paths,'Paver',1.114,5.038,(x,y))
 if not terrace.any():
  jstreet.paint(layer,x,y,tint);return
 # Interlaced slate and honed square stones. The joints are part of this
 # single displacement colour map rather than a stack of decals.
 tint(terrace,'Road',1.187,4.479,(x,y))
 U=x/.354;V=y/.354
 iu=np.floor(U).astype('i');iv=np.floor(V).astype('i')
 v=V-iv;u=U-iu
 L=(iu-iv)%4
 idx=iu+iv
 stone=(L<=1)
 idu=iu-(L==1)
 idv=iv+(L==3)
 vline=(np.minimum(v,1.-v)<.071)&(stone|((L==2)&(1-v<.071))|((L==3)&(v<.071)))
 uline=(np.minimum(u,1.-u)<.071)&(~stone|((L==1)&(1-u<.071))|((L==0)&(u<.071)))
 grout=uline|vline
 med=np.clip(np.sin(idu*2.618+idv*5.211)*.685+np.sin(idv*2.991)*.341,-1.,1.)
 block=(layer[terrace].astype('f')*.541+[88.,84.,81.])+(med[terrace]*12.-grout[terrace]*37.)[:,None]
 layer[terrace]=np.clip(block,0,255)
 frame=terrace&((abs(x+22.791)<.193)|(abs(x+29.445)<.183)|(abs(y-35.587)<.202)|(abs(y+5.561)<.177)|(abs(x+13.245)<.15))
 tint(frame,'Road',1.417,3.312,(x,y))
 deck=terrace&(x>-22.742)&(x<-11.089)&(y>5.919)&(y<13.309)
 tint(deck,'Paver',1.21,4.261,(x,y))
 jstreet.paint(layer,x,y,tint)
