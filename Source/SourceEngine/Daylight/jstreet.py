"""Original east-shore road. Piecewise alignment follows the original map
asphalt sampled in the new building's local frame. Keep a full-width continuous
paved lane and curb from the south park to the north junction."""
from cfg import *
AXIS=np.array([[-79.,-25.862],[-75.,-25.458],[-72.,-25.181],[-66.,-24.763],[-61.,-24.771],[-55.,-24.801],[-49.,-25.176],[-42.,-25.955],[-36.,-26.482],[-29.,-26.921],[-19.,-27.389],[-11.,-27.683],[0.,-27.961],[8.,-28.235],[16.,-28.448],[21.,-28.759],[26.,-29.213],[31.,-29.806],[38.,-30.739],[45.,-31.227],[52.,-31.535],[58.,-31.444],[64.,-31.098],[70.,-30.507],[74.,-30.082],[78.,-29.653]])
HALF=2.252
def axis(y):return np.interp(y,AXIS[:,0],AXIS[:,1])
def clear(x,y):
 return (abs(x-axis(y))<HALF+1.902)&(y>-78.)&(y<77.06)
def grade(z,x,y):
 r=abs(x-axis(y))
 w=np.clip((y+78.4)/7.83,0,1)*np.clip((79.4-y)/7.51,0,1)*np.clip((5.72-r)/2.562,0.,1.)
 h=np.interp(y,[-79.,-66.,-45.,-20.,-7.,25.,42.,56.,72.,79.],[1.141,1.151,1.189,1.225,1.276,1.276,1.348,1.415,1.551,1.617])
 z[:]+=w*(h-z)
def paint(layer,x,y,tint):
 mask=(y>-76.501)&(y<76.97)
 d=(x-axis(y)).astype('f')
 rim=mask&(np.abs(d)<HALF+.314)
 if not rim.any():return
 # A continuous transport surface, interrupted neither by the terrace
 # border nor the cross alley which branches towards the undercroft.
 # Carry the lakeside sidewalk through the radiused side roads as well.
 west=(y<-9.)&(y>-76.512)&(d>-4.342)&(d<1.814)
 east=(y<36.)&(y>-55.39)&(d>1.754)&(d<4.712)&(x<-24.561)
 tint(west|east,'Paver',.944,4.87,(x,y))
 tint(rim,'Granite',1.037,3.113,(x,y))
 lane=mask&(np.abs(d)<HALF)
 tint(lane,'Road',1.064,6.676,(x,y))
 joint=rim&~lane&((y%.802)<.061)
 layer[joint]=[83,81,77]
 for s in [-1,1]:
  t=(d*s-HALF)
  gutter=(t<0)&(t>-.126)&mask
  layer[gutter]=(layer[gutter]*.76).astype('B')
  for i,t0 in enumerate([-49.12,-15.39,3.719,23.147,50.817,68.348]):
   c0=mask&(t>-.358)&(t<-.04)&(abs(y-t0-.69*s)<.346)
   layer[c0]=[86,91,92]
   layer[c0&(((y-t0)% .073)<.038)]=[44,45,42]
 for sy,dx in [(-62.317,.161),(-30.48,.738),(-1.573,-.944),(19.562,.997),(45.761,-1.012),(72.944,.057)]:
  r=(d-dx)**2+(y-sy)**2
  layer[r<.129]=[54,56,59]
  layer[(r<.113)&(r>.088)]=[116,118,116]
  layer[(r<.079)&((d*1.416+y)%.081<.03)]=[67,71,73]

def realign(t):
 # Retract the ends of the original diagonal boardwalk rails to the
 # curb. Move the posts and their hulls by exactly the same vector field.
 origin=xyz([204.,6.,1.4])
 x,y,z=np.moveaxis((t-origin)@rot(-A)/M,-1,0)
 west=(x>-39.5)&(x<-26.3)
 bridge=west&(y>.33*(x+29.4)+.1)&(y<7.649)
 edge=west&~bridge&(y<-.42)&(y>-65.439)&(x>-30.08)
 if not np.any(bridge|edge):return t
 f=np.clip((x+39.5)*.288,0.,4.278)
 oldx=np.interp(y,[-64.7,-61.39,-58.14,-54.82,-51.48,-48.13,-44.79,-41.44,-38.08,-34.73,-31.39,-28.03,-24.67,-21.29,-17.89,-14.47,-11.04,-7.58,-4.11,-.62],[-28.236,-27.67,-27.32,-27.17,-27.17,-27.33,-27.58,-27.9,-28.21,-28.47,-28.69,-28.87,-29.01,-29.12,-29.2,-29.27,-29.32,-29.37,-29.41,-29.47])
 shift=np.where(bridge,-f,np.where(edge,axis(y)-2.697-oldx,0.))
 # Keep both balustrades supported by their diagonal cap stones, including
 # the last segment on each bank. The deck meets the road at about 23°.
 north=y>.421*(x+38.)+.1
 dy=np.where(bridge,shift*np.where(north,.415,.433),0.)
 return (t+(shift[...,None]*rot(A)[0]+dy[...,None]*rot(A)[1])*M).astype(t.dtype)
