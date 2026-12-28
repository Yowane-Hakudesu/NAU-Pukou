"""Small-scale details for the background figures, in the local walking frame.
A swept sleeve follows the elbow, including sleeve hems and creases at the cuff.
"""
from geom import *
def sweep(m,P,T,ma,ratio=.88,n=12,phase=0,wave=.03):
 P=np.asarray(P,float);i0=len(m.v)
 for j,(p,r) in enumerate(zip(P,T)):
  d=P[min(len(P)-1,j+1)]-P[max(0,j-1)]
  d/=np.linalg.norm(d)
  u=np.cross([0,1,0],d);u/=np.linalg.norm(u)
  v=np.cross(d,u)
  for i in range(n):
   a=2*pi*i/n;f=1+wave*(cos(3*a+.3*j+phase)+.72*sin(5*a-.12*j)+.45*sin(7*a+phase))
   m.v.append(tuple(p+f*r*(u*cos(a)+ratio*v*sin(a))))
  if j:
   for i in range(n):
    a=i0+n*(j-1)+i;b=i0+n*(j-1)+(i+1)%n
    m.idx(ma,a,b,b+n,a+n)
 m.idx(ma,*range(i0+n-1,i0-1,-1))
 m.idx(ma,*range(len(m.v)-n,len(m.v)))
def sleeve(m,i,s,x,shoulder,elbow,hand,short,coat):
 A=np.array(shoulder);B=np.array(elbow);C=np.array(hand)
 def up(t):return A*(1-t)+B*t
 def fore(t):return B*(1-t)+C*t
 # Swinging arm, shoulder seam, folds around the elbow and cuff.
 p=np.array([-.012,0.,.029])
 v=s*.007
 first=[A+p+[.0,-.043*s,.038],A+[-.004,-.006*s,.036],A,up(.122),up(.341),up(.472)]
 ra=[.048,.071,.085,.089,.085,.079]
 if short:
  sweep(m,first+[up(.65),up(.684),up(.729)],ra+[.088,.093,.091],coat,.966,15,i,.048)
  sweep(m,[up(.53),up(.857),B,fore(.218),fore(.624),fore(.871),C],[.057,.053,.054,.051,.042,.031,.028],'Skin',.87,12,i,.004)
 else:
  # The forward elbow compresses cloth on the inside. A supporting shape
  # closes the small gap between sleeves when a forearm is sharply flexed.
  sweep(m,first+[up(.615),up(.747),up(.84),up(.926),B,fore(.078)],ra+[.078,.074,.078,.081,.078,.059],coat,.943,14,i,.056)
  sweep(m,[up(.926),B,fore(.075),fore(.132),fore(.283),fore(.47),fore(.62),fore(.722),fore(.817),fore(.86),fore(.899)], [.068,.073,.079,.066,.074,.064,.061,.069,.064,.056,.049],coat,.928,14,i+.9,.054)
  sweep(m,[fore(.865),fore(.879),fore(.965),fore(.979)],[.045,.05,.047,.042],coat,.919,13,i,.017)
  m.orb(*B,.069,.067,.068,coat,12,7)
  m.rod(fore(.865),C,.031,'Skin',11,.029)
 if (i in (4,14,15) and s==1) or (i in (8,9) and s==-1) or i in (11,12):
  m.orb(*C,.043,.029,.043,'Skin',12,7)
  for f in range(4):
   t=C+(.026,-s*.006,(f-1.5)*.015)
   m.rod(t+(-.008,.009*s,0),t+(.005,-.025*s,-.004),.0085,'Skin',7,.007,True)
 else:
  m.orb(*C,.037,.024,.047,'Skin',11,7)
  u=C+[.021,-.014*s,0];m.rod(u,u+(.029,-.012*s,-.038),.013,'Skin',8,.01,True)
  for f in range(4):
   t=C+[(f-1.4)*.015,.001,-.023]
   m.rod(t,t+[-.01,-.013*s,-.048+.004*abs(f-1.)],.0098,'Skin',7,.0075,True)
