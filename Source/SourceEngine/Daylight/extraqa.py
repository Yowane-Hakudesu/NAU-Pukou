from rainbow import *
from audit import *
from schoolqa import clear
def flighttest():
 import rainbow as rr
 g=stair()
 def pic(k,v,t,d=.946):aim('r_'+k,g.where(v),g.where(t),d)
 pic('full',(1.064,-7.718,1.98),(.11,6.475,4.822))
 pic('open',(-2.471,-3.24,1.583),(-.595,6.227,3.576))
 pic('mid',(-2.694,10.692,7.139),(-.55,21.403,11.857))
 pic('back',(2.803,RUN+.925,RISE*TN+1.727),(.212,7.21,3.225))
 pic('high',(13.211,-2.29,24.71),(-5.883,3.76,1.626))
 for s in [-1,1]:
  x=2.54*s
  u='r_west'if s<0 else'r_east'
  for j in range(TN):
   y,z=shape(j)
   start=g.where([x,y+.5*DEPTH,z])
   probe(f'{u}_{j}',start,True,False)
   clear(f'{u}_head{j}',start+V(0,0,17.97))
   if j%NSTEP==NSTEP-1 and j<(NF-1)*NSTEP:
    probe(f'{u}_rest{j}',g.where([x,y+DEPTH+LAND*.5,z]),True,False)
  view(u+'_walk',g.where([x,-.81,.216]if s<0 else[x,RUN+1.43,TN*RISE+.324])+[0,0,64],-10 if s<0 else 19,g.yaw+90*s*-1,6.702,5.5)
  view(u+'_return',g.where([x,-.81,.216]if s>0 else[x,RUN+1.43,TN*RISE+.324])+[0,0,64],-10 if s>0 else 19,g.yaw+90*s,6.702,5.5)
def fieldviews():
 w=world()
 for i,shots in [
 (125,[('tower',(27,-62,8.),(-6,2,14.)),('square',(22,-31,2.),(7,4,5.8)),('column',(1,-9,1.67),(-13.6,7,14.))]),
 (101,[('zewide',(23.,-24.,5.411),(1,-3,3.46)),('ze',(9.24,-16.95,1.55),(-2.054,-3.118,3.24))]),
 (150,[('goal',(3,8,1.68),(0,-59,5.)),('tower',(24,9,8.66),(1.,-63.,8.69)),('qin',(-37,41,7.),(1.,-19.,3.7)),('bank',(1,.13,1.63),(-46,1,4.123)),('mount',(27.,66.,54.),(-3.,-16.,2.13))]),
 (165,[('qin',(29.,-43.,6.44),(1.,-12.,4.28)),('roof',(18.,-39.,27.33),(6,-5,8.71))]),
 (24,[('hall',(2,-53,6.91),(1,0,5.67)),('lane',(-47.,11.,3.33),(-9.,4.,6.32)),('north',(-28.,64.,3.17),(-5.,7.,7.65))]),
 (51,[('run',(17,-43.,4.59),(11,1.,6.24)),('rear',(-16,44.,1.62),(-11,3,5.21)),('wide',(29,54.,86.),(-3,13.,1.54))]),
 (143,[('site',(27,-31,2.56),(-2,1,4.4)),('roof',(23,34,32),(-4.,-2.,1.3))])]:
  o=w.a.objects[i]['frame']
  def pt(v):return frame(i,np.array(o[:3])+V(*v)@rot(o[3]))
  for key,a,b in shots:aim('extra'+str(i)+'_'+key,pt(a),pt(b),.857)

