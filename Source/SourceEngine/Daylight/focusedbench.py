"""Repeat the player camera path without running the bulk physics scan."""
from bench import *
def poles(n):
 f=HERE/('qa'+n)/'proberesults.txt'
 if not f.is_file():f=bc.GROOT/'garrysmod/data/nau_temp_check_1229/proberesults.txt'
 raw=[int(j)-1 for j in f.read_text('ascii').splitlines()if j.isdigit()]
 pts=np.fromfile(TEST/'bodies.bin','<f4').reshape(-1,6)
 for i in raw:
  c=pts[i,:3].astype('d')
  for j in range(3):
   a=np.eye(3)[j]
   for s,sign in enumerate((1,-1)):
    line('postcross%d_%d_%d'%(i,j,s),c-sign*a*11,c+sign*a*.336)
   line('postmid%d_%d'%(i,j),c+a*.37,c+a*.626)
  line('posttest%d'%i,c,c+[0.,0.,.267])
def fast(n,skip=False):
 populate()
 if not skip:poles('field2')
 save(n)
if __name__=='__main__':fast(sys.argv[1],'--skip'in sys.argv)