def shoe(m,s,x,y,z,mat):
 # Sole, rounded upper and laces, with a lifted heel at toe-off.
 from passers import form
 Q=len(m.v)
 form(m,[(x+.046,y,z-.073,.123,.05),(x+.047,y,z-.067,.135,.057),(x+.046,y,z-.046,.138,.058),(x+.041,y,z-.04,.135,.058)],'Edge',15,.004)
 form(m,[(x+.042,y,z-.043,.137,.061),(x+.044,y,z-.027,.135,.06),(x+.029,y,z+.006,.119,.064),(x,y,z+.036,.081,.056),(x-.009,y,z+.058,.061,.052)],mat,16,.012)
 for j in range(4):
  x1=x+.034+.019*j;z1=z+.044-j*.009
  m.rod((x1,y-.029,z1-.004),(x1+.009,y+.029,z1-.006),.0032,'Cap',6)
 m.rod((x+.042,y+s*.056,z+.004),(x-.022,y+s*.051,z-.02),.007,'Slate' if mat=='Snow' else 'Silver',6)
 m.orb(x-.067,y,z+.025,.009,.019,.022,mat,7,5)
 if x<-.2:
  for k,(X,Y,Z) in enumerate(m.v[Q:],Q):
   u,v=rot(X-x,Z-z,-23.71)
   m.v[k]=(x+u,Y,z+v)
def collar(m,i,coat,form):
 # Locally model a hood resting behind the neck or a turned-down collar.
 if i in (0,5,7,8,12,13,14,15):
  m.orb(-.069,0,1.357,.087,.148,.091,coat,15,8)
  m.orb(-.014,0,1.412,.095,.128,.069,coat,15,8)
  for s in (-1,1):
   a=(.092,s*.066,1.426)
   b=(.153,s*.047,1.294-.033*s)
   m.rod(a,b,.003,'Cloth' if i==14 else 'LightWall',5)
   m.pillar(b[0],b[1],b[2]-.016,.005,.019,'Nickel',5)
 else:
  for s in (-1,1):
   m.face(coat,(.089,.023*s,1.386),(.143,.073*s,1.349),(.083,.096*s,1.423),(.081,.03*s,1.447))
def details(m,i,hair):
 # Near-field accents. These are illustrative, faceless at campus scale.
 for s in (-1,1):
  m.orb(.152,.035*s,1.601,.006,.016,.0041,'Hair',8,5)
  m.rod((.145,.061*s,1.616),(.161,.023*s,1.617),.0036,'Hair',6,.0042)
  m.orb(.048,.077*s,1.622,.032,.012,.049,'Hair',9,6)
  m.orb(.081,.064*s,1.63,.034,.014,.025,'Hair',9,6)
  m.rod((.029,.077*s,1.663),(.058,.079*s,1.583),.016,'Hair',8,.009)
 for j in range(9):
  a=(j-4)*.0171
  m.orb(.121-.038*abs(a/.078)**1.34,a,1.662+.007*sin(i+j),.048,.025,.049+.006*cos(i*j),'Hair',9,6)
 m.rod((.153,-.019,1.539),(.153,.019,1.539),.0023,'Drape',5)
 if i in (0,3,7,12,13):
  for s in [-1,1]:
   m.line([(.1715,.009*s,1.619),(.162,.068*s,1.619),(.159,.061*s,1.59),(.168,.014*s,1.59),(.1715,.009*s,1.619)],.004,.004,'Ink')
   m.rod((.162,.068*s,1.615),(.03,.084*s,1.61),.0028,'Ink',6)
  m.rod((.1715,-.011,1.611),(.1715,.011,1.611),.0028,'Ink',6)
 if i in (6,11,14):
  for s in (-1,1):
   m.face('PaleGreen',(.11,.078*s,1.563),(.094,.056*s,1.515),(.142,0,1.49),(.182,0,1.542),(.184,0,1.577))
   m.rod((.11,.077*s,1.562),(.036,.085*s,1.59),.0024,'Snow',5)
   m.rod((.094,.056*s,1.515),(.034,.083*s,1.56),.0024,'Snow',5)