def extras():
 import volley
 import extras as ex
 from kit import Geo
 from schoolqa import stairtest
 def pic(k,v,t):aim(k,g.where(v),g.where(t),.879)
 def walk(k,v,a,d):
  view(k,g.where(v)+[0,0,67],3,g.yaw+a,d+1.056,d)
 g=volley.court()
 pic('v_hall',[4.811,-23.254,3.105],[1,-13.43,5.285])
 pic('v_front',[-1.281,-20.136,.984],[0,-13.376,3.39])
 pic('v_net',[-2.133,9.067,1.665],[-5.9,1.,2.591])
 pic('v_seat',[10.556,-11.99,1.673],[6.112,-.439,3.184])
 pic('v_mid',[.064,9.128,6.54],[0,-.76,.68])
 pic('v_exit',[.072,-1.014,1.631],[-1.99,13.51,2.4])
 pic('v_high',[-17.1,25.497,31.51],[.03,6.95,3.93])
 for s in [-1,1]:
  for l in [-1,1]:
   x=l*1.511
   q=f'v{s}_{l}'
   a=volley.D
   y=a+3.282
   for j in range(4):
    u=s*(y-(j+.5)*.401);z=-.669+.16725*(j+1)
    probe(q+'step'+str(j),g.where([x,u,z]),True,False)
    clear(q+'head'+str(j),g.where([x,u,z+.417]))
   probe(q+'porch',g.where([x,s*(a+.831),-.002]))
   clear(q+'door',g.where([x,s*(a+1.062),.048]),g.where([x,s*(a-2.38),.048]))
   probe(q+'travel',g.where([x,s*(a+4.253),-.669]),False,False)
   clear(q+'approach',g.where([x,s*(a+6.111),-.285]),g.where([x,s*(a+3.814),-.285]))
   for k in range(12):
    x0=l*volley.TC+(k-5.5)*.766
    line(q+'net'+str(k),g.where([x0,-.222,2.083]),g.where([x0,.222,2.083]))
    line(q+'below'+str(k),g.where([x0,-.222,1.023]),g.where([x0,.222,1.023]),'empty')
   for j in range(1,13):
    probe(q+'court'+str(j),g.where([l*volley.TC,s*(j if j<12 else 11.762),0.]))
   line(q+'bench',g.where([l*volley.TC,s*12.841,.939]),g.where([l*volley.TC,s*12.841,.14]))
   clear(q+'benchfront',g.where([l*volley.TC,s*11.909,.03]))
   walk(q+'_walk',[x,s*(y+2.834),-.382]if l==-1 else [x,s*10.722,.003],s*l*90.,2.139)
 g=ex.gallery()
 pic('e_centre',[1.34,-16.086,1.634],[.429,-1.605,3.041])
 pic('e_logo',[1.864,-8.755,1.466],[.311,-2.487,1.751])
 pic('e_up',[-6.436,-4.857,1.696],[-16.52,5.35,12.524])
 pic('e_curve',[6.291,-9.753,1.648],[-14.,-5.312,5.472])
 pic('e_tower',[7.593,-27.264,8.235],[-8.941,3.81,10.358])
 for j in range(15):
  x=(j-7)*.733
  u=(j-7)*.593
  line('e_letter'+str(j),g.where([u,-4.169,.515]),g.where([u,-.971,.515]))
  if j in [0,14]:
   u=4.417*(1 if j==14 else -1)
   line('e_beside'+str(j),g.where([u,-4.169,.751]),g.where([u,-2.61,.751]),'empty')
  probe('e_floor'+str(j),g.where([x,-6.07,0.]),True,False)
  clear('e_way'+str(j),g.where([x,-6.07,.079]))
 g=ex.space(101,'zeways')
 pic('z_face',[4.185,-10.581,1.633],[-.33,-2.87,2.26])
 pic('z_side',[-2.61,-7.663,1.7],[2.72,-1.39,2.013])
 walk('z_front',[.711,-6.979,-.05],90.,1.032)
 walk('z_top',[6.92,-1.277,-.04],180.,1.165)
 for i in [145,150]:
  g=ex.field(i)
  L=(52.5*25.1 if i==145 else 40.5*25.)/M
  for s in [-1,1]:
   y=s*L
   q=f't{i}_{s}'
   for j in range(15):
    a=(j-7)*.42
    clear(q+'mouth'+str(j),g.where([a,y-s*.89,.071]),g.where([a,y+s*.276,.071]))
    line(q+'pad'+str(j),g.where([a,y-s*.473,2.51]),g.where([a,y+s*.36,2.51]))
    line(q+'back'+str(j),g.where([a,y+s*1.17,1.793]),g.where([a,y+s*1.991,1.793]))
    line(q+'roof'+str(j),g.where([a,y+s*.781,2.867]),g.where([a,y+s*.781,1.941]))
   for l in [-1,1]:
    line(q+'side'+str(l),g.where([l*3.39,y+s*.67,.7]),g.where([l*4.01,y+s*.67,.7]))
   pic(q+'sport',[2.1,y-s*9.173,1.642],[.3,y,1.33])
   walk(q+'walk',[.1,y-3.087*s,.08],s*90.,1.167)
  if i==145:continue
  pic('t_wide',[21.001,14.056,16.713],[-7.128,3.969,1.643])
  pic('t_track',[4.965,22.,1.652],[.261,-43.784,5.923])
  pic('t_bank',[-13.13,-29.674,1.79],[1.005,-44.664,6.09])
  pic('t_hedge',[1.061,-31.94,1.731],[-1.416,-49.137,2.94])
  pic('t_step',[-17.866,-19.743,1.694],[-26.07,-12.856,2.841])
  pic('t_upper',[-30.49,-3.253,4.391],[3.777,9.31,1.2])
  for j,a in enumerate(ex.AISLES):
   for k in range(16):
    x=-ex.MX-ex.QDEP*(k+.5)/2
    z=(k+1)*ex.QR/2
    probe(f'tseat{j}_{k}',g.where([x,a,z]),True,False)
    clear(f'tpass{j}_{k}',g.where([x,a,z+.417]))
   walk('t_climb'+str(j),[-ex.MX+.788,a,.066],180.,1.469)
