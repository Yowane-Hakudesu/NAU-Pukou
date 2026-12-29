from audit import *
from academy import School,HOUR,YDOOR,REAR
FEET=[[-16,-16,0],[16,16,72]]
def clear(k,p,q=None):
 line(k,p,p+[0,0,.033] if q is None else q,'empty',FEET)
def stairtest(name,g,x,y1,y2,z1,z2,n,w):
 s=np.sign(y2-y1)
 d=(y2-y1)/n;h=(z2-z1)/n
 for i in range(n):
  e=z1+h*(i+1)
  def at(x0,z):return g.where(V(x+x0,y1+d*(i+.5),z))
  probe(name+'_floor'+str(i),at(0,e),True,False)
  clear(name+'_head'+str(i),at(0,e+min(n-i-1,2)*h+.081))
 for off in [.735,1.302]:
  a=g.where([x,y2+s*off,z2])
  probe(name+'_land'+str(off),a)
def school():
 for i in range(4):
  s=School(i);g=s.g;w=s.w;e=s.e;r=s.r;f=s.fold
  key='s'+str(i)+'_'
  def see(k,v,t,d=.7):aim(key+k,g.where(v),g.where(t),d)
  def move(k,v,yaw,d,pitch=1.):view(key+k,g.where(v)+[0,0,67],pitch,g.yaw+yaw,d+1.,d)
  see('front',(e+11.4,-3.24,1.626),(e-1.66,0,5.113 if not s.zh else 6.19),1.05)
  see('hero',(e+17.,14.7,9.1),(e-4.479,.224,6.14))
  see('bird',(e+12.32,-39.875,36.28),(1.093,-1.721,5.071))
  see('rear',(w-12.785,-6.75,2.414),(w,0,5.26))
  see('court',(s.stop-1.232,3.,1.614),(s.start+2.59,1.,4.5))
  see('eave',(s.start+.65,s.r-1.477,5.844),(s.stop-1.,s.r-1.696,6.111))
  if i in [0,3]:
   see('ascent',(f.ascent,-4.227,1.636),(f.ascent,.337,2.683))
   move('up',(f.ascent,f.y0-1.407,0),90,1.212)
   move('turn',(f.descent,f.y1+1.042,HOUR/2),-90,1.195)
  if s.zh:
   see('name',(e+.66,0,1.658),(e-8.011,0,9.011))
   see('steps',(e-8.4,-2.892,5.803),(e+2.303,0,1.771))
   see('lab',(e-7.186,0,5.722),(e-12.51,0,5.567))
   for j in range(24):
    t=V(e-7.411*(j+.5)/24,0,HOUR*(j+1)/24+.005)
    probe(key+'stair'+str(j),g.where(t),True,False)
    clear(key+'head'+str(j),g.where(t)+V(0,0,17))
   move('enter',(e+2.08,3.412,-.24),180,2.797)
  else:
   for y in (-4.296,0,4.296):
    clear(key+'front'+str(y),g.where([e+1.2,y,.061]),g.where([e-3.92,y,.061]))
   move('enter',(e+2.44,0,-.24),180,2.248)
  for j in range(s.levels-1):
   stairtest(key+'up'+str(j),g,f.ascent,f.y0,f.y1,j*HOUR,j*HOUR+HOUR/2,f.n,2)
   stairtest(key+'back'+str(j),g,f.descent,f.y1,f.y0,j*HOUR+HOUR/2,(j+1)*HOUR,f.n,2)
  for y in [-(r+3.61)/2,(r+3.61)/2]:
   clear(key+'west'+str(y),g.where([w-1.89,y,.061]),g.where([w+3.641,y,.061]))
  for j in range(s.levels):
   for d in (-1.,1.):
    y=d*(s.r-1.87);z=HOUR*j
    if s.banks[d]<=j:continue
    clear(key+'hallway'+str(j)+'_'+str(d),g.where([s.start-.614,y,z+.061]),g.where([s.stop+.472,y,z+.061]))
   if j:
    x=s.stop-1.258
    clear(key+'cross'+str(j),g.where([x,-r+1.65,z+.087]),g.where([x,r-1.685,z+.087]))
  for j,(q,ang,num)in enumerate(s.rooms):
   mat=rot(ang)
   def at(x,y,z):return g.where(q+V(x,y,z)@mat)
   tag=key+num
   for u in [-1,1]:
    y=YDOOR if u>0 else REAR
    clear(tag+'door'+str(u),at(5.78,y,.086),at(2.036,y,.086))
    probe(tag+'sill'+str(u),at(4.09,y,0))
   clear(tag+'aisle',at(0,-4.135,.068),at(0,2.66,.068))
   clear(tag+'backrow',at(3.827,-4.132,.068),at(-3.161,-4.132,.068))
   clear(tag+'frontrow',at(3.33,3.589,.068),at(1.18,3.589,.068))
   line(tag+'chalk',at(-1.1,4.198,2.093),at(-1.1,5.417,2.093))
   line(tag+'glazing',at(-3.21,2.09,1.699),at(-4.76,2.09,1.699))
   line(tag+'lectern',at(-1.333,3.647,1.751),at(-1.333,3.647,.819))
   probe(tag+'middle',at(0,.823,0))
   if num in ('101','204','302','403'):
    for col,x in enumerate([-3.011,-1.259,1.259,3.011]):
     for l in range(7):
      y=2.354-.859*l
      line(f'{tag}desk{col}_{l}',at(x,y,1.12),at(x,y,.554))
      for u in [-1,1]:line(f'{tag}chair{col}_{l}_{u}',at(x+.304*u,y-.352,1.25),at(x+.304*u,y-.352,.27))
   if num=='101' and i in (0,3):
    for name,v,t in [('rearview',(0,-4.398,1.653),(0,4.888,1.414)),('side',(3.471,-3.995,1.64),(-1.433,3.255,1.501)),('teach',(-2.12,4.012,1.563),(.711,-.83,1.329)),('board',(.176,3.048,1.413),(.068,4.844,1.957)),('into',(5.931,3.997,1.66),(1.315,3.728,1.46)),('leave',(2.66,-3.875,1.639),(5.715,-3.949,1.235))]:
     aim(key+name,at(*v),at(*t),1.)
    move('class',q+V(6.039,3.952,0)@mat,ang+180,.863)
    move('room',q+V(0,-4.209,0)@mat,ang+90,1.371)
