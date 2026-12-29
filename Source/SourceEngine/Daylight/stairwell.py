"""Metric flights with continuous underside, toe guards and grasp rails."""
from kit import *
def flight(g,base,w,n,d,h,a=0,k='Portal',string='Edge',stepmark='Granite',rail='Steel',split=False,edges=True):
 q=np.array(base)
 def at(x,y,z):return q+V(x,y,z)@rot(a)
 for j in range(n):
  g.box(*at(0,(j+.5)*d,j*h),w,d,h,k,a,'stairs')
  g.box(*at(0,j*d+.036,(j+1)*h-.001),w-.053,.044,.005,stepmark,a,False)
 # A stair spine is fitted under the tread corners. This stair does not place
 # a hidden walking ramp above the modeled steps.
 bottom=np.array([at(-w*.5,0,0),at(-w*.5,n*d,n*h),at(-w*.5,n*d,n*h-.198),at(-w*.5,0,-.198)])
 side=V(w,0,0)@rot(a)
 def solid(loop):
  q=np.vstack([loop,loop+side])
  s=q[TRI]
  r=np.sum(np.cross(s[:,1]-s[:,0],s[:,2]-s[:,0])*(s.mean(1)-q.mean(0)),axis=1)
  s[r<0]=s[r<0,::-1]
  g.add(s,string)
  g.hull(q,'stairs')
 solid(bottom)
 for s in [-1.,1.]:
  if not edges:continue
  x=s*(w/2-.04)
  g.beam(at(x,0,.04),at(x,n*d,n*h+.04),.118,.214,string,'stairs')
  if rail:g.rail(at(x,0,h*.59),at(x,n*d,n*h+h*.59),1.011,rail,n=max(2,n//4))
 if split:g.rail(at(0,0,h*.59),at(0,n*d,n*h+h*.59),1.027,rail,n=max(2,n//4))
 return at(0,n*d,n*h)
class Fold:
 def __init__(self,x,y,w=4.26,n=12,d=.309,h=4.16):
  self.x=x;self.y=y;self.w=w;self.n=n;self.d=d;self.h=h
  self.run=n*d;self.z=h/(2*n)
  self.x0=self.x-self.w/2;self.x1=self.x+self.w/2
  self.y0=self.y-self.run/2;self.y1=self.y+self.run/2
  self.end=self.y1+2.084
  self.ascent=x-w*.25;self.descent=x+w*.25
 def hole(self):return sh.box(self.x0-.021,self.y0-.002,self.x1+.021,self.end+.016)
 def add(self,g,floor,count,k='Portal',rail='Steel',line='Edge',band='Granite'):
  z=self.h*floor
  if floor<count-1:
   for x,y,v,az in [(self.ascent,self.y0,z,0),(self.descent,self.y1,z+self.h/2,180)]:
    flight(g,V(x,y,v),self.w*.5-.041,self.n,self.d,self.z,az,k,line,band,rail)
   g.box(self.x,(self.end+self.y1)*.5,z+self.h/2-.212,self.w+.037,2.084,.212,k,solid='stairs')
   g.rail([self.x0,self.end,z+self.h/2],[self.x1,self.end,z+self.h/2],1.069,rail)
   for x in [self.x0,self.x1]:g.rail([x,self.y1,z+self.h/2],[x,self.end,z+self.h/2],1.065,rail)
  if floor>0:
   for x in [self.x0-.052,self.x1+.052]:
    # Landing is backed by the wall so there are no blind floor edges.
    g.rail([x,self.y0+.046,z],[x,self.end+.063,z],1.069,rail)
   g.rail([self.x0-.051,self.end+.063,z],[self.x1+.051,self.end+.063,z],1.069,rail)
   if floor==count-1:g.rail([self.x0-.069,self.y0,z],[self.x-.006,self.y0,z],1.069,rail)
def gang(g,p,q,h=1.036,k='Steel',foot='RafterDark',glass=False):
 if np.linalg.norm(np.subtract(p,q))<.08:return
 g.rail(p,q,h,k,glass=glass)
 if foot:g.beam(np.array(p)+[0,0,h-.014],np.array(q)+[0,0,h-.014],.083,.049,foot,'rail')
