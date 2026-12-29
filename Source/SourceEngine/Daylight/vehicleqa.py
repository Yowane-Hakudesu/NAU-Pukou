"""Exercise the restored alignment using the unmodified Sandbox vehicle."""
from audit import *
from jstreet import axis
import jxplan
def build(name):
 g=jxplan.base()
 def end(y):
  q=g.where([axis(y),y,0])
  q[2]=terrain2.ground(q[:2])
  return q
 for d,y0,y1 in [('north',-4.62,32.81),('south',32.81,-4.62)]:
  a,b=end(y0),end(y1)
  v=b-a
  view('jeep_'+d,a+[0,0,64],0.,degrees(math.atan2(v[1],v[0])),7.791)
  views[-1].append([a,b,-90])
  aim('jeep_exit_'+d,b+[0,0,72],a+[0,0,36],1.04)
 save(name)
if __name__=='__main__':build(sys.argv[1])
