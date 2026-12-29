"""Micro-grading in HE (Hammer) coordinates for the public entrances."""
from cfg import *
def local2(x,y,q,a):
 p=xyz(q)
 dx=(x-p[0])/M;dy=(y-p[1])/M
 return dx*cos(radians(a))+dy*sin(radians(a)),dy*cos(radians(a))-dx*sin(radians(a))
RISE0=4.819
STAIR1=[251.,54.,1.742]
STAIR2=[296.,54.,8.731+RISE0]
def bank(x,y):
 # Re-estimate the local relief to accommodate the full stair count.
 t=np.minimum(np.clip((x-249.)/47.,0.,1.),np.clip((398.-x)/44.,0.,1.))
 t*=np.minimum(np.clip((y+47.)/53.,0.,1.),np.clip((169.-y)/37.,0.,1.))
 return t*RISE0
def grade(z,I,J,X,Y):
 z+=bank(X,Y)
 # Use actual Hammer positions, as these lawns sit in nonuniform parts of
 # the survey conversion. Keep the striped stair treads above the grass.
 p=xyz(STAIR1);q=xyz(STAIR2);d=q-p
 u,v=local2(I,J,STAIR1,degrees(math.atan2(d[1],d[0]))-90.)
 L=np.linalg.norm(d[:2])/M
 a=np.maximum(abs(u)-5.25,np.maximum(-2.55-v,v-L-2.34))
 h=STAIR1[2]+np.clip(v/L,0,1)*(STAIR2[2]-STAIR1[2])-.467+np.clip(-v,0.,1.4)*.21+np.clip((v-L)*.158,0,.318)
 z+=np.clip(1.-a/2.9,0.,1.)*(h-z)
 # Make the white paving sit continuously above the hillside at Ze College.
 u,v=local2(I,J,[-285.3700535,173.7928423,15.11],A-72.)
 t=np.clip((7.91-abs(u))*.651,0.,1.)*np.clip((8.484-abs(v+1.953))*.668,0.,1.)
 z+=t*(14.914-z)
 # Activity centre paving extends over the south-eastern slope. Grade up to
 # the basement, then leave the daylight between bushes and paving clear.
 u,v=local2(I,J,[-236.231142,487.138169,20.4],A)
 uv=np.c_[(u/.6093858).ravel(),(v/.6049437).ravel()]
 import shapely as sh
 plaza=sh.Polygon([(-57,19),(45,8),(54,-10),(17,-48),(-21,-39),(-51,10)])
 a=sh.distance(plaza,sh.points(uv)).reshape(I.shape)
 z+=np.clip((7.4-a)/5.61,0.,1.)*(20.214-z)
 # Athletic hall entrances have four 167 mm risers, with a gentle approach
 # at either side continuing to the main walk.
 x,y=local2(I,J,[460.316724,308.69965,5.6],A+30.)
 h=5.521-.349*np.clip((abs(y)-14.8)/1.991,0,1)
 margin=np.maximum(abs(x)-14.216,abs(y)-17.331)
 t=np.clip((3.1-margin)/3.1,0.,1.)
 z+=t*(h-z)
 f=np.clip((9.271-abs(x))/3.44,0.,1.)*(abs(y)>14.8)
 h=5.172-np.maximum(abs(y)-21.841,0.)*np.where(y>0,.183,.274)
 z+=f*np.clip((27.-abs(y))/2.,0,1)*(h-z)
 # Run the old track onto a level promenade under the western stand.
 u,v=local2(I,J,[428.941,148.075,3.05],A+4.8)
 x=u+26.86
 f=np.clip(1.-np.maximum(abs(x)-4.37,abs(v)-24.277)/3.322,0.,1.)
 z+=f*(3.098-z)
 # Slope around the NAU planting bank at the south bend.
 t=np.clip((17.16-abs(u))*.253,0.,1.)*np.clip((v+57.)*.161,0.,1.)*np.clip((-v-40.27)*.414,0.,1.)
 h=3.098+np.clip((-v-45.032)*.429,0.,2.629)
 z+=t*(h-z)
def removed(x,y):
 u=x-460.316724;v=y-308.69965
 X=u*.866025+v*.5;Y=v*.866025-u*.5
 u=x-428.94;v=y-148.075
 t=u*.996493+v*.08368;r=v*.996493-u*.08368
 return ((x>-250.13)&(x<-207.68)&(y>462.1)&(y<492.6))|((abs(X)<24.476)&(abs(Y)<34.61))|((abs(X)<15.01)&(Y>28.)&(Y<40.45))|((abs(X)<20.)&(Y< -29.1)&(Y> -45.8))|((abs(t+40.676)<7.426)&(abs(r)<37.432))|((abs(t)<24.167)&(r< -63.85)&(r> -77.93))
