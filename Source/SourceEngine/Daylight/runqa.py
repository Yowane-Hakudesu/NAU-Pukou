"""Checks for public stairs and gallery, never a bedroom."""
from audit import *
import rypublic as ry
FEET=[[-16,-16,0],[16,16,72]]
def stations():
 g=ry.site();H=ry.H
 cx=ry.CX
 loc=g.where
 def see(k,p,q,t=.91):aim('y_'+k,loc(p),loc(q),t)
 def walk(k,q,a,d,pitch=2.):
  view('y_'+k,loc(q)+[0,0,67],pitch,A+a,d+1.,d)
 def floor(k,x,y):
  q=loc([x,y,0]);q[2]=terrain2.ground(q[:2]);probe(k,q,False)
 def clear(k,p,q):line('y_'+k,loc(p),loc(q),'empty',FEET)
 see('gallery',[-6.083,4.36,3*H+1.653],[15.713,4.457,3*H+1.459],1.51)
 see('gallerywest',[3.061,4.396,3*H+1.651],[-14.,4.522,3*H+1.342])
 see('roof',[-7.92,4.983,3*H+1.618],[-7.47,32.366,3.612])
 see('door',[cx,3.718,2*H+1.641],[cx-.172,.052,2*H+1.149])
 see('stairs',[cx+1.134,-2.826,2.5*H+1.625],[cx+.359,2.862,3*H+1.142])
 see('turn',[cx+1.099,.239,3*H+1.169],[cx+.193,-3.881,2.5*H+1.373])
 see('bricks',[cx,1.174,1.66],[cx+1.968,5.636,1.477])
 see('inside',[cx,4.307,1.617],[ry.ROAD,4.361,1.443])
 see('check',[ry.ROAD,1.182,1.631],[ry.ROAD,-10.652,1.456])
 see('arrow',[ry.ROAD+.148,-5.591,1.61],[9.314,-12.014,1.185])
 see('reader',[9.113,-10.276,1.63],[6.632,-10.692,1.209])
 see('snack',[6.321,-11.168,1.655],[1.903,-6.477,1.219])
 see('exit',[4.698,-10.622,1.638],[-17.953,-8.771,1.567])
 see('opposite',[-8.618,-6.613,1.598],[-4.27,-14.218,6.483])
 see('entry',[-.461,-10.12,1.615],[6.47,-11.188,1.65])
 see('built',[-29.026,19.619,25.626],[2.226,-7.028,4.107])
 see('post',[-23.98,33.365,1.657],[-13.53,32.429,2.687])
 see('mail',[-20.616,25.792,1.63],[-12.706,27.922,1.402])
 see('outside',[-6.844,15.977,1.652],[-8.454,26.541,2.617])
 see('palms',[-11.444,20.066,4.142],[-8.797,5.395,10.372])
 # Foyer, door thresholds and both treads of every turning flight.
 for i in range(6):
  z=i*H
  for j in [-1,1]:
   x=cx+j*1.043
   clear(f'start{i}_{j}',[x,4.249,z+.049],[x,(1.764 if i==5 and j<0 else 1.612),z+.049])
   for k,y in enumerate([1.821,2.866,3.818,4.668]):probe(f'y_front{i}_{j}_{k}',loc([x,y,z]))
  clear(f'corridor{i}',[-20.626,4.248,z+.062],[20.626,4.248,z+.062])
  for k,x in enumerate(np.arange(-20.56,20.61,.771)):
   probe(f'y_paving{i}_{k}',loc([x,4.366,z]))
   if x>ry.WEST-.31 and x<ry.EAST+.31:continue
   if i==0 and ry.LO-.151<x<ry.HI+.151:continue
   line(f'y_wall{i}_{k}',loc([x,4.594,z+1.501]),loc([x,2.477,z+1.488]))
  for k,x in enumerate([.702,4.44,-9.628]):
   line(f'y_guard{i}_{k}',loc([x,4.434,z+(1.174 if i else .644)]),loc([x,6.146,z+(1.174 if i else .644)]))
  if i>=5:continue
  for j in [-1,1]:
   x=cx+j*1.134
   a=z if j<0 else z+H/2
   y0=ry.SY if j<0 else ry.EY
   for k in range(10):
    y=y0+j*(k+.5)*(ry.SY-ry.EY)/10
    h=a+H*(k+1)/20.
    probe(f'y_step{i}_{j}_{k}',loc([x,y,h]),True,False)
    clear(f'head{i}_{j}_{k}',[x,y,h+.361],[x,y,h+.397])
  clear(f'landing{i}',[cx-1.33,-2.867,z+H/2+.056],[cx+1.33,-2.867,z+H/2+.056])
  for m in range(6):
   probe(f'y_mid{i}_{m}',loc([cx-1.416+.566*m,-3.176,z+.5*H]))
 for k,j in enumerate(ry.LANES):
  line('y_gate'+str(k),loc([8.677,j,.871]),loc([6.261,j,.871]))
 for i,y in enumerate([-10.551,-12.132]):
  clear('barrier'+str(i),[9.369,y,.035],[4.866,y,.035])
  for j,x in enumerate(np.arange(4.969,9.388,.164)):
   probe('y_lane'+str(i)+'_'+str(j),loc([x,y,0]),False)
 clear('to_door',[9.18,4.599,.064],[9.18,-12.351,.064])
 clear('leave',[9.174,-10.593,.04],[3.447,-10.593,.04])
 for i,x in enumerate(np.arange(-20.26,4.,.37)):floor(f'y_drive{i}',x,-8.36)
 for i,y in enumerate(np.arange(11.11,21.237,.531)):floor(f'y_park{i}',-6.914,y)
 clear('mail',[-19.46,26.877,.071],[-4.624,26.877,.071])
 for i,x in enumerate(np.arange(-16.87,-11.74,.49)):
  line('y_post'+str(i),loc([x,27.447,.633]),loc([x,28.841,.633]))
 for i,x in enumerate([-11.51,-11.211,-10.909]):line(f'y_counter{i}',loc([x,27.462,.633]),loc([x,29.739,.633]))
 clear('counterlane',[-10.047,27.66,.061],[-10.047,30.311,.061])
 # Actual movement. Verify all endpoints with the stock Sandbox player.
 walk('down1',[cx+1.109,4.045,3*H],-90,1.489,22)
 walk('down2',[cx-1.099,-2.812,2.5*H],90,1.461,19)
 walk('up1',[cx-1.132,3.86,H],-90,1.366,-8)
 walk('up2',[cx+1.102,-2.989,1.5*H],90,1.453,-6)
 walk('east',[cx,4.335,0],0,4.17)
 walk('south',[9.169,4.391,0],-90,3.193)
 walk('lane1',[9.164,-10.552,0],180,1.427)
 walk('lane2',[2.641,-12.116,-.156],0,1.477)
 walk('west',[2.347,-8.377,-.167],180,4.149)
 walk('collect',[-20.266,26.784,-.155],0,2.683)
def runbrief():
 i=len(views)
 stations()
 names='y_gallery y_roof y_door y_reader y_post y_east y_up2 y_down2 y_lane1 y_collect'.split()
 views[i:]=[v for v in views[i:] if v[0] in names]
